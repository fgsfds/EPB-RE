"""Recompile pinned historical Build sources and compare complete EPB OMF inputs.

Research only: this does not register C coverage or replace production sections.
Obtain enginerr files from NBlood/Redneck-Rampage-RE at REVISION without
newline conversion. Supply an original Watcom 10.5 H directory separately.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import shutil

import restoration_build as rb
from link_omf import INPUTS, link_section, load_module
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object

REVISION = '4109fb04260eaaddf9ccfcd5ef42bcd355b5f353'
SOURCE_BLOBS = {
    'engine.c': '3034afa28fb51f3d54b390dd34ce644f6fe5aaba',
    'build.h': '9446962e445e9d9c868e5238b38d42dd4f515e03',
    'pragmas.h': '54d03efba615a4197b4a47e3ab979244a081f6a3',
    'ves2.h': '4a3ddf06a96c95391cb831c5b4c666e21dccabed',
    'buildlic.txt': '2751ea106870d5acba69071fc0b105b952153c2c',
    'makefile': '21df7bef89b9357acb759bc1f191e92a2cccc8d5',
}
ORIGINAL = '2d2fe08148359770d6f839cfd7919dacfdc83957c5947efb26eca2110b9afee4'
FLAGS = '/4r /s /or /bt=dos /i=.'


def source_inputs(root):
    paths = {p.name.lower(): p for p in root.iterdir() if p.is_file()}
    selected = {}
    for name, expected in SOURCE_BLOBS.items():
        path = paths[name]
        data = path.read_bytes()
        blob = sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()
        if blob != expected:
            raise ValueError('Unexpected source Git blob: ' + name)
        selected[name] = path
    return selected


def staged_source_inputs(root, provenance):
    """Reconstruct the exact staged profile from separately pinned seed blobs."""
    if 'source_seed' not in provenance:
        return source_inputs(root)
    if provenance['source_seed'] != 'seed' or not (root / 'seed').resolve().is_relative_to(root.resolve()):
        raise ValueError('Invalid original engine seed directory')
    seed = source_inputs(root / 'seed')
    expected = {name: path.read_bytes() for name, path in seed.items()}
    if provenance.get('semantic_changes'):
        from shared_engine_safety import apply, WORD_MODEL_SOURCE, POINTER_MODEL_SOURCE, ADDRESS_MODEL_SOURCE
        expected['engine.c'], changes = apply(expected['engine.c'])
        if (changes != provenance['semantic_changes']
                or provenance.get('safety_adapter_sha256') != rb.digest(rb.TOOLS / 'shared_engine_safety.py')
                or (root / 'wordmod.c').read_bytes() != WORD_MODEL_SOURCE
                or (root / 'ptrmod.c').read_bytes() != POINTER_MODEL_SOURCE
                or (root / 'addrmod.c').read_bytes() != ADDRESS_MODEL_SOURCE):
            raise ValueError('Unrecognized staged engine arithmetic profile')
    if provenance.get('intrinsic_changes'):
        from shared_engine_intrinsics import apply
        expected['pragmas.h'], changes = apply(expected['pragmas.h'])
        if (changes != provenance['intrinsic_changes']
                or provenance.get('intrinsics_adapter_sha256') != rb.digest(rb.TOOLS / 'shared_engine_intrinsics.py')):
            raise ValueError('Unrecognized staged engine intrinsic profile')
    selected = {name: root / name for name in SOURCE_BLOBS}
    if any(path.read_bytes() != expected[name] for name, path in selected.items()):
        raise ValueError('Staged engine source differs from its pinned profile')
    return selected


def ownership(row, original, compiled, objects):
    """Exercise the production DATA/BSS gate against complete private layouts."""
    from c_restoration import validate_data_sections
    bindings = dict(row['bindings'])
    owned = []
    for section in (2, 4, 5):
        native = original[0][section]
        symbol = '@segment:' + native['name']
        bases = {tuple(bindings[symbol])} if symbol in bindings else set()
        definitions = [(offset, name) for seg, offset, name in original[1] if seg == section]
        for offset, name in definitions:
            if name in row['bindings']:
                obj, address = row['bindings'][name]
                bases.add((obj, address - offset))
        if len(bases) != 1:
            raise ValueError('Ambiguous original engine storage base: ' + native['name'])
        base = next(iter(bases))
        bindings[symbol] = list(base)
        owned.append(dict(section=section, name=native['name'], cls=native['cls'],
                          bytes=len(native['data']), object=base[0], object_offset=base[1],
                          definitions=len(definitions),
                          bound_native_definitions=sum(name in row['bindings'] for _, name in definitions)))
    placement = dict(omf={'sha256': ORIGINAL, 'section': 1}, section=1, bindings=bindings,
                     data_sections=[dict(section=2, omf_section=2), dict(section=4, omf_section=4)],
                     bss_sections=[dict(section=5, omf_section=5)])
    validate_data_sections(placement, row, compiled, original, objects)
    # Include every local definition and the newly proved segment bindings in
    # linkage too. Exact bytes/LE tuples must still equal the original section.
    if link_section(dict(row, bindings=bindings), compiled, objects) != link_section(row, original, objects):
        raise ValueError('Owned engine storage changes bound CODE/LE identity')
    return owned


def compare(obj):
    manifest = json.loads((INPUTS / 'omf/layout.json').read_text())
    versions = json.loads((INPUTS / 'versions.json').read_text())
    original_path = INPUTS / 'omf' / manifest['inputs'][ORIGINAL]['file']
    original = load_module(original_path, ORIGINAL)
    original_full = load_module(original_path, ORIGINAL, include_locals=True)
    data = obj.read_bytes()
    sections, publics = read_object(data)
    compiled = sections, publics, read_externals(data), read_fixups(data)
    compiled_full = sections, read_object(data, include_locals=True)[1], compiled[2], compiled[3]
    for label, old, new in zip(('sections', 'publics', 'externals', 'fixups'), original, compiled):
        if old != new:
            raise ValueError('Fresh engine differs in ' + label)
    targets, owned_storage = {}, {}
    for target, version in versions.items():
        rows = [r for r in manifest['targets'][target] if r['sha256'] == ORIGINAL]
        if len(rows) != 3 or sum(r['section'] == 1 for r in rows) != 1:
            raise ValueError('Unexpected engine placements: ' + target)
        code_row = next(row for row in rows if row['section'] == 1)
        owned_storage[target] = ownership(code_row, original_full, compiled_full, version['objects'])
        targets[target] = []
        for row in rows:
            old = link_section(row, original, version['objects'])
            new = link_section(row, compiled, version['objects'])
            if old != new:
                raise ValueError('Linked bytes or LE tuples differ: ' + target)
            targets[target].append(dict(section=row['section'], address=row['address'],
                                        bytes=len(new[0]), le_sites=len(new[1]),
                                        payload_sha256=sha256(new[0]).hexdigest()))
    return dict(original_sha256=ORIGINAL, compiled_sha256=rb.digest(obj),
                publics=len(publics), externals=len(compiled[2]),
                omf_fixups=len(compiled[3]), targets=targets, owned_storage=owned_storage,
                ownership_verifier_sha256={name: rb.digest(rb.TOOLS / name) for name in
                    ('c_restoration.py', 'link_omf.py', 'omf_sections.py')},
                sections=[dict(name=s['name'], cls=s['cls'], bytes=len(s['data']),
                               sha256=sha256(s['data']).hexdigest()) for s in sections[1:]])


def verify_identity_model(build, stem, entry, contract):
    """Require the complete module to be one identity RET, with no side effects."""
    path = build / (stem + '.obj')
    blob = path.read_bytes()
    sections, entries = read_object(blob, include_locals=True)
    if (len(sections) < 2 or sections[1]['cls'] != 'CODE'
            or bytes(sections[1]['data']) != b'\xc3'
            or entries != [(1, 0, entry)]
            or read_fixups(blob)
            or any(sec and sec['data'] for sec in sections[2:])):
        raise ValueError('Pinned ' + stem + ' dynamic cast is not a complete identity return')
    return dict(source_sha256=rb.digest(build / (stem + '.c')), object_sha256=rb.digest(path),
                log_sha256=rb.digest(build / (stem + '.log')), code_hex='c3', contract=contract)


def verify_word_model(build):
    return verify_identity_model(build, 'wordmod', 'epb_word_model_',
        '32-bit long/unsigned/int, 16-bit short, two-complement word and explicit low-word signed conversion. This is implementation-defined target behavior, not a portable signed cast claim.')


def verify_pointer_model(build):
    return {stem: verify_identity_model(build, stem, entry, contract)
            for stem, entry, contract in (
                ('ptrmod', 'epb_pointer_model_', 'Flat32 unsigned address to pointer is bit identity for the pinned compiler; char is unsigned8. This permits address value formation only, not arbitrary bounds, alignment or effective-type assumptions.'),
                ('addrmod', 'epb_address_model_', 'Flat32 pointer to unsigned32 address is bit identity for the pinned compiler. No memory dereference or object enlargement.'))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--headers', type=Path, required=True)
    parser.add_argument('--build', type=Path)
    parser.add_argument('--word-output-intrinsic', action='store_true', help='Route all 15 word-output calls through the pinned compiler intrinsic')
    parser.add_argument('--preprocess', action='store_true', help='Retain native preprocessor text for this exact staged profile')
    parser.add_argument('--line-info', action='store_true', help='Emit runtime-matched native d1 line records for manual research')
    parser.add_argument('--defined-arithmetic', action='store_true',
                        help='Apply reviewed research rewrites before full object comparison')
    args = parser.parse_args()
    flags = FLAGS + (' /d1' if args.line_info else '')
    source = source_inputs(args.sources.resolve())
    headers = args.headers.resolve()
    if not (headers / 'STDIO.H').is_file():
        raise ValueError('Expected the original Watcom H directory')
    build = (args.build or rb.ROOT / 'work/shared-engine' /
             datetime.now(timezone.utc).strftime('compile-%Y%m%dT%H%M%S%fZ')).resolve()
    if not build.is_relative_to((rb.ROOT / 'work').resolve()):
        raise ValueError('Research outputs must stay under checkout work/')
    # A new directory retains each previous source/object/log/provenance snapshot.
    build.mkdir(parents=True, exist_ok=False)
    shutil.copytree(headers, build, dirs_exist_ok=True)
    (build / 'seed').mkdir()
    for name, path in source.items():
        shutil.copy2(path, build / name)
        shutil.copy2(path, build / 'seed' / name)
    changes = []
    if args.defined_arithmetic:
        from shared_engine_safety import apply, WORD_MODEL_SOURCE, POINTER_MODEL_SOURCE, ADDRESS_MODEL_SOURCE
        engine = build / 'engine.c'
        adapted, changes = apply(engine.read_bytes())
        engine.write_bytes(adapted)
        (build / 'wordmod.c').write_bytes(WORD_MODEL_SOURCE)
        (build / 'ptrmod.c').write_bytes(POINTER_MODEL_SOURCE)
        (build / 'addrmod.c').write_bytes(ADDRESS_MODEL_SOURCE)
    intrinsic_changes = []
    if args.word_output_intrinsic:
        from shared_engine_intrinsics import apply
        header = build / 'pragmas.h'
        adapted, intrinsic_changes = apply(header.read_bytes())
        header.write_bytes(adapted)
    compiler = rb.TOOLS / 'inputs/watcom/binw'
    dosbox = rb.TOOLS / 'inputs/dosbox-staging/dosbox.exe'
    identity = rb.tool_identity(compiler, dosbox, '105')
    for name in ('wcc386.exe', 'w32run.exe'):
        shutil.copy2(compiler / name, build / name)
    files = {p.relative_to(build).as_posix(): rb.digest(p)
             for p in build.rglob('*') if p.is_file()}
    provenance = dict(revision=REVISION, source_blobs=SOURCE_BLOBS, tools=identity,
                      flags=flags, files=files, driver_sha256=rb.digest(__file__),
                      semantic_changes=changes, intrinsic_changes=intrinsic_changes, source_seed='seed')
    if changes:
        provenance['safety_adapter_sha256'] = rb.digest(rb.TOOLS / 'shared_engine_safety.py')
    if intrinsic_changes:
        provenance['intrinsics_adapter_sha256'] = rb.digest(rb.TOOLS / 'shared_engine_intrinsics.py')
    if args.preprocess:
        provenance['preprocess_flags'] = flags + ' /pl /zq'
    rb.write_json(build / 'inputs.json', provenance)
    units = ([rb.Unit(n, n, flags) for n in ('wordmod', 'ptrmod', 'addrmod')] if changes else []) + [rb.Unit('engine', 'engine', flags)]
    if args.preprocess:
        units.append(rb.Unit('engine', 'engpp', provenance['preprocess_flags'], staged='engine'))
    rb.run_compiler_batch(build, units, dosbox)
    for unit in units:
        log = (build / (unit.name + '.log')).read_text(errors='replace')
        if re.search(r'\bError!', log) or (unit.name != 'engpp' and not re.search(r',\s*0 errors', log)):
            raise ValueError('Compiler diagnostics failed: ' + str(build / (unit.name + '.log')))
    if any(rb.digest(build / name) != digest for name, digest in files.items()):
        raise ValueError('Compiler inputs changed during qualification')
    staged_source_inputs(build, provenance)
    report = compare(build / 'engine.obj')
    if args.preprocess:
        report['preprocessing'] = dict(file='engpp.obj', kind='native_preprocessor_text_not_OMF',
                                       sha256=rb.digest(build / 'engpp.obj'), flags=provenance['preprocess_flags'])
    if args.line_info:
        from omf_lines import read_line_records
        lines = read_line_records((build / 'engine.obj').read_bytes())
        rb.write_json(build / 'line-records.json', lines)
        report['line_info'] = dict(modules=lines['modules'], records=len(lines['records']),
                                   metadata_sha256=rb.digest(build / 'line-records.json'),
                                   parser_sha256=rb.digest(rb.TOOLS / 'omf_lines.py'),
                                   authored_byte_credit=0, limitations=lines['limitations'])
    if changes:
        report['word_model'] = verify_word_model(build)
        report['pointer_model'] = verify_pointer_model(build)
    report.update(observed_utc=datetime.now(timezone.utc).isoformat(),
                  compiler_log_sha256=rb.digest(build / 'engine.log'),
                  inputs_sha256=rb.digest(build / 'inputs.json'),
                  production_replacement=False, c_coverage_credit=0,
                  semantic_changes=changes, intrinsic_changes=intrinsic_changes, semantic_review_complete=False)
    rb.write_json(build / 'comparison.json', report)
    print(json.dumps(dict(build=str(build), **report), indent=2))


if __name__ == '__main__':
    main()
