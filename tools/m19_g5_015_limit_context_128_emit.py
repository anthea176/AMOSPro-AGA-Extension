#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE read-only live screen and Limit context for 128 Bobs.

A1: trusted contiguous 48-byte writable engine scratch; A5: AMOS.
D3=1 success / 0 refusal; D2=0, other registers and SP preserved.
Only on success publish width,height,Limit table (0 if stale/unset),
B8 epoch, AGA State, Screen, DBState, both physical BitMaps, front,
B5 status and depth. No caller geometry or limit pointer is accepted.

Use the SAME source P5d/P5k/P5lb/B8 owner and exact callback-derived
B5 guard. Read-only queries may use IDLE, or matching DIRTY/READY;
BUSY/unknown is refused. No SafePort/Blitter/page writes, even while
Safe is pending. This is serialized foreground code; TypeOfMem is not
a lifetime lock. The B8 epoch is local, not an OS allocation generation.
No public token, no new object table/cache or installed library.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_p5k_public_compat_128_emit import R as P5K,MARKER,PROLOGUE
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_p0j_swap_barrier_emit import G as B5,READY
from m19_g5_015_limit_bob_128_emit import (
    ROOT as LIMIT_ROOT,TABLE as LIMIT_TABLE,R as LIMIT_R,TABLE_BYTES)

ENTRY="g5_015_live_limit_context_128_private_entry"
CONTEXT_FIELDS=("width","height","table","epoch","state","screen","db",
                "bitmap0","bitmap1","front","status","depth")
CONTEXT_BYTES=4*len(CONTEXT_FIELDS)
F={k:4*i for i,k in enumerate(CONTEXT_FIELDS+(
    "out","owner","callback","callback_start","guard","sb0","sb1","bpr","rows"))}
FRAME=96
assert CONTEXT_BYTES==48 and max(F.values())+4<=FRAME

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         limit_labels:dict[str,int],guard_delta:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("life_preflight","p5k_registration_state","p5lb_state","b8_service_root")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or any(k not in source_labels or not 0<=source_labels[k]<len(source_prefix)
               for k in required)
        or any(k not in limit_labels or not len(dispatch)+len(source_prefix)
               <=limit_labels[k]<len(base) for k in (LIMIT_ROOT,LIMIT_TABLE))
        or limit_labels[LIMIT_ROOT]+8!=limit_labels[LIMIT_TABLE]
        or limit_labels[LIMIT_TABLE]+TABLE_BYTES>len(base)
        or not 8<=guard_delta<=65534 or guard_delta&1):
        raise ValueError("G5 live Limit context requires original P5k/B8/Limit owner")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(key):
        delta=len(dispatch)+source_labels[key]-(len(c.b)+2)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def lea(target,reg=0,*,source=True):
        delta=target+(len(dispatch) if source else 0)-(len(c.b)+2)
        c.word(0x41fb|(reg<<9));c.word(0x0170);c.raw(pack(">i",delta).hex())
    def root(key,reg=0):lea(source_labels[key],reg)
    def mapped(key,size):
        G(key,D(0));c.tst(D(0));B(7,"limit_ctx_bad")
        c.imm("and",1,D(0));B(6,"limit_ctx_bad")
        for extra in (0,size-1):
            G(key,D(0))
            if extra:c.imm("add",extra,D(0));B(5,"limit_ctx_bad")
            c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,"limit_ctx_bad")
    def match(key,reg,off):
        G(key,D(0));c.alu("cmp",M(reg,off),0);B(6,"limit_ctx_bad")
    def end(ok):
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf7fff"+("760174004e75" if ok else "760074004e75"))

    L(ENTRY)
    c.raw("48e7fffe");c.word(0x4fef);c.word(-FRAME);c.move(A(7),A(2))
    S(A(1),"out");S(A(5),"owner")
    mapped("out",CONTEXT_BYTES);mapped("owner",0x1cc)
    pc_call("life_preflight")
    c.move(A(7),A(2));c.tst(D(0));B(7,"limit_ctx_bad")

    # Authenticate the registered original B7 callback and exact B5 guard.
    root("p5k_registration_state")
    match("owner",0,P5K["owner"])
    c.move(M(0,P5K["callback"]),D(0));S(D(0),"callback")
    c.imm("sub",4,D(0));B(5,"limit_ctx_bad");S(D(0),"callback_start")
    mapped("callback_start",8)
    G("callback",A(0))
    c.imm("cmp",MARKER,M(0,-4));B(6,"limit_ctx_bad")
    c.imm("cmp",PROLOGUE,M(0,0));B(6,"limit_ctx_bad")
    G("callback",D(0));c.imm("sub",guard_delta,D(0));B(5,"limit_ctx_bad")
    S(D(0),"guard")
    root("p5k_registration_state");match("guard",0,P5K["guard_ptr"])
    mapped("guard",24)

    # Same P5lb/B8 identity, plus actual current AGA Screen and DB.
    root("p5lb_state");root("b8_service_root",1)
    match("owner",0,P5LB["owner"])
    for key in ("owner","epoch","screen","db","bitmap0","bitmap1"):
        c.move(M(0,P5LB[key]),D(0));c.alu("cmp",M(1,B8[key]),0)
        B(6,"limit_ctx_bad")
    c.move(M(1,B8["epoch"]),D(0));c.tst(D(0));B(7,"limit_ctx_bad")
    S(D(0),"epoch")
    c.move(M(5,0x1c8),D(0));S(D(0),"state");mapped("state",36)
    G("state",A(0))
    c.move(M(0,0),D(0));S(D(0),"screen")
    c.move(M(0,32),D(0));S(D(0),"db")
    for off,key in ((12,"width"),(16,"height"),(28,"depth")):
        c.move(M(0,off),D(0));c.tst(D(0));B(15,"limit_ctx_bad");S(D(0),key)
    G("depth",D(0));c.imm("cmp",8,D(0));B(2,"limit_ctx_bad")
    mapped("screen",1);mapped("db",24)
    root("b8_service_root");match("screen",0,B8["screen"]);match("db",0,B8["db"])

    G("db",A(0))
    c.move(M(0,8),D(0));c.imm("cmp",1,D(0));B(2,"limit_ctx_bad")
    S(D(0),"front")
    for off,key in ((0,"sb0"),(4,"sb1")):
        c.move(M(0,off),D(0));S(D(0),key)
    G("sb0",D(0));c.alu("cmp",M(2,F["sb1"]),0);B(7,"limit_ctx_bad")
    for sb,bm in (("sb0","bitmap0"),("sb1","bitmap1")):
        mapped(sb,4);G(sb,A(0));c.move(M(0,0),D(0));S(D(0),bm);mapped(bm,40)
        root("b8_service_root");match(bm,0,B8[bm])
    G("bitmap0",D(0));c.alu("cmp",M(2,F["bitmap1"]),0);B(7,"limit_ctx_bad")

    # Actual logical size must fit BOTH physical BitMaps. Match their
    # BPR/Rows/Depth and the originally bound snapshot byte capacity.
    G("bitmap0",A(0));G("bitmap1",A(1))
    c.move(M(0,0),D(0));c.alu("cmp",M(1,0),0);B(6,"limit_ctx_bad")
    for reg in (0,1):
        c.move(I(0),D(0));c.move(M(reg,5),D(0),"b")
        c.alu("cmp",M(2,F["depth"]),0);B(6,"limit_ctx_bad")
    c.move(I(0),D(0));c.move(M(0,0),D(0),"w")
    c.imm("cmp",2,D(0));B(5,"limit_ctx_bad");S(D(0),"bpr")
    c.imm("and",1,D(0));B(6,"limit_ctx_bad")
    G("bpr",D(0));c.shift(0,3,left=True)
    c.alu("cmp",M(2,F["width"]),0);B(5,"limit_ctx_bad")
    c.move(I(0),D(0));c.move(M(0,2),D(0),"w");S(D(0),"rows")
    c.alu("cmp",M(2,F["height"]),0);B(5,"limit_ctx_bad")
    G("bpr",D(0));G("rows",D(1));c.word(0xc0c1)
    G("depth",D(7));c.move(I(0),D(4))
    L("limit_ctx_size_loop")
    c.alu("add",D(0),4);B(5,"limit_ctx_bad")
    c.quick(1,D(7),sub=True);B(6,"limit_ctx_size_loop")
    root("b8_service_root")
    c.alu("cmp",M(0,B8["bytes"]),4);B(6,"limit_ctx_bad")

    # IDLE may retain fields after a successful original Swap.
    # DIRTY/READY must match all live values; BUSY is not a query.
    G("guard",A(0));c.move(M(0,B5["status"]),D(0));S(D(0),"status")
    c.tst(D(0));B(7,"limit_ctx_configuration")
    c.imm("cmp",READY,D(0));B(2,"limit_ctx_bad")
    for key in ("owner","state","db","front","screen"):
        match(key,0,B5[key])

    L("limit_ctx_configuration")
    S(I(0),"table")
    lea(limit_labels[LIMIT_ROOT],source=False)
    G("owner",D(0));c.alu("cmp",M(0,LIMIT_R["owner"]),0)
    B(6,"limit_ctx_commit")
    G("epoch",D(0));c.alu("cmp",M(0,LIMIT_R["epoch"]),0)
    B(6,"limit_ctx_commit")
    lea(limit_labels[LIMIT_TABLE],source=False);S(A(0),"table")
    L("limit_ctx_commit")
    G("out",A(0))
    for key in CONTEXT_FIELDS:
        G(key,D(0));c.move(D(0),POST(0))
    end(True)
    L("limit_ctx_bad");end(False)
    native=c.out()
    if not native.startswith(base) or c.labels[ENTRY]!=len(base) or len(native)&1 or len(native)>=65534:
        raise ValueError("G5 live Limit context must fit the single native root")
    return native,c.labels,dict(
        entry=c.labels[ENTRY]-len(dispatch),added_bytes=len(native)-len(base),
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        context_bytes=CONTEXT_BYTES,capacity=128,
        actual_screen_geometry=True,physical_bitmaps=True,owner_epoch=True,
        stale_limits_ignored=True,read_only=True,guard_delta=guard_delta,
        public="PENDING: B7 render clipping and public routes",
        installable=False,gates="MC68020 CPU model only; real B/C/D/DMA untested")
