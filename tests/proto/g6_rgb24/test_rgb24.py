"""Host tests. Historical fields contain palette loads, no RGB24 raster proof."""
import unittest
from hashlib import sha256
from pathlib import Path
from struct import pack

from rgb24 import (Context, CEND, END, field, context, moves,
                   append_after_wait, verify_merge)

ROOT = Path(__file__).resolve().parents[3]
CTX = Context(0x0c40, 0x11)
WAIT = 0x4001fffe
TAIL = pack(">6H", 1, 20, 0, *CEND)


def binary(words):
    return pack(f">{len(words)}I", *words)


def group(ctx, pen, rgb):
    return [r << 16 | v for r,v in moves(ctx, pen, rgb)]


class RGB24(unittest.TestCase):
    def test_four_real_fields_and_synthetic_insertions(self):
        raw = (ROOT/"docs/evidence/M19_S3A3_P9D_COPPER.BIN").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),
                         "25a67d33924296c3a01522d3b0a9357d28be22e3841e946ea70fff375830bf38")
        for k,last in enumerate((567,563,563,567)):
            words = field(raw[4160*k+64:4160*(k+1)])
            self.assertEqual(len(words)-1,last)
            ctx = context(words,last)
            self.assertEqual(ctx,CTX)
            # Synthetic suffix only. Each field supplies its own register state.
            trial = list(words[:-1])+[0x9001fffe]+group(ctx,0,0x123456)+[END]
            self.assertEqual(verify_merge(binary(trial),last,0x9001fffe,ctx,0,0x123456),0x9001)

    def test_separate_low_nibbles(self):
        for rgb,high,low in ((0x123456,0x135,0x246),(0x1f3e5d,0x135,0xfed),
                             (0xfff,0x00f,0x0ff),(0,0,0),(0xffffff,4095,4095)):
            self.assertEqual(moves(CTX,0,rgb),((262,0xc40),(384,high),(262,0xe40),
                                               (384,low),(262,0xc40)))

    def test_all_indices_and_context_bits(self):
        for pen in range(256):
            # Put all simple Sprite pens outside the bank being tested.
            for saved in (0,0xffff,0x6241,0x1dff):
                ctx = Context(saved,0 if pen >= 16 else 0x11)
                a,b,c,d,e = moves(ctx,pen,0xabcdef)
                self.assertEqual((a[1] >> 13)*32+(b[0]-384)//2,pen)
                self.assertEqual((b,d),((384+2*(pen%32),0xace),(b[0],0xbdf)))
                self.assertEqual(a[1] & 0x1fff,saved & 0x1dff)
                self.assertEqual(c,(262,a[1]+512))
                self.assertEqual(e,(262,saved))

    def test_invalid_args_and_pointer_and_sprite_pens(self):
        for pen in (-1,256,17,18,19,21,22,23,25,26,27,29,30,31):
            with self.assertRaises(ValueError):
                moves(CTX,pen,0)
        for rgb in (-1,0x1000000):
            with self.assertRaises(ValueError):
                moves(CTX,0,rgb)
        with self.assertRaises(ValueError):
            moves(None,0,0)

    def test_capacity_and_cend(self):
        prefix = pack(">HHH",0,384,0)
        before = prefix*1016+TAIL
        result = append_after_wait(before,CTX,32,0x123456,256)
        self.assertEqual(len(result),1023*6)
        self.assertEqual(result[:-36],before[:-6])
        self.assertEqual(result[-36:],pack(">18H",0,262,0x2c40,0,384,0x135,
                                         0,262,0x2e40,0,384,0x246,0,262,0xc40,*CEND))
        for bad in (prefix+before,TAIL[:-1],TAIL[:-1]+b'X',prefix+TAIL[-6:]):
            original = bytes(bytearray(bad))
            with self.assertRaises(ValueError):
                append_after_wait(bad,CTX,0,0,256)
            self.assertEqual(original,bad)

    def test_lines(self):
        for y in (255,256,287,288):
            for height in (256,288):
                data = pack(">6H",1,y,0,*CEND)
                if y < height:
                    self.assertEqual(len(append_after_wait(data,CTX,0,0,height)),42)
                else:
                    with self.assertRaises(ValueError):
                        append_after_wait(data,CTX,0,0,height)

    def test_merge_and_rgb4_followup(self):
        prefix = [0x0106ffff,0x010c0011,0x01060c40,WAIT]
        batch = group(CTX,32,0x123456)
        suffix = [0x7c01fffe,0x01800f00,END]
        words = prefix+batch+suffix
        self.assertEqual(verify_merge(binary(words),3,WAIT,CTX,32,0x123456),0x4001)
        self.assertEqual(context(field(binary(words)),10),CTX)
        with self.assertRaises(ValueError):
            verify_merge(binary(words),3,0x4101fffe,CTX,32,0x123456)
        for i in range(5):
            for change in ([],[batch[i]^1],[0x01060c42,batch[i]],[WAIT,batch[i]]):
                bad = prefix+batch[:i]+change+batch[i+1:]+suffix
                with self.assertRaises(ValueError):
                    verify_merge(binary(bad),3,WAIT,CTX,32,0x123456)

    def test_ambiguous_path_and_rebuild(self):
        for first in (0x00880000,0x008a0000,0x2201ffff,0x2201ff00,
                      0x01060c41,0x010c0022,END):
            bad = [0x01060c40,0x010c0011,first,WAIT]+group(CTX,0,1)+[END]
            with self.assertRaises(ValueError):
                verify_merge(binary(bad),3,WAIT,CTX,0,1)
        for data in (b'',b'X',binary([WAIT]),bytes(8193*4)):
            with self.assertRaises(ValueError):
                field(data)
        with self.assertRaises(ValueError):
            context(field(binary([WAIT,END])),0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
