#!/usr/bin/env python3
"""Host-only S2j independent screen-pixel checks."""
import random
import unittest
from itertools import product
from m19_s2j_geometry import (
    MIN, MAX, SCREEN, EMPTY, limit, effective, geometry, plane,
)


class GeometryTests(unittest.TestCase):
    def test_limits(self):
        self.assertIsNone(limit(0, 0, 0, 0))
        self.assertEqual(limit(-5, -6, 10, 10), (0, 0, 5, 4))
        self.assertEqual(limit(320, 0, 1, 1), EMPTY)
        self.assertEqual(effective((1, 2, 100, 110), (50, 60, 120, 130)),
                         (50, 60, 100, 110))
        self.assertEqual(effective(None, EMPTY), EMPTY)
        for args in ((MAX, 0, 1, 1), (0, MAX, 1, 1), (0, 0, 0, 1),
                     (1, 1, 0, 0), (0, 0, -1, 1), (True, 0, 1, 1)):
            with self.assertRaises(ValueError):
                limit(*args)

    def test_anchor_and_extremes(self):
        for w, h, hx, hy, mode in product(
                (16, 32, 64), (1, 16, 256), (-32768, 0, 32767),
                (-32768, 0, 32767), range(4)):
            ax = 25 + (w - 1 - hx if mode & 1 else hx)
            ay = 0 + (h - 1 - hy if mode & 2 else hy)
            g = geometry(ax, ay, hx, hy, w, h, mode)
            self.assertEqual(g.words, (25, 0, 0, 0, 0, 0, w, h))
            self.assertEqual(g.status, 1)
        for args in ((MIN, 0, 1, 0, 16, 1, 0),
                     (MAX, 0, -1, 0, 16, 1, 0),
                     (MIN, 0, -32768, 0, 64, 1, 1),
                     (0, MIN, 0, -32768, 16, 256, 2)):
            with self.assertRaises(ValueError):
                geometry(*args)

    def test_pixels_against_absolute_screen(self):
        rng = random.Random(0x52A)
        count = 0
        for w, h, mode in product((16, 32, 64), (1, 7, 16), range(4)):
            raw = rng.randbytes(w // 8 * h)
            for ox, oy in ((-w, 2), (1-w, 2), (-3, -2), (0, 0),
                           (25, 30), (319, 255), (320-w+1, 256-h+1),
                           (320, 256)):
                hx, hy = -3, 4
                ax = ox + (w-1-hx if mode & 1 else hx)
                ay = oy + (h-1-hy if mode & 2 else hy)
                for clip in (SCREEN, (2, 3, 315, 250), (26, 31, 40, 38), EMPTY):
                    g = geometry(ax, ay, hx, hy, w, h, mode, clip)
                    out = plane(raw, w, h, mode, g.dx, g.dy, g.clip)
                    # Forward source-to-screen mapping; independent of placement.
                    want = set()
                    stride = w//8
                    for sy, sx in product(range(h), range(w)):
                        if raw[sy*stride+sx//8] & (128 >> (sx%8)):
                            px = ox + (w-1-sx if mode & 1 else sx)
                            py = oy + (h-1-sy if mode & 2 else sy)
                            if (0 <= px < 320 and 0 <= py < 256 and
                                clip[0] <= px < clip[2] and clip[1] <= py < clip[3]):
                                want.add((px, py))
                    got = {(g.x+xx,g.y+yy) for yy,xx in product(range(h),range(w))
                           if out[yy*stride+xx//8] & (128 >> (xx%8))}
                    self.assertEqual(got, want)
                    self.assertEqual(len(out), len(raw))
                    count += 1
        self.assertEqual(count, 1152)

    def test_mask_and_refusals(self):
        raw = bytes.fromhex("ffff")
        self.assertEqual(plane(raw,16,1,0,0,0,(3,0,11,1)),bytes.fromhex("1fe0"))
        self.assertEqual(plane(raw,16,1,3,0,0,EMPTY),bytes(2))
        for args in ((raw,16,1,0,2,0,(0,0,16,1)),
                     (raw,16,1,0,0,0,(0,0,17,1)),
                     (raw,16,1,4,0,0,(0,0,16,1)),
                     (raw,16,1,0,16,0,EMPTY),
                     (raw+b"x",16,1,0,0,0,EMPTY)):
            with self.assertRaises(ValueError):
                plane(*args)


if __name__ == "__main__":
    unittest.main(verbosity=2)
