#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Inspect M21-P1d VASM HUNK executables, not a WinUAE runtime test.

Machine-code source is the project MC68020 scanner plus two optional
standalone display helpers; no AP20/Lib/AMOS entry or deployment.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import unittest

SRC = Path(__file__).resolve().parents[1] / "src/native/m21/M21_P1D_OS_CLI_MC68020.s"


def inspect(scan: bytes, view: bytes) -> dict:
    src = SRC.read_text(encoding="ascii")
    assert src.startswith("; AGA_NATIVE_MIN_CPU: MC68020\n")
    assert 'include "src/native/m21/M21_P1A_DPF_MODE_SCAN_MC68020.s"' in src
    assert 'include "src/native/m21/M21_P1B_DPF_PREPARE_MC68020.s"' in src
    assert 'include "src/native/m21/M21_P1C_DPF_ATTACH_MC68020.s"' in src
    assert "ifd M21_VISUAL" in src and "m21d_uncertain:" in src
    assert b"PREPARE" not in scan, "Read-only binary cannot include screen prep"
    assert b"PREPARE" in view, "Visual binary must include screen prep"
    assert b"ATTACH" in view and b"DETACH" in view and b"CLOSE" in view
    assert b"NO LEGACY $00000400 MODE" in view
    assert b"PALETTE SKIP" in view and b"PALETTE SKIP" not in scan
    assert "cmpi.w #10,2(a2)" in src  # do not address pen9 beyond ColorMap.Count
    assert b"UNSAFE RETIRE" in view and b"UNSAFE RETIRE" not in scan
    assert b"M21-P1d AmigaOS CLI native 68020" in scan
    assert b"M21-P1d AmigaOS CLI native 68020" in view
    for name, blob in (("M21SCAN", scan), ("M21VIEW", view)):
        assert len(blob) > 400, (name,len(blob))
        assert len(blob) < 65536, (name,len(blob))
        assert unpack_from(">I", blob)[0] == 0x3F3, "Missing HUNK_HEADER"
        assert blob.count(b"\x00\x00\x03\xF2") >= 1, "Missing HUNK_END"
    assert len(view) > len(scan) + 1000
    return {"M21SCAN": (len(scan), sha256(scan).hexdigest()),
            "M21VIEW": (len(view), sha256(view).hexdigest())}


class FormatTests(unittest.TestCase):
    def test_exact_test_fixtures(self):
        # This is not a fake native build; source rules are tested separately.
        # The real HUNK format and code checks run on the VASM outputs below.
        self.assertIn("M21_P1D_OS_CLI_MC68020.s", str(SRC))
        self.assertTrue(SRC.read_text(encoding="ascii").startswith("; AGA_NATIVE_MIN_CPU: MC68020"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scan", type=Path, required=True)
    parser.add_argument("--view", type=Path, required=True)
    options = parser.parse_args()
    tests = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(FormatTests)
    )
    if not tests.wasSuccessful():
        raise SystemExit(1)
    receipt = inspect(options.scan.read_bytes(), options.view.read_bytes())
    for name,(size,sha) in receipt.items():
        print(f"M21_P1D_HUNK_FORMAT_PASS {name} bytes={size} sha256={sha}",flush=True)
    print("M21_P1D_HUNK_BUILD_PASS_NOT_WINUAE",flush=True)


if __name__ == "__main__":
    main()
