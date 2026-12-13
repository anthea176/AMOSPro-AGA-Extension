#!/usr/bin/env python3
"""G5 host-only AGBO axes: 1..32767 with legacy native MAX_SIDE unchanged.

Tests the Python model, not MC68020 execution, AMOS Runtime or Compiler.
Builds complete deterministic payloads and checks masks, alignment, limits
and exact read-back. Existing native emitters must keep importing MAX_SIDE.
"""
from __future__ import annotations

from dataclasses import replace
from struct import pack_into
import unittest

from m19_p0a_multi_bob_abk import (
    BobImage, ENTRY, HEADER, HOST_MAX_SIDE, MAX_BANK_BYTES, MAX_IMAGE_ID,
    MAX_PIXELS, MAX_SIDE, _build, _geometry, empty_bank, insert_blank_image,
    make_abk, make_mask, no_mask, pack_pixels, parse_abk, parse_payload,
    put_image,
)


class ExtendedAGBOHostAxes(unittest.TestCase):
    def test_constants_and_geometry_limits(self):
        self.assertEqual((MAX_SIDE, HOST_MAX_SIDE), (4096, 32767))
        self.assertEqual((MAX_IMAGE_ID, MAX_PIXELS, MAX_BANK_BYTES),
                         (4096, 4194304, 16777216))
        self.assertEqual(_geometry(4096, 1, 1), (512, 512))
        self.assertEqual(_geometry(4097, 1, 1), (514, 514))
        self.assertEqual(_geometry(32767, 1, 1), (4096, 4096))
        self.assertEqual(_geometry(1, 32767, 8), (2, 65534))
        self.assertEqual(_geometry(32767, 128, 1), (4096, 524288))
        for width, height in ((0, 1), (1, 0), (32768, 1), (1, 32768),
                              (32767, 129), (32768, 32768)):
            with self.subTest(width=width, height=height):
                with self.assertRaises(ValueError):
                    _geometry(width, height, 1)
        for depth in (0, 9):
            with self.assertRaises(ValueError):
                _geometry(4097, 1, depth)

    def test_wide_pixel_pack_mask_abk_roundtrip(self):
        for depth in (1, 4, 8):
            for width in (4096, 4097, 32767):
                with self.subTest(depth=depth, width=width):
                    pixels = bytes((x % (1 << depth)) for x in range(width))
                    visible = bytes((x & 1) for x in range(width))
                    image = pack_pixels(4096, width, 1, depth, pixels,
                                        visibility=visible)
                    self.assertEqual(image.stride, 2 * ((width + 15)//16))
                    payload = _build((image,), 7)
                    loaded = parse_payload(payload).image(4096)
                    for x in (0, 1, width//2, 4095, width-1):
                        self.assertEqual(loaded.colour(x, 0), pixels[x])
                        self.assertEqual(loaded.visible(x, 0), bool(visible[x]))
                    number, flags, saved = parse_abk(make_abk(10, payload))
                    self.assertEqual((number, flags), (10, 1))
                    self.assertEqual(saved.raw, payload)

    def test_tall_pixel_pack_and_mask_roundtrip(self):
        for depth in (1, 4, 8):
            height = 32767
            pixels = bytes((y % (1 << depth)) for y in range(height))
            payload = put_image(empty_bank(), 1, 1, height, depth, pixels)
            image = parse_payload(payload).image(1)
            self.assertEqual((image.width, image.height, image.stride),
                             (1, height, 2))
            for y in (0, 1, 4096, 16383, 32766):
                self.assertEqual(image.colour(0, y), pixels[y])
            masked = make_mask(payload, 1, 0)
            changed = parse_payload(masked).image(1)
            self.assertEqual(changed.visible(0, 0), False)
            self.assertEqual(changed.visible(0, 1), True)
            self.assertEqual(changed.visible(0, 32766),
                             bool(pixels[32766] != 0))
            self.assertEqual(parse_payload(no_mask(masked, 1)).image(1).mask,
                             None)
            self.assertEqual(parse_payload(payload).image(1), image)

    def test_blank_image_and_padding_at_high_width(self):
        payload = insert_blank_image(empty_bank(), 4096, 32767, 1, 8)
        image = parse_payload(payload).image(4096)
        self.assertEqual((image.width, image.stride, len(image.mask)),
                         (32767, 4096, 4096))
        self.assertEqual(image.mask, bytes(4096))
        self.assertEqual(image.planes, bytes(4096 * 8))
        altered = bytearray(image.planes)
        altered[4095] = 1  # bit outside 32767 width must remain clear
        with self.assertRaises(ValueError):
            _build((replace(image, planes=bytes(altered)),), 2)
        payload = put_image(empty_bank(), 1, 4097, 1, 8,
                            bytes(4097), visibility=bytes(4097))
        self.assertEqual(parse_payload(payload).image(1).stride, 514)

    def test_area_cap_and_transactional_invalid_inputs(self):
        near = BobImage(1, 32767, 128, 1, 4096, bytes(4096*128))
        payload = _build((near,), 2)
        self.assertEqual(len(payload), HEADER.size + ENTRY.size + 4096*128)
        self.assertEqual(parse_payload(payload).image(1), near)
        # 4096x1024 = exactly 4,194,304 pixels, unchanged.
        exact = BobImage(1, 4096, 1024, 1, 512, bytes(512*1024))
        self.assertEqual(parse_payload(_build((exact,), 2)).image(1), exact)
        with self.assertRaises(ValueError):
            _build((replace(near, height=129, planes=bytes(4096*129)),), 2)
        original = put_image(empty_bank(), 3, 1, 1, 1, b"\x01")
        for width, height in ((32768, 1), (1, 32768),
                              (32767, 129)):
            with self.subTest(width=width, height=height):
                with self.assertRaises(ValueError):
                    put_image(original, 4, width, height, 1, b"")
                self.assertEqual(parse_payload(original).image(3).colour(0,0),1)

    def test_excessive_bank_and_bad_ids_still_refused(self):
        large = BobImage(1, 32767, 128, 8, 4096, bytes(4096*128*8))
        # This is within 16MiB; four large images exceed the budget.
        single = _build((large,), 1)
        self.assertEqual(len(single), 32+40+4194304)
        self.assertEqual(parse_payload(single).image(1), large)
        four = tuple(replace(large, image_id=i) for i in range(1, 5))
        with self.assertRaises(ValueError):
            _build(four, 2)
        for ident in (0, 4097):
            with self.assertRaises(ValueError):
                _build((replace(large, image_id=ident),), 2)
        self.assertEqual(parse_payload(single).image(1).width, 32767)


if __name__ == "__main__":
    result = unittest.main(verbosity=2, exit=False).result
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("G5_AGBO_HOST_EXTENDED_AXES_PASS",
          result.testsRun, "host unit scenarios;",
          "legacy native MAX_SIDE=4096 unchanged;",
          "no AMOS/Compiler/hardware qualification", flush=True)
