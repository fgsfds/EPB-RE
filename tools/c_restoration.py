"""Bind registered compiler sections into EPB's existing production spans."""
import json
from pathlib import Path
import re
from link_omf import INPUTS, link_section, load_module, omf_key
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
            if ('source' in placement) == ('omf' in placement):
                raise ValueError('Placement needs exactly one runtime source or OMF identity')
            if 'omf' in placement:
                identity = placement['omf']
                if (not isinstance(identity, dict) or set(identity) != {'sha256', 'section'}
                        or not isinstance(identity.get('sha256'), str)
                        or not re.fullmatch(r'[0-9a-f]{64}', identity['sha256'])
                        or type(identity.get('section')) is not int or identity['section'] < 1
                        or type(placement.get('address')) is not int
                        or placement['address'] < 0
                        or type(placement.get('section')) is not int or placement['section'] < 1
                        or not isinstance(placement.get('bindings'), dict)):
                    raise ValueError('Invalid pinned OMF placement identity')
                key = (target, 'omf', identity['sha256'], identity['section'], placement['address'])
            else:
                key = (target, 'runtime', placement['source'], placement.get('address'))
            if target not in ('retail-1.0', 'update') or key in seen:
                raise ValueError(f'Unknown/duplicate C placement: {key}')
            seen.add(key)
    return rows


def bind_payload(row, placement, original, objects, build):
    assert_fresh(build, [row['name']])
    blob = (Path(build) / (row['name'] + '.obj')).read_bytes()
    # Local calls can use LEXTDEF/LPUBDEF names just like global calls. Their
    # registered addresses must agree with the compiled entries as well.
    sections, publics = read_object(blob, include_locals=True)
    module = sections, publics, read_externals(blob), read_fixups(blob)
    if 'omf' in placement and (placement['section'] >= len(sections)
            or not sections[placement['section']]
            or sections[placement['section']]['cls'] != 'CODE'):
        raise ValueError('Compiled historical replacement must be CODE')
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


def select_omf_section(placement, sections):
    identity = placement['omf']
    matches = [s for s in sections if s['sha256'] == identity['sha256']
               and s['section'] == identity['section'] and s['address'] == placement['address']]
    if len(matches) != 1:
        raise ValueError(f'Ambiguous/missing pinned OMF section: {placement}')
    return matches[0]


def instruction_count(placement, size):
    """Count independently audited instruction ranges; omitted bytes are data/padding."""
    ranges = placement.get('instruction_ranges')
    if not isinstance(ranges, list) or not ranges:
        raise ValueError('OMF placement needs audited instruction ranges')
    end = 0
    total = 0
    for item in ranges:
        if (not isinstance(item, list) or len(item) != 2
                or any(type(value) is not int for value in item)):
            raise ValueError('Invalid OMF instruction range')
        start, length = item
        if start < end or length <= 0 or start + length > size:
            raise ValueError('Overlapping/out-of-bounds OMF instruction range')
        end = start + length
        total += length
    return total


def omf_original(placement, manifest, target):
    original = select_omf_section(placement, manifest['targets'][target])
    digest = original['sha256']
    entry = manifest['inputs'][digest]
    module = load_module(INPUTS / 'omf' / entry['file'], digest)
    if original['object'] not in (1, 2) or module[0][original['section']]['cls'] != 'CODE':
        raise ValueError('Historical C replacement requires a complete CODE section')
    instruction_count(placement, original['size'])
    return original, module


def replacements(target, sections, objects, build, manifest=None):
    result = {}
    for row in registrations():
        placement = row['targets'].get(target)
        if placement is None:
            continue
        if 'omf' in placement:
            if manifest is None:
                raise ValueError('OMF replacement requires the pinned object manifest')
            original, _ = omf_original(placement, manifest, target)
            key = omf_key(original)
        else:
            original = select_section(placement, sections)
            key = (original['source'], original['address'])
        if key in result:
            raise ValueError(f'Duplicate C section placement: {key}')
        result[key] = bind_payload(row, placement, original, objects, build)
    return result
