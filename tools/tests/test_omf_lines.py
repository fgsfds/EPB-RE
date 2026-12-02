"""Native LINNUM validation; metadata must never become byte provenance."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omf_lines import read_line_records
from omf_fixups import METAWARE_386


def record(kind, data):
    raw = bytes([kind]) + (len(data) + 1).to_bytes(2, 'little') + data
    return raw + bytes([-sum(raw) & 255])


def module(lines, *, kind=0x95, segments=1, prefix=b''):
    return b''.join([prefix, record(0x80, b'\x06unit.c'),
        record(0x96, b'\x05_TEXT\x04CODE'),
        *[record(0x99, b'\x69\x10\0\0\0\x01\x02\0') for _ in range(segments)],
        record(kind, lines), record(0x8a, b'\0')])


class NativeLineTests(unittest.TestCase):
    def test_16_and_32_bit_offsets_and_duplicate_metadata_are_preserved(self):
        for kind, width in ((0x94, 2), (0x95, 4)):
            data = b'\0\x01' + (7).to_bytes(2, 'little') + (2).to_bytes(width, 'little')
            data += (8).to_bytes(2, 'little') + (2).to_bytes(width, 'little')
            report = read_line_records(module(data, kind=kind))
            self.assertEqual(report['modules'], ['unit.c'])
            self.assertEqual([(r['line'], r['offset']) for r in report['records']], [(7, 2), (8, 2)])
            self.assertTrue(report['limitations'])

    def test_wide_segment_index_is_decoded_as_an_index(self):
        data = b'\0\x80\x81\x07\0\x02\0\0\0'
        report = read_line_records(module(data, segments=129))
        self.assertEqual(report['records'][0]['segment'], 129)

    def test_bad_pairs_segments_groups_and_extents_are_rejected(self):
        for data in (b'\0\x01\x07', b'\0\x02\x07\0\x02\0\0\0',
                     b'\x01\x01\x07\0\x02\0\0\0',
                     b'\0\x01\x07\0\x11\0\0\0'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                read_line_records(module(data))

    def test_record_corruption_and_unsupported_source_metadata_fail_closed(self):
        good = module(b'\0\x01\x07\0\x02\0\0\0')
        damaged = bytearray(good)
        damaged[-1] ^= 1
        for blob in (good[:-1], bytes(damaged), good[len(record(0x80, b'\x06unit.c')):],
                     module(b'', prefix=record(0x80, b'\x07other.c')),
                     module(b'', prefix=record(0x82, b'\0')),
                     module(b'', prefix=record(0xc5, b'\0')),
                     module(b'', prefix=record(0x88, METAWARE_386))):
            with self.subTest(blob=blob[:20]), self.assertRaises(ValueError):
                read_line_records(blob)


if __name__ == '__main__':
    unittest.main()
