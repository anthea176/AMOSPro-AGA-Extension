#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private G5/0.15 SINGLE Bob authentic origin -> P2b mirrored Chip stage.

D3=Bob ID 1..128, A0=trusted writable 116B result, A1=separate trusted
writable 116B temporary, A5=original AMOS owner. Returns D3=1/0,
D2=0, preserves A3 and all other AMOS registers. Both buffers are
engine-owned, aligned, mapped, disjoint, and never passed by an AMOS
program. No public token, second table/cache, B7 painter or Col route.

Original source stamp/AGBO hotspot and logical anchor are read by the
existing 80B P0f/P0j origin service. Modes 1..3 then pass that exact
original 36B P0j descriptor to the existing MEMF_CHIP P2b materializer.
That materializer rechecks the owner, Flip and original descriptor and
rolls back failed allocations. Only when BOTH succeed does this stage
publish all 116B: 80B original/source receipt + 36B mirrored Chip P0j.
The caller now owns the new P2b block and MUST use the same-screen
private WaitBlit/FreeMem retire service after any B7 DMA use.

Models do not prove OS DMA, real AMOS Runtime or Compiler operation.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST

ENTRY="g5_015_flip_source_to_chip_single_128_private_entry"
POST_ORIGIN="g5_015_flip_source_to_chip_after_origin_private"
OUTPUT_BYTES=116
ORIGIN_BYTES=80
P0J_BYTES=36
FRAME=32
F=dict(output=0,scratch=4,ident=8,result=12)


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         origin_entry:int,chip_entry:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
            or not source_prefix or len(base)>=64500
            or origin_entry==chip_entry
            or any(not len(source_prefix)<=off<len(base)-len(dispatch)
                   or off&1 for off in (origin_entry,chip_entry))):
        raise ValueError("G5 single Flip pipeline needs one exact P5d/P0j/P2b root")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def pc_call(off):
        at=len(c.b)
        delta=len(dispatch)+off-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 single Flip pipeline PC32 overflow")
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def mapped(key):
        G(key,D(0));c.tst(D(0));B(7,"flip_chain_refuse")
        c.imm("and",3,D(0));B(6,"flip_chain_refuse")
        for extra in (0,OUTPUT_BYTES-1):
            G(key,D(0))
            if extra:
                c.imm("add",extra,D(0));B(5,"flip_chain_refuse")
            c.move(D(0),A(1))
            c.raw("2c780004") # ExecBase from AbsExecBase
            c.call_os(-534)   # Exec TypeOfMem, both ends
            c.tst(D(0));B(7,"flip_chain_refuse")

    L(ENTRY)
    c.raw("48e7efee")  # same private AMOS contract as both callees
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(A(0),"output");S(A(1),"scratch")
    S(D(3),"ident");S(I(0),"result")
    G("ident",D(0));c.imm("cmp",1,D(0));B(5,"flip_chain_refuse")
    c.imm("cmp",128,D(0));B(2,"flip_chain_refuse")
    mapped("output");mapped("scratch")

    # Non-overlap includes both complete 116-byte spans. Reject before
    # either service touches a caller-provided private scratch pointer.
    G("output",D(0));G("scratch",D(1))
    c.alu("cmp",D(1),0);B(2,"flip_chain_output_above")
    c.alu("sub",D(0),1)
    c.imm("cmp",OUTPUT_BYTES,D(1));B(5,"flip_chain_refuse")
    B(0,"flip_chain_buffers_ok")
    L("flip_chain_output_above")
    c.alu("sub",D(1),0)
    c.imm("cmp",OUTPUT_BYTES,D(0));B(5,"flip_chain_refuse")
    L("flip_chain_buffers_ok")

    # P0f identity + original B7/P0j Chip + signed AGBO hotspot, for
    # exactly ONE Bob; the output stays private until P2b succeeds.
    G("scratch",A(0));G("ident",D(3))
    pc_call(origin_entry)
    c.move(A(7),A(2))
    L(POST_ORIGIN)
    c.imm("cmp",1,D(3));B(6,"flip_chain_refuse")
    G("scratch",A(4))
    c.move(M(4,ORIGIN_BYTES-4),D(0))
    c.imm("cmp",1,D(0));B(5,"flip_chain_refuse")
    c.imm("cmp",3,D(0));B(2,"flip_chain_refuse")

    # The P0j copy is the 36-byte record which the origin service
    # itself authenticated, never a descriptor supplied by the caller.
    G("scratch",D(0));c.imm("add",24,D(0));B(5,"flip_chain_refuse")
    c.move(D(0),A(0))
    G("scratch",D(0));c.imm("add",ORIGIN_BYTES,D(0))
    B(5,"flip_chain_refuse");c.move(D(0),A(1))
    G("ident",D(3));pc_call(chip_entry)
    c.move(A(7),A(2))
    c.imm("cmp",1,D(3));B(6,"flip_chain_refuse")

    # Materializer owns rollback on failure; after success no further
    # operation can refuse before publishing this complete private
    # ticket. Final B7/DMA ownership is intentionally NOT connected.
    G("output",A(1));G("scratch",A(4))
    for off in range(0,OUTPUT_BYTES,4):
        c.move(M(4,off),D(0));c.move(D(0),POST(1))
    S(I(1),"result")
    L("flip_chain_refuse")
    G("result",D(3));c.move(I(0),D(2))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 Flip single native chain must append inside P5d root")
    return native,{ENTRY:c.labels[ENTRY],POST_ORIGIN:c.labels[POST_ORIGIN]},dict(
        capacity=128,entry=c.labels[ENTRY]-len(dispatch),
        post_origin=c.labels[POST_ORIGIN]-len(dispatch),
        added_bytes=len(native)-len(base),
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        output_bytes=OUTPUT_BYTES,origin_bytes=ORIGIN_BYTES,
        descriptor_bytes=P0J_BYTES,
        no_second_bob=True,no_user_descriptors=True,
        output_atomic_on_failure=True,rollback="existing P2b materializer",
        lifetime="private P2b allocation requires WaitBlit/FreeMem retire",
        public="PENDING: not connected to P0d/B7 or Col",installable=False,
        gates="source/CPU only; AMOS B/C, real OS/DMA and D NOT EXECUTED")
