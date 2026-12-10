#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private AMOS GETP ABI bridge to the source-owned 128-Bob Col kernel.

Historical signature: Aga Bob Col(A,B,Mode), "00,0,0".
D3=Mode, A3 points to B then A (two LONG arguments). Both are
consumed, exactly 8 A3 bytes even on native collision refusal.
The bridge passes D0=A, D1=B, D4=Mode to the source-verified kernel.
Result D3=-1 refused /0 miss /1 hit, D2=0; other AMOS registers
are preserved except the documented A3 argument stack movement.

NO PUBLIC TOKEN is rebound until Flip's displayed Chip variants and
Col's mirrored hotspots/masks share the B7 lifetime. RAM source ONLY;
not a Runtime, AMOS Compiler, AmigaOS or physical-DMA qualification.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import Code, D, POST

ENTRY = "g5_015_bob_col_amos_abi_128_private_entry"
SIGNATURE = "00,0,0"
ARG_BYTES = 8


def emit(base: bytes, *, source_prefix: bytes, source_entry: int,
         with_dispatcher: bool = True):
    dispatch = DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch + source_prefix) or len(base) & 1
            or not source_prefix or len(base) >= 65500
            or not len(source_prefix) <= source_entry < len(base)-len(dispatch)
            or source_entry & 1):
        raise ValueError("G5 Col AMOS bridge must share exact source P5d/P0f/P0j/P2a root")
    c = Code()
    c.raw(base.hex())
    c.label(ENTRY)
    # Exact original P2a GETP MOVEM frame, all except result D2/D3/A3.
    c.raw("48e7efee")
    c.move(D(3), D(4))
    c.move(POST(3), D(1))  # Bob B first
    c.move(POST(3), D(0))  # Bob A second
    at = len(c.b)
    delta = len(dispatch) + source_entry - (at + 2)
    if not -(1 << 31) <= delta < (1 << 31):
        raise ValueError("G5 Col AMOS PC32 source entry out of range")
    c.raw("4ebb0170" + pack(">i", delta).hex())
    c.raw("4cdf77f774004e75")
    native = c.out()
    if (not native.startswith(base) or c.labels[ENTRY] != len(base)
            or len(native) & 1 or len(native) >= 65534):
        raise ValueError("G5 Col AMOS bridge no longer append-only")
    return native, c.labels, dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native), added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        source_entry=source_entry, args_bytes=ARG_BYTES,
        signature=SIGNATURE, capacity=128, no_extra_cache=True,
        public="PENDING: Flip Chip/B7/collision not linked; no AMOS token change",
        installable=False,
        gates="MC68020 CPU source only; true B/C/D/real DMA NOT EXECUTED")
