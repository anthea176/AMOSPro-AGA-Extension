#!/usr/bin/env python3
"""M21-P1a: source contract + read-only OS-mode model (NOT CPU/WinUAE)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/native/m21/M21_P1A_DPF_MODE_SCAN_MC68020.s"
DUALPF, HAM, EHB, FOREIGN = 0x2, 0x8, 0x1000, 0x80000000
AA = 0x10000
SCAN_LIMIT = 1024
CAPACITY_LIMIT = 64


@dataclass(frozen=True)
class DisplayRecord:
    modeid: int
    flags: int
    max_depth: int
    available: bool = True
    disp_bytes: int = 56
    dims_bytes: int = 88
    disp_tag: int = 0x80000000
    dims_tag: int = 0x80001000


def model_scan(records: list[DisplayRecord], capacity: int) -> tuple[list[tuple[int, int, int, int]], int, int]:
    """Independent contract model; not a 68k emulator or source execution."""
    if not 1 <= capacity <= CAPACITY_LIMIT:
        return [], 0, -1
    output: list[tuple[int, int, int, int]] = []
    visited = 0
    last = -1
    for rec in records:
        if visited == SCAN_LIMIT or rec.modeid == last:
            return output, visited, 2
        last = rec.modeid
        visited += 1
        if not (22 <= rec.disp_bytes <= 64 and rec.disp_tag == 0x80000000 and rec.available):
            continue
        if not (rec.flags & DUALPF) or rec.flags & (HAM | EHB | FOREIGN):
            continue
        if not (18 <= rec.dims_bytes <= 88 and rec.dims_tag == 0x80001000):
            continue
        if not 1 <= rec.max_depth <= 8:
            continue
        output.append((rec.modeid, rec.flags, rec.max_depth, 0))
        if len(output) == capacity:
            return output, visited, 1
    return output, visited, 0


class SourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.src = SOURCE.read_text(encoding="ascii")

    def test_native_target_and_no_public_token(self) -> None:
        s = self.src
        self.assertIn("; AGA_NATIVE_MIN_CPU: MC68020", s.splitlines()[0])
        self.assertIn("No AMOS A3 stack consumption", s)
        self.assertNotIn("AGO_PUBLIC_TOKEN", s)
        self.assertNotIn("; AGA_NATIVE_PURPOSE: AUDIT_ONLY", s)
        self.assertIn("M21_P1A_SCAN_MODES:", s)

    def test_verified_ndk_offsets_and_lvo(self) -> None:
        s = self.src
        for key, value in {
            "M21_P1A_LVO_NEXT": "-732",
            "M21_P1A_LVO_GETDATA": "-756",
            "M21_P1A_DTAG_DISP": "$80000000",
            "M21_P1A_DTAG_DIMS": "$80001000",
            "M21_P1A_FORBID_FLAGS": "$80001008",
            "M21_P1A_SCAN_LIMIT": "1024",
            "M21_P1A_MAX_RECORDS": "64",
            "M21_P1A_FRAME": "168",
            "M21_P1A_CAPACITY": "152",
        }.items():
            self.assertRegex(s, rf"(?m)^\s*{key}\s+equ\s+{re.escape(value)}\s*$")
        self.assertIn("move.l M21_P1A_INFO+18(a2),d7", s)
        self.assertIn("move.w M21_P1A_DIMS+16(a2),d4", s)
        self.assertIn("tst.w M21_P1A_INFO+16(a2)", s)

    def test_no_os_display_mutation_or_unbounded_output(self) -> None:
        s = self.src
        calls = [call.strip() for call in re.findall(r"(?m)^\s*jsr\s+([^;\n]+)", s)]
        self.assertEqual(calls, ["M21_P1A_LVO_NEXT(a6)"] + ["M21_P1A_LVO_GETDATA(a6)"] * 2)
        self.assertIn("cmp.l M21_P1A_CAPACITY(a2),d6", s)
        self.assertIn("cmpi.l #M21_P1A_SCAN_LIMIT,d3", s)
        self.assertIn("move.l d5,(a3)+", s)
        self.assertIn("M21_P1A_FRAME        equ 168", s)
        self.assertEqual(s.count("movem.l (sp)+,d3-d7/a0-a5"), 2)
        self.assertEqual(s.count("rts\n"), 2)


class ScanModel(unittest.TestCase):
    def test_legacy_and_aga_modes_both_retained(self) -> None:
        records = [
            DisplayRecord(0x00000400, DUALPF, 6),
            DisplayRecord(0x00021400, DUALPF | AA, 8),
            DisplayRecord(0x00021000, AA, 8),
        ]
        got, count, status = model_scan(records, 8)
        self.assertEqual(got, [(0x400, DUALPF, 6, 0), (0x21400, DUALPF | AA, 8, 0)])
        self.assertEqual((count, status), (3, 0))

    def test_all_rejections(self) -> None:
        recs = [DisplayRecord(i, f, d, a, db, ds, dh, vh) for i, f, d, a, db, ds, dh, vh in [
            (1, 0, 8, True, 56, 64, 0x80000000, 0x80001000),
            (2, DUALPF | HAM, 6, True, 56, 64, 0x80000000, 0x80001000),
            (3, DUALPF | EHB, 6, True, 56, 64, 0x80000000, 0x80001000),
            (4, DUALPF | FOREIGN, 8, True, 56, 64, 0x80000000, 0x80001000),
            (5, DUALPF, 8, False, 56, 64, 0x80000000, 0x80001000),
            (6, DUALPF, 0, True, 56, 64, 0x80000000, 0x80001000),
            (7, DUALPF, 9, True, 56, 64, 0x80000000, 0x80001000),
            (8, DUALPF, 8, True, 21, 64, 0x80000000, 0x80001000),
            (9, DUALPF, 8, True, 56, 17, 0x80000000, 0x80001000),
            (10, DUALPF, 8, True, 56, 64, 0xdeadbeef, 0x80001000),
            (11, DUALPF, 8, True, 56, 64, 0x80000000, 0xdeadbeef),
        ]]
        got, count, status = model_scan(recs, 16)
        self.assertEqual((got, count, status), ([], 11, 0))

    def test_capacity_and_bounds(self) -> None:
        recs = [DisplayRecord(i, DUALPF | AA, 8) for i in range(100)]
        self.assertEqual(model_scan(recs, 1)[1:], (1, 1))
        self.assertEqual(len(model_scan(recs, 64)[0]), 64)
        self.assertEqual(model_scan(recs, 0), ([], 0, -1))
        self.assertEqual(model_scan(recs, 65), ([], 0, -1))

    def test_repeat_and_scan_budget(self) -> None:
        self.assertEqual(model_scan([DisplayRecord(10, DUALPF, 6)] * 2, 4)[1:], (1, 2))
        many = [DisplayRecord(i, 0, 0) for i in range(1050)]
        self.assertEqual(model_scan(many, 16)[1:], (SCAN_LIMIT, 2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
