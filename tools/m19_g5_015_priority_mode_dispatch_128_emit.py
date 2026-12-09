#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private G5/0.15 mode-aware Draw / B8 Update / explicit Update+Swap.

All three read one source P5lb/B8 epoch-bound Priority mode via the
native private mode getter, then invoke exact REAL P5i/B7 sorted paint,
B8 two-page refresh or guarded B7 Swap, respectively. All functions
use original P5d/P0f/P5k/B8 owner, no second Bob table or cache.
No public AMOS tokens change: especially no claim that original P5x
Auto Update / End handoff has been routed through these private entries.
Mode invalid, stale/foreign owner, B5 DIRTY/READY -> fail without draw.
D2=0 / D3=1 or 0, A3 untouched, MC68020 min.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import Code,D

DRAW="g5_015_priority_mode_draw_128_private_entry"
UPDATE="g5_015_priority_mode_update_128_private_entry"
EXPLICIT_SWAP="g5_015_priority_mode_update_swap_128_private_entry"

def emit(base:bytes,*,source_prefix:bytes,mode_read_entry:int,
         painter_entry:int,update_entry:int,swap_entry:int,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    offsets=(mode_read_entry,painter_entry,update_entry,swap_entry)
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=65000
        or any(not len(source_prefix)<=off<len(base)-len(dispatch)
               or off&1 for off in offsets)):
        raise ValueError("G5-015 private mode dispatch must use one P5d/B8 source")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    for name,target in ((DRAW,painter_entry),(UPDATE,update_entry),
                        (EXPLICIT_SWAP,swap_entry)):
        L(name)
        c.raw("48e7fffe") # all caller-owned AMOS registers preserved
        pc_call(mode_read_entry)
        c.imm("cmp",3,D(3));B(2,name+"_refuse") # excludes 0xffffffff
        pc_call(target)
        c.tst(D(3));B(7,name+"_refuse")
        c.raw("4cdf7fff760174004e75")
        L(name+"_refuse")
        c.raw("4cdf7fff760074004e75")
    native=c.out()
    if not native.startswith(base) or c.labels[DRAW]!=len(base) or len(native)&1 or len(native)>=65534:
        raise ValueError("G5-015 private priority mode dispatcher is not append-only")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entries={DRAW:c.labels[DRAW]-len(dispatch),
                 UPDATE:c.labels[UPDATE]-len(dispatch),
                 EXPLICIT_SWAP:c.labels[EXPLICIT_SWAP]-len(dispatch)},
        slots=128,mode_count=4,
        B8="real physical back capture/restore from source",
        painter="source P5i/B7 sorted Safe/Chip/Blitter",
        swap="source B7 guarded Swap only on successful sorted Update",
        autoreg="NOT P5x AUTO UPDATE; original End must be integrated separately",
        public="PENDING; zero AP20 token changes",installable=False,
        gates="MC68020 with modeled OS; Runtime B/Compiler C/DMA D untested")
