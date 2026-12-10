#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE source P0f checked 128-Bob pair -> P0j Chip images.

D0=Bob A ID (1..128), D1=Bob B ID (1..128), A1=caller-owned
writable 120-byte output, A5=current AMOS owner. Returns D3=1/0,
D2=0, preserves D0,D1,D4..D7,A0..A6,A3 and stack. No public AP20 token.

The single original P5d/P0f checked-pair entry populates 48 bytes of
private STACK scratch. BOTH original P0j-b3 explicit_image_resolve
calls use each Bob's recorded ORIGINAL bank and image, never the bank
selection shadow. The P0j private callback address is derived from
the source-verified P5I! B7 callback delta in the SAME original B7
group and authenticated by its real 68020 entry prologue. A second
full checked-pair read must match exactly before the result is
published atomically, 24+36 bytes for each object.

The original P0j service requires each source bank's Chip image
context to have been staged already. This source is read-only and
does NOT cause staging, render, Chip allocation, Blit, Swap or
clear READY/DIRTY. No additional P5d object or Chip cache is created.
Output memory must be a contiguous TRUSTED engine-owned 120B buffer:
TypeOfMem endpoints cannot prove every intermediate byte.

STILL PENDING for real Aga Bob Col: derive signed geometry and mask
span from these verified outputs, apply current Flip/Limit/screen
bounds, then call real P2a mask kernel and route public AP20.
This does NOT prove AMOS Runtime/Compiler B/C or hardware DMA D.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST

ENTRY="g5_015_bob_col_pair_chip_128_private_entry"
FRAME=256
PAIR=64
IMG_A=112
IMG_B=148
RECHECK=184
OBJECT_BYTES=24
IMAGE_BYTES=36
OUTPUT_BYTES=120
F=dict(id_a=0,id_b=4,output=8,resolver=12,result=16)
assert RECHECK+2*OBJECT_BYTES<=FRAME
P0J_PROLOGUE_0=0x48e7efee
P0J_PROLOGUE_1=0x4fefff40

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         pair_entry:int,resolver_delta:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5k_registration_state",)
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=64000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)
        or not len(source_prefix)<=pair_entry<len(base)-len(dispatch)
        or pair_entry&1
        or not 8<=resolver_delta<65535 or resolver_delta&1):
        raise ValueError("G5 Col P0j source requires exact one P0f/P5k/B7 root")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(offset):
        pc=len(c.b);delta=len(dispatch)+offset-(pc+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea_source(key):
        pc=len(c.b);delta=len(dispatch)+source_labels[key]-(pc+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("41fb0170"+pack(">i",delta).hex())
    def scratch(off,reg=1):
        c.move(A(2),D(4))
        c.imm("add",off,D(4))
        c.move(D(4),A(reg))
    def mapped(key,extent,*,end_label):
        for extra in (0,extent-1):
            G(key,D(0))
            c.tst(D(0));B(7,end_label)
            if extra:
                c.imm("add",extra,D(0));B(5,end_label)
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534) # Exec TypeOfMem
            c.tst(D(0));B(7,end_label)

    L(ENTRY)
    c.raw("48e7efee")   # preserve AMOS registers except D2,D3 outputs
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(0),"id_a");S(D(1),"id_b")
    S(A(1),"output");S(I(0),"result")
    G("output",D(0));c.move(D(0),D(1))
    c.imm("and",1,D(1));B(6,"col_chip_refuse")
    mapped("output",OUTPUT_BYTES,end_label="col_chip_refuse")

    # Exact original source B7 P5I! callback, not an absolute machine
    # address. Derive P0j explicit-image resolver through the audited
    # delta of two labels belonging to that same P4b B7 source group.
    pc_lea_source("p5k_registration_state")
    c.move(M(0,0),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"col_chip_refuse");c.tst(D(0));B(7,"col_chip_refuse")
    c.move(M(0,4),D(0))
    c.tst(D(0));B(7,"col_chip_refuse")
    c.imm("sub",resolver_delta,D(0))
    B(5,"col_chip_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"col_chip_refuse")
    S(D(0),"resolver")
    mapped("resolver",8,end_label="col_chip_refuse")
    G("resolver",A(0))
    c.move(M(0,0),D(0));c.imm("cmp",P0J_PROLOGUE_0,D(0))
    B(6,"col_chip_refuse")
    c.move(M(0,4),D(0));c.imm("cmp",P0J_PROLOGUE_1,D(0))
    B(6,"col_chip_refuse")

    # One atomic P0f double-object identity check and bank-generation
    # validation; no P0j lookup or CPU pixel read before this check.
    G("id_a",D(0));G("id_b",D(1));scratch(PAIR)
    pc_call(pair_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_chip_refuse")
    for record,image in ((PAIR,IMG_A),(PAIR+OBJECT_BYTES,IMG_B)):
        c.move(M(2,record+0),D(3)) # ORIGINAL bank number
        c.move(M(2,record+4),D(0)) # ORIGINAL image ID
        scratch(image)
        G("resolver",A(0))
        c.raw("4e90")             # JSR original P0j-b3 resolver
        c.move(A(7),A(2));c.tst(D(3))
        B(7,"col_chip_refuse")

    # Recheck both Bob records after BOTH resolver services: any
    # synchronous generation/owner/ABA discrepancy refuses publication.
    G("id_a",D(0));G("id_b",D(1));scratch(RECHECK)
    pc_call(pair_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_chip_refuse")
    for off in range(0,2*OBJECT_BYTES,4):
        c.move(M(2,PAIR+off),D(4))
        c.alu("cmp",M(2,RECHECK+off),4)
        B(6,"col_chip_refuse")

    # Publish two validated (P5d 24B, P0j Chip 36B) pairs atomically.
    G("output",A(0))
    for obj,img in ((PAIR,IMG_A),(PAIR+OBJECT_BYTES,IMG_B)):
        for off in range(0,OBJECT_BYTES,4):
            c.move(M(2,obj+off),D(4));c.move(D(4),POST(0))
        for off in range(0,IMAGE_BYTES,4):
            c.move(M(2,img+off),D(4));c.move(D(4),POST(0))
    S(I(1),"result")
    L("col_chip_refuse")
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 0.15 Col Chip resolver must append to ONE native group")
    return native,{ENTRY:c.labels[ENTRY]},dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        capacity=128,output_bytes=OUTPUT_BYTES,
        original_source_p0j_delta=resolver_delta,
        source_authentication="P5k B7 callback + P0j exact prologue + P0f pair twice",
        atomic="P5d 24+Chip 36 for both original banks, only after full recheck",
        original_b7=True,original_p0j=True,
        allocations="NONE: source Chip cache must already exist",
        public="PENDING; descriptor/Flip/Limit/Col AP20 handoff unlinked",
        installable=False,gates="CPU OS model only; true B/C/D/DMA untested")
