"""Regression checks for EPB's adapted restoration contracts."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_restoration as cr
import restoration_build as rb
import restore
import build_epb
import restoration_coverage as coverage
from omf_sections import read_object


class RegistrationTests(unittest.TestCase):
    def manifest(self, rows):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        path = Path(temporary.name) / 'units.json'
        path.write_text(json.dumps(rows))
        return path

    def test_attribution_distinguishes_db_instructions_and_tables(self):
        lines = ['     1 00000000 85C0                        test eax, eax',
                 '     2 00000002 8BC0                        db 0x8b, 0xc0 ; mov eax, eax',
                 '     3 00000004 00000000                    dd 0']
        self.assertEqual(coverage.listing_counts('\n'.join(lines), 8),
                         {'assembly': 4, 'data_or_padding': 4})

    def test_attribution_conservatively_detects_inline_instructions(self):
        self.assertTrue(coverage.has_inline('#pragma aux port = "in al, dx";'))
        self.assertTrue(coverage.has_inline('#pragma aux port = 0xFA;'))
        self.assertTrue(coverage.has_inline('void f() { __asm { cli } }'))
        self.assertFalse(coverage.has_inline('/* __asm */ int f(void) {return 1;}'))
        self.assertFalse(coverage.has_inline('#pragma aux identity = parm [eax] value [eax];'))

    def test_reject_unsafe_compiler_flags(self):
        path = self.manifest([{'source': 'game/test', 'name': 'test', 'flags': '/4r & exit'}])
        with self.assertRaises(ValueError):
            rb.load_units(path)

    def test_forced_frame_flag_preserves_command_boundary(self):
        path = self.manifest([{'source': 'game/test', 'name': 'test',
                               'flags': '/5r /s /of+ /bt=dos'}])
        unit, = rb.load_units(path)
        self.assertIn('/of+', unit.command)
        for flags in ('/of+&exit', '/of+ >other', '/of++;exit', '/of+\n& exit'):
            with self.subTest(flags=flags), self.assertRaises(ValueError):
                rb.load_units(self.manifest([{'source': 'game/test', 'name': 'test',
                                             'flags': flags}]))

    def test_reject_duplicate_dos_names(self):
        path = self.manifest([{'source': 'game/test', 'name': 'test'}] * 2)
        with self.assertRaises(ValueError):
            rb.load_units(path)

    def test_reject_path_escape(self):
        path = self.manifest([{'source': '../outside', 'name': 'test'}])
        with self.assertRaises(ValueError):
            rb.load_units(path)

    def test_reject_duplicate_target_placement(self):
        rows = [{'source': 'game/test', 'name': name,
                 'targets': {'update': {'source': 'same'}}} for name in ('first', 'second')]
        with patch.object(cr, 'MANIFEST', self.manifest(rows)), patch.object(cr, 'load_units'):
            with self.assertRaises(ValueError):
                cr.registrations()

    def test_ambiguous_source_requires_address(self):
        sections = [{'source': 'shared', 'address': x} for x in (1, 2)]
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            cr.select_section({'source': 'shared'}, sections)
        self.assertEqual(cr.select_section({'source': 'shared', 'address': 2}, sections), sections[1])

    def test_cache_rejects_modified_object(self):
        with TemporaryDirectory() as directory:
            build = Path(directory)
            obj = build / 'test.obj'; obj.write_bytes(b'original')
            previous = {'test': {'key': 'key', 'object_sha256': rb.digest(obj)}}
            self.assertTrue(rb.is_current(build, 'test', {'key': 'key'}, previous))
            obj.write_bytes(b'corrupted')
            self.assertFalse(rb.is_current(build, 'test', {'key': 'key'}, previous))

    def test_transitive_header_change_invalidates_inputs(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'test.c'; source.write_text('#include "test.h"')
            header = root / 'test.h'; header.write_text('#define VALUE 1')
            with patch.object(rb, 'ROOT', root):
                before = rb.dependencies(source, {})
                header.write_text('#define VALUE 2')
                self.assertNotEqual(before, rb.dependencies(source, {}))

    def test_computed_include_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'test.c'; source.write_text('#include HEADER')
            with patch.object(rb, 'ROOT', root), self.assertRaises(ValueError):
                rb.dependencies(source, {})

    def test_doctor_rejects_stale_inputs(self):
        with TemporaryDirectory() as directory:
            build = Path(directory)
            (build / 'validation.json').write_text(json.dumps({'status': 'passed', 'inputs': {}}))
            with patch.object(restore, 'snapshot', return_value={'changed': 'hash'}):
                with self.assertRaises(ValueError):
                    restore.doctor(build)

    def test_bind_rejects_stale_object_before_link(self):
        with patch.object(cr, 'assert_fresh', side_effect=ValueError('stale')):
            with self.assertRaisesRegex(ValueError, 'stale'):
                cr.bind_payload({'name': 'test'}, {}, {}, [], Path('.'))


@unittest.skipUnless(sys.platform == 'win32', 'Bundled DOSBox compiler requires Windows')
class CompilerIntegrationTests(unittest.TestCase):
    def test_real_windowless_compiler_and_cache(self):
        work = rb.ROOT / 'work'
        work.mkdir(exist_ok=True)
        with TemporaryDirectory(prefix='compiler-test-', dir=work) as directory:
            root = Path(directory)
            (root / 'src').mkdir()
            source = root / 'src/test.c'
            source.write_text('int probe(void) { return 7; }\n')
            manifest = root / 'units.json'
            manifest.write_text('[{"source":"test","name":"test"}]')
            original_loader = rb.load_units
            with patch.object(rb, 'ROOT', root), patch.object(rb, 'load_units',
                    side_effect=lambda: original_loader(manifest)):
                build = root / 'work/probe'
                first = rb.compile_units(build, incremental=True)
                self.assertEqual(first['compiled'], ['test'])
                self.assertEqual(json.loads((build / 'dosbox-process.json').read_text())['status'], 'terminated')
                sections, publics = read_object((build / 'test.obj').read_bytes())
                section = next(i for i, item in enumerate(sections) if item and item['cls'] == 'CODE')
                code = bytes(sections[section]['data'])
                objects = [[len(code), 65536, 0, 1, 1, 0]]
                original = {'source': 'oracle', 'address': 65536, 'size': len(code), 'object': 1}
                placement = {'section': section, 'bindings': {}}
                payload, fixups = cr.bind_payload({'name': 'test'}, placement, original, objects, build)
                self.assertEqual(payload, code)
                self.assertEqual(fixups, ())
                with patch.object(build_epb, 'assemble', side_effect=AssertionError('C must replace NASM')):
                    span, = build_epb.runtime_spans(None, build, objects, [original],
                                                   {('oracle', 65536): (payload, fixups)})
                self.assertEqual(span.payload, code)
                self.assertEqual(span.name, 'oracle (C)')
                second = rb.compile_units(build, incremental=True)
                self.assertEqual(second['compiled'], [])
                rb.assert_fresh(build)
                source.write_text('int probe(void) { return 9; }\n')
                with self.assertRaisesRegex(ValueError, 'Stale'):
                    rb.assert_fresh(build)
                third = rb.compile_units(build, incremental=True)
                self.assertEqual(third['compiled'], ['test'])
                rb.assert_fresh(build)
                source.write_text('this is invalid C !\n')
                with self.assertRaises(ValueError):
                    rb.compile_units(build, incremental=True)
                with self.assertRaisesRegex(ValueError, 'Stale'):
                    rb.assert_fresh(build)


if __name__ == '__main__':
    unittest.main()
