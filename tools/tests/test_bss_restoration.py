"""Exact BSS ownership: private layouts, retained zero storage and virtual bounds."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_restoration as cr
from omf_fixups import Fixup

SHA = 'a' * 64


class BssOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.module = ([None,
            {'name': '_TEXT', 'cls': 'CODE', 'data': bytearray(b'\xb8\0\0\0\0\xc3\x90\x90')},
            {'name': '_BSS', 'cls': 'BSS', 'data': bytearray(32)}],
            [(2, 0, 'public'), (2, 8, 'private')], [None],
            [Fixup(1, 1, 4, 9, False, (1, 1), (0, 2), 0)])
        self.native = deepcopy(self.module)
        self.original = dict(section=1, size=8, address=65536, object=1,
                             bindings={'public': [3, 64], 'private': [3, 72]})
        self.placement = dict(omf={'sha256': SHA, 'section': 1}, address=65536,
                              section=1, instruction_ranges=[[0, 6]],
                              bindings={'@segment:_BSS': [3, 64],
                                        'public': [3, 64], 'private': [3, 72]},
                              bss_sections=[{'section': 2, 'omf_section': 2}])
        # BSS is virtual storage; it need not have any file-backed LE pages.
        self.objects = [[8, 65536, 0, 1, 1, 0], [0, 720896, 0, 2, 0, 0],
                        [128, 786432, 0, 2, 0, 0]]

    def bind(self, module=None, target=None, native=..., objects=None):
        module = self.module if module is None else module
        target = self.placement if target is None else target
        native = self.native if native is ... else native
        objects = self.objects if objects is None else objects
        with TemporaryDirectory() as directory:
            build = Path(directory)
            (build / 'unit.obj').write_bytes(b'object')
            with patch.object(cr, 'assert_fresh'), \
                 patch.object(cr, 'read_object', return_value=module[:2]), \
                 patch.object(cr, 'read_externals', return_value=module[2]), \
                 patch.object(cr, 'read_fixups', return_value=module[3]):
                return cr.bind_payload({'name': 'unit'}, target, self.original,
                                       objects, build, native)

    def test_direct_and_private_symbol_references_bind_retained_virtual_storage(self):
        payload, sites = self.bind()
        self.assertEqual(payload, b'\xb8\x40\0\0\0\xc3\x90\x90')
        self.assertEqual(sites, ((1, 7, 0, 3, 64),))
        local = deepcopy(self.module)
        local[2].append('private')
        local[3][:] = [Fixup(1, 1, 4, 9, False, (1, 1), (2, 1), 0)]
        self.assertEqual(self.bind(module=local)[0][1:5], (72).to_bytes(4, 'little'))

    def test_same_code_cannot_hide_bss_extent_initialization_or_layout_changes(self):
        for side in ('compiled', 'native'):
            for mutation in ('size', 'nonzero', 'private_offset', 'missing_private', 'duplicate'):
                changed = deepcopy(self.module)
                if mutation == 'size': changed[0][2]['data'].append(0)
                elif mutation == 'nonzero': changed[0][2]['data'][0] = 1
                elif mutation == 'private_offset': changed[1][1] = (2, 9, 'private')
                elif mutation == 'missing_private': changed[1].pop()
                else: changed[1].append((1, 0, 'private'))
                self.assertEqual(changed[0][1], self.module[0][1])
                with self.subTest(side=side, mutation=mutation), self.assertRaises(ValueError):
                    self.bind(module=changed) if side == 'compiled' else self.bind(native=changed)

    def test_bss_class_name_and_fixups_fail_closed_on_either_side(self):
        for side in ('compiled', 'native'):
            for mutation in ('class', 'name', 'fixup', 'duplicate_name'):
                changed = deepcopy(self.module)
                if mutation == 'class': changed[0][2]['cls'] = 'DATA'
                elif mutation == 'name': changed[0][2]['name'] = 'OTHER'
                elif mutation == 'fixup':
                    changed[3].append(Fixup(2, 0, 4, 9, False, (1, 1), (0, 2), 0))
                else: changed[0].append(deepcopy(changed[0][2]))
                with self.subTest(side=side, mutation=mutation), self.assertRaises(ValueError):
                    self.bind(module=changed) if side == 'compiled' else self.bind(native=changed)

    def test_mapping_needs_original_proof_and_consistent_all_symbol_bases(self):
        missing = deepcopy(self.placement)
        del missing['bss_sections']
        with self.assertRaisesRegex(ValueError, 'pinned DATA section'):
            self.bind(target=missing)
        with self.assertRaisesRegex(ValueError, 'pinned original module'):
            self.bind(native=None)
        for bindings in ({}, {'public': [3, 64], 'private': [3, 73]},
                         {'public': [3, 64], '@segment:_BSS': [3, 65]},
                         {'public': [True, 64]}, {'public': [3, -1]},
                         {'public': [3, 64], 'private': [3, 1]}):
            self.original['bindings'] = bindings
            with self.subTest(bindings=bindings), self.assertRaises(ValueError):
                self.bind()

    def test_missing_or_wrong_compiled_bss_bindings_rejected(self):
        for name, replacement in (('@segment:_BSS', [3, 65]), ('private', [3, 73]),
                                  ('private', None), ('@segment:_BSS', None),
                                  ('public', [True, 64])):
            changed = deepcopy(self.placement)
            if replacement is None: del changed['bindings'][name]
            else: changed['bindings'][name] = replacement
            with self.subTest(name=name, replacement=replacement), self.assertRaises(ValueError):
                self.bind(target=changed)

    def test_bss_extent_must_fit_the_original_le_virtual_object(self):
        objects = deepcopy(self.objects)
        objects[2][0] = 95
        with self.assertRaisesRegex(ValueError, 'LE virtual object'):
            self.bind(objects=objects)
        objects[2][0] = 96
        self.bind(objects=objects)

    def test_bss_cannot_claim_zero_storage_inside_file_backed_pages(self):
        objects = deepcopy(self.objects)
        objects[2][4] = 1
        with self.assertRaisesRegex(ValueError, 'file-backed LE pages'):
            self.bind(objects=objects)

    def test_bss_schema_is_historical_explicit_and_disjoint_from_data(self):
        def registrations(p):
            with TemporaryDirectory() as directory:
                path = Path(directory) / 'units.json'
                path.write_text(json.dumps([dict(name='unit', source='unit', targets={'update': p})]))
                with patch.object(cr, 'MANIFEST', path), patch.object(cr, 'load_units'):
                    return cr.registrations()
        registrations(self.placement)
        for mapping in ([], {}, [None], [{'section': True, 'omf_section': 2}],
                        [{'section': 2, 'omf_section': 0}],
                        [{'section': 2, 'omf_section': 2}] * 2):
            changed = deepcopy(self.placement)
            changed['bss_sections'] = mapping
            with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                registrations(changed)
        for mapping in ({'section': 2, 'omf_section': 3}, {'section': 3, 'omf_section': 2}):
            changed = deepcopy(self.placement)
            changed['data_sections'] = [mapping]
            with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                registrations(changed)
        changed = deepcopy(self.placement)
        del changed['omf']
        changed['source'] = 'runtime'
        with self.assertRaises(ValueError): registrations(changed)

    def test_historical_bss_loader_includes_private_definitions(self):
        original = dict(sha256=SHA, section=1, address=65536, size=8, object=1)
        manifest = dict(inputs={SHA: {'file': 'original.obj'}}, targets={'update': [original]})
        with patch.object(cr, 'load_module', return_value=self.native) as load:
            cr.omf_original(self.placement, manifest, 'update')
            self.assertTrue(load.call_args.kwargs['include_locals'])


if __name__ == '__main__':
    unittest.main()
