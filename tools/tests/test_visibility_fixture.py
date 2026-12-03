"""Structural and geometric validity of the native capacity counterexample."""
import struct
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from probe_visibility_capacity import make_corridor


class VisibilityFixtureTests(unittest.TestCase):
    def test_corridor_has_closed_wall_rings_and_reciprocal_portals(self):
        for count in (1, 512, 513, 1024):
            sectors, walls = make_corridor(count)
            self.assertEqual((len(sectors), len(walls)), (count * 40, count * 4 * 32))
            self.assertLessEqual(count, 1024)
            self.assertLessEqual(count * 4, 8192)
            for sector in range(count):
                wallptr, wallnum, ceiling, floor, cstat, fstat = struct.unpack_from('<hhiiHH', sectors, sector * 40)
                self.assertEqual((wallptr, wallnum, ceiling, floor, cstat, fstat), (sector * 4, 4, -100, 100, 0, 0))
                for index in range(wallptr, wallptr + wallnum):
                    x, y, point2, nextwall, neighbor, _ = struct.unpack_from('<iihhhh', walls, index * 32)
                    self.assertTrue(wallptr <= point2 < wallptr + wallnum)
                    if neighbor >= 0:
                        self.assertTrue(0 <= neighbor < count)
                        xx, yy, _, reciprocal, backsector, _ = struct.unpack_from('<iihhhh', walls, nextwall * 32)
                        endx, endy = struct.unpack_from('<ii', walls, point2 * 32)
                        self.assertEqual((xx, yy, reciprocal, backsector), (endx, endy, index, sector))

    def test_513_sector_forward_portals_pass_native_parameter_filters(self):
        # Source(1,1), target(1025,1): all512 forward portals are strictly
        # inside the segment. Fixed-point quotient and intersection fit.
        sectors, walls = make_corridor(513)
        dx, denominator = 1024, 2048
        for sector in range(512):
            x, y = struct.unpack_from('<ii', walls, (sector * 4 + 1) * 32)
            top_wall = -dx * (y - 1)
            top_ray = 2 * (x - 1)
            self.assertTrue(0 <= top_wall < denominator)
            self.assertTrue(0 <= top_ray < denominator)
            fraction = (top_ray << 24) // denominator
            self.assertTrue(0 <= fraction < 1 << 24)
            self.assertEqual(1 + ((dx * fraction) >> 24), x)

    def test_fixture_rejects_counts_outside_the_original_sector_extent(self):
        for count in (0, -1, 1025):
            with self.subTest(count=count), self.assertRaises(ValueError):
                make_corridor(count)


if __name__ == '__main__':
    unittest.main()
