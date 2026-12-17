#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""M21-P1e 2+2, 3+3, 4+4 HUNK Gate A: reproducibility + models.

These checks DO NOT run AmigaOS/Chipset. E22/E33 are frozen byte witnesses
only. They predate the FULLPALETTE fix and should not be run.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import unittest

ROOT = Path(__file__).resolve().parents[1]
P1D = ROOT / "src/native/m21/M21_P1D_OS_CLI_MC68020.s"
P1E = ROOT / "src/native/m21/M21_P1E_VIDEOTEST_MC68020.s"
PLANES = ROOT / "src/native/m21/M21_P1E_PLANES_PALETTE_MC68020.s"

EXPECTED_P1D = {
    "scan": (1928, "e7e2a2e78a349119ced49fdca4f8a3de6216c54ba705c61609db78aee271398d"),
    "view": (5416, "cd9053d7d330cda26c9a2fbca84e4c91a8e76264f50064adde3dae09248be48e"),
}
# P1e 2+2 and 3+3 already passed the user's WinUAE open/close trial.
# Do not silently change their tested HUNK bytes while fixing 4+4.
EXPECTED_STABLE_P1E = {
    2: (7508, "dd371698b7298108aeb1864fde7bd647b1cd79713b91aec11a8b7eb7bf0edcbd"),
    3: (7508, "ae1c0822380b1ad8bab09a95c318cf6547f62022d5e7205ace06a889733c876d"),
}

PF1_PATTERNS = (0x55, 0x33, 0x0F, 0xFF)
PF2_PATTERNS = (0xF0, 0xCC, 0xAA, 0xFF)


def pixel(pats, depth, x, row):
    value = 0
    for plane in range(depth):
        b = pats[plane]
        if plane == 3 and row % 2:
            b ^= 0xFF
        if b & (0x80 >> (x & 7)):
            value |= 1 << plane
    return value


class Logic(unittest.TestCase):
    def test_patterns_cover_every_local_pen(self):
        for depth in (2, 3, 4):
            for pf, pats in enumerate((PF1_PATTERNS, PF2_PATTERNS)):
                with self.subTest(depth=depth, pf=pf):
                    values = {pixel(pats,depth,x,row)
                              for x in range(16) for row in (0,1)}
                    self.assertEqual(values,set(range(1 << depth)))
                    self.assertIn(0,values)  # transparent PF2 pen0 available

    def test_independent_stride_no_overflow(self):
        for depth in (2,3,4):
            for width,height,stride in ((320,200,40),(320,256,44),
                                        (352,224,44),(352,224,48),(352,256,64)):
                with self.subTest(depth=depth,width=width,height=height,stride=stride):
                    self.assertGreaterEqual(stride*8,width)
                    writes = [(row*stride+byte)
                              for row in range(200) for byte in range(40)]
                    self.assertEqual(len(writes),8000)
                    self.assertLess(max(writes),height*stride)
                    self.assertGreaterEqual(min(writes),0)

    def test_only_legacy_mode_exercised(self):
        source = P1D.read_text(encoding="ascii")
        helper = PLANES.read_text(encoding="ascii")
        wrapper = P1E.read_text(encoding="ascii")
        self.assertIn("cmpi.l #$00000400,(a2)",source)
        self.assertIn("cmpi.w #M21_E_DEPTH*2,8(a2)",source)
        self.assertIn("cmpi.w #M21_E_NEED,2(a3)",helper)
        self.assertIn("m21e_restore_palette:",helper)
        self.assertIn("m21e_verify_plane:",helper)
        self.assertIn("m21e_fill_all:",helper)
        self.assertIn("m21e_setup_palette:",helper)
        self.assertIn("m21e_load_palette:",helper)
        p1c=(ROOT/"src/native/m21/M21_P1C_DPF_ATTACH_MC68020.s").read_text()
        self.assertIn("move.l #4,M21C_STATE(a4)",p1c)
        self.assertIn("ifd M21_P1E_AGA44",p1c)
        self.assertIn("move.b 236(a6),d0",p1c)
        self.assertIn("M21_P1E_AGA44 equ 1",wrapper)
        self.assertIn("ifd M21E44",source)
        self.assertIn('include "src/native/m21/M21_P1D_OS_CLI_MC68020.s"',wrapper)
        self.assertIn('include "src/native/m21/M21_P1E_PLANES_PALETTE_MC68020.s"',source)
        for tag in ("$80000026","$80000027","$80000039","$8000002A",
                    "$8000002B","$80000038","$8000003A"):
            self.assertIn(tag,source)
        self.assertTrue(helper.startswith("; AGA_NATIVE_MIN_CPU: MC68020\n"))
        self.assertTrue(wrapper.startswith("; AGA_NATIVE_MIN_CPU: MC68020\n"))

    def test_visible_pen_ranges(self):
        for depth,base,count in ((2,8,12),(3,8,16),(4,16,32)):
            self.assertGreaterEqual(base,1<<depth)
            self.assertEqual(count,base+(1<<depth))
            self.assertLessEqual(count,256)


def check_binary(name: str, data: bytes, *, variant: int | None):
    assert data[:4] == b"\x00\x00\x03\xf3",name
    assert b"\x00\x00\x03\xf2" in data,name
    assert 400 < len(data) < 65536,(name,len(data))
    if variant is None:
        size,known_sha=EXPECTED_P1D[name]
        assert len(data)==size,(name,size,len(data))
        assert sha256(data).hexdigest()==known_sha,(name,sha256(data).hexdigest())
    else:
        expected=f"M21E{variant}{variant} legacy DPF".encode("ascii")
        assert expected in data,(name,expected)
        assert f"VISUAL 320x200 {variant}+{variant}".encode("ascii") in data, name
        assert b"PALETTE REFUSED" in data,name
        assert b"CM COUNT=$" in data,name
        assert b"UNSAFE RETIRE" in data,name
        assert b"M21-P1d AmigaOS CLI native 68020" in data,name
        if variant in EXPECTED_STABLE_P1E:
            stable_size,stable_sha=EXPECTED_STABLE_P1E[variant]
            assert (len(data),sha256(data).hexdigest()) == (stable_size,stable_sha), \
                "Previously tested 2+2/3+3 binary changed"
            assert b"AGA CHIPREV=$" not in data, "read-only AA probe belongs only to 4+4"
        else:
            assert variant==4
            assert b"R2 CM256" in data
            assert b"AGA CHIPREV=$" in data, "missing 4+4 hardware diagnostic"
            assert b"NEED ALICE+LISA=$0000000C" in data
    print(f"M21_P1E_HUNK_PASS {name} bytes={len(data)} sha256={sha256(data).hexdigest()}",
          flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scan",type=Path,required=True)
    parser.add_argument("--view",type=Path,required=True)
    for n in (22,33,44):
        parser.add_argument(f"--e{n}",type=Path,required=True)
    args=parser.parse_args()
    checks=unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Logic))
    if not checks.wasSuccessful():
        raise SystemExit(1)
    check_binary("scan",args.scan.read_bytes(),variant=None)
    check_binary("view",args.view.read_bytes(),variant=None)
    for n in (22,33,44):
        check_binary(f"M21E{n}",getattr(args,f"e{n}").read_bytes(),
                     variant=n//11)
    print("M21_P1E_SOURCE_MODEL_AND_HUNK_PASS_NO_REAL_AMIGAOS",flush=True)


if __name__=="__main__":
    main()
