#!/usr/bin/env python3
"""Synthetic, redistributable fixtures for the AmIc host converter."""
import struct
import unittest

from amos_icon_convert import (
    parse_icons, convert_image, convert_atlas, convert_palette, metadata,
)
from m16_agapic import parse_abk, unpack_image


def fixture(entries, palette=None):
    raw = bytearray(b"AmIc" + struct.pack(">H", len(entries)))
    for w, h, depth, hx, hy, values in entries:
        raw += struct.pack(">HHHhh", w // 16, h, depth, hx, hy)
        # Independent reference encoder using a word per 16 pixels.
        for plane in range(depth):
            for y in range(h):
                for x in range(0, w, 16):
                    word = sum(((values[y*w+x+v] >> plane) & 1) << (15-v)
                               for v in range(16))
                    raw += struct.pack(">H", word)
    raw += struct.pack(">32H", *(palette if palette is not None else range(32)))
    return bytes(raw)


def image(binary):
    # The native DATA flag is required; clear it only for the legacy codec.
    length = struct.unpack_from(">I", binary, 8)[0]
    assert length & 0x80000000
    assert (length & 0x7FFFFFFF) == len(binary) - 12
    raw = binary[:8] + struct.pack(">I", length & 0x7FFFFFFF) + binary[12:]
    n, flags, pic = parse_abk(raw)
    return n, flags, pic, unpack_image(pic)


class ConverterTests(unittest.TestCase):
    def setUp(self):
        self.pixels = bytes((x + 3*y) % 8 for y in range(3) for x in range(32))
        self.raw = fixture([(32, 3, 3, -2, 4, self.pixels),
                            (0, 0, 0, 0, 0, b"")])
        self.bank = parse_icons(self.raw)

    def test_geometry_planes_and_ids(self):
        self.assertEqual(self.bank.get(1).pixels(), self.pixels)
        self.assertEqual(metadata(self.bank)["icons"][0]["hotspot"], [-2, 4])
        self.assertTrue(self.bank.get(2).empty)

    def test_image_and_depth(self):
        for depth in (3, 4, 8):
            n, flags, pic, data = image(convert_image(self.bank, 1, 10, depth))
            self.assertEqual((n, flags, pic.width, pic.height, pic.depth),
                             (10, 1, 32, 3, depth))
            self.assertEqual(data, (self.pixels, None))

    def test_explicit_mask(self):
        _, _, _, data = image(convert_image(self.bank, 1, 10, transparent=3))
        self.assertEqual(data, (self.pixels, bytes(p != 3 for p in self.pixels)))

    def test_atlas_opaque_cells_and_holes(self):
        a = bytes([1,0,1,0,1] + [0]*11)*8
        b = bytes([0,1,0,1,0] + [0]*11)*8
        bank = parse_icons(fixture([(16,8,1,0,0,a), (0,0,0,0,0,b""),
                                    (16,8,1,0,0,b)]))
        _, _, pic, data = image(convert_atlas(bank,1,3,5,8,11,allow_empty=True))
        self.assertEqual((pic.width,pic.height,pic.depth),(15,8,1))
        self.assertEqual(data,(bytes([1,0,1,0,1]+[0]*5+[0,1,0,1,0])*8,None))
        with self.assertRaises(ValueError):
            convert_atlas(bank,1,3,5,8,11)
        with self.assertRaises(ValueError):
            convert_atlas(bank,1,3,4,8,11,allow_empty=True)
        with self.assertRaises(ValueError):
            convert_atlas(bank,1,3,5,7,11,allow_empty=True)

    def test_palette(self):
        bank = parse_icons(fixture([(0,0,0,0,0,b"")],
                                   [0xABC,0xF00,0x03F]+[0]*29))
        b = convert_palette(bank,12,3)
        self.assertEqual(struct.unpack_from(">4sHHI8s",b),
                         (b"AmBk",12,1,0x80000320,b"AGAPAL  "))
        self.assertEqual(struct.unpack_from(">6sHHHI",b,20),(b"AGAPAL",1,1,0,0))
        self.assertEqual(struct.unpack_from(">IHH",b,36),(24,3,0))
        self.assertEqual(b[44:53],bytes([170,187,204,255,0,0,0,51,255]))
        self.assertEqual(b[53:],bytes(759))

    def test_rejections(self):
        for data in (b"",self.raw[:-1],self.raw+b"\0",
                     b"AmSp"+self.raw[4:],
                     self.raw[:4]+b"\0\0"+self.raw[6:],
                     self.raw[:6]+b"\0\0"+self.raw[8:],
                     self.raw[:-2]+b"\xff\xff"):
            with self.subTest(data=data[:12]):
                with self.assertRaises(ValueError):
                    parse_icons(data)
        for args in ((2,10,None,None),(1,4,None,None),(1,10,2,None),
                     (1,10,None,8),(3,10,None,None)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    convert_image(self.bank,*args)
        with self.assertRaises(ValueError):
            convert_atlas(self.bank,1,1,32,3,10)
        with self.assertRaises(ValueError):
            convert_palette(self.bank,12,33)

    def test_deterministic(self):
        self.assertEqual(convert_image(self.bank,1,10),convert_image(self.bank,1,10))


if __name__ == "__main__":
    unittest.main()
