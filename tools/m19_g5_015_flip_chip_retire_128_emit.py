#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private G5/0.15 one-shot P2b Chip variant retirement with real WaitBlit.

D3=1 success / 0 refusal; A0 points to the engine-owned, never externally
supplied, 36-byte P0j-format descriptor returned by the source-verified
G5 Flip materializer. A5 is the live P5lb/B8 AMOS owner. No A3 pops;
D2=0 and the other AMOS registers remain unchanged.

This is NOT a generic FreeMem command. A0 MUST be the private result of a
successful m19_g5_015_flip_p0j_chip_128_emit stage in the same serialized
screen lifetime. The descriptor alone is not an unforgeable allocation
ticket: no public API or untrusted/AMOS-supplied pointer can call here.

Validate the unchanged P5lb/B8 screen owner and epoch, the source AGA
graphics.library base, canonical P0j variant geometry, and BOTH endpoints
of its exact MEMF_CHIP allocation. WaitBlit is ALWAYS called before
FreeMem(-210) and the successful descriptor is zeroed in full, preventing
the same caller from releasing it twice. Any refusal leaves the descriptor
and block intact so the trusted owner can retry after repairing context.

No second 128-Bob table or cache. This does not yet link B7/Col and does
not prove actual Amiga DMA/AMOS Runtime/Compiler or real OS behavior.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_p0j_swap_barrier_emit import STATE_A5

ENTRY="g5_015_flip_chip_retire_waitblit_128_private_entry"
PRE_WAIT="g5_015_flip_chip_retire_before_waitblit"
POST_WAIT="g5_015_flip_chip_retire_after_waitblit"
FRAME=96
DESCRIPTOR_BYTES=36
MAX_BYTES=16*1024*1024
F=dict(desc=0,block=4,size=8,state=12,gfx=16,epoch=20,
       color=24,result=28)


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lb_state","b8_service_root")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or not source_prefix or len(base)>=64500
        or any(k not in source_labels or not 0<=source_labels[k]<len(source_prefix)
               or source_labels[k]&1 for k in required)):
        raise ValueError("G5 Flip Chip retirement needs exact P5lb/B8 owner")
    c=Code()
    c.raw(base.hex())
    B,L=c.branch,c.label

    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def pc_lea(key,reg):
        at=len(c.b)
        delta=len(dispatch)+source_labels[key]-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 Flip retirement PC32 source out of range")
        c.word(0x41fb | reg<<9)
        c.word(0x0170)
        c.raw(pack(">i",delta).hex())
    def mapped(key,last,chip=False):
        for extra in (0,last):
            G(key,D(0))
            c.tst(D(0));B(7,"flip_retire_refuse")
            if extra:
                c.imm("add",extra,D(0))
                B(5,"flip_retire_refuse")
            c.move(D(0),A(1))
            c.raw("2c780004") # ExecBase from AbsExecBase
            c.call_os(-534)   # TypeOfMem on each endpoint
            if chip:
                c.imm("and",2,D(0))
            c.tst(D(0));B(7,"flip_retire_refuse")

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(A(0),"desc")
    S(I(0),"result")
    # Use the exact source-owned live screen identity, not a caller gfx.
    pc_lea("p5lb_state",0)
    c.move(M(0,P5LB["owner"]),D(0))
    c.tst(D(0));B(7,"flip_retire_refuse")
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_retire_refuse")
    c.move(M(0,P5LB["epoch"]),D(4))
    c.tst(D(4));B(7,"flip_retire_refuse")
    S(D(4),"epoch")
    pc_lea("b8_service_root",0)
    c.move(M(0,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_retire_refuse")
    c.move(M(0,B8["epoch"]),D(0))
    c.alu("cmp",D(4),0)
    B(6,"flip_retire_refuse")

    # The returned P0j variant descriptor exists ONLY in private engine
    # scratch and is never an AMOS-visible address or object bank pointer.
    mapped("desc",DESCRIPTOR_BYTES-1)
    G("desc",A(4))
    c.move(M(4,28),D(0));S(D(0),"block")
    c.tst(D(0));B(7,"flip_retire_refuse")
    c.alu("cmp",M(4,0),0)
    B(6,"flip_retire_refuse") # only canonical P2b block==pixels
    c.move(M(4,32),D(0));S(D(0),"size")
    c.tst(D(0));B(7,"flip_retire_refuse")
    c.imm("cmp",MAX_BYTES,D(0))
    B(2,"flip_retire_refuse")
    c.imm("and",1,D(0))
    B(6,"flip_retire_refuse") # FreeMem requires positive even extent
    for off in (8,12,16,24):
        c.move(M(4,off),D(0))
        c.tst(D(0));B(7,"flip_retire_refuse")
    c.move(M(4,20),D(0))
    c.imm("cmp",1,D(0));B(5,"flip_retire_refuse")
    c.imm("cmp",8,D(0));B(2,"flip_retire_refuse")
    c.move(M(4,24),D(6))
    c.move(M(4,20),D(4))
    c.raw("4c046000") # MULU.L D4,D6; plane bytes verified below
    S(D(6),"color")
    c.tst(D(6));B(7,"flip_retire_refuse")
    c.imm("cmp",MAX_BYTES,D(6));B(2,"flip_retire_refuse")
    c.move(M(4,4),D(0))
    c.tst(D(0))
    B(7,"flip_retire_plain")
    G("block",D(1))
    c.alu("add",D(6),1);B(5,"flip_retire_refuse")
    c.alu("cmp",D(0),1);B(6,"flip_retire_refuse")
    c.move(M(4,24),D(4))
    c.alu("add",D(4),6);B(5,"flip_retire_refuse")
    L("flip_retire_plain")
    G("size",D(0));c.alu("cmp",D(6),0)
    B(6,"flip_retire_refuse")
    G("block",D(0));G("size",D(4))
    c.alu("add",D(4),0);B(5,"flip_retire_refuse")
    c.quick(1,D(0),sub=True)
    S(D(0),"color")  # exclusive-end minus 1, for CHIP check
    mapped("block",0,chip=True)
    G("color",D(0))
    c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
    c.imm("and",2,D(0))
    B(7,"flip_retire_refuse")

    # Derive graphics.library base from the real AGA state. Keep the
    # allocation intact on missing/stale/foreign screen, for retry.
    c.move(M(5,STATE_A5),D(0));S(D(0),"state")
    mapped("state",11)
    G("state",A(0));c.move(M(0,8),D(0));S(D(0),"gfx")
    mapped("gfx",3)

    # Quiesce even when the frame latch is B5 READY or DIRTY. WaitBlit
    # is the OS/graphics.library synchronization contract, not VBL.
    L(PRE_WAIT)
    G("gfx",A(6))
    c.call_os(-228) # graphics.library WaitBlit()
    L(POST_WAIT)
    G("size",D(0))
    G("block",A(1))
    c.raw("2c780004") # ExecBase after GfxBase WaitBlit
    c.call_os(-210)   # Exec FreeMem(block,exact size)

    # A succeeded FreeMem transfers no ownership back to B7: destroy the
    # engine scratch receipt to prevent accidental same-address double free.
    G("desc",A(0))
    for _ in range(DESCRIPTOR_BYTES//4):
        c.move(I(0),POST(0))
    S(I(1),"result")
    L("flip_retire_refuse")
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 Flip variant retirement must append in one source root")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        entry=c.labels[ENTRY]-len(dispatch),
        pre_wait=c.labels[PRE_WAIT]-len(dispatch),
        post_wait=c.labels[POST_WAIT]-len(dispatch),
        added_bytes=len(native)-len(base),
        descriptor_bytes=DESCRIPTOR_BYTES,
        capacity=128,source_owner="P5lb/B8 epoch and A5 AGA state",
        release="graphics.library WaitBlit BEFORE Exec FreeMem(-210)",
        descriptor="trusted P2b stage result, NOT unforgeable/public input",
        no_double_free="zero entire private 36B receipt on success",
        failure="no mutation, no FreeMem on failed preflight",
        b5="READY/DIRTY allowed for cleanup after pending DMA",
        no_second_cache=True,public="PENDING; B7 and Col not yet linked",
        installable=False,
        gates="modeled MC68020/OS only; real Runtime/Compiler/DMA NOT EXECUTED")
