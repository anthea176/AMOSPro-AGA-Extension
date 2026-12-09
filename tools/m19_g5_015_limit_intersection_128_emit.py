#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE read-only 128-ID global/local rectangle intersection.

D3=Bob ID 1..128; A0=input [left,top,right,bottom] signed LONGs,
A1=output 16-byte region. Result D3=1 visible (writes all four longs),
0 empty (no write), -1 invalid owner/ID/pointer/B5/B8 (no write);
D2=0, all other AMOS registers preserved, no A3 pops.

Requires original source P5lc/P5lb/B8 IDLE screen owner+epoch. When
the private Limit table belongs to a previous screen/epoch its whole
configuration is ignored, without modifying or resurrecting it.
Both slot 0 (global) and slot N (local) are intersected. Four zeroes
mean an unconfigured rectangle; a legal exclusive right=0 is NOT an
empty marker unless its left is also equal to right. Bounds are signed
LONG comparisons, not 16-pixel OCS clipping or fixed 320x256 limits.

This is geometry ONLY: the caller provides a validated source rectangle
(e.g. already screen-clipped by the existing B7 painter). No AGBO image
scan, pixel copy, Blitter, collision or public token is performed.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_g5_015_limit_bob_128_emit import (
    TABLE as LIMIT_TABLE, ROOT as LIMIT_ROOT, R as LIMIT_R,
    MAX_ID, TABLE_BYTES,
)

ENTRY="g5_015_limit_intersection_128_private_entry"
FRAME=96
F=dict(ident=0,src=4,dst=8,epoch=12,
       left=16,top=20,right=24,bottom=28)

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         limit_labels:dict[str,int],with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lc_consumer_guard","p5lb_state","b8_service_root")
    limits=(LIMIT_TABLE,LIMIT_ROOT)
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=61000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)
        or any(k not in limit_labels for k in limits)
        # Limit labels are native byte positions INCLUDING DISPATCH_V2,
        # unlike original P5s source labels that exclude that prefix.
        or any(not len(dispatch)+len(source_prefix)<=limit_labels[k]<len(base)
               for k in limits)
        or limit_labels[LIMIT_TABLE]+TABLE_BYTES!=len(base)):
        raise ValueError("G5 Limit intersection requires exact prior 129-rectangle table")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(label):
        at=len(c.b);delta=len(dispatch)+source_labels[label]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(off,reg=0,*,source_relative=False):
        at=len(c.b)
        # Source P5s uses offsets inside the native after DISPATCH_V2;
        # labels returned by the appended Limit emitter are already
        # absolute byte offsets inside c.b and MUST NOT be rebased twice.
        target=off+(len(dispatch) if source_relative else 0)
        delta=target-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.word(0x41fb|(reg<<9));c.word(0x0170)
        c.raw(pack(">i",delta).hex())
    def mapped(key):
        G(key,D(0))
        c.tst(D(0));B(7,"limit_intersection_bad")
        c.move(D(0),D(1));c.imm("and",1,D(1))
        B(6,"limit_intersection_bad")
        for extra in (0,15):
            G(key,D(0))
            if extra:c.imm("add",extra,D(0));B(5,"limit_intersection_bad")
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,"limit_intersection_bad")
    def end(label,value):
        L(label)
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf7fff")
        c.raw(("760174004e75" if value==1 else
               "760074004e75" if value==0 else
               "76ff74004e75"))

    L(ENTRY)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"ident");S(A(0),"src");S(A(1),"dst")
    G("ident",D(0));c.imm("cmp",1,D(0));B(5,"limit_intersection_bad")
    c.imm("cmp",MAX_ID,D(0));B(2,"limit_intersection_bad")
    mapped("src");mapped("dst")

    pc_call("p5lc_consumer_guard")
    c.move(A(7),A(2))
    c.tst(D(0));B(7,"limit_intersection_bad")
    pc_lea(source_labels["p5lb_state"],source_relative=True)
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"limit_intersection_bad");c.tst(D(0));B(7,"limit_intersection_bad")
    c.move(M(0,P5LB["epoch"]),D(0))
    c.tst(D(0));B(7,"limit_intersection_bad")
    S(D(0),"epoch")
    pc_lea(source_labels["b8_service_root"],1,source_relative=True)
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"limit_intersection_bad")
    c.move(M(1,B8["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"limit_intersection_bad")

    G("src",A(0))
    for k,off in (("left",0),("top",4),("right",8),("bottom",12)):
        c.move(M(0,off),D(0));S(D(0),k)
    # Empty input is not a malformed pointer; return 0 without output.
    G("left",D(0));G("right",D(1))
    c.alu("cmp",D(1),0);B(12,"limit_intersection_empty")
    G("top",D(0));G("bottom",D(1))
    c.alu("cmp",D(1),0);B(12,"limit_intersection_empty")

    # Exact per-screen Limit owner/epoch. Stale settings are ignored.
    pc_lea(limit_labels[LIMIT_ROOT])
    c.move(M(0,LIMIT_R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"limit_intersection_emit")
    c.move(M(0,LIMIT_R["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0)
    B(6,"limit_intersection_emit")

    pc_lea(limit_labels[LIMIT_TABLE])
    B(1,"limit_intersection_one")
    G("ident",D(0));c.shift(0,4,left=True)
    pc_lea(limit_labels[LIMIT_TABLE])
    c.raw("d1c0") # ADDA.L BobID*16,A0
    B(1,"limit_intersection_one")

    # Reject invisible intersections before any partial output write.
    L("limit_intersection_emit")
    G("left",D(0));G("right",D(1))
    c.alu("cmp",D(1),0);B(12,"limit_intersection_empty")
    G("top",D(0));G("bottom",D(1))
    c.alu("cmp",D(1),0);B(12,"limit_intersection_empty")
    G("dst",A(1))
    for k,off in (("left",0),("top",4),("right",8),("bottom",12)):
        G(k,D(0));c.move(D(0),M(1,off))
    B(0,"limit_intersection_accept")

    # Private BSR helper, with A0=configured slot, A2=caller FRAME.
    # No arithmetic on signed endpoints: only BLT/BGT comparisons.
    L("limit_intersection_one")
    c.move(M(0,0),D(0))
    c.alu("cmp",M(0,8),0)
    B(7,"limit_intersection_one_return") # no rectangle (all zeros)
    for k,off,branch in (("left",0,13),("top",4,13),
                         ("right",8,14),("bottom",12,14)):
        G(k,D(0))
        c.alu("cmp",M(0,off),0)
        B(branch,"limit_intersection_set_"+k)
        B(0,"limit_intersection_done_"+k)
        L("limit_intersection_set_"+k)
        c.move(M(0,off),D(0));S(D(0),k)
        L("limit_intersection_done_"+k)
    L("limit_intersection_one_return")
    c.raw("4e75")
    end("limit_intersection_empty",0)
    end("limit_intersection_bad",-1)
    end("limit_intersection_accept",1)
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5-015 Limit intersection must append on one P5d root")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        max_id=128,global_and_local=True,
        rectangle="signed LONG exclusive right/bottom, no width assumption",
        mutation="WRITE OUTPUT ONLY if visible; never mutate limit/P5d/B8",
        status="1 visible; 0 empty; -1 invalid/stale owner",
        public="PENDING; B7 painter and collision remain unmodified",
        installable=False,gates="CPU OS model only; true B/C/D/DMA untested")
