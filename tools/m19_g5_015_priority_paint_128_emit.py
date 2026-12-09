#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 private priority-ordered real P5i/B7 128-object painter.

This is append-only to the SINGLE P5d/P0f/P5k/B8 candidate; no new
object/AGBO cache. Before any B7 writes: complete P5h source/padding
validation, owner/B5/B8 scan and the private 128-object priority plan.
Then the ORIGINAL source-proven B7 P5I! callback BEGIN, PAINT in
priority order, FINISH. A paint failure leaves B5 DIRTY and NEVER Swaps.

D3=priority mode 0..3 on entry, D3=1/0 D2=0 on return; AMOS register
file preserved. 1124-byte bounded local stack (96 header+1028 plan).
The public Priority token and old P5i Update/Draw routes are UNCHANGED.
No claim of Runtime/Compiler, real OS or hardware DMA validation.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from m68k_emit import A,Code,D,I,M
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_priority_plan_128_emit import BUFFER_BYTES

ENTRY="g5_015_priority_paint_128_private_entry"
HEADER=96
LOCAL=HEADER+BUFFER_BYTES
F=dict(mode=0,callback=4,table=8,cursor=12,remain=16,result=20)
assert LOCAL==1124 and max(F.values())+4<=HEADER

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         planner_entry:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("frame_agbo_full_128_entry","p5k_owner_idle",
              "p5k_registration_state","object_root")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=65000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)
        or not len(source_prefix)<=planner_entry<len(base)-len(dispatch)
        or planner_entry&1):
        raise ValueError("G5-015 ordered painter requires P5d and private planner")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,field):c.move(src,M(2,F[field]))
    def G(field,dst):c.move(M(2,F[field]),dst)
    def pc_call(offset):
        pc=len(c.b)
        delta=len(dispatch)+offset-(pc+2)
        if not -(1<<31)<=delta<(1<<31):raise ValueError("G5 ordered painter PC32 overflow")
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(offset):
        pc=len(c.b)
        delta=len(dispatch)+offset-(pc+2)
        if not -(1<<31)<=delta<(1<<31):raise ValueError("G5 ordered painter PC32 LEA overflow")
        c.raw("41fb0170"+pack(">i",delta).hex())

    L(ENTRY)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-LOCAL)
    c.move(A(7),A(2))
    S(D(3),"mode");S(I(0),"result")
    G("mode",D(0));c.imm("cmp",3,D(0));B(2,"ordered_return")

    # First check FULL AGBO state/padding and 128 object stamps, no DMA.
    pc_call(source_labels["frame_agbo_full_128_entry"])
    c.move(A(7),A(2));c.tst(D(3));B(7,"ordered_return")
    pc_call(source_labels["p5k_owner_idle"])
    c.move(A(7),A(2));c.tst(D(0));B(7,"ordered_return")

    # The existing private planner fills a BOUNDED caller-owned stack
    # list. It calls P5lc 128 P5d/B8 owner/active scan BEFORE writing it.
    c.raw("41ea0060") # LEA 96(A2),A0
    G("mode",D(3))
    pc_call(planner_entry)
    c.move(A(7),A(2));c.tst(D(3));B(7,"ordered_return")

    # Retrieve the SAME source P5k P5I! callback and P5d object root.
    pc_lea(source_labels["p5k_registration_state"])
    c.move(M(0,4),D(0));c.tst(D(0));B(7,"ordered_return")
    S(D(0),"callback")
    pc_lea(source_labels["object_root"])
    c.move(M(0,4),D(0));c.tst(D(0));B(7,"ordered_return")
    S(D(0),"table")
    c.raw("41ea0060")  # scratch header 96 bytes from SP
    c.move(M(0,0),D(0));c.imm("cmp",128,D(0));B(2,"ordered_return")
    S(D(0),"remain")
    c.raw("d1fc00000004") # ADDA.L #4,A0 -> first (Y, ID) pair
    S(A(0),"cursor")

    # Begin only after all required preflight/planning completed.
    G("callback",A(0));c.move(I(0),D(5))
    c.raw("4e90")  # actual B7 P5I! BEGIN
    c.move(A(7),A(2));c.tst(D(3));B(7,"ordered_return")

    L("ordered_next")
    G("remain",D(0));c.tst(D(0));B(7,"ordered_finish")
    G("cursor",A(4))
    c.move(M(4,4),D(0))  # 1-based Bob ID from private plan
    c.imm("sub",1,D(0));c.imm("cmp",127,D(0));B(2,"ordered_return")
    c.move(D(0),D(1))
    c.shift(0,4,left=True)
    c.shift(1,3,left=True)
    c.alu("add",D(1),0)     # index*24, not 64-slot table
    G("table",A(1))
    c.raw("d3c0")          # ADDA.L D0,A1
    c.imm("cmp",1,M(1,16));B(6,"ordered_return")
    c.move(M(1,0),D(3))  # original B7 AGBO bank
    c.move(M(1,4),D(0))  # image
    c.move(M(1,8),D(1))  # X signed
    c.move(M(1,12),D(4)) # Y signed
    c.move(I(1),D(5))
    G("callback",A(0))
    c.raw("4e90")         # actual B7 P5I! Safe PAINT/WaitBlit
    c.move(A(7),A(2));c.tst(D(3));B(7,"ordered_return")
    G("cursor",A(4))
    c.raw("d9fc00000008") # ADDA.L #8,A4
    S(A(4),"cursor")
    G("remain",D(0));c.quick(1,D(0),sub=True);S(D(0),"remain")
    B(0,"ordered_next")

    L("ordered_finish")
    G("callback",A(0));c.move(I(2),D(5))
    c.raw("4e90")         # actual B7 P5I! FINISH -> B5 READY
    c.move(A(7),A(2));c.tst(D(3));B(7,"ordered_return")
    S(I(1),"result")

    L("ordered_return")
    G("result",D(0));c.tst(D(0));B(6,"ordered_success")
    c.word(0x4fef);c.word(LOCAL)
    c.raw("4cdf7fff760074004e75")
    L("ordered_success")
    c.word(0x4fef);c.word(LOCAL)
    c.raw("4cdf7fff760174004e75")
    native=c.out()
    if not native.startswith(base) or c.labels[ENTRY]!=len(base) or len(native)>=65534 or len(native)&1:
        raise ValueError("G5-015 ordered painter must be append-only")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),capacity=128,stack_bytes=LOCAL,
        painter="REAL P5i/B7 BEGIN/PAINT/FINISH in 128 signed-Y/ID plan",
        all_AGBO_preflight=True,original_B7=True,implicit_swap=False,
        protected="ONE P5d/P0f/P5k/B8; no second table or Chip cache",
        public="PENDING; priority getter and Update/Draw public routes untouched",
        installable=False,gates="CPU mocked OS only; Runtime/Compiler/DMA NOT TESTED")
