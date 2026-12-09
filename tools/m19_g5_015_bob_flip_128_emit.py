#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE Aga Bob Flip mode 0..3, active P5d IDs 1..128.

D3=orientation 0 normal,1 horizontal,2 vertical,3 both; A3 -> BobID
one LONG, D3=1/0 with A3+4 always, preserving AMOS registers. The
private read D3=ID returns orientation 0..3, -1 if source ID/ownership
invalid. A per-screen P5lb/B8 owner+epoch root and 128 four-byte mode
slots hold only draw configuration, not a second P5d object/AGBO cache.
The first valid setter in a new epoch resets all 128 modes; Bob Off/On
keeps the mode on the same live screen.

Historical P2b Flip also transforms hotspot, Chip image+mask variants,
collisions and display. NONE of those consumers is routed yet: this
source only establishes the source-checked orientation selector,
without allocating Chip or changing the B7 Safe Painter or public
AMOS tokens. Tests in Unicorn are not real Runtime/Compiler/DMA.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

SET="g5_015_bob_flip_set_128_private_entry"
READ="g5_015_bob_flip_read_128_private_entry"
ROOT="g5_015_bob_flip_owner_epoch_root"
TABLE="g5_015_bob_flip_orientation_1_128"
R=dict(owner=0,epoch=4)
COUNT=128
SLOT_BYTES=4
FRAME=96
F=dict(mode=0,ident=4,epoch=8,result=12)

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lc_consumer_guard","frame_agbo_full_128_entry",
              "object_root","p5lb_state","b8_service_root")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=61000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)):
        raise ValueError("G5-015 Flip requires EXACT one P5d/P5h/P5lb/B8 root")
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
    L("flip_live")
    pc_call("p5lc_consumer_guard")
    c.tst(D(0));B(7,"flip_live_bad")
    pc_lea("p5lb_state")
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_live_bad");c.tst(D(0));B(7,"flip_live_bad")
    c.move(M(0,P5LB["epoch"]),D(0));c.tst(D(0))
    B(7,"flip_live_bad");S(D(0),"epoch")
    pc_lea("b8_service_root",1)
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_live_bad")
    c.move(M(1,B8["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"flip_live_bad")
    c.move(I(1),D(0));c.raw("4e75")
    L("flip_live_bad")
    c.move(I(0),D(0));c.raw("4e75")

    # Exact active P5d slot for the supplied 1..128 ID. After the
    # single-record active flag, P5h checks *all* source AGBO stamps
    # before allowing a configuration decision on potentially stale data.
    L("flip_active")
    pc_lea("object_root")
    c.move(M(0,4),D(0))
    c.tst(D(0));B(7,"flip_active_bad")
    c.move(D(0),A(4))
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.move(D(0),D(1))
    c.shift(0,4,left=True);c.shift(1,3,left=True)
    c.alu("add",D(1),0)
    c.raw("d9c0")            # ADDA.L (ID-1)*24,A4
    c.imm("cmp",1,M(4,16));B(6,"flip_active_bad")
    pc_call("frame_agbo_full_128_entry")
    c.tst(D(3));B(7,"flip_active_bad")
    c.move(I(1),D(0));c.raw("4e75")
    L("flip_active_bad")
    c.move(I(0),D(0));c.raw("4e75")

    frame(SET)
    S(D(3),"mode")
    c.move(POST(3),D(0));S(D(0),"ident")
    G("mode",D(0));c.imm("cmp",3,D(0))
    B(2,"flip_set_refuse")  # unsigned includes signed negative
    G("ident",D(0));c.imm("cmp",1,D(0));B(5,"flip_set_refuse")
    c.imm("cmp",COUNT,D(0));B(2,"flip_set_refuse")
    B(1,"flip_live")
    c.move(A(7),A(2));c.tst(D(0));B(7,"flip_set_refuse")
    B(1,"flip_active")
    c.move(A(7),A(2));c.tst(D(0));B(7,"flip_set_refuse")

    # A new owner+epoch invalidates the old per-Bob drawing preferences.
    # This is a fixed 512-byte static settings area, not another P5d.
    c.lea(0,ROOT)
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_clear_epoch")
    c.move(M(0,R["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(7,"flip_write")
    L("flip_clear_epoch")
    c.lea(0,TABLE)
    c.move(I(COUNT),D(7));c.move(I(0),D(1))
    L("flip_zero_next")
    c.move(D(1),POST(0))
    c.quick(1,D(7),sub=True);B(6,"flip_zero_next")
    c.lea(0,ROOT)
    c.move(A(5),M(0,R["owner"]))
    G("epoch",D(0));c.move(D(0),M(0,R["epoch"]))

    L("flip_write")
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.shift(0,2,left=True) # 4*(ID-1), no overflow for 128
    c.lea(1,TABLE)
    c.raw("d3c0")           # ADDA.L D0,A1
    G("mode",D(0))
    c.move(D(0),M(1,0))
    S(I(1),"result")
    B(0,"flip_set_return")
    L("flip_set_refuse")
    S(I(0),"result")
    L("flip_set_return")
    ret()

    frame(READ)
    S(D(3),"ident")
    S(I(-1),"result")
    G("ident",D(0));c.imm("cmp",1,D(0))
    B(5,"flip_read_return")
    c.imm("cmp",COUNT,D(0));B(2,"flip_read_return")
    B(1,"flip_live")
    c.move(A(7),A(2));c.tst(D(0));B(7,"flip_read_return")
    B(1,"flip_active")
    c.move(A(7),A(2));c.tst(D(0));B(7,"flip_read_return")
    S(I(0),"result") # unconfigured/new screen: all destination flip
    c.lea(0,ROOT)
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_read_return")
    c.move(M(0,R["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"flip_read_return")
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.shift(0,2,left=True)
    c.lea(1,TABLE);c.raw("d3c0")
    c.move(M(1,0),D(0))
    c.imm("cmp",3,D(0));B(2,"flip_read_corrupt")
    S(D(0),"result")
    B(0,"flip_read_return")
    L("flip_read_corrupt")
    S(I(-1),"result")
    L("flip_read_return")
    ret()

    L(ROOT);c.raw("00"*8)
    L(TABLE);c.raw("00"*(COUNT*SLOT_BYTES))
    native=c.out()
    if (not native.startswith(base)
        or c.labels["flip_live"]!=len(base)
        or c.labels[TABLE]+COUNT*SLOT_BYTES!=len(native)
        or len(native)&1 or len(native)>=65534):
        raise ValueError("G5-015 Flip must append in the ONE P5d root")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entries={SET:c.labels[SET]-len(dispatch),
                 READ:c.labels[READ]-len(dispatch)},
        mode_root=c.labels[ROOT]-len(dispatch),
        mode_table=c.labels[TABLE]-len(dispatch),
        slots=COUNT,table_bytes=COUNT*SLOT_BYTES,
        orientation="0 normal, 1 horizontal, 2 vertical, 3 combined",
        lifetime="B8/P5lb owner+epoch, Bob Off retains orientation",
        source_validation="active P5d and P5h all AGBO stamps",
        public="PENDING; B7 Chip variant/hotspot/Col not yet wired",
        installable=False,gates="CPU OS model; true B/C/D/DMA untested")
