#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE real P0f/P0j Chip descriptor -> P2b mirror materializer.

Inputs: D3=current P5d Bob ID 1..128; A0=trusted 36B original
P0j descriptor from SAME source-owned P0f checked 120B pair; A1=trusted
engine-owned disjoint writable 36B output; A5=AMOS owner. Only a
currently active Flip mode 1..3 is accepted via the EXACT P5d/P5h/
P5lb/B8 private Flip READ source. No external mode/geometry is trusted.

The original P0j descriptor is checked for 1..8 planes, valid AGBO
16-pixel aligned stride, width/height, contiguous pixel+mask bytes and
bounds inside the original Chip allocation. Real Exec TypeOfMem tests
both original Chip endpoints. The exact source-pinned P2b CHIP routine
allocates MEMF_CHIP and mirrors all color planes and optional mask.

Before publication, recheck current P5d/Flip settings and the entire
36B source descriptor. On failure, free the new allocation (if any),
leave output byte-identical. On success, output the same nine LONG
P0j descriptor fields, with new pixel/mask/Chip block pointers. The
private caller OWNS the returned block and MUST WaitBlit before FreeMem
if it ever submits that block to B7: this source does NOT install the
lifecycle hooks, B7 painter, Col source or public Flip/Col token.

Input A0/A1 must come from trusted engine scratch, NEVER AMOS user
memory. No second Bob object table/cache or installed .Lib changes.
This is source/MC68020 only, NOT WinUAE Runtime B/Compiler C/DMA D.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_015_bob_flip_128_emit import READ as FLIP_READ

ENTRY="g5_015_flip_p0j_chip_128_private_entry"
POST_ALLOC="g5_015_flip_p0j_chip_after_alloc_private"
FRAME=160
SOURCE_BYTES=36
ORIG=80
F=dict(ident=0,source=4,output=8,mode=12,
       size=16,block=20,
       color_bytes=24,total=28,planes=32,
       image_end=36,allocation_end=40,result=44)
DIMS=(8,12,16,20,24)
assert ORIG+SOURCE_BYTES<=FRAME


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         flip_read_entry:int,chip_entry:int,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    offsets=(flip_read_entry,chip_entry)
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
            or not source_prefix or len(base)>=64500
            or any(not len(source_prefix)<=o<len(base)-len(dispatch)
                   or o&1 for o in offsets)
            or flip_read_entry==chip_entry):
        raise ValueError("G5 P0j Flip must use exact one P5d/P2b native root")
    c=Code()
    c.raw(base.hex())
    B,L=c.branch,c.label

    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def O(off,dst):c.move(M(2,ORIG+off),dst)
    def pc_call(off):
        at=len(c.b)
        delta=len(dispatch)+off-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 P0j Flip PC32 call overflow")
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def original_source_chip(off):
        O(off,D(0))
        c.tst(D(0));B(7,"flip_p0j_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004") # ExecBase from AbsExecBase
        c.call_os(-534)   # TypeOfMem
        c.imm("and",2,D(0))
        B(7,"flip_p0j_refuse")

    L(ENTRY)
    c.raw("48e7efee")  # preserve AMOS other than D2,D3; no A3 pops
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"ident")
    S(A(0),"source");S(A(1),"output")
    S(I(0),"result");S(I(0),"block");S(I(0),"size")

    # Exact source P5d/B8 identity, bank stamps, epoch and orientation.
    G("ident",D(3))
    pc_call(flip_read_entry)
    c.imm("cmp",1,D(3));B(5,"flip_p0j_refuse")
    c.imm("cmp",3,D(3));B(2,"flip_p0j_refuse")
    S(D(3),"mode")
    for key in ("source","output"):
        G(key,D(0))
        c.tst(D(0));B(7,"flip_p0j_refuse")
        c.imm("and",3,D(0));B(6,"flip_p0j_refuse")
    G("source",A(4))
    # Snapshot all nine original P0j LONGs; future validation never
    # trusts source pointer or directory a second time without checking.
    for off in range(0,SOURCE_BYTES,4):
        c.move(M(4,off),D(0));c.move(D(0),M(2,ORIG+off))

    for off in (8,12):
        O(off,D(0))
        c.tst(D(0));B(7,"flip_p0j_refuse")
        c.imm("cmp",32767,D(0));B(2,"flip_p0j_refuse")
    O(20,D(0))
    c.imm("cmp",1,D(0));B(5,"flip_p0j_refuse")
    c.imm("cmp",8,D(0));B(2,"flip_p0j_refuse")

    # AGBO planar stride: two bytes per 16-pixel word.
    O(8,D(0));c.imm("add",15,D(0))
    c.shift(0,4)
    c.shift(0,1,left=True)
    c.alu("cmp",M(2,ORIG+16),0)
    B(6,"flip_p0j_refuse")
    O(16,D(4));O(12,D(6))
    c.raw("4c046000")  # MULU.L D4,D6 -> expected bytes/plane
    c.alu("cmp",M(2,ORIG+24),6)
    B(6,"flip_p0j_refuse")
    O(20,D(4))
    c.raw("4c046000")  # MULU.L D4,D6 -> full color planes
    S(D(6),"color_bytes")
    O(4,D(0))
    c.tst(D(0));B(7,"flip_p0j_unmasked")
    S(I(1),"planes")
    O(0,D(1));c.alu("add",D(6),1)
    B(5,"flip_p0j_refuse")
    c.alu("cmp",D(0),1)
    B(6,"flip_p0j_refuse") # exact canonical mask adjacency
    O(24,D(0));c.alu("add",D(0),6)
    B(5,"flip_p0j_refuse")
    B(0,"flip_p0j_total")
    L("flip_p0j_unmasked")
    S(I(0),"planes")
    L("flip_p0j_total")
    c.tst(D(6));B(7,"flip_p0j_refuse")
    c.imm("cmp",16*1024*1024,D(6));B(2,"flip_p0j_refuse")
    S(D(6),"total")
    G("planes",D(4));O(20,D(0));c.alu("add",D(0),4)
    S(D(4),"planes") # color depth + optional mask

    # Source P0j Chip block must include the complete input pixel+mask
    # byte span. Both exclusive ends must be monotone (no 32-bit wrap).
    O(28,D(0));c.tst(D(0));B(7,"flip_p0j_refuse")
    c.alu("add",M(2,ORIG+32),0);B(5,"flip_p0j_refuse")
    S(D(0),"allocation_end")
    O(0,D(0));c.tst(D(0));B(7,"flip_p0j_refuse")
    O(28,D(4));c.alu("cmp",D(4),0)
    B(5,"flip_p0j_refuse")
    G("total",D(4));c.alu("add",D(4),0)
    B(5,"flip_p0j_refuse")
    S(D(0),"image_end")
    G("allocation_end",D(4));c.alu("cmp",D(4),0)
    B(2,"flip_p0j_refuse")
    original_source_chip(0)
    G("image_end",D(0));c.quick(1,D(0),sub=True)
    c.move(D(0),A(1))
    c.raw("2c780004")
    c.call_os(-534)
    c.imm("and",2,D(0))
    B(7,"flip_p0j_refuse")

    # Exact P2b materializer (AllocMem MEMF_CHIP + endpoint checks +
    # source-mirrored color AND optional alpha plane, with own rollback).
    O(0,A(0));O(8,D(0));O(12,D(1))
    G("planes",D(4));G("mode",D(5));G("total",D(6))
    c.raw("2c780004")
    pc_call(chip_entry)
    c.tst(D(3));B(7,"flip_p0j_refuse")
    S(A(1),"block");S(D(7),"size")
    G("size",D(0));c.alu("cmp",M(2,F["total"]),0)
    B(6,"flip_p0j_free_refuse")
    L(POST_ALLOC)

    # Revalidate live source owner/bank generation/active ID/Flip.
    G("ident",D(3))
    pc_call(flip_read_entry)
    c.alu("cmp",M(2,F["mode"]),3)
    B(6,"flip_p0j_free_refuse")
    G("source",A(4))
    for off in range(0,SOURCE_BYTES,4):
        c.move(M(4,off),D(0))
        c.alu("cmp",M(2,ORIG+off),0)
        B(6,"flip_p0j_free_refuse")

    # Atomic publication of a genuine 36B P0j-style Chip descriptor.
    # No extra persistent variant cache. Original Chip is unchanged.
    G("output",A(1))
    for off in range(0,SOURCE_BYTES,4):
        if off in (0,28):
            G("block",D(0))
        elif off==4:
            G("planes",D(0))
            O(20,D(4));c.alu("cmp",D(4),0)
            B(7,"flip_p0j_write_mask_none")
            G("block",D(0))
            G("color_bytes",D(4));c.alu("add",D(4),0)
            B(0,"flip_p0j_write_mask")
            L("flip_p0j_write_mask_none")
            c.move(I(0),D(0))
            L("flip_p0j_write_mask")
        elif off==32:
            G("size",D(0))
        else:
            O(off,D(0))
        c.move(D(0),POST(1))
    S(I(1),"result")
    B(0,"flip_p0j_return")

    L("flip_p0j_free_refuse")
    G("block",A(1))
    G("size",D(0))
    c.raw("2c780004")
    c.call_os(-210) # FreeMem before publication; only new allocation
    L("flip_p0j_refuse")
    L("flip_p0j_return")
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 P0j Flip source Chip stage must append only")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        entry=c.labels[ENTRY]-len(dispatch),
        post_alloc=c.labels[POST_ALLOC]-len(dispatch),
        added_bytes=len(native)-len(base),
        descriptor_bytes=SOURCE_BYTES,capacity=128,
        original_source="P0f/P0j checked 120B pair; trusted engine buffer ONLY",
        source_flip="P5d/P5h/P5lb/B8 READ, double-checked after AllocMem",
        source_bounds="AGBO stride, depth 1..8, pixel/mask adjacency, Chip endpoints",
        allocation="exact original P2b MEMF_CHIP color/mask materializer",
        no_original_chip_mutation=True,rollback_on_recheck=True,
        output="P0j 36B compatible; NEW Chip block owned by private caller",
        lifetime="B7 WaitBlit then FreeMem UNLINKED; never publish to DMA yet",
        public="PENDING; not a Bob Flip/Col B7 consumer",installable=False,
        gates="MC68020 CPU source only, real B/C/D/DMA NOT EXECUTED")
