"""Pinned intrinsic substitutions and exact-profile inventory boundaries."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from copy import deepcopy
import json
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import shared_engine_intrinsics as intrinsic
import qualify_shared_engine as qualification
import audit_shared_engine as audit


class EngineIntrinsicTests(unittest.TestCase):
    def test_recipe_rejects_missing_duplicate_or_already_adapted_sites(self):
        original = b''.join(r['before'].encode() for r in intrinsic.REWRITES)
        adapted, rows = intrinsic.apply(original)
        self.assertEqual(rows, intrinsic.REWRITES)
        self.assertNotIn(b'"out dx, ax"', adapted)
        self.assertIn(b'#pragma intrinsic(outpw)', adapted)
        for data in (b'', original + original, adapted):
            with self.subTest(data=data), self.assertRaises(ValueError):
                intrinsic.apply(data)

    def test_seed_profile_requires_exact_transformation_and_preserves_originals(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            seed = root / 'seed'
            seed.mkdir()
            original = {name: (b''.join(r['before'].encode() for r in intrinsic.REWRITES)
                              if name == 'pragmas.h' else b'original ' + name.encode())
                        for name in qualification.SOURCE_BLOBS}
            for name, data in original.items():
                (seed / name).write_bytes(data)
                (root / name).write_bytes(data)
            adapted, changes = intrinsic.apply(original['pragmas.h'])
            (root / 'pragmas.h').write_bytes(adapted)
            provenance = dict(source_seed='seed', semantic_changes=[], intrinsic_changes=changes,
                intrinsics_adapter_sha256=qualification.rb.digest(Path(intrinsic.__file__)))
            with patch.object(qualification, 'source_inputs', return_value={name:seed/name for name in original}):
                qualification.staged_source_inputs(root, provenance)
                self.assertEqual((seed / 'pragmas.h').read_bytes(), original['pragmas.h'])
                for mutation in ('stage', 'recipe', 'adapter', 'directory'):
                    candidate = deepcopy(provenance)
                    if mutation == 'stage': (root / 'pragmas.h').write_bytes(adapted + b'changed')
                    elif mutation == 'recipe': candidate['intrinsic_changes'] = []
                    elif mutation == 'adapter': candidate['intrinsics_adapter_sha256'] = '0'*64
                    else: candidate['source_seed'] = '../elsewhere'
                    with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                        qualification.staged_source_inputs(root, candidate)
                    (root / 'pragmas.h').write_bytes(adapted)

    def test_old_macro_headers_cannot_be_used_for_a_new_line_map(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / 'engine.obj').write_bytes(b'object')
            (root / 'engine.c').write_bytes(b'engine')
            (root / 'pragmas.h').write_bytes(b'new macros')
            files = {n:sha256((root/n).read_bytes()).hexdigest() for n in ('engine.c','pragmas.h')}
            (root / 'inputs.json').write_text(json.dumps(dict(flags='/4r /d1',files=files)))
            report = dict(provenance={'input_files': dict(files, **{'pragmas.h':sha256(b'old macros').hexdigest()})})
            with patch.object(qualification, 'compare') as compare:
                with self.assertRaisesRegex(ValueError, 'inputs differ'):
                    audit.aux_line_map(report, root/'engine.obj', b'engine')
                compare.assert_not_called()
            report['provenance'].update(source_configuration='staged_profile', input_files=files,
                                        compilation_flags='/4r')
            with patch.object(qualification, 'compare') as compare:
                with self.assertRaisesRegex(ValueError, 'profiles differ'):
                    audit.aux_line_map(report, root/'engine.obj', b'engine')
                compare.assert_not_called()


if __name__ == '__main__':
    unittest.main()
