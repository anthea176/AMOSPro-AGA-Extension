#!/usr/bin/env python3
"""S2i host oracle tests only; native transaction and DMA are separate gates."""
import unittest
from struct import pack_into
from m19_s1_agsp_bank import (
    empty_bank, parse_payload, make_abk, parse_abk, set_hotspot,
)
from m19_s2i_agsp_edit import delete_range, insert_blank, palette_rgb
from test_m19_s1_agsp_bank import simple_screen, capture

class S2iHost(unittest.TestCase):
    def setUp(self):
        screen, cmap = simple_screen()
        self.first = capture(screen, cmap, image_id=3)
        self.bank = capture(screen, cmap, image_id=7, payload=self.first)
        self.bank = set_hotspot(self.bank, 7, -5, 12)

    def test_insert_all_geometries(self):
        for w in (16, 32, 64):
            for h in (1, 256):
                for depth in (2, 4):
                    with self.subTest(w=w, h=h, depth=depth):
                        raw = insert_blank(empty_bank(), 4096, w, h, depth,
                                           registry_present=False)
                        b = parse_payload(raw)
                        i = b.image(4096)
                        self.assertEqual(b.generation, 2)
                        self.assertEqual((i.width, i.height, i.depth), (w,h,depth))
                        self.assertEqual(i.planes, bytes(w//8*h*depth))
                        self.assertEqual(i.palette, bytes(48))
                        self.assertEqual((i.hotspot_x,i.hotspot_y,i.opaque_count), (0,0,0))

    def test_sparse_insertion_and_survivors(self):
        before = parse_payload(self.bank)
        after = parse_payload(insert_blank(self.bank, 5, 32, 7, 2, registry_present=False))
        self.assertEqual([i.image_id for i in after.images], [3,5,7])
        self.assertEqual(after.generation, before.generation + 1)
        self.assertEqual(after.image(3), before.image(3))
        self.assertEqual(after.image(7), before.image(7))

    def test_inclusive_delete_sparse_range(self):
        before = parse_payload(self.bank)
        raw = insert_blank(self.bank, 5, 16, 1, 2, registry_present=False)
        after = parse_payload(delete_range(raw, 3, 5, registry_present=False))
        self.assertEqual(after.images, (before.image(7),))
        self.assertEqual(after.generation, before.generation + 2)

    def test_delete_last_and_reinsert(self):
        b = delete_range(self.bank, 1, 4096, registry_present=False)
        self.assertEqual(len(b), 32)
        self.assertEqual(parse_payload(b).images, ())
        a = parse_payload(insert_blank(b, 3, 16, 1, 2, registry_present=False))
        self.assertEqual(a.image(3).image_id, 3)
        self.assertEqual(a.generation, parse_payload(self.bank).generation + 2)

    def test_duplicate_refusal(self):
        with self.assertRaises(ValueError):
            insert_blank(self.bank, 3, 16, 1, 2, registry_present=False)

    def test_empty_range_refusal(self):
        for start, end in ((4,6),(8,4096),(7,3),(0,3),(3,4097)):
            with self.subTest(start=start,end=end), self.assertRaises(ValueError):
                delete_range(self.bank, start, end, registry_present=False)

    def test_registry_guard(self):
        for guard in (True, None, 0, 1):
            with self.subTest(guard=guard):
                with self.assertRaises(ValueError):
                    insert_blank(self.bank, 5, 16, 1, 2, registry_present=guard)
                with self.assertRaises(ValueError):
                    delete_range(self.bank, 3, 7, registry_present=guard)

    def test_geometry_and_id_refusals(self):
        for args in ((0,16,1,2),(4097,16,1,2),(5,8,1,2),
                     (5,16,0,2),(5,16,257,2),(5,16,1,3),(True,16,1,2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                insert_blank(self.bank,*args,registry_present=False)

    def test_generation_saturation(self):
        raw = bytearray(self.bank)
        pack_into(">I", raw, 24, 0xffffffff)
        frozen = bytes(raw)
        with self.assertRaises(ValueError):
            insert_blank(frozen, 5, 16, 1, 2, registry_present=False)
        with self.assertRaises(ValueError):
            delete_range(frozen, 3, 7, registry_present=False)
        self.assertEqual(palette_rgb(frozen, 3, 1), 0xff5038)

    def test_palette_exact_and_padding(self):
        self.assertEqual(palette_rgb(self.bank,3,1),0xff5038)
        self.assertEqual(palette_rgb(self.bank,3,2),0xedc642)
        self.assertEqual(palette_rgb(self.bank,3,3),0x3dc7b6)
        self.assertEqual(palette_rgb(self.bank,3,0),0)
        self.assertEqual(palette_rgb(self.bank,3,15),0)
        with self.assertRaises(KeyError):
            palette_rgb(self.bank,4,1)
        for bad in (-1,16,True):
            with self.assertRaises(ValueError):
                palette_rgb(self.bank,3,bad)

    def test_corruption_refusal(self):
        for payload in (self.bank[:-1], b"BAD!" + self.bank[4:]):
            with self.assertRaises(ValueError):
                insert_blank(payload,5,16,1,2,registry_present=False)
            with self.assertRaises(ValueError):
                delete_range(payload,3,7,registry_present=False)
            with self.assertRaises(ValueError):
                palette_rgb(payload,3,1)

    def test_abk_host_roundtrip(self):
        raw = insert_blank(self.bank, 5, 64, 4, 4, registry_present=False)
        raw = delete_range(raw, 3, 3, registry_present=False)
        for chip in (False, True):
            n, flags, b = parse_abk(make_abk(29, raw, chip_preferred=chip))
            self.assertEqual(n,29)
            self.assertEqual(flags,3 if chip else 1)
            self.assertEqual(b.raw,raw)

if __name__ == "__main__":
    unittest.main(verbosity=2)
