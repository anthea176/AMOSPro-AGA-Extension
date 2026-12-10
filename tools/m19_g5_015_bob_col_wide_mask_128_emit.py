#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 private 128-capable P2a pixel-mask collision kernel.

Append the ACTUAL existing 68020 P2a collision source, reemitted with
AGBO unsigned-WORD width/height capacity (1..65535) instead of the
historical 4096-pixel software cap. The historic 764-byte default P2a
kernel is independently pinned and remains byte-identical.
Rectangles use signed 32-bit exclusive endpoints and preserve original
AGBO 16-pixel-word mask stride, zero mask pointer means opaque.

This low-level kernel consumes ONLY two TRUSTED 40-byte descriptors and
an explicit mode (0 rect, 1 mask) and produces D3=1 hit, 0 no hit, or
-1 bad descriptor. It NEVER reads or changes a Bob ID, P5d/P0f table,
P5lb/B8 owner, bank list, graphics or Chip state. The calling future
G5 public Col path MUST derive both descriptors and mask pointers from
the source-checked atomic P0f pair, AGBO P0j, current Flip hotpots and
global/local Limits before invoking this kernel. Not installable or
claimed as a complete collision API or actual Amiga Runtime/Compiler.

For 16-bit AGBO W/H, row_stride<=8192 and local_y<=65534, so the
original MULU.W row-stride product remains exact within 32 bits.
No artificial 320x256x8 screen contract and no extra source table.
"""
from __future__ import annotations

from hashlib import sha256
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_p2a_collision020_emit import (
    emit_collision020, DESCRIPTOR_BYTES, MAX_SIDE,
    AGBO_FIELD_SIDE_MAX,
)

ENTRY="g5_015_bob_col_wide_mask_128_private_entry"
HISTORICAL_BYTES=764
HISTORICAL_SHA256="2546b269cad753c6b401c5d3cf3330e0f96545e64506a023d381b60c154450b7"


def emit(base: bytes, *, source_prefix: bytes, with_dispatcher: bool = True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
            or len(base)>=64000 or len(source_prefix)==0):
        raise ValueError("G5 wide collision kernel must join the only P5d RAM owner")
    historic,hs=emit_collision020()
    if (len(historic)!=HISTORICAL_BYTES
            or sha256(historic).hexdigest()!=HISTORICAL_SHA256
            or hs.get("p2a_pair_entry")!=0 or MAX_SIDE!=4096):
        raise ValueError("G5 wide collision old P2a source byte provenance drift")
    wide,labels=emit_collision020(max_side=AGBO_FIELD_SIDE_MAX)
    if (labels.get("p2a_pair_entry")!=0 or len(wide)&1
            or wide==historic or len(base)+len(wide)>=65534):
        raise ValueError("G5 wide 68020 collision must be append-only")
    native=base+wide
    pos=len(base)
    return native,{ENTRY:pos},dict(
        source_sha256=sha256(source_prefix).hexdigest(),
        source_p2a_original_sha256=HISTORICAL_SHA256,
        sha256=sha256(native).hexdigest(),native_bytes=len(native),
        added_bytes=len(wide),entry=pos-len(dispatch),
        max_id=128,descriptor_bytes=DESCRIPTOR_BYTES,
        geometry_max_side=AGBO_FIELD_SIDE_MAX,
        format_constraint="unsigned WORD AGBO width/height, not 4096 software limit",
        modes=(0,1),kernel="actual original P2a MC68020 rectangle/mask collision",
        signed_origin_overflow="refuse before any pixel pointer access",
        source_validation="INPUT TRUSTED ONLY: atomic pair, mask span, Flip and Limits must be bound",
        public="PENDING; exact 128-P5d descriptor source still unlinked",
        installable=False,
        gates="CPU modeled only; true B/C/D/DMA not tested")
