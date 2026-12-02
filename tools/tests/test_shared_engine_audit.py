"""Boundaries of the analysis-only legacy engine inventory."""
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_shared_engine as audit
import shared_engine_safety as safety
import qualify_shared_engine as qualification

PARSER = importlib.util.find_spec('pycparser') is not None


class SharedEngineAuditTests(unittest.TestCase):
    def test_line_marker_inside_pragma_preserves_next_source_location(self):
        raw = (b'#line 12 "pragmas.h"\n#pragma aux f = "cli" \\\n'
               b'parm [eax\\\n#line 22 "engine.c"\n]\nint run(void) { return 1; }\n')
        text, pragmas, edits = audit.analysis_view(raw)
        self.assertIn('#line 22 "engine.c"', text)
        self.assertNotIn(']', text)
        self.assertEqual(pragmas[0]['name'], 'f')
        self.assertEqual(pragmas[0]['location']['line'], 12)
        self.assertNotIn('#line', pragmas[0]['text'])
        self.assertEqual(edits, [])
        if PARSER:
            result = audit.inventory(raw)
            self.assertEqual(result['functions'][0]['location']['line'], 23)

    def test_literals_and_comments_are_not_extension_adapters(self):
        raw = (b'#line 1 "engine.c"\n'
               b'char *a="__far __segment __based(void) :>";\n'
               b'/* __far :> */ char x=\':\'; int __based_flag;\n')
        text, pragmas, edits = audit.analysis_view(raw)
        self.assertEqual(text, raw.decode())
        self.assertEqual(edits, [])
        self.assertEqual(pragmas, [])

    def test_segment_operations_and_qualifiers_are_explicitly_unreviewed(self):
        raw = (b'#line 9 ".\\ves2.h"\n'
               b'void __far *f(__segment s) { return s:>((void __based(void) *)0); }\n')
        text, _, edits = audit.analysis_view(raw)
        self.assertTrue(text.startswith('typedef unsigned short __segment;'))
        self.assertIn('s, ', text)
        self.assertEqual({e['kind'] for e in edits}, {
            'removed_qualifier', 'removed_based_void',
            'segmented_pointer_syntax_only', 'analysis_only_segment_typedef'})
        self.assertEqual(edits[0]['location']['file'], 'ves2.h')
        self.assertEqual(edits[0]['location']['line'], 9)

    def test_multiline_based_adapter_preserves_line_count(self):
        raw = b'#line 1 "engine.c"\nvoid __based(\nvoid) *x;\n'
        text, _, edits = audit.analysis_view(raw)
        self.assertEqual(text.count('\n'), raw.count(b'\n'))
        self.assertEqual(edits[0]['kind'], 'removed_based_void')

    def test_unknown_directives_and_unfinished_pragmas_fail(self):
        for raw in (b'#include "x.h"\n', b'#pragma aux f = "cli" \\\n',
                    b'#define X 1\n', b'#line 1 \"x.c\"\n#pragmax aux f;\n'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                audit.analysis_view(raw)

    @unittest.skipUnless(PARSER, 'Optional research parser is not installed')
    def test_parse_failure_cannot_emit_partial_success(self):
        with self.assertRaises(Exception):
            audit.inventory(b'#line 1 "engine.c"\nint x = unknown:> ;\n')

    @unittest.skipUnless(PARSER, 'Optional research parser is not installed')
    def test_inventory_preserves_operations_without_claiming_safety(self):
        result = audit.inventory(b'#line 5 "engine.c"\n'
            b'int f(int *a, int x) { a[x] += x << 2; return -a[x] / 3; }\n')
        self.assertFalse(result['production_replacement'])
        self.assertEqual(result['c_coverage_credit'], 0)
        self.assertEqual(result['review_status'], 'unreviewed')
        self.assertEqual(result['summary']['functions'], 1)
        self.assertEqual(result['summary']['binary_arithmetic_by_operator'], {'/': 1, '<<': 1})
        self.assertEqual(result['summary']['operations_by_kind']['array_access'], 2)
        self.assertEqual(result['summary']['operations_by_kind']['compound_assignment'], 1)
        self.assertTrue(all(r['review_status'] == 'unreviewed' for r in result['operations']))
        self.assertEqual(result['functions'][0]['location']['line'], 5)

    def test_safety_rewrites_require_exactly_one_original_site(self):
        groups = {}
        for row in safety.REWRITES:
            groups.setdefault(row['function'], []).append(row['before'])
        original = ''.join(name + '()\n{\n' + '\n'.join(lines) + '\n}\n'
                           for name, lines in groups.items()).encode()
        changed, rows = safety.apply(b'/* prefix */\n' + original + b'/* suffix */\n')
        self.assertIn(safety.GETANGLE_NEGATION['after'].encode(), changed)
        self.assertEqual(len(rows), len(safety.REWRITES))
        for data in (b'', original + original, changed):
            with self.subTest(data=data), self.assertRaises(ValueError):
                safety.apply(data)

    def test_rewrites_cannot_use_a_matching_expression_in_another_function(self):
        groups = {}
        for row in safety.REWRITES:
            groups.setdefault(row['function'], []).append(row['before'])
        original = ''.join(name + '()\n{\n' + '\n'.join(lines) + '\n}\n'
                           for name, lines in groups.items()).encode()
        before = safety.GETANGLE_NEGATION['before'].encode()
        outside = b'unrelated()\n{\n' + before + b'\n}\n'
        changed, _ = safety.apply(original + outside)
        self.assertTrue(changed.endswith(outside))
        misplaced = original.replace(before, b'/* missing expected site */', 1) + outside
        with self.assertRaisesRegex(ValueError, 'original site'):
            safety.apply(misplaced)

    def test_multiline_function_scope_does_not_cross_prototypes_or_other_bodies(self):
        row = dict(id='multi', function='segment', before='x-y', after='WORD(x-y)')
        prefix = b'segment(long x);\nother(long x)\n{\nreturn x-y;\n}\n'
        body = b'segment(long x,\n        long y)\n{\nreturn x-y;\n}\n'
        suffix = b'next(long x)\n{\nreturn x-y;\n}\n'
        with patch.object(safety, 'REWRITES', (row,)):
            result, rows = safety.apply(prefix + body + suffix)
            self.assertEqual(result, prefix + body.replace(b'x-y', b'WORD(x-y)') + suffix)
            self.assertEqual(rows, [row])
            for invalid in (prefix + suffix, body + body, body.replace(b'x-y', b'x+y')):
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    safety.apply(invalid)

    def test_segment_divide_accepted_range_cannot_overflow_signed_quotient(self):
        # Native signed branch filters imply equal signs and |top| < |bottom|.
        # Check extremal denominators and both endpoint numerators before IDIV.
        for bottom in (-2147483648, -2147483647, -2, -1, 1, 2, 2147483647):
            tops = (0, bottom + 1) if bottom < 0 else (0, bottom - 1)
            for top in tops:
                self.assertLess(abs(top), abs(bottom))
                quotient = (abs(top) << 24) // abs(bottom)
                self.assertGreaterEqual(quotient, 0)
                self.assertLess(quotient, 1 << 24)
        # Ray filters alone do not imply a representable signed32 quotient.
        self.assertGreater(((2147483647 << 16) // 1), 2147483647)

    def test_word_model_rejects_nonidentity_code_definitions_fixups_and_storage(self):
        from copy import deepcopy
        expected = ([None, {'cls': 'CODE', 'data': bytearray(b'\xc3')},
                     {'cls': 'BSS', 'data': bytearray()}], [(1, 0, 'epb_word_model_')])
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name, value in (('wordmod.c', safety.WORD_MODEL_SOURCE),
                                ('wordmod.obj', b'object'), ('wordmod.log', b'0 errors')):
                (root / name).write_bytes(value)
            with patch.object(qualification, 'read_object', return_value=expected), \
                 patch.object(qualification, 'read_fixups', return_value=[]):
                self.assertEqual(qualification.verify_word_model(root)['code_hex'], 'c3')
            for mutation in ('code', 'entry', 'storage', 'fixup'):
                changed = deepcopy(expected)
                if mutation == 'code': changed[0][1]['data'][:] = b'\x31\xc0\xc3'
                elif mutation == 'entry': changed[1][:] = [(1, 1, 'epb_word_model_')]
                elif mutation == 'storage': changed[0][2]['data'].append(0)
                with self.subTest(mutation=mutation), \
                     patch.object(qualification, 'read_object', return_value=changed), \
                     patch.object(qualification, 'read_fixups', return_value=[object()] if mutation == 'fixup' else []):
                    with self.assertRaisesRegex(ValueError, 'identity return'):
                        qualification.verify_word_model(root)

    def test_pointer_models_reject_changed_code_symbols_storage_and_fixups(self):
        from copy import deepcopy
        for stem, entry in (('ptrmod', 'epb_pointer_model_'),
                            ('addrmod', 'epb_address_model_')):
            expected = ([None, {'cls': 'CODE', 'data': bytearray(b'\xc3')},
                         {'cls': 'BSS', 'data': bytearray()}], [(1, 0, entry)])
            with TemporaryDirectory() as folder:
                root = Path(folder)
                for suffix in ('.c', '.obj', '.log'):
                    (root / (stem + suffix)).write_bytes(b'fixture')
                with patch.object(qualification, 'read_object', return_value=expected), \
                     patch.object(qualification, 'read_fixups', return_value=[]):
                    self.assertEqual(qualification.verify_identity_model(
                        root, stem, entry, 'test')['code_hex'], 'c3')
                for mutation in ('code', 'entry', 'extra_definition', 'storage', 'fixup'):
                    changed = deepcopy(expected)
                    if mutation == 'code': changed[0][1]['data'][:] = b'\x31\xc0\xc3'
                    elif mutation == 'entry': changed[1][:] = [(1, 0, 'wrong_model_')]
                    elif mutation == 'extra_definition': changed[1].append((2, 0, '_hidden'))
                    elif mutation == 'storage': changed[0][2]['data'].append(0)
                    with self.subTest(stem=stem, mutation=mutation), \
                         patch.object(qualification, 'read_object', return_value=changed), \
                         patch.object(qualification, 'read_fixups', return_value=[object()] if mutation == 'fixup' else []):
                        with self.assertRaisesRegex(ValueError, 'identity return'):
                            qualification.verify_identity_model(root, stem, entry, 'test')

    def test_unsigned_negation_matches_native_low_word_on_boundary_inputs(self):
        # Equality needs no conversion back to signed. Include LONG_MIN, whose
        # signed negation was undefined in the historical C expression.
        modulus = 1 << 32
        edges = (-(1 << 31), -(1 << 31) + 1, -1, 0, 1, (1 << 31) - 1)
        for x in edges:
            for y in edges:
                unsigned_equality = (x % modulus) == ((0 - y % modulus) % modulus)
                native_equality = ((x + y) % modulus) == 0
                self.assertEqual(unsigned_equality, native_equality, (x, y))

    def test_unsigned_determinant_matches_native_wrapping_arithmetic(self):
        from itertools import product
        modulus = 1 << 32
        edges = (-(1 << 31), -(1 << 31) + 1, -1, 0, 1, (1 << 31) - 1)
        for x1, y2, x2, y1 in product(edges, repeat=4):
            determinant = ((x1 % modulus) * (y2 % modulus) -
                           (x2 % modulus) * (y1 % modulus)) % modulus
            self.assertEqual(determinant ^ (y2 % modulus),
                             ((x1 * y2 - x2 * y1) % modulus) ^ (y2 % modulus))

    @unittest.skipUnless(PARSER, 'Optional research parser is not installed')
    def test_aux_identifiers_distinguish_calls_addresses_and_duplicate_occurrences(self):
        raw = (b'#line 1 "a.h"\n#pragma aux op = "cli";\n'
               b'#line 1 "b.h"\n#pragma aux op = "cli";\n'
               b'#line 9 "engine.c"\nvoid g(void) { op(); callback(op); }\n')
        report = audit.inventory(raw)
        self.assertEqual(len(report['pragmas']), 2)
        self.assertEqual([u['kind'] for u in report['aux_identifier_uses']],
                         ['direct_call', 'noncall_identifier'])
        self.assertTrue(all(u['name'] == 'op' for u in report['aux_identifier_uses']))

    def test_aux_line_candidates_do_not_infer_header_source_or_emitted_bytes(self):
        from hashlib import sha256
        report = dict(functions=[dict(name='h', location={'file': 'header.h'}),
                                 dict(name='g', location={'file': 'engine.c'})],
                      pragmas=[dict(kind='aux', name='op', text='#pragma aux op = "cli";',
                                    location={'file': 'a.h', 'line': 1}, sha256='a'*64)],
                      aux_identifier_uses=[dict(name='op', kind='direct_call', function='h',
                                               location={'file': 'header.h', 'line': 4}),
                                           dict(name='op', kind='direct_call', function='g',
                                                location={'file': 'engine.c', 'line': 9})])
        lines = dict(modules=['C:\\engine.c'], records=[dict(segment=1, line=4, offset=0),
                                                  dict(segment=1, line=9, offset=4)])
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            obj = root / 'engine.obj'
            obj.write_bytes(b'object')
            (root / 'engine.c').write_bytes(b'source')
            (root / 'inputs.json').write_text(json.dumps(dict(flags='/4r /d1',
                files={'engine.c': sha256(b'source').hexdigest()})))
            with patch('shared_engine_safety.apply', return_value=(b'source', [])), \
                 patch.object(audit.qualification, 'compare', return_value={}), \
                 patch('omf_lines.read_line_records', return_value=lines), \
                 patch('omf_sections.read_object', return_value=(
                     [None, {'cls': 'CODE', 'data': bytearray(8)}], [(1, 0, 'h_'), (1, 4, 'g_')])):
                result = audit.aux_line_map(report, obj, b'original')
            self.assertEqual(result['call_sites'][0]['candidate_line_offsets'], [])
            self.assertEqual(result['call_sites'][0]['line_metadata_status'],
                             'included_header_file_not_identified_by_d1')
            self.assertEqual(result['call_sites'][1]['candidate_line_offsets'], [4])
            self.assertEqual(result['c_coverage_credit'], 0)
            self.assertEqual(result['authored_byte_credit'], 0)
            self.assertTrue(all(s['review_status']=='unreviewed' for s in result['call_sites']))

    def test_changed_or_escaping_inputs_fail_before_parsing(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'engine.c').write_bytes(b'changed')
            manifest = root / 'inputs.json'
            for files in ({'engine.c': sha256(b'original').hexdigest()},
                          {'../escape': '0'*64}, {}):
                manifest.write_text(json.dumps(dict(files=files)))
                with self.subTest(files=files), patch.object(audit, 'inventory') as parse:
                    with self.assertRaises(ValueError):
                        audit.verified_inventory(root / 'engine.obj', manifest)
                    parse.assert_not_called()


if __name__ == '__main__':
    unittest.main()
