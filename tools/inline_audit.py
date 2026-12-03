"""Pinned, manually reviewed authored-assembly spans in complete replacement CODE.

Hashes freeze the reviewed source/declarations and compiler CODE. They do not
infer instruction boundaries or prove that the human audit found every site.
Unsupported assembly syntax remains conservatively unqualified.
"""
from hashlib import sha256
import re

from restoration_build import ROOT, dependencies, staged_sources, load_units


def source_hash(data):
    """Git text checkouts may differ only in their CRLF/LF representation."""
    return sha256(data.replace(b'\r\n', b'\n')).hexdigest()


def clean_source(source):
    return re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)


def has_inline(source):
    text = clean_source(source)
    if re.search(r'\b(?:__asm|_asm|asm)\b', text):
        return True
    # C preprocessing splices continued physical lines before recognizing a
    # directive. Legacy Watcom pragmas need no trailing semicolon, including at
    # EOF; requiring one can silently label authored instructions as pure C.
    logical = re.sub(r'\\\r?\n', ' ', text)
    for line in logical.splitlines():
        match = re.match(r'^\s*#\s*pragma\s+aux\b[^=]*=\s*(.*)', line)
        if match:
            rhs = match[1].split(';', 1)[0].strip()
            if not re.match(r'(?:parm|value|modify)\b', rhs) or '"' in rhs:
                return True
    return False


def declarations(sources):
    """Accept only literal-instruction aux declarations, never macro/asm blocks."""
    result = {}
    for path, data in sources.items():
        text = clean_source(data.decode('utf-8').replace('\r\n', '\n'))
        pattern = re.compile(r'#\s*pragma\s+aux\s+(\w+)\s*=\s*([^;]*);', re.S)
        for match in pattern.finditer(text):
            rhs = match[2].strip()
            if re.match(r'(?:parm|value|modify)\b', rhs):
                if '"' in rhs:
                    raise ValueError('Unsupported authored assembly syntax in inline audit')
                continue  # Instruction-free register contract.
            if not re.fullmatch(r'(?:"(?:[^"\\]|\\.)*"\s*(?:\\\s*)?)+(?:(?:parm|value|modify)\b.*)?', rhs, re.S):
                raise ValueError('Unsupported authored assembly syntax in inline audit')
            key = path + ':' + match[1]
            if key in result:
                raise ValueError('Duplicate authored assembly declaration')
            result[key] = sha256(match[0].encode()).hexdigest()
        # Do not silently ignore other aux syntaxes alongside a supported body.
        if has_inline(pattern.sub('', text)):
            raise ValueError('Unrecognized assembly cannot use audited inline ranges')
    return result


def validate_schema(placement):
    audit = placement.get('inline_assembly')
    if audit is None:
        if 'inline_assembly' in placement:
            raise ValueError('Invalid inline assembly audit')
        return
    if (('omf' not in placement and not (isinstance(placement.get('source'), str)
                                        and type(placement.get('address')) is int
                                        and placement['address'] >= 0))
            or not isinstance(audit, dict)
            or set(audit) != {'sources', 'declarations', 'code_sha256', 'ranges'}):
        raise ValueError('Inline assembly audit requires a complete historical or addressed runtime placement')
    for field in ('sources', 'declarations'):
        values = audit[field]
        if (not isinstance(values, dict) or not values
                or any(not isinstance(k, str) or not isinstance(v, str)
                       or not re.fullmatch(r'[0-9a-f]{64}', v) for k, v in values.items())):
            raise ValueError('Inline assembly audit needs pinned ' + field)
    if not isinstance(audit['code_sha256'], str) or not re.fullmatch(r'[0-9a-f]{64}', audit['code_sha256']):
        raise ValueError('Inline assembly audit needs a compiler CODE hash')
    ranges = audit['ranges']
    if not isinstance(ranges, list) or not ranges:
        raise ValueError('Inline assembly audit needs nonempty ranges')
    for span in ranges:
        if (not isinstance(span, dict) or set(span) != {'offset', 'bytes', 'declaration'}
                or type(span['offset']) is not int or span['offset'] < 0
                or not isinstance(span['bytes'], str)
                or not re.fullmatch(r'(?:[0-9a-f]{2})+', span['bytes'])
                or not isinstance(span['declaration'], str)):
            raise ValueError('Invalid inline assembly range')


def verify_audit(placement, module, size, sources):
    validate_schema(placement)
    audit = placement.get('inline_assembly')
    if audit is None:
        return None
    if audit['sources'] != {p: source_hash(b) for p, b in sources.items()}:
        raise ValueError('Inline assembly source snapshot differs')
    if audit['declarations'] != declarations(sources):
        raise ValueError('Inline assembly declaration inventory differs')
    sections, _, _, fixups = module
    segment = placement['section']
    if (segment >= len(sections) or not sections[segment]
            or sections[segment]['cls'] != 'CODE'):
        raise ValueError('Inline assembly audit needs compiler CODE')
    code = bytes(sections[segment]['data'])
    if len(code) != size or sha256(code).hexdigest() != audit['code_sha256']:
        raise ValueError('Inline assembly compiler CODE differs')
    end, count, referenced = 0, 0, set()
    for span in audit['ranges']:
        start, expected = span['offset'], bytes.fromhex(span['bytes'])
        stop = start + len(expected)
        if start < end or stop > size:
            raise ValueError('Overlapping/out-of-bounds inline assembly range')
        if not any(a <= start and stop <= a+n for a, n in placement['instruction_ranges']):
            raise ValueError('Inline assembly range includes data/padding')
        if span['declaration'] not in audit['declarations']:
            raise ValueError('Inline assembly range names an unknown declaration')
        if code[start:stop] != expected:
            raise ValueError('Inline assembly instruction bytes differ')
        for f in fixups:
            if f.segment == segment and f.offset < stop and start < f.offset + f.width:
                if not start <= f.offset < f.offset + f.width <= stop:
                    raise ValueError('Inline assembly range cuts a relocation operand')
        referenced.add(span['declaration'])
        end, count = stop, count + len(expected)
    if referenced != set(audit['declarations']):
        raise ValueError('Inline assembly audit omits a declaration')
    return count


def validate_inline_audit(row, placement, module, size):
    if 'inline_assembly' not in placement:
        return None
    staged = staged_sources(load_units())
    paths = dependencies(ROOT/'src'/(row['source']+'.c'), staged)
    sources = {p: (ROOT/p).read_bytes() for p in paths}
    return verify_audit(placement, module, size, sources)
