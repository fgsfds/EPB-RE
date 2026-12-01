"""Bind registered compiler sections into EPB's existing production spans."""
import json
from pathlib import Path
from link_omf import link_section
from omf_sections import read_object
from omf_fixups import read_externals, read_fixups
from restoration_build import MANIFEST, assert_fresh, load_units


def registrations():
    load_units()  # Validate source names, DOS aliases, flags and duplicates.
    rows = json.loads(MANIFEST.read_text(encoding='utf-8'))
    seen = set()
    for row in rows:
        if not row.get('targets'):
            raise ValueError('Restoration unit needs explicit target placements')
        for target, placement in row['targets'].items():
            key = (target, placement['source'], placement.get('address'))
            if target not in ('retail-1.0', 'update') or key in seen:
                raise ValueError(f'Unknown/duplicate C placement: {key}')
            seen.add(key)
    return rows


def bind_payload(row, placement, original, objects, build):
    assert_fresh(build, [row['name']])
    blob = (Path(build) / (row['name'] + '.obj')).read_bytes()
    sections, publics = read_object(blob)
    module = sections, publics, read_externals(blob), read_fixups(blob)
    linked_row = dict(original, section=placement['section'],
                      bindings=placement['bindings'], object=original.get('object', 1))
    payload, fixups = link_section(linked_row, module, objects)
    records = tuple((site - original['address'], *record) for site, record in sorted(fixups.items()))
    return bytes(payload), records


def select_section(placement, sections):
    matches = [s for s in sections if s['source'] == placement['source']
               and ('address' not in placement or s['address'] == placement['address'])]
    if len(matches) != 1:
        raise ValueError(f'Ambiguous/missing section placement: {placement}')
    return matches[0]


def replacements(target, sections, objects, build):
    result = {}
    for row in registrations():
        placement = row['targets'].get(target)
        if placement is None:
            continue
        original = select_section(placement, sections)
        key = (original['source'], original['address'])
        if key in result:
            raise ValueError(f'Duplicate C section placement: {key}')
        result[key] = bind_payload(row, placement, original, objects, build)
    return result
