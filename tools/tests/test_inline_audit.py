"""Fail-closed boundaries for manually audited authored assembly in C CODE."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_restoration as cr
import inline_audit as ia
import restoration_coverage as coverage
import restoration_build as rb
from omf_fixups import Fixup


class InlineAuditTests(unittest.TestCase):
    def setUp(self):
        self.code = b'\x90\x90\x66\x89\x15\0\0\0\0\0\x90\x90'
        self.sources = {
            'src/unit.c': b'#pragma aux store = "mov word ptr state,dx" parm [dx] modify exact [];\n',
            'src/abi.h': b'#pragma aux identity = parm [eax] value [eax] modify exact [];\n',
        }
        self.module = ([None, {'cls': 'CODE', 'data': self.code}], [], [None, 'state'],
                       [Fixup(1, 5, 4, 9, False, (1, 2), (2, 1), 0)])
        self.p = {'omf': {'sha256': 'a'*64, 'section': 1}, 'section': 1,
                  'instruction_ranges': [[0, 9], [10, 2]], 'inline_assembly': {
                      'sources': {p: sha256(b).hexdigest() for p, b in self.sources.items()},
                      'declarations': ia.declarations(self.sources),
                      'code_sha256': sha256(self.code).hexdigest(),
                      'ranges': [{'offset': 2, 'bytes': self.code[2:9].hex(),
                                  'declaration': 'src/unit.c:store'}]}}

    def verify(self, p=None, module=None, sources=None):
        return ia.verify_audit(self.p if p is None else p,
                               self.module if module is None else module, 12,
                               self.sources if sources is None else sources)

    def test_verified_inline_and_c_are_disjoint_and_fallback_is_conservative(self):
        self.assertEqual(self.verify(), 7)
        self.assertEqual(self.verify(sources={p: b.replace(b'\n', b'\r\n')
                                             for p, b in self.sources.items()}), 7)
        self.assertEqual(coverage.omf_counts(self.p, 12, True, self.verify()),
                         {'c': 4, 'authored_inline_assembly': 7, 'data_or_padding': 1})
        self.assertEqual(coverage.omf_counts(self.p, 12, True),
                         {'inline_or_mixed_upper_bound': 11, 'data_or_padding': 1})
        self.assertIsNone(ia.verify_audit({}, self.module, 12, {}))

    def test_source_snapshot_and_declaration_changes_fail(self):
        for sources in ({'src/unit.c': self.sources['src/unit.c']},
                        dict(self.sources, **{'src/new.h': b''}),
                        dict(self.sources, **{'src/abi.h': b'changed'})):
            with self.subTest(sources=sources), self.assertRaisesRegex(ValueError, 'snapshot'):
                self.verify(sources=sources)
        p = deepcopy(self.p)
        p['inline_assembly']['declarations']['src/unit.c:store'] = 'b'*64
        with self.assertRaisesRegex(ValueError, 'inventory'):
            self.verify(p)

    def test_legacy_eof_and_continuation_are_conservatively_assembly(self):
        for source in ('#pragma aux f = "cli"\n', '#pragma aux f = OPCODES',
                       '#pragma aux f \\\n= "cli"\\\nmodify exact []\n',
                       '#pragma aux f \\\r\n= "cli"\\\r\nmodify exact []\r\n'):
            with self.subTest(source=source):
                self.assertTrue(ia.has_inline(source))
                with self.assertRaises(ValueError):
                    ia.declarations({'src/unit.c': source.encode()})
                self.assertEqual(coverage.omf_counts(self.p, 12, inline=ia.has_inline(source)),
                                 {'inline_or_mixed_upper_bound': 11, 'data_or_padding': 1})
        self.assertFalse(ia.has_inline('#pragma aux id = parm [eax] value [eax] modify exact []\nchar *s="text";\n'))
        self.assertFalse(ia.has_inline('char *s="#pragma aux f = OPCODES";\n'))

    def test_unknown_syntax_cannot_claim_an_audit(self):
        for text in (b'#pragma aux f = OPCODES;', b'#pragma aux f = 0xfa;',
                     b'void f() { __asm { cli } }',
                     b'#pragma aux f = parm [eax] "cli";'):
            with self.subTest(text=text):
                self.assertTrue(ia.has_inline(text.decode()))
                with self.assertRaises(ValueError):
                    ia.declarations({'src/unit.c': text})
        self.assertFalse(ia.has_inline(self.sources['src/abi.h'].decode()))
        self.assertIn('src/unit.c:f', ia.declarations({'src/unit.c': b'# pragma aux f = "cli";'}))
        with self.assertRaises(ValueError):
            ia.declarations({'src/unit.c': self.sources['src/unit.c'] +
                             b'#pragma aux (other) = "cli";'})

    def test_actual_transitive_header_mutation_invalidates_the_audit(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'src').mkdir()
            sources = dict(self.sources)
            sources['src/unit.c'] = b'#include "abi.h"\n' + sources['src/unit.c']
            for path, blob in sources.items():
                (root/path).write_bytes(blob)
            p = deepcopy(self.p)
            p['inline_assembly']['sources'] = {path: ia.source_hash(b) for path, b in sources.items()}
            with patch.object(ia, 'ROOT', root), patch.object(rb, 'ROOT', root), \
                    patch.object(ia, 'load_units', return_value=[]), \
                    patch.object(ia, 'staged_sources', return_value={'abi.h': root/'src/abi.h'}):
                self.assertEqual(ia.validate_inline_audit({'source': 'unit'}, p, self.module, 12), 7)
                (root/'src/abi.h').write_bytes(sources['src/abi.h'] + b'/* changed */')
                with self.assertRaisesRegex(ValueError, 'snapshot'):
                    ia.validate_inline_audit({'source': 'unit'}, p, self.module, 12)

    def test_new_or_unmapped_declarations_cannot_be_omitted(self):
        sources = dict(self.sources)
        sources['src/unit.c'] += b'#pragma aux second = "cli" modify exact [];\n'
        p = deepcopy(self.p)
        p['inline_assembly']['sources'] = {p: sha256(b).hexdigest() for p, b in sources.items()}
        p['inline_assembly']['declarations'] = ia.declarations(sources)
        with self.assertRaisesRegex(ValueError, 'omits'):
            self.verify(p, sources=sources)
        p = deepcopy(self.p)
        p['inline_assembly']['ranges'][0]['declaration'] = 'src/unit.c:other'
        with self.assertRaisesRegex(ValueError, 'unknown'):
            self.verify(p)
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            ia.declarations({'src/unit.c': self.sources['src/unit.c']*2})

    def test_code_pin_class_and_authored_bytes_fail_closed(self):
        module = deepcopy(self.module)
        module[0][1]['data'] = self.code[:-1] + b'\xcc'
        with self.assertRaisesRegex(ValueError, 'CODE differs'):
            self.verify(module=module)
        module[0][1]['cls'] = 'DATA'
        with self.assertRaisesRegex(ValueError, 'compiler CODE'):
            self.verify(module=module)
        p = deepcopy(self.p)
        p['inline_assembly']['ranges'][0]['bytes'] = '90'*7
        with self.assertRaisesRegex(ValueError, 'instruction bytes'):
            self.verify(p)

    def test_ranges_cannot_overlap_cover_padding_or_cut_fixups(self):
        ranges = self.p['inline_assembly']['ranges']
        for spans in (ranges*2,
                      [dict(ranges[0], offset=10)],
                      [dict(ranges[0], offset=8, bytes=self.code[8:11].hex())],
                      [dict(ranges[0], bytes=self.code[2:7].hex())],
                      [dict(ranges[0], offset=True)],
                      [dict(ranges[0], bytes='')], []):
            p = deepcopy(self.p)
            p['inline_assembly']['ranges'] = spans
            with self.subTest(spans=spans), self.assertRaises(ValueError):
                self.verify(p)
        p = deepcopy(self.p)
        del p['omf']
        with self.assertRaisesRegex(ValueError, 'historical'):
            self.verify(p)
        for audit in (None, {}, dict(self.p['inline_assembly'], extra=True)):
            p = deepcopy(self.p)
            p['inline_assembly'] = audit
            with self.subTest(audit=audit), self.assertRaises(ValueError):
                self.verify(p)

    def test_production_binding_enforces_the_audit(self):
        with TemporaryDirectory() as directory:
            Path(directory, 'unit.obj').write_bytes(b'fixture')
            with patch.object(cr, 'assert_fresh'), patch.object(cr, 'read_object', return_value=self.module[:2]), \
                    patch.object(cr, 'read_externals', return_value=self.module[2]), \
                    patch.object(cr, 'read_fixups', return_value=self.module[3]), \
                    patch.object(cr, 'validate_data_sections'), \
                    patch.object(cr, 'validate_inline_audit', side_effect=ValueError('audit gate')) as check:
                runtime = deepcopy(self.p)
                del runtime['omf']
                runtime.update(source='oracle', address=65536)
                for placement in (self.p, runtime):
                    with self.subTest(placement=placement), self.assertRaisesRegex(ValueError, 'audit gate'):
                        cr.bind_payload({'name': 'unit'}, placement,
                                        {'size': 12}, [], directory)
                self.assertEqual(check.call_count, 2)

    def test_addressed_runtime_audit_keeps_all_existing_pins(self):
        p = deepcopy(self.p)
        del p['omf']
        p.update(source='oracle', address=65536)
        self.assertEqual(self.verify(p), 7)
        for change in ('address', 'source'):
            bad = deepcopy(p)
            del bad[change]
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.verify(bad)
        module = deepcopy(self.module)
        module[0][1]['data'] = self.code[:-1] + b'\xcc'
        with self.assertRaisesRegex(ValueError, 'CODE differs'):
            self.verify(p, module=module)
        bad = deepcopy(p)
        bad['inline_assembly']['ranges'][0]['bytes'] = self.code[2:7].hex()
        with self.assertRaisesRegex(ValueError, 'relocation operand'):
            self.verify(bad)

    def test_runtime_coverage_checks_oracle_totals_and_keeps_fallback(self):
        p = deepcopy(self.p)
        del p['omf']
        p.update(source='oracle', address=65536)
        parts = {'assembly': 11, 'data_or_padding': 1}
        with TemporaryDirectory() as directory:
            Path(directory, 'unit.obj').write_bytes(b'fixture')
            with patch.object(coverage, 'read_object', return_value=self.module[:2]), \
                    patch('omf_fixups.read_externals', return_value=self.module[2]), \
                    patch('omf_fixups.read_fixups', return_value=self.module[3]), \
                    patch.object(coverage, 'validate_inline_audit', return_value=7) as gate:
                result = coverage.runtime_c_counts({'name': 'unit'}, p, parts, directory, True)
                self.assertEqual(result, {'c': 4, 'authored_inline_assembly': 7, 'data_or_padding': 1})
                gate.assert_called_once_with({'name': 'unit'}, p, self.module, 12)
                with self.assertRaisesRegex(ValueError, 'NASM baseline'):
                    coverage.runtime_c_counts({'name': 'unit'}, p, {'assembly': 12}, directory, True)
        del p['inline_assembly']
        self.assertEqual(coverage.runtime_c_counts({}, p, parts, 'missing', True),
                         {'inline_or_mixed_upper_bound': 11, 'data_or_padding': 1})
        self.assertEqual(coverage.runtime_c_counts({}, p, parts, 'missing', False),
                         {'c': 11, 'data_or_padding': 1})

    def test_coverage_reads_the_selected_build_directory(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            build = root/'custom-build'
            build.mkdir()
            (build/'unit.obj').write_bytes(b'fixture')
            (root/'src').mkdir()
            (root/'src/unit.c').write_bytes(self.sources['src/unit.c'])
            tools = root/'tools'
            (tools/'inputs/omf').mkdir(parents=True)
            (tools/'inputs/omf/original.obj').write_bytes(b'fixture')
            native = {'sha256': 'a'*64, 'section': 1, 'address': 65536,
                      'object': 1, 'size': 12}
            manifest = {'inputs': {'a'*64: {'file': 'original.obj'}},
                        'targets': {'update': [native]}}
            for name, data in [('runtime-layout.json', {'update': []}),
                               ('versions.json', {'update': {'hardwareBase': 0, 'fpuOffset': 0}}),
                               ('omf/layout.json', manifest)]:
                (tools/'inputs'/name).write_text(json.dumps(data))
            unit = {'name': 'unit', 'source': 'unit', 'targets': {'update': dict(self.p, address=65536)}}
            with patch.object(coverage, 'ROOT', root), patch.object(coverage, 'TOOLS', tools), \
                    patch.object(coverage, 'registrations', return_value=[unit]), \
                    patch.object(coverage, 'load_units', return_value=[]), \
                    patch.object(coverage, 'staged_sources', return_value={}), \
                    patch.object(coverage, 'dependencies', return_value={'src/unit.c': 'pin'}), \
                    patch.object(coverage, 'read_object', return_value=self.module[:2]), \
                    patch.object(coverage, 'assemble_audit', return_value={}), \
                    patch.object(coverage, 'validate_inline_audit', return_value=7), \
                    patch.object(coverage.build_epb, 'bundled_nasm', return_value='unused'), \
                    patch.object(coverage.build_epb, 'link_startup', return_value=[]), \
                    patch('omf_fixups.read_externals', return_value=self.module[2]), \
                    patch('omf_fixups.read_fixups', return_value=self.module[3]):
                result = coverage.audit(build)['targets']['update']
            self.assertEqual(result['c'], 4)
            self.assertEqual(result['authored_inline_assembly'], 7)
            self.assertEqual(result['source_owned_instruction_bytes'], 11)
