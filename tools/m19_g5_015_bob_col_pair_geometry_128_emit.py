#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE 128-Bob geometry formatter from the original P2a source.

Input to the appended private routine:
 D0/D1: distinct Bob IDs 1..128
 A0: trusted, already authenticated P0f/P0j 120-byte pair
 A1: trusted screen width/height (two signed positive LONGs)
 A3: two signed AGBO hotspot WORD pairs (8 bytes, verified by CALLER)
 A4: current screen-owned G5 129x16 global/local Limit table, or 0
     ONLY for the authenticated absence of current-screen configuration
 A6: trusted 80-byte writable destination for two P2a descriptors

The original 64-Bob source emitter is SHA-pinned and re-emitted with
only 128-ID capacity, AGBO unsigned-WORD dimensions, dynamic positive
screen dimensions, and signed-overflow guards. The historical emitter
and the 0.15 installed Lib remain unchanged. No token, allocations,
DMA or screen mutation. This routine is NOT safe as a public Col API:
the P0f/P0j output, original-bank hotspots, G5 Limit owner/epoch and
Flip Chip variants must be authenticated and bound by the caller.
It is intentionally not wired to the public token.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_limit_bob_128_emit import MAX_ID, RECT_BYTES, TABLE_BYTES
from m19_p2a_collision020_emit import DESCRIPTOR_BYTES

ENTRY = "g5_015_bob_col_pair_geometry_128_private_entry"
ROOT = Path(__file__).resolve().parents[1]
HISTORICAL_SHA256 = "210a4becb0b3e0ef11eabd0ae2233c1dcd6c8553085748e7a706048cd62eb530"
PAIR_BYTES = 120
OUTPUT_BYTES = 80
assert MAX_ID == 128 and TABLE_BYTES == 129 * RECT_BYTES == 2064
assert DESCRIPTOR_BYTES == 40


def _once(source: str, old: str, new: str, count: int = 1) -> str:
    if source.count(old) != count:
        raise ValueError(f"G5 Col historical geometry anchor drift: {old!r}")
    return source.replace(old, new, 1)


def source_verified_variant(*, long_hotspots: bool = False) -> bytes:
    path = ROOT / "tools" / "m19_p2a_pair_geometry020_emit.py"
    original = path.read_bytes()
    if sha256(original).hexdigest() != HISTORICAL_SHA256:
        raise ValueError("G5 Col original P2a geometry SOURCE SHA drift")
    src = original.decode("utf-8")
    src = _once(
        src, "from m19_p1d_limit_bob_emit import SLOT_BYTES, SLOTS",
        "from m19_g5_015_limit_bob_128_emit import RECT_BYTES as SLOT_BYTES\nSLOTS = 129")
    src = _once(src, "(40,28,30,16,65)", "(40,28,30,16,129)")
    src = _once(src, "c.imm('cmp',64,D(4))", "c.imm('cmp',128,D(4))")
    old_side = "c.imm('cmp',4096,D(4));B(2,'p2a_geo_reject')"
    if src.count(old_side) != 2:
        raise ValueError("G5 Col P2a original image/screen caps changed")
    src = _once(src, old_side,
                "c.imm('cmp',65535,D(4));B(2,'p2a_geo_reject')", 2)
    src = _once(src, old_side,
                "c.tst(D(4));B(15,'p2a_geo_reject') # signed positive actual screen size")
    src = _once(
        src, "c.alu('sub',D(4),5)\n            c.move(D(5),M(2,tmp+origin))",
        "c.alu('sub',D(4),5)\n            B(9,'p2a_geo_reject') # signed origin overflow\n            c.move(D(5),M(2,tmp+origin))")
    src = _once(
        src, "c.alu('add',M(0,wh),4)\n            c.move(D(4),M(2,tmp+slot))",
        "c.alu('add',M(0,wh),4)\n            B(9,'p2a_geo_reject') # signed exclusive-end overflow\n            c.move(D(4),M(2,tmp+slot))")
    # Null has one private meaning: no current-epoch configuration.
    src = _once(src, "for name in ('pair','screen','hot','limits','out'):",
                "for name in ('pair','screen','hot','out'):")
    src = _once(src, "    G('screen',A(1))\n    for pos,name",
                "    G('limits',D(4));c.imm('and',1,D(4));B(6,'p2a_geo_reject')\n    G('screen',A(1))\n    for pos,name")
    src = _once(src, "        for zone in ('global','local'):",
                "        G('limits',D(4));c.tst(D(4));B(7,f'{tag}_limits_done')\n        for zone in ('global','local'):")
    src = _once(src, "        # Canonical empty footprint",
                "        L(f'{tag}_limits_done')\n        # Canonical empty footprint")
    # Retain bit-identical historical WORD-hotspot bytes by default.
    # Flip's source-verified projection emits FOUR signed LONG hotspots;
    # after mirroring a WORD may exceed +32767. Generate a distinct
    # source-pinned formatter for that private pipeline, never truncate.
    if long_hotspots:
        src = _once(
            src,
            "objoff=which*60;imgoff=objoff+24;hot_off=which*4;tmp=TMP[which]",
            "objoff=which*60;imgoff=objoff+24;hot_off=which*8;tmp=TMP[which]")
        src = _once(
            src, "('y',objoff+12,hot_off+2,20)):",
            "('y',objoff+12,hot_off+4,20)):")
        src = _once(
            src,
            "c.move(M(3,wordoff),D(4),'w')\n            c.word(0x48c4) # EXT.L D4 (source P1b signed WORD)",
            "c.move(M(3,wordoff),D(4)) # verified mirrored signed LONG")
    env = {"__name__": "_g5_015_128_geometry_source", "__file__": str(path)}
    exec(compile(src, str(path), "exec"), env)
    code, labels = env["emit_p2a_pair_geometry020"]()
    if labels.get("p2a_pair_geometry_entry") != 0 or len(code) & 1:
        raise ValueError("G5 Col P2a 128 native source entry/size invalid")
    return code


def emit(base: bytes, *, source_prefix: bytes, with_dispatcher: bool = True):
    dispatch = DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch + source_prefix) or len(base) & 1
            or not source_prefix or len(base) >= 64000):
        raise ValueError("G5 Col geometry must append to the one P5d native root")
    fragment = source_verified_variant()
    if len(base) + len(fragment) >= 65534:
        raise ValueError("G5 Col geometry would overflow the native AP20 group")
    native = base + fragment
    return native, {ENTRY: len(base)}, dict(
        native_sha256=sha256(native).hexdigest(),
        source_p2a_geometry_sha256=HISTORICAL_SHA256,
        entry=len(base) - len(dispatch), added_bytes=len(fragment),
        max_id=128, output_bytes=OUTPUT_BYTES,
        source_pair_bytes=PAIR_BYTES, limit_slots=129,
        geometry_max_side=65535, dynamic_screen=True,
        signed_origin_and_end_overflow="REJECT",
        original_source_unchanged=True,null_limit_means_unconfigured=True,
        public="PENDING: AGBO hotspot/Flip/Limit owner and P2a kernel handoff",
        installable=False,
        gates="MC68020 CPU only; real Runtime/Compiler/DMA not qualified")
