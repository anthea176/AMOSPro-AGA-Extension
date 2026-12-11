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
The production builder supplies an authenticated current-epoch Limit
context, the current 128 Planes mode table and a temporary B7 scope.\nStandalone historical fixtures may
omit both. Public Priority and old P5i Update/Draw routes are unchanged.
No claim of Runtime/Compiler, real OS or hardware DMA validation.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from m68k_emit import A,Code,D,I,M
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_priority_plan_128_emit import BUFFER_BYTES
from m19_g5_015_limit_b7_scope_emit import MAGIC as LIMIT_MAGIC,SCOPE_BYTES

ENTRY="g5_015_priority_paint_128_private_entry"
FLIP_HOOK="g5_015_priority_flip_serial_paint_patchpoint"
FLIP_CALL_PLACEHOLDER=bytes.fromhex("4ebb017000000000")
HEADER=96
LOCAL=HEADER+BUFFER_BYTES
F=dict(mode=0,callback=4,table=8,cursor=12,remain=16,result=20,scope=24,ident=28,planes=80)
CONTEXT=32
assert LOCAL==1124 and max(F.values())+4<=HEADER

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         planner_entry:int,limit_context_entry:int|None=None,
         limit_scope_delta:int|None=None,planes_root_entry:int|None=None,
         planes_table_entry:int|None=None,flip_scope_delta:int|None=None,
         with_dispatcher:bool=True):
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
    # Production always supplies both source-proven values. The no-scope
    # option preserves the historical standalone B7-m2 CPU fixtures only.
    scoped=limit_context_entry is not None
    if (scoped!=(limit_scope_delta is not None)
            or scoped!=(planes_root_entry is not None)
            or scoped!=(planes_table_entry is not None)):
        raise ValueError("G5 Limit/Planes painter requires same scope and source table")
    if scoped and (not len(source_prefix)<=limit_context_entry<len(base)-len(dispatch)
                   or limit_context_entry&1 or not 4<=limit_scope_delta<65535
                   or limit_scope_delta&1
                   or not len(source_prefix)<=planes_root_entry<len(base)-len(dispatch)
                   or planes_table_entry!=planes_root_entry+8
                   or planes_table_entry+512>len(base)-len(dispatch)):
        raise ValueError("G5 Limit/Planes scope/context offsets invalid")
    flip_hook=flip_scope_delta is not None
    if flip_hook and (not scoped or not 4<=flip_scope_delta<65534
                     or flip_scope_delta&1):
        raise ValueError("G5 private Flip painter must borrow exact B7 source scope")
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

    if scoped:
        # Snapshot authenticated actual screen/epoch once BEFORE BEGIN.
        # The foreground AMOS caller owns both native groups until return.
        c.raw("43ea0020") # LEA CONTEXT(A2),A1
        pc_call(limit_context_entry)
        c.move(A(7),A(2));c.tst(D(3));B(7,"ordered_return")
        G("callback",D(0));c.imm("add",limit_scope_delta,D(0))
        B(5,"ordered_return");S(D(0),"scope")
        for extra in (0,SCOPE_BYTES-1):
            G("scope",D(0))
            if extra:c.imm("add",extra,D(0));B(5,"ordered_return")
            c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,"ordered_return")
        G("scope",A(0))
        c.imm("cmp",LIMIT_MAGIC,M(0,0));B(6,"ordered_return")
        for off in (4,8,12,16):
            c.tst(M(0,off));B(6,"ordered_return")
        # No Planes configuration is the all-planes default. A mode
        # table is borrowed ONLY for the current authenticated epoch.
        pc_lea(planes_root_entry)
        c.move(M(0,0),D(0));c.move(A(5),D(1))
        c.alu("cmp",D(1),0);B(6,"ordered_planes_default")
        c.move(M(0,4),D(0))
        c.alu("cmp",M(2,CONTEXT+12),0)
        B(6,"ordered_planes_default")
        pc_lea(planes_table_entry);S(A(0),"planes")
        B(0,"ordered_planes_ready")
        L("ordered_planes_default");S(I(0),"planes")
        L("ordered_planes_ready")

    # Begin only after all required preflight/planning completed.
    G("callback",A(0));c.move(I(0),D(5))
    c.raw("4e90")  # actual B7 P5I! BEGIN
    c.move(A(7),A(2));c.tst(D(3));B(7,"ordered_return")

    L("ordered_next")
    G("remain",D(0));c.tst(D(0));B(7,"ordered_finish")
    G("cursor",A(4))
    c.move(M(4,4),D(0))  # 1-based Bob ID from private plan
    if scoped:S(D(0),"ident")
    c.imm("sub",1,D(0));c.imm("cmp",127,D(0));B(2,"ordered_return")
    c.move(D(0),D(1))
    c.shift(0,4,left=True)
    c.shift(1,3,left=True)
    c.alu("add",D(1),0)     # index*24, not 64-slot table
    G("table",A(1))
    c.raw("d3c0")          # ADDA.L D0,A1
    c.imm("cmp",1,M(1,16));B(6,"ordered_return")
    if scoped:
        # Only the synchronous original B7 PAINT sees this borrowed
        # table and ID. Arm owner LAST; clear on every numeric return.
        # Before publishing any scope bytes, validate the Planes
        # configuration. A corrupted table must leave the entire scope
        # disarmed AND cleared, while B5 DIRTY blocks Swap.
        # The source-owned 128 mask settings are inverted LONGs,
        # zero encoding default $FF. Never accept corrupt >$FF.
        c.move(I(255),D(7))
        G("planes",D(0));c.tst(D(0))
        B(7,"ordered_planes_selected")
        c.move(D(0),A(0))
        G("ident",D(7));c.quick(1,D(7),sub=True)
        c.shift(7,2,left=True)
        c.raw("d1c7") # ADDA.L D7,A0 -> P5d table[BobID-1]
        c.move(M(0,0),D(7));c.imm("cmp",255,D(7))
        B(2,"ordered_return") # B5 already DIRTY; no Swap allowed
        c.raw("0a0700ff") # EORI.B #$FF,D7 -> true RastPort.Mask
        L("ordered_planes_selected")
        G("scope",A(0))
        c.move(M(2,CONTEXT+8),M(0,8))
        G("ident",D(0));c.move(D(0),M(0,12))
        c.move(D(7),M(0,16))
        c.move(A(5),M(0,4))
    if flip_hook:
        # Legacy CPU scope fixture may have already armed the private
        # P0d mirror before B7 BEGIN. NEVER double-ARM that scope:
        # let the original P0d hook validate and paint it as before.
        G("callback",D(0))
        c.imm("add",flip_scope_delta,D(0))
        B(5,"ordered_flip_reject")
        c.move(D(0),A(0))
        c.tst(M(0,4))
        B(6,"ordered_default_paint")
        # Otherwise, a single native entry orchestrates P0j cold-cache
        # prep, P2b mirror, P0d ARM/PAINT/CLEAR and WaitBlit/FreeMem.
        # Its return D3=2 means normal-mode fallback, 1 rendered/retired,
        # 0 refused (B5 stays DIRTY). Only one exact eight-byte patch site.
        G("ident",D(3));G("callback",A(0))
        L(FLIP_HOOK);c.raw(FLIP_CALL_PLACEHOLDER.hex())
        c.imm("cmp",2,D(3));B(7,"ordered_default_paint")
        c.imm("cmp",1,D(3));B(2,"ordered_flip_reject")
        B(0,"ordered_after_paint")
        L("ordered_flip_reject")
        c.move(I(0),D(3))
        B(0,"ordered_after_paint")
        L("ordered_default_paint")
    c.move(M(1,0),D(3))  # original B7 AGBO bank
    c.move(M(1,4),D(0))  # image
    c.move(M(1,8),D(1))  # X signed
    c.move(M(1,12),D(4)) # Y signed
    c.move(I(1),D(5))
    G("callback",A(0))
    c.raw("4e90")         # actual B7 P5I! Safe PAINT/WaitBlit
    if flip_hook:L("ordered_after_paint")
    c.move(A(7),A(2))
    if scoped:
        G("scope",A(0))
        for off in (4,8,12,16):c.move(I(0),M(0,off))
    c.tst(D(3));B(7,"ordered_return")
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
        source_limit_scope=scoped,source_planes_scope=scoped,
        scope_cleared_after_paint=scoped,
        private_flip_hook=flip_hook,
        flip_hook_site=c.labels[FLIP_HOOK]-len(dispatch) if flip_hook else None,
        flip_scope_delta=flip_scope_delta,
        protected="ONE P5d/P0f/P5k/B8; no second table or Chip cache",
        public="PENDING; priority getter and Update/Draw public routes untouched",
        installable=False,gates="CPU mocked OS only; Runtime/Compiler/DMA NOT TESTED")
