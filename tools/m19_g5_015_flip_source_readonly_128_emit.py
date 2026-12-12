#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Read-only Flip mode for a verified current P5lb/B8 screen, READY or DIRTY.

Dedicated native source service for the *already linked* single-Bob
P0f/P0j/AGBO Flip-origin checker when borrowed by Col. The original
B7 in-frame Flip reader keeps its strict DIRTY/IDLE contract for the
raster and painting paths. This reader NEVER paints, swaps, changes
the Flip table, allocates a cache or bypasses a P0f identity read.

D3=Bob ID 1..128, A5=AMOS owner. D3=0..3 on success, -1
on invalid/stale screen, invalid ID or mode. D2=0, all other
AMOS registers (including A3) and stack preserved. Limit-context
source authenticates physical screen, P5lb/B8 owner/epoch and B5
state before this reads the same P5d-owned Flip root/table.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M

ENTRY="g5_015_flip_mode_source_readonly_128_private_entry"
FRAME=96
CONTEXT=32
F=dict(ident=0,result=4)
assert CONTEXT+48<=FRAME

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         context_entry:int,flip_root_entry:int,flip_table_entry:int,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    shift=len(dispatch)
    if (not source_prefix or not base.startswith(dispatch+source_prefix)
        or len(base)&1 or len(base)>=65534
        or any(not len(source_prefix)<=v<len(base)-shift or v&1 for v in
               (context_entry,flip_root_entry,flip_table_entry))
        or flip_table_entry!=flip_root_entry+8
        or flip_table_entry+128*4>len(base)-shift):
        raise ValueError("G5 read-only Flip requires exact Limit/P5d/B8 source owner")
    c=Code()
    c.raw(base.hex());B,L=c.branch,c.label

    def pc_call(entry):
        at=len(c.b);delta=shift+entry-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 read-only Flip PC32 call overflow")
        c.raw("4ebb0170"+pack(">i",delta).hex())

    def pc_lea(entry,reg=0):
        at=len(c.b);delta=shift+entry-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 read-only Flip PC32 LEA overflow")
        c.word(0x41fb | reg<<9);c.word(0x0170)
        c.raw(pack(">i",delta).hex())

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    c.move(D(3),M(2,F["ident"]))
    c.move(I(-1),M(2,F["result"]))
    c.move(M(2,F["ident"]),D(0))
    c.imm("cmp",1,D(0));B(5,"flip_ro_refuse")
    c.imm("cmp",128,D(0));B(2,"flip_ro_refuse")

    # The *same* 48B source Limit context used by Col and the B7 painter.
    # It validates physical screen and current B5/epoch before Flip reads.
    c.word(0x43ea);c.word(CONTEXT) # LEA (CONTEXT,A2),A1
    pc_call(context_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"flip_ro_refuse")

    pc_lea(flip_root_entry)
    c.move(M(0,0),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_ro_default")
    c.move(M(0,4),D(0))
    c.alu("cmp",M(2,CONTEXT+12),0)
    B(6,"flip_ro_default")
    pc_lea(flip_table_entry,1)
    c.move(M(2,F["ident"]),D(0))
    c.quick(1,D(0),sub=True)
    c.shift(0,2,left=True)
    c.raw("d3c0") # ADDA.L D0,A1
    c.move(M(1,0),D(0))
    c.imm("cmp",3,D(0));B(2,"flip_ro_refuse")
    c.move(D(0),M(2,F["result"]))
    B(0,"flip_ro_return")

    L("flip_ro_default")
    c.move(I(0),M(2,F["result"]))
    L("flip_ro_refuse")
    L("flip_ro_return")
    c.move(M(2,F["result"]),D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 read-only Flip source outside native AP20 group")
    return native,{ENTRY:c.labels[ENTRY]},dict(
        capacity=128,entry=c.labels[ENTRY]-shift,
        added_bytes=len(native)-len(base),
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        source_context_entry=context_entry,
        modes=(0,1,2,3),ready_read_only=True,dirty_read_only=True,
        no_screen_change=True,no_extra_cache=True,
        original_p5d_flip_owner=True,installable=False,
        gates="RAM MC68020 modeled only; not B/C/D/DMA")
