"""Read native OMF LINNUM metadata for manual review, never byte attribution.

LINNUM identifies module-level line numbers, not individual authored instruction
ranges. In particular Watcom /d1 does not identify included-header function lines.
"""
from omf_fixups import Reader, METAWARE_386
from omf_sections import read_object


def read_line_records(blob):
    sections, _ = read_object(blob)  # Validate all record bounds/checksums first.
    rows, modules = [], []
    offset, module, groups = 0, None, 0
    while offset < len(blob):
        kind = blob[offset]
        length = int.from_bytes(blob[offset + 1:offset + 3], 'little')
        data = blob[offset + 3:offset + 2 + length]
        if kind == 0x88 and data == METAWARE_386:
            raise ValueError('Unsupported MetaWare LINNUM dialect')
        if kind == 0x80:
            reader = Reader(data)
            module = reader.name()
            if reader.pos != len(data) or modules:
                raise ValueError('Unsupported multiple/extended OMF module headers')
            modules.append(module)
        elif kind in (0x82, 0xc4, 0xc5):
            raise ValueError('Unsupported local-header/LINSYM line attribution')
        elif kind == 0x9a:
            groups += 1
        elif kind in (0x94, 0x95):
            if module is None:
                raise ValueError('LINNUM has no OMF module identity')
            reader = Reader(data)
            group, segment = reader.index(), reader.index()
            width = 4 if kind == 0x95 else 2
            if (group > groups or not 0 < segment < len(sections) or not sections[segment]
                    or (len(data) - reader.pos) % (2 + width)):
                raise ValueError('Invalid LINNUM segment/group/pair layout')
            while reader.pos < len(data):
                line, address = reader.number(2), reader.number(width)
                if address > len(sections[segment]['data']):
                    raise ValueError('LINNUM offset exceeds its section')
                rows.append(dict(module=module, segment=segment, line=line,
                                 offset=address, record_offset=offset))
        offset += 3 + length
    return dict(modules=modules, records=rows,
                limitations=['Module-level line metadata is not an instruction boundary or assembly provenance proof.',
                             'Included-header source-file attribution is not inferred.',
                             'Duplicate line/offset records are retained, not resolved by guessing.'])
