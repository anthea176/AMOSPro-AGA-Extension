#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 PRIVATE Flip READ for one serialized B7 frame, no mode mutation.

Existing Flip READ is retained exactly (and Flip SET remains IDLE-only).
This additional read delegates to existing READ while B5 is IDLE; when
it refuses, the only alternative is current B5 DIRTY with the genuine
P5k-pinned B7 latch, AMOS owner/State, matching P5lb/B8 epoch and
a source-valid active Bob. READY and foreign/stale contexts refuse -1.
No second cache, no public API, no alteration of the 128 LONG mode table.
The source-to-P2b stage may use this during P5i PAINT while B5 is DIRTY.
The caller still owns temporary Chip allocation and rollback.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,STATE_A5

ENTRY="g5_015_flip_read_in_b7_dirty_128_private_entry"
FRAME=32
F=dict(ident=0,guard=4,epoch=8,mode=12,result=16)


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         idle_read_entry:int,flip_root_entry:int,flip_table_entry:int,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5k_registration_state","life_preflight",
              "p5lb_state","b8_service_root","object_root",
              "frame_agbo_full_128_entry")
    offsets=(idle_read_entry,flip_root_entry,flip_table_entry)
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or not source_prefix or len(base)>=65534
        or any(k not in source_labels or not 0<=source_labels[k]<len(source_prefix)
               or source_labels[k]&1 for k in required)
        or any(not len(source_prefix)<=v<len(base)-len(dispatch) or v&1
               for v in offsets)
        or flip_table_entry!=flip_root_entry+8
        or flip_table_entry+512>len(base)-len(dispatch)):
        raise ValueError("G5 frame Flip READ requires one pinned P5d/P5k/B8 owner")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(off,reg=0):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        c.word(0x41fb | reg<<9);c.word(0x0170)
        c.raw(pack(">i",delta).hex())
    def source(name):return source_labels[name]
    def guard_checks():
        G("guard",A(4))
        c.imm("cmp",DIRTY,M(4,B5["status"]))
        B(6,"flip_draw_read_refuse")
        c.move(M(4,B5["owner"]),D(0))
        c.move(A(5),D(1));c.alu("cmp",D(1),0)
        B(6,"flip_draw_read_refuse")
        c.move(M(5,STATE_A5),D(0))
        c.tst(D(0));B(7,"flip_draw_read_refuse")
        c.alu("cmp",M(4,B5["state"]),0)
        B(6,"flip_draw_read_refuse")

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"ident");S(I(-1),"result")
    G("ident",D(0))
    c.imm("cmp",1,D(0));B(5,"flip_draw_read_refuse")
    c.imm("cmp",128,D(0));B(2,"flip_draw_read_refuse")
    # Keep exactly the pre-existing original Flip semantics for IDLE.
    G("ident",D(3));pc_call(idle_read_entry)
    c.move(A(7),A(2))
    c.imm("cmp",-1,D(3));B(7,"flip_draw_read_dirty")
    S(D(3),"result")
    B(0,"flip_draw_read_return")
    L("flip_draw_read_dirty")
    # The source full-AGBO gate below calls life_preflight itself,
    # before any dereference of the 128-P5d object island. Repeating
    # it here is redundant. P5k static state is source-resident and
    # its dynamic B5 guard pointer is still checked with TypeOfMem.
    pc_lea(source("p5k_registration_state"))
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_draw_read_refuse")
    c.move(M(0,P5K["guard_ptr"]),D(0))
    c.tst(D(0));B(7,"flip_draw_read_refuse")
    S(D(0),"guard")
    for extra in (0,23):
        G("guard",D(0))
        if extra:c.imm("add",extra,D(0));B(5,"flip_draw_read_refuse")
        c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"flip_draw_read_refuse")
    guard_checks()
    pc_lea(source("p5lb_state"))
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_draw_read_refuse")
    c.move(M(0,P5LB["epoch"]),D(4))
    c.tst(D(4));B(7,"flip_draw_read_refuse")
    S(D(4),"epoch")
    pc_lea(source("b8_service_root"),1)
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_draw_read_refuse")
    c.move(M(1,B8["epoch"]),D(0))
    c.alu("cmp",D(4),0);B(6,"flip_draw_read_refuse")
    # Detect half-bound B8 without four copies of the comparator.
    # Both original source structs hold exactly four consecutive LONGs
    # in the same order: screen/db/bitmap0/bitmap1, at +8/+4.
    assert ([P5LB[k] for k in ("screen","db","bitmap0","bitmap1")]
            ==[8,12,16,20])
    assert ([B8[k] for k in ("screen","db","bitmap0","bitmap1")]
            ==[4,8,12,16])
    c.raw("4de80008") # LEA 8(A0),A6 (P5lb screen)
    c.raw("49e90004") # LEA 4(A1),A4 (B8 screen)
    c.move(I(4),D(7))
    L("flip_draw_read_compare_b8")
    c.move(POST(6),D(0));c.alu("cmp",POST(4),0)
    B(6,"flip_draw_read_refuse")
    c.quick(1,D(7),sub=True);B(6,"flip_draw_read_compare_b8")
    pc_call(source("frame_agbo_full_128_entry"))
    c.move(A(7),A(2));c.tst(D(3));B(7,"flip_draw_read_refuse")
    pc_lea(source("object_root"))
    c.move(M(0,4),A(4))
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.move(D(0),D(1))
    c.shift(0,4,left=True);c.shift(1,3,left=True)
    c.alu("add",D(1),0)
    c.raw("d9c0") # original 24B P5d record, NOT a new table
    c.imm("cmp",1,M(4,16));B(6,"flip_draw_read_refuse")
    S(I(0),"mode")
    pc_lea(flip_root_entry)
    c.move(M(0,0),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_draw_read_recheck") # unconfigured: default mode 0
    G("epoch",D(4))
    c.move(M(0,4),D(0));c.alu("cmp",D(4),0)
    B(6,"flip_draw_read_recheck") # stale epoch: mode 0
    pc_lea(flip_table_entry,1)
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.shift(0,2,left=True);c.raw("d3c0")
    c.move(M(1,0),D(0))
    c.imm("cmp",3,D(0));B(2,"flip_draw_read_refuse")
    S(D(0),"mode")
    L("flip_draw_read_recheck")
    # Recheck owner/State/status after AGBO and any OS access.
    guard_checks()
    G("mode",D(0));S(D(0),"result")
    L("flip_draw_read_refuse")
    L("flip_draw_read_return")
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 Flip in-frame source READ exceeded AP20 native limit")
    return native,dict(
        capacity=128,entry=c.labels[ENTRY]-len(dispatch),
        added_bytes=len(native)-len(base),
        source_sha256=sha256(base).hexdigest(),
        native_sha256=sha256(native).hexdigest(),
        original_idle_read_entry=idle_read_entry,
        ready="REFUSE",dirty="exact P5k/B5 owner+State and P5lb/B8 epoch",
        mode_source="one P5d 128 mode table; never a variant cache",
        installable=False,
        gates="MC68020 source/CPU only; no B/C/D/DMA")
