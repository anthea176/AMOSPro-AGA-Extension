#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE Priority mode, bound to source P5lb/B8 screen epoch.

AMOS-shaped D3 mode 0..3 setter returns 1/0, no A3 pops. Read helper
returns D3=current mode 0..3 or 0xffffffff on invalid owner/B5/B8.
A small static 12-byte owner/epoch/mode root is NOT a second Bob table,
cache or allocation. Epoch/owner mismatch defaults to mode0 without
resurrecting settings from a closed screen. Both entries require B5
IDLE and the original source P5lc/P5k/P5lb/B8 owner guards.
No pixel, Chip, DMA or public AMOS token is changed at this stage.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

SET="g5_015_priority_mode_set_128_private_entry"
READ="g5_015_priority_mode_read_128_private_entry"
ROOT="g5_015_priority_mode_epoch_root"
R=dict(owner=0,epoch=4,mode=8)
FRAME=64
F=dict(mode=0,epoch=4,result=8)

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lc_consumer_guard","p5lb_state","b8_service_root")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=65000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)):
        raise ValueError("G5-015 Priority mode must share one P5lb/B8 owner")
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
    def begin(name):
        L(name)
        # Preserve D0/D1/D4..D7 and A0..A6; intentionally leave
        # D3 unsaved for the dynamic READ result (same AMOS D3 ABI).
        c.raw("48e7effe")
        c.word(0x4fef);c.word(-FRAME)
        c.move(A(7),A(2))
    def ret():
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf7ff774004e75") # restore except D3; D2=0, RTS

    # Private in-group helper, called with caller A2=local FRAME.
    # Require source P5lc/P5k IDLE, then both original epoch/owners.
    L("priority_mode_live")
    pc_call("p5lc_consumer_guard")
    # We were called by BSR: A7 contains a return address BELOW the
    # caller's local frame. Keep the caller's A2 intact, never copy SP
    # into A2 or the epoch write would overwrite the saved mode.
    c.tst(D(0));B(7,"priority_mode_bad")
    pc_lea("p5lb_state")
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"priority_mode_bad");c.tst(D(0));B(7,"priority_mode_bad")
    c.move(M(0,P5LB["epoch"]),D(0))
    c.tst(D(0));B(7,"priority_mode_bad")
    S(D(0),"epoch")
    pc_lea("b8_service_root",1)
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"priority_mode_bad")
    c.move(M(1,B8["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"priority_mode_bad")
    c.move(I(1),D(0));c.raw("4e75")
    L("priority_mode_bad")
    c.move(I(0),D(0));c.raw("4e75")

    begin(SET)
    S(D(3),"mode")
    G("mode",D(0));c.imm("cmp",3,D(0))
    B(2,"priority_mode_set_refuse") # BHI covers negatives
    B(1,"priority_mode_live")
    c.move(A(7),A(2))
    c.tst(D(0));B(7,"priority_mode_set_refuse")
    c.lea(0,ROOT)
    c.move(A(5),M(0,R["owner"]))
    G("epoch",D(0));c.move(D(0),M(0,R["epoch"]))
    G("mode",D(0));c.move(D(0),M(0,R["mode"]))
    c.move(I(1),D(3));ret()
    L("priority_mode_set_refuse")
    c.move(I(0),D(3));ret()

    begin(READ)
    S(I(-1),"result")
    B(1,"priority_mode_live")
    c.move(A(7),A(2))
    c.tst(D(0));B(7,"priority_mode_read_return")
    S(I(0),"result") # unconfigured/new screen: mode0
    c.lea(0,ROOT)
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"priority_mode_read_return")
    c.move(M(0,R["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"priority_mode_read_return")
    c.move(M(0,R["mode"]),D(0))
    c.imm("cmp",3,D(0));B(2,"priority_mode_read_corrupt")
    S(D(0),"result")
    B(0,"priority_mode_read_return")
    L("priority_mode_read_corrupt")
    S(I(-1),"result")
    L("priority_mode_read_return")
    G("result",D(3));ret()

    L(ROOT);c.raw("00"*12)
    native=c.out()
    if (not native.startswith(base) or
            c.labels["priority_mode_live"]!=len(base) or
            c.labels[SET]<=c.labels["priority_mode_live"] or
            c.labels[READ]<=c.labels[SET] or len(native)>=65534
            or len(native)&1):
        raise ValueError("G5-015 Priority mode source must append to existing native")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entries={SET:c.labels[SET]-len(dispatch),
                 READ:c.labels[READ]-len(dispatch)},
        mode_root=c.labels[ROOT]-len(dispatch),
        capacity=128,mode_count=4,
        epoch_guard="P5lc/P5lb+B8 physical owner and epoch, no stale mode",
        public="PENDING; no public Priority token nor Draw/Update rewiring",
        installable=False,gates="CPU OS model only; B/C/D/DMA NOT EXECUTED")
