#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE Aga Bob Planes setter/reader, IDs 1..128.

Historical P2c public function: D3=mask (0..255), A3 -> one LONG BobID;
D3 returns 1/0 and A3 always advances four bytes (GetP ABI).
Private reader D3=ID -> mask 0..255, or -1 on invalid/foreign/stale
P5d/B5/B8 (no A3 pops). Default is 255, masked value 0 means no
destination planes written by the future Blitter.

128 inverted-mask LONG slots: zero encodes default 255; slot values
0..255. This is per-screen drawing CONFIGURATION, not another 128-Bob
object table, no AGBO image/mask cache and no separate allocation.
The root is scoped to the real P5lb/B8 owner+epoch. Reopening a screen
resets all 128 slots on the next successfully accepted setter call.
A bank eviction or Bob Off retains a slot (historic P2c behavior),
but setter and reader require that Bob to be currently active and the
source P5h AGBO preflight to succeed.

No P2c RastPort.Mask hook on the real P5I!/B7 painter yet, no public
AP20 token and NO real Runtime/Compiler, OS or physical DMA claim.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

SET="g5_015_bob_planes_set_128_private_entry"
READ="g5_015_bob_planes_read_128_private_entry"
ROOT="g5_015_bob_planes_owner_epoch_root"
TABLE="g5_015_bob_planes_inverted_mask_1_128"
R=dict(owner=0,epoch=4)
COUNT=128
SLOT_BYTES=4
FRAME=96
F=dict(mask=0,ident=4,epoch=8,result=12)

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lc_consumer_guard","frame_agbo_full_128_entry",
              "object_root","p5lb_state","b8_service_root")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=61000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)):
        raise ValueError("G5-015 Planes requires EXACT one P5d/P5h/P5lb/B8 root")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(key):
        at=len(c.b);delta=len(dispatch)+source_labels[key]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(key,reg=0):
        at=len(c.b);delta=len(dispatch)+source_labels[key]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.word(0x41fb|(reg<<9));c.word(0x0170)
        c.raw(pack(">i",delta).hex())
    def frame(name):
        L(name)
        c.raw("48e7efee")      # D3/A3 are AMOS caller result/pops
        c.word(0x4fef);c.word(-FRAME)
        c.move(A(7),A(2))
    def ret():
        G("result",D(3))
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf77f774004e75") # all except D2/D3/A3; D2=0

    # Inner helper: caller's A2 points to the local frame. BSR pushes a
    # return address, so never overwrite A2 with SP inside this helper.
    L("planes_live")
    pc_call("p5lc_consumer_guard")
    c.tst(D(0));B(7,"planes_live_bad")
    pc_lea("p5lb_state")
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"planes_live_bad");c.tst(D(0));B(7,"planes_live_bad")
    c.move(M(0,P5LB["epoch"]),D(0));c.tst(D(0))
    B(7,"planes_live_bad");S(D(0),"epoch")
    pc_lea("b8_service_root",1)
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"planes_live_bad")
    c.move(M(1,B8["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"planes_live_bad")
    c.move(I(1),D(0));c.raw("4e75")
    L("planes_live_bad")
    c.move(I(0),D(0));c.raw("4e75")

    # Exact active P5d slot for the supplied 1..128 ID. After the
    # single-record active flag, P5h checks *all* source AGBO stamps
    # before allowing a configuration decision on potentially stale data.
    L("planes_active")
    pc_lea("object_root")
    c.move(M(0,4),D(0))
    c.tst(D(0));B(7,"planes_active_bad")
    c.move(D(0),A(4))
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.move(D(0),D(1))
    c.shift(0,4,left=True);c.shift(1,3,left=True)
    c.alu("add",D(1),0)
    c.raw("d9c0")            # ADDA.L (ID-1)*24,A4
    c.imm("cmp",1,M(4,16));B(6,"planes_active_bad")
    pc_call("frame_agbo_full_128_entry")
    c.tst(D(3));B(7,"planes_active_bad")
    c.move(I(1),D(0));c.raw("4e75")
    L("planes_active_bad")
    c.move(I(0),D(0));c.raw("4e75")

    frame(SET)
    S(D(3),"mask")
    c.move(POST(3),D(0));S(D(0),"ident")
    G("mask",D(0));c.imm("cmp",255,D(0))
    B(2,"planes_set_refuse")  # unsigned includes signed negative
    G("ident",D(0));c.imm("cmp",1,D(0));B(5,"planes_set_refuse")
    c.imm("cmp",COUNT,D(0));B(2,"planes_set_refuse")
    B(1,"planes_live")
    c.move(A(7),A(2));c.tst(D(0));B(7,"planes_set_refuse")
    B(1,"planes_active")
    c.move(A(7),A(2));c.tst(D(0));B(7,"planes_set_refuse")

    # A new owner+epoch invalidates the old per-Bob drawing preferences.
    # This is a fixed 512-byte static settings area, not another P5d.
    c.lea(0,ROOT)
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"planes_clear_epoch")
    c.move(M(0,R["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(7,"planes_write")
    L("planes_clear_epoch")
    c.lea(0,TABLE)
    c.move(I(COUNT),D(7));c.move(I(0),D(1))
    L("planes_zero_next")
    c.move(D(1),POST(0))
    c.quick(1,D(7),sub=True);B(6,"planes_zero_next")
    c.lea(0,ROOT)
    c.move(A(5),M(0,R["owner"]))
    G("epoch",D(0));c.move(D(0),M(0,R["epoch"]))

    L("planes_write")
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.shift(0,2,left=True) # 4*(ID-1), no overflow for 128
    c.lea(1,TABLE)
    c.raw("d3c0")           # ADDA.L D0,A1
    G("mask",D(0))
    c.raw("0a0000ff")       # EORI.B #$FF,D0; invert 8-bit mask
    c.move(D(0),M(1,0))
    S(I(1),"result")
    B(0,"planes_set_return")
    L("planes_set_refuse")
    S(I(0),"result")
    L("planes_set_return")
    ret()

    frame(READ)
    S(D(3),"ident")
    S(I(-1),"result")
    G("ident",D(0));c.imm("cmp",1,D(0))
    B(5,"planes_read_return")
    c.imm("cmp",COUNT,D(0));B(2,"planes_read_return")
    B(1,"planes_live")
    c.move(A(7),A(2));c.tst(D(0));B(7,"planes_read_return")
    B(1,"planes_active")
    c.move(A(7),A(2));c.tst(D(0));B(7,"planes_read_return")
    S(I(255),"result") # unconfigured/new screen: all destination planes
    c.lea(0,ROOT)
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"planes_read_return")
    c.move(M(0,R["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"planes_read_return")
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.shift(0,2,left=True)
    c.lea(1,TABLE);c.raw("d3c0")
    c.move(M(1,0),D(0))
    c.imm("cmp",255,D(0));B(2,"planes_read_corrupt")
    c.raw("0a0000ff")
    S(D(0),"result")
    B(0,"planes_read_return")
    L("planes_read_corrupt")
    S(I(-1),"result")
    L("planes_read_return")
    ret()

    L(ROOT);c.raw("00"*8)
    L(TABLE);c.raw("00"*(COUNT*SLOT_BYTES))
    native=c.out()
    if (not native.startswith(base)
        or c.labels["planes_live"]!=len(base)
        or c.labels[TABLE]+COUNT*SLOT_BYTES!=len(native)
        or len(native)&1 or len(native)>=65534):
        raise ValueError("G5-015 Planes must append in the ONE P5d root")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entries={SET:c.labels[SET]-len(dispatch),
                 READ:c.labels[READ]-len(dispatch)},
        mode_root=c.labels[ROOT]-len(dispatch),
        mask_table=c.labels[TABLE]-len(dispatch),
        slots=COUNT,table_bytes=COUNT*SLOT_BYTES,
        mode="0=write nothing; 255=all planes; inverted zero=default255",
        lifetime="B8/P5lb owner+epoch, Bob Off retains selection",
        source_validation="active P5d and P5h all AGBO stamps",
        public="PENDING; real B7 RastPort.Mask NOT yet wired",
        installable=False,gates="CPU OS model; true B/C/D/DMA untested")
