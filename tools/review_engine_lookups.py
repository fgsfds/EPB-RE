"""Bounded review of the exact Build square-root lookup initializer.

"Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman.
Ken Silverman's official site: http://www.advsys.net/ken
See tools/data/BUILDLIC.TXT. This review/transcription modifies the original
presentation and retains its attribution; it is not original engine source.

Research only: this proves the pinned local initialization/range model, not
whole-engine semantics, production registration, or all caller ordering.
"""
import argparse
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path
import re
import struct

import qualify_shared_engine as qualification
from omf_sections import read_object

MASK = (1 << 32) - 1
ROOT_OFFSET = 0x8c08
ROOT_CODE = bytes.fromhex('b800000040bb0000002039c17c0529c18d049829d8d1e8c1eb0275ee39c183d8ffd1e8')
BODY_HASHES = {
    'initksqrt': '50286db1be8dafc420e08ea87afa4229e7b0cb5a8d9cecda87d021f354da599e',
    'loadtables': 'c80c06922f13f0b08de3ec977e71b8aaa8467fc219ebcea5c206ff269dde80e1',
}


def signed(word):
    return word if word < (1 << 31) else word - (1 << 32)


def native_root(word):
    """Transcribe the byte-pinned MOV/CMP/JL/SUB/LEA/SHR/SBB fragment.

    JL consumes signed comparison; final SBB consumes unsigned CMP carry.
    No general CPU emulation or unbounded square-root correctness is claimed.
    """
    if not 0 <= word <= MASK:
        raise ValueError('Expected a native unsigned32 input word')
    eax, ebx, ecx = 0x40000000, 0x20000000, word
    steps = 0
    while True:
        if signed(ecx) >= signed(eax):
            ecx = (ecx - eax) & MASK
            eax = (eax + 4 * ebx) & MASK
        eax = ((eax - ebx) & MASK) >> 1
        ebx >>= 2
        steps += 1
        if ebx == 0:
            break
    carry = int(ecx < eax)
    eax = (eax + 1 - carry) & MASK  # SBB EAX,-1
    return eax >> 1, steps


def prove_intervals(shifts):
    """Cover every unsigned32 input by monotone constant-shift intervals."""
    if len(shifts) != 4352:
        raise ValueError('Expected all 4352 initialized shift-table entries')
    covered = 0
    for high in (False, True):
        indexes = range(1, 256) if high else range(4096)
        width = 24 if high else 12
        for index in indexes:
            entry = shifts[index + (4096 if high else 0)]
            first, last = entry & 255, entry >> 8
            lower, upper = index << width, ((index + 1) << width) - 1
            if not (0 <= first <= 20 and 0 <= last <= 10):
                raise ValueError('Invalid native shift count')
            if not (0 <= (lower >> first) <= (upper >> first) <= 4095):
                raise ValueError('Square-root table index can escape its extent')
            covered += upper - lower + 1
    if covered != 1 << 32:
        raise ValueError('Intervals do not cover every native input word')
    return dict(intervals=4096 + 255, covered_input_words=covered,
                sqrtable_index_min=0, sqrtable_index_max=4095,
                first_shift_max=20, final_shift_max=10,
                full_eax_after_first_shift_max=4095,
                result_word_max=65535)


def model():
    roots, shifts = [], [None] * 4352
    j, k = 1, 0
    for i in range(4096):
        if i >= j:
            j <<= 2
            k += 1
        expected_k = (i.bit_length() + 1) // 2
        if k != expected_k or j != 1 << (2 * k):
            raise ValueError('Loop counters disagree with independent log4 bounds')
        numerator = (i << 18) + 131072
        root, steps = native_root(numerator)
        if root != isqrt(numerator) or steps != 15:
            raise ValueError('Native root disagrees with independent integer oracle')
        if not (0 <= root <= 32765 and root * 2 <= 65535):
            raise ValueError('Root/result shift escapes the initialized 16-bit extent')
        roots.append(root * 2)
        if not (0 <= k <= 6 and 0 <= 10 - k <= 10):
            raise ValueError('Low table expression has an invalid signed shift')
        shifts[i] = (k << 1) + ((10 - k) << 8)
        if i < 256:
            if not (0 <= k <= 4 and 0 <= 10 - (k + 6) <= 4):
                raise ValueError('High table expression has an invalid signed shift')
            shifts[i + 4096] = ((k + 6) << 1) + ((10 - (k + 6)) << 8)
    if any(v is None or not 0 <= v <= 65535 for v in shifts):
        raise ValueError('Shift table has an unwritten or invalid entry')
    return dict(root_inputs=4096, native_iterations_per_input=15,
                root_result_max=max(roots) // 2, root_table_word_max=max(roots),
                input_min=131072, input_max=(4095 << 18) + 131072,
                signed_counter_bounds=dict(i_max=4096, j_max=j, k_max=k),
                root_table_sha256=sha256(struct.pack('<4096H', *roots)).hexdigest(),
                shift_table_sha256=sha256(struct.pack('<4352H', *shifts)).hexdigest(),
                interval_proof=prove_intervals(shifts))


def review(build):
    build = build.resolve()
    manifest_bytes = (build / 'inputs.json').read_bytes()
    manifest = json.loads(manifest_bytes)
    for name, expected in manifest['files'].items():
        path = (build / name).resolve()
        if not path.is_relative_to(build) or sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Changed or escaping research input: ' + name)
    qualification.staged_source_inputs(build, manifest)
    qualification.verify_word_model(build)
    source = (build / 'engine.c').read_bytes()
    for name, expected in BODY_HASHES.items():
        match = re.search(rb'(?m)^' + name.encode() + rb'\([^;{}]*?\)\n\{', source)
        if match is None:
            raise ValueError('Missing reviewed initializer: ' + name)
        end = source.find(b'\n}\n', match.start())
        if end < 0 or sha256(source[match.start():end + 3]).hexdigest() != expected:
            raise ValueError('Changed reviewed initializer: ' + name)
    obj = (build / 'engine.obj').read_bytes()
    sections, _ = read_object(obj)
    if bytes(sections[1]['data'])[ROOT_OFFSET:ROOT_OFFSET + len(ROOT_CODE)] != ROOT_CODE:
        raise ValueError('Changed native root primitive')
    complete = qualification.compare(build / 'engine.obj')
    _, all_definitions = read_object(obj, include_locals=True)
    native = qualification.INPUTS / 'omf/engine.c-2d2fe0814835.obj'
    _, native_definitions = read_object(native.read_bytes(), include_locals=True)
    if all_definitions != native_definitions:
        raise ValueError('Private/global definition inventory differs')
    return dict(scope='Pinned local initializer and lookup bounds only',
                production_replacement=False, c_coverage_credit=0,
                inputs_sha256=sha256(manifest_bytes).hexdigest(),
                compiled_object_sha256=sha256(obj).hexdigest(),
                reviewer_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                source_body_sha256=BODY_HASHES, primitive_offset=ROOT_OFFSET,
                primitive_hex=ROOT_CODE.hex(), primitive_bytes=len(ROOT_CODE),
                matching_global_and_private_definitions=len(all_definitions),
                root_model=model(), whole_object_comparison=complete,
                initialization_order='Pinned loadtables calls initksqrt before opening tables.dat when tablesloaded==0, then publishes tablesloaded=1. Missing/short files do not bypass root/shift initialization.',
                limitations=['API/caller ordering before loadtables remains an integration gate.',
                             'The 35-byte root primitive remains authored assembly.',
                             'The model checks exactly the 4096 initializer inputs, not every possible msqrtasm caller.',
                             'Expected table hashes describe initialized values, not stored BSS image bytes.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = review(args.build)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result['root_model'], indent=2))


if __name__ == '__main__':
    main()
