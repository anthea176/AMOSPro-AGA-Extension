#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE Aga Limit Bob rectangle setter for IDs 0..128.

D3=H, A3 -> W,Y,X,N (four LONGs) as historical P1d GetP ABI.
Always consumes 16 bytes from A3, even on rejection. D3=1/0 D2=0.
Configured rectangles are signed 32-bit [X,right) x [Y,bottom)
with strictly positive W,H and overflow checks; four zero coordinates
clear one specific slot. ID 0 = global, 1..128 = individual Bob.

The 129x16-byte screen settings table is NOT another P5d Bob table,
does not duplicate X/Y/image/bank or allocate a second P5d owner. It
is reset lazily on a genuine P5lb/B8 owner/epoch change after the
source P5lc guard accepts a B5 IDLE screen. An invalid request never
mutates the existing table or root. No 320x256x8 or alignment limit.
This is ONLY the native configuration PREPARATION: no B7 clipping hook
and NO public AP20 token until actual 128-Bob paint/collision clip uses
both configured global and per-ID limits.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

ENTRY="g5_015_limit_bob_set_128_private_entry"
ROOT="g5_015_limit_owner_epoch_root"
TABLE="g5_015_limit_rectangles_0_128"
MAX_ID=128
RECT_BYTES=16
TABLE_BYTES=(MAX_ID+1)*RECT_BYTES
R=dict(owner=0,epoch=4)
FRAME=80
F=dict(h=0,w=4,y=8,x=12,n=16,epoch=20,right=24,bottom=28)
assert TABLE_BYTES==2064 and max(F.values())+4<=FRAME

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lc_consumer_guard","p5lb_state","b8_service_root")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=62000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)):
        raise ValueError("G5 Limit Bob requires source P5lc/P5lb/B8 same owner")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,field):c.move(src,M(2,F[field]))
    def G(field,dst):c.move(M(2,F[field]),dst)
    def pc_call(label):
        at=len(c.b);delta=len(dispatch)+source_labels[label]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(label,reg=0):
        at=len(c.b);delta=len(dispatch)+source_labels[label]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.word(0x41fb|(reg<<9));c.word(0x0170)
        c.raw(pack(">i",delta).hex())
    def refuse_or_accept(ok):
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf77f7"+("760174004e75" if ok else "760074004e75"))

    L(ENTRY)
    c.raw("48e7efee")   # preserve D0,D1,D4..D7 and A0..A2,A4..A6
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"h")
    for field in ("w","y","x","n"):
        c.move(POST(3),D(0));S(D(0),field)

    G("n",D(0));c.imm("cmp",MAX_ID,D(0))
    B(2,"limit_refuse")        # above128 OR negative N
    G("w",D(0));c.tst(D(0))
    B(7,"limit_reset_request")
    B(15,"limit_refuse")       # W <=0 (zero handled above)
    G("h",D(0));c.tst(D(0))
    B(15,"limit_refuse")       # H <=0
    G("x",D(0));G("w",D(1))
    c.alu("add",D(1),0)        # right = X + W, signed
    B(9,"limit_refuse")        # signed overflow must not wrap
    S(D(0),"right")
    G("y",D(0));G("h",D(1))
    c.alu("add",D(1),0)        # bottom = Y + H
    B(9,"limit_refuse")
    S(D(0),"bottom")
    B(0,"limit_checked_rect")
    L("limit_reset_request")
    for field in ("x","y","h"):
        G(field,D(0));c.tst(D(0));B(6,"limit_refuse")
    for field in ("x","y","right","bottom"):
        S(I(0),field)

    L("limit_checked_rect")
    # Validate genuine screen B5 IDLE/P5d owner/B8 epoch BEFORE root or
    # table write. Like P5lc, do not claim independent snapshot ownership.
    pc_call("p5lc_consumer_guard")
    c.move(A(7),A(2))
    c.tst(D(0));B(7,"limit_refuse")
    pc_lea("p5lb_state")
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"limit_refuse");c.tst(D(0));B(7,"limit_refuse")
    c.move(M(0,P5LB["epoch"]),D(0))
    c.tst(D(0));B(7,"limit_refuse")
    S(D(0),"epoch")
    pc_lea("b8_service_root",1)
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"limit_refuse")
    c.move(M(1,B8["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"limit_refuse")

    # New screen/epoch: invalidate 129 stale rectangles atomically from
    # this serialized AMOS caller BEFORE writing the selected slot.
    c.lea(0,ROOT)
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"limit_reset_all")
    c.move(M(0,R["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(7,"limit_store")
    L("limit_reset_all")
    c.lea(0,TABLE)
    c.move(I(TABLE_BYTES//4),D(7))
    c.move(I(0),D(1))
    L("limit_zero_next")
    c.move(D(1),POST(0))
    c.quick(1,D(7),sub=True)
    B(6,"limit_zero_next")
    c.lea(0,ROOT)
    c.move(A(5),M(0,R["owner"]))
    G("epoch",D(0));c.move(D(0),M(0,R["epoch"]))

    L("limit_store")
    G("n",D(0));c.shift(0,4,left=True) # N*16, IDs0..128 only
    c.lea(1,TABLE)
    c.raw("d3c0")             # ADDA.L D0,A1
    for field,off in (("x",0),("y",4),("right",8),("bottom",12)):
        G(field,D(0));c.move(D(0),M(1,off))
    L("limit_accept")
    refuse_or_accept(True)
    L("limit_refuse")
    refuse_or_accept(False)
    L(ROOT);c.raw("00"*8)
    L(TABLE);c.raw("00"*TABLE_BYTES)
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
        or c.labels[TABLE]+TABLE_BYTES!=len(native)
        or len(native)&1 or len(native)>=65534):
        raise ValueError("G5-015 Limit rectangle table must append to ONE native root")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        root=c.labels[ROOT]-len(dispatch),
        table=c.labels[TABLE]-len(dispatch),
        max_id=MAX_ID,rect_bytes=RECT_BYTES,
        table_bytes=TABLE_BYTES,screen_slots=129,
        ownership="shared P5lb/B8, no 2nd P5d table or allocation",
        signed="32-bit exclusive right/bottom; reject overflow",
        public="PENDING; B7 actual painter/collision do NOT clip yet",
        installable=False,gates="CPU OS model only; B/C/D/DMA NOT EXECUTED")
