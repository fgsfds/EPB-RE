"""Audit linked EPB source instructions, C/inline risk, tables and opaque CODE spans."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import build_epb
from c_restoration import registrations, select_section, select_omf_section, instruction_count
from link_omf import omf_key
from omf_sections import read_object
from restoration_build import ROOT, TOOLS, digest, dependencies, staged_sources, load_units
from inline_audit import has_inline, validate_inline_audit

DATA = {'db','dw','dd','dq','dt','do','dy','dz','incbin','resb','resw','resd','resq'}


def listing_counts(text, size):
    rows = []
    for line in text.splitlines():
        match = re.match(r'^\s*\d+ ([0-9A-F]{8}) ', line)
        if match:
            address = int(match[1], 16)
            source = line[40:].strip()
            if source:
                rows.append((address, source))
    counts = Counter()
    for index, (address, source) in enumerate(rows):
        end = rows[index+1][0] if index+1 < len(rows) else size
        if not 0 <= address <= end <= size:
            raise ValueError('Nonmonotonic NASM listing')
        code, _, comment = source.partition(';')
        code = re.sub(r'^times\s+\S+\s+', '', code.strip(), flags=re.I)
        opcode = code.split()[0].lower() if code else ''
        # Existing db annotations explicitly identify instruction encodings.
        instruction_db = opcode == 'db' and re.match(
            r'^(?:mov|lea|cmp|test|add|sub|xor|and|or|jmp|call|push|pop|nop|f[a-z]+)\b', comment.strip(), re.I)
        category = 'assembly' if opcode not in DATA or instruction_db else 'data_or_padding'
        counts[category] += end-address
    if sum(counts.values()) != size:
        raise ValueError('NASM listing does not account for complete section')
    return counts


def assemble_audit(nasm, scratch, source, bindings):
    stem = sha256(json.dumps([source,bindings],sort_keys=True).encode()).hexdigest()[:16]
    output, listing = scratch/(stem+'.bin'), scratch/(stem+'.lst')
    if not listing.exists():
        subprocess.run([nasm, '-f','bin',*(f'-D{k}={v}' for k,v in bindings.items()),
                        '-l',listing,ROOT/'src'/(source+'.asm'),'-o',output],check=True)
    return listing_counts(listing.read_text(), output.stat().st_size)


def omf_counts(placement, size, inline=False, audited_inline_bytes=None):
    instructions = instruction_count(placement, size)
    result = Counter(data_or_padding=size-instructions)
    if audited_inline_bytes is not None:
        if not inline or type(audited_inline_bytes) is not int or not 0 < audited_inline_bytes <= instructions:
            raise ValueError('Invalid validated inline assembly count')
        result['authored_inline_assembly'] = audited_inline_bytes
        result['c'] = instructions-audited_inline_bytes
    elif inline:
        result['inline_or_mixed_upper_bound'] = instructions
    else:
        result['c'] = instructions
    return result


def runtime_c_counts(row, placement, parts, build, inline):
    """Audit complete runtime CODE; preserve the NASM instruction/data totals."""
    if 'inline_assembly' in placement:
        from omf_fixups import read_externals, read_fixups
        blob = (Path(build)/(row['name']+'.obj')).read_bytes()
        compiled = (*read_object(blob, include_locals=True), read_externals(blob), read_fixups(blob))
        size = sum(parts.values())
        authored = validate_inline_audit(row, placement, compiled, size)
        result = omf_counts(placement, size, inline, authored)
        if result['data_or_padding'] != parts.get('data_or_padding', 0):
            raise ValueError('Runtime instruction/data ranges differ from the NASM baseline')
        return result
    result = Counter(data_or_padding=parts.get('data_or_padding', 0))
    result['inline_or_mixed_upper_bound' if inline else 'c'] = parts.get('assembly', 0)
    return result


def audit(build=None):
    build = Path(build) if build is not None else ROOT/'work/restoration-build'
    runtime=json.loads((TOOLS/'inputs/runtime-layout.json').read_text())
    versions=json.loads((TOOLS/'inputs/versions.json').read_text())
    manifest=json.loads((TOOLS/'inputs/omf/layout.json').read_text())
    nasm=build_epb.bundled_nasm() if sys.platform=='win32' else 'nasm'
    rows=registrations(); modules={}; results={}
    staged=staged_sources(load_units())
    with TemporaryDirectory(prefix='epb-attribution-') as directory:
        scratch=Path(directory)
        for target,version in versions.items():
            counts=Counter(); replacements={}; omf_replacements={}; omf_c_bytes=0
            for row in rows:
                placement=row['targets'].get(target)
                if placement:
                    if 'omf' in placement:
                        section=select_omf_section(placement,manifest['targets'][target])
                        omf_replacements[omf_key(section)]=(row,placement)
                    else:
                        section=select_section(placement,runtime[target])
                        replacements[(section['source'],section['address'])]=(row,placement)
            for section in runtime[target]:
                if section.get('object',1) not in (1,2):
                    continue
                parts=assemble_audit(nasm,scratch,section['source'],section['bindings'])
                if sum(parts.values()) != section['size']:
                    raise ValueError('Runtime listing size differs: '+section['source'])
                replacement=replacements.get((section['source'],section['address']))
                if replacement:
                    row,placement=replacement
                    sources=dependencies(ROOT/'src'/(row['source']+'.c'), staged)
                    inline=any(has_inline((ROOT/path).read_text()) for path in sources)
                    counts.update(runtime_c_counts(row,placement,parts,build,inline))
                else:
                    counts.update(parts)
            counts.update(assemble_audit(nasm,scratch,'hardware',
                {'DATA_BASE':version['hardwareBase'],'FPU_OFFSET':version['fpuOffset']}))
            for row in manifest['targets'][target]:
                if row['object'] not in (1,2):
                    continue
                entry=manifest['inputs'][row['sha256']]
                path=TOOLS/'inputs/omf'/entry['file']
                if path not in modules:
                    modules[path]=read_object(path.read_bytes())[0]
                if modules[path][row['section']]['cls']=='CODE':
                    replacement=omf_replacements.get(omf_key(row))
                    if replacement:
                        unit,placement=replacement
                        sources=dependencies(ROOT/'src'/(unit['source']+'.c'),staged)
                        inline=any(has_inline((ROOT/path).read_text()) for path in sources)
                        audited = None
                        if 'inline_assembly' in placement:
                            from omf_fixups import read_externals, read_fixups
                            blob=(build/(unit['name']+'.obj')).read_bytes()
                            compiled=(*read_object(blob,include_locals=True), read_externals(blob), read_fixups(blob))
                            audited=validate_inline_audit(unit,placement,compiled,row['size'])
                        attributed=omf_counts(placement,row['size'],inline,audited)
                        counts.update(attributed)
                        omf_c_bytes+=attributed['c']
                    else:
                        counts['opaque_code']+=row['size']
                else:
                    counts['data_or_padding']+=row['size']
            # The startup is an opaque historical object, not restored source C.
            counts['opaque_code']+=sum(len(s.payload) for s in build_epb.link_startup(version))
            assembly=counts['assembly']+counts['inline_or_mixed_upper_bound']+counts['authored_inline_assembly']
            source_code=assembly+counts['c']
            total=source_code+counts['opaque_code']
            results[target]=dict(counts, c_from_omf=omf_c_bytes, source_owned_instruction_bytes=source_code,
                code_and_opaque_bytes=total,
                assembly_percent_of_source_owned=round(100*assembly/source_code,6),
                assembly_percent_of_code_and_opaque=round(100*assembly/total,6),
                opaque_percent=round(100*counts['opaque_code']/total,6))
    return {'method':'NASM emitted instruction bytes; explicit db instruction annotations included; '
            'table/padding excluded; authored inline spans counted from pinned manual audits; '
            'unaudited mixed inline C conservatively charged in full; '
            'unreplaced historical CODE/startup objects remain opaque; restored OMF CODE uses explicit audited instruction ranges',
            'targets':results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'work/code-inventory.json')
    parser.add_argument('--build',type=Path,default=ROOT/'work/restoration-build')
    args=parser.parse_args()
    from restore import doctor
    doctor(args.build.resolve())
    result=audit(args.build.resolve()); args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
