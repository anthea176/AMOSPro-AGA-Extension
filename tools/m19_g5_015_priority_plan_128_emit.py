#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private G5/0.15 128-Bob priority plan, SAME P5d/P0f/P5k/B8 owner.

A0 = caller-owned writable 1028-byte scratch {count.l, (Y.l,ID.l)[128]}.
D3 = priority mode 0..3, A5 = AMOS screen owner.
D3=1 success (including empty frame), 0 refusal; D2=0; others intact.

Mode 0: ascending ID; 1: signed Y then ID ascending; 2: descending
ID; 3: signed Y then ID descending. Stable insertion uses signed 32-bit
Y, not old 64-Bob packed 16-bit Y keys. Calls EXACT source P5lc 128
scan + B8/owner guard BEFORE writing any scratch bytes. No new object
table, no Chip/Blitter/Swap, no new public token. The real P5i painter
does NOT consume this plan yet; Priority public API remains PENDING.
CPU/OS models do not qualify real AMOS Runtime/Compiler/DMA.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from m68k_emit import A, Code, D, I, M
from compiler_bridge_v2_probe import DISPATCH_V2

ENTRY="g5_015_priority_plan_128_private_entry"
BOB_COUNT=128
SLOT_BYTES=24
ITEM_BYTES=8
BUFFER_BYTES=4+BOB_COUNT*ITEM_BYTES
FRAME=96
F=dict(out=0,mode=4,table=8,ident=12,remain=16,
       count=20,key=24,cursor=28)
assert (BOB_COUNT,SLOT_BYTES,BUFFER_BYTES)==(128,24,1028)
assert max(F.values())+4<=FRAME

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lc_p2d_scan_128_entry","object_root")
    if (not base.startswith(dispatch+source_prefix) or len(base)>=65000
        or len(base)&1 or any(n not in source_labels for n in required)
        or any(not 0<=source_labels[n]<len(source_prefix) for n in required)):
        raise ValueError("G5-015 Priority planner requires exact P5lc/P5d")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def call_source(label):
        at=len(c.b);delta=len(dispatch)+source_labels[label]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def lea_source(label):
        at=len(c.b);delta=len(dispatch)+source_labels[label]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("41fb0170"+pack(">i",delta).hex())

    L(ENTRY)
    c.raw("48e7efee")          # preserve AMOS D0/D1/D4-D7/A0-A2/A4-A6
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(A(0),"out");S(D(3),"mode")
    S(I(0),"count")
    G("mode",D(0));c.imm("cmp",3,D(0))
    B(2,"prio_refuse")         # mode 0..3 only; signed negatives fail too
    # Source P5lc scans 128 active flags and validates owner / B5 / B8.
    # This is read-only and completes before any output scratch write.
    call_source("p5lc_p2d_scan_128_entry")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"prio_refuse")
    # Validate the PRIVATE caller's scratch first and last byte.
    G("out",D(0));c.tst(D(0));B(7,"prio_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"prio_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534);c.tst(D(0));B(7,"prio_refuse")
    G("out",D(0));c.imm("add",BUFFER_BYTES-1,D(0))
    B(5,"prio_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534);c.tst(D(0));B(7,"prio_refuse")

    # The outer owner/flags gate completed. The slot memory is P5d,
    # whose single dynamic allocation remains governed by life_preflight.
    lea_source("object_root")
    c.move(M(0,4),A(4))
    S(A(4),"table")
    S(I(1),"ident")
    S(I(BOB_COUNT),"remain")
    # Mode 2 is PURE descending ID: a reverse source traversal is O(128)
    # and preserves the exact output without quadratic record shifting.
    # No extra scratch allocation and no P5d mutation.
    G("mode",D(0));c.imm("cmp",2,D(0))
    B(6,"prio_next")
    G("table",A(4))
    c.raw("d9fc00000be8")      # ADDA.L #127*24 = 3048,A4
    S(A(4),"table")
    S(I(BOB_COUNT),"ident")

    L("prio_next")
    G("table",A(4))
    c.tst(M(4,16));B(7,"prio_advance")  # inactive Bob
    G("mode",D(0))
    c.imm("and",1,D(0));B(7,"prio_key_id")
    c.move(M(4,12),D(0))         # signed LONG logical Y
    B(0,"prio_key_ready")
    L("prio_key_id")
    c.move(I(0),D(0))            # pure-ID modes
    L("prio_key_ready")
    S(D(0),"key")
    G("count",D(0));c.shift(0,3,left=True) # count*8
    G("out",A(4))
    c.raw("d9fc00000004")       # ADDA.L #4,A4 -> first key
    c.raw("d9c0")               # ADDA.L D0,A4 -> vacant slot
    L("prio_scan_insert")
    G("out",D(0));c.imm("add",4,D(0))
    c.move(A(4),D(1));c.alu("cmp",D(0),1)
    B(7,"prio_store")           # beginning reached
    G("mode",D(0))
    c.tst(D(0));B(7,"prio_store") # mode 0 simply appends
    c.imm("cmp",2,D(0));B(7,"prio_store") # mode 2 already scans 128..1
    # First branch on MODE. A CMP for mode clobbers the 68k N/Z/V/C
    # flags; compare signed Y AFTER the branch on each path.
    G("mode",D(2))
    c.imm("cmp",1,D(2));B(7,"prio_asc")
    G("key",D(0));c.move(M(4,-8),D(1))
    c.alu("cmp",D(1),0)         # mode 3: newY - oldY signed
    B(12,"prio_shift")          # new >= old shifts (ID desc ties)
    B(0,"prio_store")
    L("prio_asc")
    G("key",D(0));c.move(M(4,-8),D(1))
    c.alu("cmp",D(1),0)         # mode 1: newY - oldY signed
    B(13,"prio_shift")          # new < old shifts (ID asc ties)
    B(0,"prio_store")
    L("prio_shift")
    c.move(M(4,-8),D(0));c.move(D(0),M(4,0))
    c.move(M(4,-4),D(0));c.move(D(0),M(4,4))
    c.quick(8,A(4),sub=True)
    B(0,"prio_scan_insert")
    L("prio_store")
    G("key",D(0));c.move(D(0),M(4,0))
    G("ident",D(0));c.move(D(0),M(4,4))
    G("count",D(0));c.quick(1,D(0));S(D(0),"count")

    L("prio_advance")
    G("mode",D(0));c.imm("cmp",2,D(0))
    B(7,"prio_advance_backward")
    G("table",A(4))
    c.raw("d9fc00000018")       # ADDA.L #24,A4, modes 0/1/3
    S(A(4),"table")
    G("ident",D(0));c.quick(1,D(0));S(D(0),"ident")
    B(0,"prio_advance_done")
    L("prio_advance_backward")
    G("table",A(4))
    c.raw("d9fcffffffe8")       # ADDA.L #-24,A4, mode 2 only
    S(A(4),"table")
    G("ident",D(0));c.quick(1,D(0),sub=True);S(D(0),"ident")
    L("prio_advance_done")
    G("remain",D(0));c.quick(1,D(0),sub=True);S(D(0),"remain")
    B(6,"prio_next")
    G("out",A(4));G("count",D(0));c.move(D(0),M(4,0))
    L("prio_accept")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f7760174004e75") # D3=1 D2=0
    L("prio_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f7760074004e75") # D3=0 D2=0
    raw=c.out()
    if not raw.startswith(base) or len(raw)>65534 or len(raw)&1 or c.labels[ENTRY]!=len(base):
        raise ValueError("G5-015 Priority planner not append-only")
    return raw,c.labels,dict(
        sha256=sha256(raw).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(raw),added_bytes=len(raw)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        capacity=BOB_COUNT,buffer_bytes=BUFFER_BYTES,
        modes=(0,1,2,3),mode2_linear_reverse_scan=True,
        key="full signed 32-bit Y, stable ID ties",
        side_effects="PRIVATE scratch only, no B8/Chip/Blitter write",
        public="PENDING; real P5i/P5ld draw path not routed",
        installable=False,gates="MC68020 CPU models only, not Runtime B/C/D/DMA")
