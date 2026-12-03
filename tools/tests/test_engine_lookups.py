"""Independent oracle and fail-closed bounds for the lookup review model."""
import sys
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import review_engine_lookups as lookups


class LookupReviewTests(unittest.TestCase):
    def test_all_initializer_inputs_match_independent_integer_oracle(self):
        result = lookups.model()
        self.assertEqual(result['root_inputs'], 4096)
        self.assertEqual(result['root_result_max'], 32765)
        self.assertEqual(result['root_table_word_max'], 65530)
        self.assertEqual(result['interval_proof']['covered_input_words'], 1 << 32)
        self.assertEqual(result['signed_counter_bounds'], dict(i_max=4096, j_max=4096, k_max=6))

    def test_wrong_root_cannot_pass_a_self_consistent_range_check(self):
        with patch.object(lookups, 'native_root', return_value=(1, 15)):
            with self.assertRaisesRegex(ValueError, 'independent integer oracle'):
                lookups.model()

    def test_zero_or_bad_shift_entries_cannot_claim_complete_bounds(self):
        with self.assertRaises(ValueError):
            lookups.prove_intervals([0] * 4352)
        with self.assertRaises(ValueError):
            lookups.prove_intervals([65535] * 4352)
        with self.assertRaises(ValueError):
            lookups.prove_intervals([0] * 4351)

    def test_changed_body_or_native_bytes_fail_before_qualification(self):
        body = b'initksqrt()\n{\n}\n'
        expected = {'initksqrt': sha256(body).hexdigest()}
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'engine.obj').write_bytes(b'object')
            for mutation in ('body', 'code'):
                source = body.replace(b'{', b'{ /* changed */', 1) if mutation == 'body' else body
                (root / 'engine.c').write_bytes(source)
                (root / 'inputs.json').write_text(json.dumps({'files': {'engine.c': sha256(source).hexdigest()}}))
                with self.subTest(mutation=mutation), \
                     patch.object(lookups, 'BODY_HASHES', expected), \
                     patch.object(lookups.qualification, 'staged_source_inputs'), \
                     patch.object(lookups.qualification, 'verify_word_model'), \
                     patch.object(lookups.qualification, 'compare') as compare, \
                     patch.object(lookups, 'read_object', return_value=([None, {'data': b'changed'}], [])):
                    with self.assertRaises(ValueError):
                        lookups.review(root)
                    compare.assert_not_called()


if __name__ == '__main__':
    unittest.main()
