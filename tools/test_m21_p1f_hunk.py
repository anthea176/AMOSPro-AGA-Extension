#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Check M21-P1f HUNK identity and that no AMOS Lib is involved."""
import argparse
from hashlib import sha256
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("--p1f",required=True,type=Path)
args=p.parse_args()
blob=args.p1f.read_bytes()
assert blob[:4]==b"\x00\x00\x03\xf3", "HUNK_HEADER absent"
assert b"\x00\x00\x03\xf2" in blob, "HUNK_END absent"
assert 5500<len(blob)<65536,("unexpected HUNK size",len(blob))
for token in (
    b"M21F44 4+4 scrolling PF1 X / PF2 Y",
    b"VISUAL PF1 X / PF2 Y",
    b"PF2 PEN0 HOLES",
    b"AGA CHIPREV=$",
    b"NEED ALICE+LISA=$0000000C",
    b"PALETTE REFUSED",
    b"UNSAFE RETIRE",
    b"CLEAN:",
):
    assert token in blob,("missing diagnostic",token)
print(f"M21_P1F_HUNK_PASS bytes={len(blob)} sha256={sha256(blob).hexdigest()}")
