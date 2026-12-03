"""Whole-section historical C placement and attribution boundaries."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from hashlib import sha256
from copy import deepcopy
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_restoration as cr
import restoration_coverage as coverage
import link_omf
import build_epb
from le import Span
from omf_sections import read_object
from omf_fixups import Fixup

SHA = 'a' * 64


def placement(**changes):
    result = {'omf': {'sha256': SHA, 'section': 1}, 'address': 65536,
              'section': 1, 'bindings': {}, 'instruction_ranges': [[0, 8]]}
    result.update(changes)
    return result


class HistoricalPlacementTests(unittest.TestCase):
    def registrations(self, placements):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'units.json'
            path.write_text(json.dumps([{'name': str(i), 'source': 'test',
                'targets': {'update': p}} for i, p in enumerate(placements)]))
            with patch.object(cr, 'MANIFEST', path), patch.object(cr, 'load_units'):
                return cr.registrations()

    def test_duplicate_historical_section_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.registrations([placement(), placement()])

    def test_runtime_and_historical_identities_cannot_be_mixed(self):
        with self.assertRaisesRegex(ValueError, 'exactly one'):
            self.registrations([placement(source='runtime')])

    def test_invalid_historical_identity_rejected(self):
        for bad in [placement(omf={'sha256': 1, 'section': 1}),
                    placement(omf={'sha256': SHA, 'section': True}),
                    placement(omf={'sha256': 'not-a-hash', 'section': 1}),
                    placement(address=None), placement(section=0)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.registrations([bad])

    def test_invalid_pinned_data_sections_rejected(self):
        for data in [[], {}, [None], [{'section': True, 'omf_section': 2}],
                     [{'section': 2, 'omf_section': 0}],
                     [{'section': 2, 'omf_section': 2, 'extra': 1}],
                     [{'section': 2, 'omf_section': 2}] * 2]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.registrations([placement(data_sections=data)])
        self.registrations([placement(data_sections=[{'section': 2, 'omf_section': 2}])])

    def test_selector_requires_hash_section_and_address(self):
        rows = [dict(sha256=SHA, section=1, address=65536),
                dict(sha256=SHA, section=1, address=65600)]
        self.assertEqual(cr.select_omf_section(placement(), rows), rows[0])
        for bad in [placement(address=1), placement(omf={'sha256': 'b'*64, 'section': 1}),
                    placement(omf={'sha256': SHA, 'section': 2})]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                cr.select_omf_section(bad, rows)
        with self.assertRaises(ValueError):
            cr.select_omf_section(placement(), rows + [rows[0]])

    def test_original_pin_and_code_class_are_required(self):
        original = dict(sha256=SHA, section=1, address=65536, size=8, object=1)
        manifest = {'inputs': {SHA: {'file': 'original.obj'}},
                    'targets': {'update': [original]}}
        with patch.object(cr, 'load_module', side_effect=ValueError('pin mismatch')):
            with self.assertRaisesRegex(ValueError, 'pin mismatch'):
                cr.omf_original(placement(), manifest, 'update')
        with patch.object(cr, 'load_module', return_value=([None, {'cls': 'DATA'}], [], [], [])):
            with self.assertRaisesRegex(ValueError, 'CODE'):
                cr.omf_original(placement(), manifest, 'update')
        with patch.object(cr, 'load_module', return_value=([None, {'cls': 'CODE'}], [], [], [])) as load:
            self.assertEqual(cr.omf_original(placement(), manifest, 'update')[0], original)
            self.assertEqual(load.call_args.args[1], SHA)

    def test_invalid_instruction_ranges_fail_closed(self):
        for ranges in [None, [], [[-1, 2]], [[0, 0]], [[0, 9]],
                       [[0, 5], [4, 2]], [[4, 2], [0, 2]], [[True, 2]], [[0]]]:
            with self.subTest(ranges=ranges), self.assertRaises(ValueError):
                cr.instruction_count(placement(instruction_ranges=ranges), 8)

    def test_instruction_data_and_inline_attribution_are_disjoint(self):
        p = placement(instruction_ranges=[[0, 2], [4, 2]])
        self.assertEqual(coverage.omf_counts(p, 8),
                         {'c': 4, 'data_or_padding': 4})
        self.assertEqual(sum(coverage.omf_counts(p, 8).values()), 8)
        self.assertEqual(coverage.omf_counts(p, 8, inline=True),
                         {'inline_or_mixed_upper_bound': 4, 'data_or_padding': 4})

    def test_runtime_and_historical_replacement_keys_are_disjoint(self):
        runtime = {'source': 'runtime', 'address': 65536}
        original = {'sha256': SHA, 'section': 1, 'address': 65536}
        units = [{'name': 'r', 'targets': {'update': {'source': 'runtime'}}},
                 {'name': 'o', 'targets': {'update': placement()}}]
        with patch.object(cr, 'registrations', return_value=units), \
             patch.object(cr, 'omf_original', return_value=(original, None)), \
             patch.object(cr, 'bind_payload', return_value=(b'C', ())):
            result = cr.replacements('update', [runtime], [], Path('.'), {})
        self.assertEqual(set(result), {('runtime', 65536), (SHA, 1, 65536)})

    def test_historical_replacement_requires_manifest(self):
        with patch.object(cr, 'registrations', return_value=[{'targets': {'update': placement()}}]):
            with self.assertRaisesRegex(ValueError, 'manifest'):
                cr.replacements('update', [], [], Path('.'))

    def test_compiled_historical_section_must_be_code(self):
        with TemporaryDirectory() as directory:
            build = Path(directory)
            (build/'unit.obj').write_bytes(b'object')
            with patch.object(cr, 'assert_fresh'), \
                 patch.object(cr, 'read_object', return_value=([None, {'cls': 'DATA'}], [])), \
                 patch.object(cr, 'read_externals'), patch.object(cr, 'read_fixups'):
                with self.assertRaisesRegex(ValueError, 'must be CODE'):
                    cr.bind_payload({'name': 'unit'}, placement(), {}, [], build)

    def test_private_entry_binding_is_checked_for_both_omf_widths(self):
        def record(kind, data):
            result = bytes([kind]) + (len(data) + 1).to_bytes(2, 'little') + data
            return result + bytes([-sum(result) & 255])

        for kind, width in [(0xb6, 2), (0xb7, 4)]:
            with self.subTest(kind=kind), TemporaryDirectory() as directory:
                blob = b''.join([
                    record(0x96, b'\x05_TEXT\x04CODE'),
                    record(0x99, b'\x69\x04\x00\x00\x00\x01\x02\x00'),
                    record(0xa1, b'\x01\x00\x00\x00\x00\x90\x90\xc3\xc3'),
                    record(kind, b'\x00\x01\x06helper' + (2).to_bytes(width, 'little') + b'\x00'),
                    record(0x8a, b'\x00'),
                ])
                self.assertEqual(read_object(blob)[1], [])
                self.assertEqual(read_object(blob, include_locals=True)[1], [(1, 2, 'helper')])
                build = Path(directory)
                (build / 'unit.obj').write_bytes(blob)
                original = dict(address=65536, section=1, size=4, object=1)
                objects = [[4, 65536, 0, 1, 1, 0]]
                with patch.object(cr, 'assert_fresh'):
                    with self.assertRaisesRegex(ValueError, 'Unexpected public binding for helper'):
                        cr.bind_payload({'name': 'unit'},
                            placement(bindings={'helper': [1, 1]}), original, objects, build)
                    payload, fixups = cr.bind_payload({'name': 'unit'},
                        placement(bindings={'helper': [1, 2]}), original, objects, build)
                self.assertEqual(payload, b'\x90\x90\xc3\xc3')
                self.assertEqual(fixups, ())


class LiteralDataTests(unittest.TestCase):
    def setUp(self):
        self.code = b'\xb8\x00\x00\x00\x00\xc3\x90\x90'
        self.module = ([None,
            {'name': '_TEXT', 'cls': 'CODE', 'data': bytearray(self.code)},
            {'name': 'CONST', 'cls': 'DATA', 'data': bytearray(b'inf\x00nan\x00')}],
            [], [None], [Fixup(1, 1, 4, 9, False, (1, 1), (0, 2), 0)])
        self.native = deepcopy(self.module)
        self.original = dict(address=65536, section=1, size=8, object=1,
                             bindings={'@segment:CONST': [3, 64]})
        self.objects = [[8, 65536, 0, 1, 1, 0], [0, 720896, 0, 2, 0, 0],
                        [128, 786432, 0, 2, 1, 0]]
        self.placement = placement(bindings={'@segment:CONST': [3, 64]},
            data_sections=[{'section': 2, 'omf_section': 2}])

    def bind(self, module=None, target=None, native=...):
        module = self.module if module is None else module
        target = self.placement if target is None else target
        native = self.native if native is ... else native
        with TemporaryDirectory() as directory:
            build = Path(directory)
            (build / 'unit.obj').write_bytes(b'object')
            with patch.object(cr, 'assert_fresh'), \
                 patch.object(cr, 'read_object', return_value=module[:2]), \
                 patch.object(cr, 'read_externals', return_value=module[2]), \
                 patch.object(cr, 'read_fixups', return_value=module[3]):
                return cr.bind_payload({'name': 'unit'}, target, self.original,
                                       self.objects, build, native)

    def test_historical_data_base_can_be_proved_by_private_definition(self):
        def record(kind, data):
            prefix = bytes([kind]) + (len(data) + 1).to_bytes(2, 'little') + data
            return prefix + bytes([-sum(prefix) & 255])

        for kind, width in [(0xb6, 2), (0xb7, 4)]:
            with self.subTest(kind=kind), TemporaryDirectory() as directory:
                blob = b''.join([
                    record(0x96, b'\x05_TEXT\x04CODE\x05CONST\x04DATA'),
                    record(0x99, b'\x69\x08\x00\x00\x00\x01\x02\x00'),
                    record(0x99, b'\x69\x08\x00\x00\x00\x03\x04\x00'),
                    record(0xa1, b'\x01\x00\x00\x00\x00' + self.code),
                    record(0xa1, b'\x02\x00\x00\x00\x00inf\x00nan\x00'),
                    record(kind, b'\x00\x02\x06owned0' + bytes(width) + b'\x00'),
                    record(0x8a, b'\x00'),
                ])
                digest = sha256(blob).hexdigest()
                inputs = Path(directory)
                (inputs / 'omf').mkdir()
                (inputs / 'omf/native.obj').write_bytes(blob)
                target = deepcopy(self.placement)
                target['omf']['sha256'] = digest
                self.original.update(sha256=digest, bindings={'owned0': [3, 64]})
                manifest = dict(inputs={digest: {'file': 'native.obj'}},
                                targets={'update': [self.original]})
                self.assertEqual(read_object(blob)[1], [])
                with patch.object(cr, 'INPUTS', inputs):
                    original, native = cr.omf_original(target, manifest, 'update')
                self.assertEqual(native[1], [(2, 0, 'owned0')])
                self.assertEqual(self.bind(target=target, native=native)[0],
                                 b'\xb8\x40\x00\x00\x00\xc3\x90\x90')
                # Identity and base checks still apply to the newly visible local.
                changed = deepcopy(self.module)
                changed[0][2]['data'][0] ^= 1
                with self.assertRaisesRegex(ValueError, 'literal DATA differs'):
                    self.bind(module=changed, target=target, native=native)
                wrong = deepcopy(target)
                wrong['bindings']['@segment:CONST'] = [3, 65]
                with self.assertRaisesRegex(ValueError, 'DATA binding differs'):
                    self.bind(target=wrong, native=native)

    def test_literal_mutation_rejected_with_identical_code(self):
        payload, fixups = self.bind()
        self.assertEqual(payload, b'\xb8\x40\x00\x00\x00\xc3\x90\x90')
        self.assertEqual(fixups, ((1, 7, 0, 3, 64),))
        changed = deepcopy(self.module)
        changed[0][2]['data'][:] = b'bad\x00nan\x00'
        self.assertEqual(changed[0][1]['data'], self.module[0][1]['data'])
        with self.assertRaisesRegex(ValueError, 'literal DATA differs'):
            self.bind(module=changed)

    def test_original_owned_data_proves_base_without_segment_reference(self):
        self.original['bindings'] = {'owned0': [3, 64], 'owned4': [3, 68]}
        self.native[1].extend([(2, 0, 'owned0'), (2, 4, 'owned4')])
        self.assertEqual(self.bind()[0], b'\xb8\x40\x00\x00\x00\xc3\x90\x90')
        wrong = deepcopy(self.placement)
        wrong['bindings']['@segment:CONST'] = [3, 65]
        with self.assertRaisesRegex(ValueError, 'DATA binding differs'):
            self.bind(target=wrong)
        self.original['bindings']['owned4'] = [3, 69]
        with self.assertRaisesRegex(ValueError, 'DATA binding differs'):
            self.bind()
        self.original['bindings']['owned4'] = [3, 68]
        for entries in ([], [(2, 0, 'owned0'), (2, 1, 'owned0')],
                        [(2, 65, 'owned0')]):
            native = deepcopy(self.native)
            native[1][:] = entries
            with self.subTest(entries=entries), self.assertRaisesRegex(ValueError, 'DATA binding differs'):
                self.bind(native=native)

    def test_literal_reference_needs_mapping_and_original_proof(self):
        missing = dict(self.placement)
        del missing['data_sections']
        with self.assertRaisesRegex(ValueError, 'needs a pinned DATA section'):
            self.bind(target=missing)
        with self.assertRaisesRegex(ValueError, 'needs its pinned original module'):
            self.bind(native=None)
        local = deepcopy(self.module)
        local[1].append((2, 0, 'literal'))
        local[2].append('literal')
        local[3][:] = [Fixup(1, 1, 4, 9, False, (1, 1), (2, 1), 0)]
        with self.assertRaisesRegex(ValueError, 'needs a pinned DATA section'):
            self.bind(module=local, target=missing)

    def test_literal_binding_class_and_relocations_fail_closed(self):
        wrong = deepcopy(self.placement)
        wrong['bindings']['@segment:CONST'] = [3, 65]
        with self.assertRaisesRegex(ValueError, 'DATA binding differs'):
            self.bind(target=wrong)
        local = deepcopy(self.module)
        local[1].append((2, 4, 'literal'))
        local[2].append('literal')
        local[3][:] = [Fixup(1, 1, 4, 9, False, (1, 1), (2, 1), 0)]
        correct = deepcopy(self.placement)
        correct['bindings']['literal'] = [3, 68]
        self.assertEqual(self.bind(module=local, target=correct)[0],
                         b'\xb8\x44\x00\x00\x00\xc3\x90\x90')
        correct['bindings']['literal'] = [3, 64]
        with self.assertRaisesRegex(ValueError, 'DATA symbol binding differs'):
            self.bind(module=local, target=correct)
        for field, value in [('name', 'OTHER'), ('cls', 'BSS')]:
            changed = deepcopy(self.module)
            changed[0][2][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'DATA class/name differs'):
                self.bind(module=changed)
        for side in ['compiled', 'native']:
            changed = deepcopy(self.module)
            changed[3].append(Fixup(2, 0, 4, 9, False, (1, 1), (0, 2), 0))
            with self.subTest(side=side), self.assertRaisesRegex(ValueError, 'Relocated literal DATA'):
                self.bind(module=changed) if side == 'compiled' else self.bind(native=changed)


class HistoricalLinkTests(unittest.TestCase):
    def setUp(self):
        self.row = {'sha256': SHA, 'section': 1, 'address': 65536, 'object': 1,
                    'size': 8, 'bindings': {}}
        self.manifest = {'inputs': {SHA: {'file': 'original.obj', 'member': 'old.c'}},
                         'targets': {'update': [self.row]}}
        self.objects = [[8, 65536, 0, 1, 1, 0]]

    def test_production_link_uses_c_payload_and_relative_fixup_sites(self):
        records = ((1, 7, 16, 3, 0x12345),)
        with patch.object(link_omf, 'load_module'), patch.object(link_omf, 'link_section') as original:
            span, = link_omf.link_inputs(self.manifest, self.objects, 'update',
                {link_omf.omf_key(self.row): (b'COMPILED', records)})
        original.assert_not_called()
        self.assertEqual(span.offset, 0)
        self.assertEqual(span.payload, b'COMPILED')
        self.assertEqual(span.fixups, records)

    def test_unregistered_historical_section_still_uses_original(self):
        fixups = {65537: (7, 16, 3, 0x12345)}
        with patch.object(link_omf, 'load_module'), \
             patch.object(link_omf, 'link_section', return_value=(b'ORIGINAL', fixups)) as original:
            span, = link_omf.link_inputs(self.manifest, self.objects, 'update')
        original.assert_called_once()
        self.assertEqual(span.payload, b'ORIGINAL')
        self.assertEqual(span.fixups, ((1, 7, 16, 3, 0x12345),))

    def test_complete_build_routes_c_bytes_and_rejects_a_mutation(self):
        payload = b'COMPILED' + bytes(4096-8)
        version = {'objects': [[8, 65536, 0, 1, 1, 0],
                              [0, 720896, 0, 2, 0, 0],
                              [0, 786432, 0, 2, 0, 0]],
                   'lastPage': 4096, 'size': 4096,
                   'sha256': sha256(payload).hexdigest()}
        with patch.object(link_omf, 'load_module'), \
             patch.object(link_omf, 'link_section', side_effect=AssertionError('original CODE used')), \
             patch.object(build_epb, 'link_startup', return_value=[]), \
             patch.object(build_epb, 'hardware_span', return_value=Span('empty', 0, b'')), \
             patch.object(build_epb, 'game_data_spans', return_value=[]), \
             patch.object(build_epb, 'runtime_spans', return_value=[]), \
             patch.object(build_epb, 'pack_relocation_pages', return_value=[]), \
             patch.object(build_epb, 'loader', return_value=b''):
            compiled = {link_omf.omf_key(self.row): (b'COMPILED', ())}
            result = build_epb.build('unused', Path('.'), 'update', version,
                                    [], [], [], self.manifest, compiled)
            self.assertEqual(result, payload)
            compiled[link_omf.omf_key(self.row)] = (b'BROKEN!!', ())
            with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
                build_epb.build('unused', Path('.'), 'update', version,
                               [], [], [], self.manifest, compiled)

    def test_truncated_compiled_section_rejected(self):
        with patch.object(link_omf, 'load_module'), self.assertRaisesRegex(ValueError, 'size differs'):
            list(link_omf.link_inputs(self.manifest, self.objects, 'update',
                {link_omf.omf_key(self.row): (b'short', ())}))


if __name__ == '__main__':
    unittest.main()
