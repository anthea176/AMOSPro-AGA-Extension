#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 private SINGLE Bob P5d/P0f/P0j original image + Flip origin.

D3=Bob ID 1..128, A0=trusted 80B engine-owned writable output, A5
=AMOS owner. D3=1 success/0 refusal, D2=0, A3 unmodified. NO external
image/geometry/hotspot pointer, no assumption of a second live Bob.

The original P0f identity_check_entry authenticates the 24B P5d record.
The exact B7 callback yields the ORIGINAL P0j cached-Chip resolver,
checked by source-pinned delta and instruction prologue. The authentic
P0f 16B bank-generation stamp is reverified before scanning the AGBO
40B image directory, whose WORD geometry must agree with the 36B P0j
descriptor. Signed AGBO hotspot WORDs are read without user input.

The current screen-epoch P5d/P5lb/B8 Flip reader selects 0/1/2/3.
Origin=(original logical X/Y) - (mirrored signed hotspot), with
signed overflow refusal, all 1..65535 AGBO WORD dimensions considered.
Before any output byte is committed, rerun the source P0f checked read,
P0j resolver, verified bank stamp/hotspot scan and Flip reader and
compare with the snapshots. A refusal leaves ALL 80 output bytes
untouched. No Chip allocation, painting, collision or other cache.

Output 80B: P5d record[24], ORIGINAL P0j Chip descriptor[36], then
four LONGs originX,originY,mirrorHotX,mirrorHotY, and LONG Flip mode.
This is the single-Bob input for the future serialized P0d Safe painter;
NOT a public token, NOT real B/C/D/DMA.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST

ENTRY="g5_015_flip_source_origin_single_128_private_entry"
RECHECK="g5_015_flip_source_origin_before_recheck"
FRAME=320
OUTPUT_BYTES=80
REC=64
IMG=REC+24
STAMP=IMG+36
HOT=STAMP+16
RECHECK_REC=HOT+4
RECHECK_IMG=RECHECK_REC+24
assert RECHECK_IMG+36<=FRAME
F=dict(ident=0,output=4,resolver=8,result=12,mode=16,
       hx=20,hy=24,newhx=28,newhy=32,originx=36,originy=40,
       saved_a3=44)
P0J_PROLOGUE=(0x48e7efee,0x4fefff40)

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         flip_read_entry:int,resolver_delta:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("life_preflight","identity_check_entry","stamp_verify_entry",
              "identity_stamp_table","p5k_registration_state")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or not source_prefix or len(base)>=64000
        or any(k not in source_labels or not 0<=source_labels[k]<len(source_prefix)
               or source_labels[k]&1 for k in required)
        or source_labels["identity_stamp_table"]+128*16>len(source_prefix)
        or not len(source_prefix)<=flip_read_entry<len(base)-len(dispatch)
        or flip_read_entry&1 or not 8<=resolver_delta<65535 or resolver_delta&1):
        raise ValueError("G5 single source Flip origin requires P5d/P0f/B7/P0j")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def scratch(off,reg=1):
        c.move(A(2),D(4));c.imm("add",off,D(4))
        c.move(D(4),A(reg))
    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        if not -(1<<31)<=delta<(1<<31):raise ValueError("PC32 G5 origin call")
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_source(key):pc_call(source_labels[key])
    def pc_lea(key):
        at=len(c.b);delta=len(dispatch)+source_labels[key]-(at+2)
        if not -(1<<31)<=delta<(1<<31):raise ValueError("PC32 G5 origin LEA")
        c.raw("41fb0170"+pack(">i",delta).hex())
    def mapped(key,length):
        G(key,D(0))
        c.tst(D(0));B(7,"flip_origin_refuse")
        c.imm("and",1,D(0));B(6,"flip_origin_refuse")
        for extra in (0,length-1):
            G(key,D(0))
            if extra:c.imm("add",extra,D(0));B(5,"flip_origin_refuse")
            c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,"flip_origin_refuse")
    def record_and_chip(record,image):
        G("ident",D(0));scratch(record)
        pc_source("identity_check_entry")
        c.move(A(7),A(2));c.tst(D(3))
        B(7,"flip_origin_refuse")
        c.move(M(2,record+0),D(3))
        c.move(M(2,record+4),D(0))
        scratch(image)
        G("resolver",A(0));c.raw("4e90")  # original B7 P0j
        c.move(A(7),A(2));c.tst(D(3))
        B(7,"flip_origin_refuse")
    def source_hotspot(recheck):
        # Stamp and payload pointer come ONLY from the current native
        # P0f identity table, never from an AMOS/user-supplied pointer.
        G("ident",D(0));c.quick(1,D(0),sub=True)
        c.word(0xc0fc);c.word(16)
        pc_lea("identity_stamp_table");c.raw("d1c0")
        for off in range(0,16,4):
            c.move(M(0,off),D(4))
            if recheck:
                c.alu("cmp",M(2,STAMP+off),4)
                B(6,"flip_origin_refuse")
            else:
                c.move(D(4),M(2,STAMP+off))
        scratch(STAMP)
        c.move(M(2,REC),D(0))
        pc_source("stamp_verify_entry")
        c.move(A(7),A(2));c.tst(D(3))
        B(7,"flip_origin_refuse")
        c.move(M(2,STAMP),A(0))
        c.move(I(0),D(0));c.move(M(0,10),D(0),"w")
        c.imm("cmp",40,D(0));B(6,"flip_origin_refuse")
        c.imm("cmp",32,M(0,12));B(6,"flip_origin_refuse")
        c.move(I(0),D(7));c.move(M(0,8),D(7),"w")
        c.move(A(0),D(0));c.imm("add",32,D(0))
        B(5,"flip_origin_refuse");c.move(D(0),A(0))
        loop="flip_origin_scan_again" if recheck else "flip_origin_scan"
        found=loop+"_found"
        L(loop)
        c.tst(D(7));B(7,"flip_origin_refuse")
        c.move(I(0),D(0));c.move(M(0,0),D(0),"w")
        c.alu("cmp",M(2,REC+4),0)
        B(7,found)
        c.move(A(0),D(0));c.imm("add",40,D(0))
        B(5,"flip_origin_refuse");c.move(D(0),A(0))
        c.quick(1,D(7),sub=True);B(0,loop)
        L(found)
        # Revalidate AGBO directory dimensions against original Chip
        # descriptor, not merely an image ID or 16-bit hotspot values.
        image=RECHECK_IMG if recheck else IMG
        for agbo,chip in ((2,8),(4,12),(8,16),(6,20)):
            c.move(I(0),D(0));c.move(M(0,agbo),D(0),"w")
            c.alu("cmp",M(2,image+chip),0)
            B(6,"flip_origin_refuse")
        c.move(M(0,28),D(0))
        if recheck:
            c.alu("cmp",M(2,HOT),0)
            B(6,"flip_origin_refuse")
        else:
            c.move(D(0),M(2,HOT))
    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(A(3),"saved_a3")
    S(D(3),"ident");S(A(0),"output");S(I(0),"result")
    G("ident",D(0));c.imm("cmp",1,D(0))
    B(5,"flip_origin_refuse")
    c.imm("cmp",128,D(0));B(2,"flip_origin_refuse")
    mapped("output",OUTPUT_BYTES)
    pc_source("life_preflight")
    c.move(A(7),A(2));c.tst(D(0));B(7,"flip_origin_refuse")
    pc_lea("p5k_registration_state")
    c.move(M(0,0),D(0));c.tst(D(0))
    B(7,"flip_origin_refuse")
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_origin_refuse")
    c.move(M(0,4),D(0));c.tst(D(0))
    B(7,"flip_origin_refuse")
    c.imm("sub",resolver_delta,D(0))
    B(5,"flip_origin_refuse")
    S(D(0),"resolver")
    mapped("resolver",8)
    G("resolver",A(0))
    for off,word in ((0,P0J_PROLOGUE[0]),(4,P0J_PROLOGUE[1])):
        c.imm("cmp",word,M(0,off));B(6,"flip_origin_refuse")

    G("ident",D(3));pc_call(flip_read_entry)
    c.move(A(7),A(2))
    c.imm("cmp",3,D(3));B(2,"flip_origin_refuse")
    S(D(3),"mode")
    record_and_chip(REC,IMG)
    source_hotspot(False)

    # AGBO hotspot WORDs are signed; the two P5d logical anchors
    # are signed LONG. All arithmetic is signed LONG with overflow test.
    c.move(M(2,HOT),D(0),"w");c.word(0x48c0)
    S(D(0),"hx");S(D(0),"newhx")
    c.move(M(2,HOT+2),D(0),"w");c.word(0x48c0)
    S(D(0),"hy");S(D(0),"newhy")
    for bit,hot,new,extent in ((1,"hx","newhx",8),
                               (2,"hy","newhy",12)):
        G("mode",D(0));c.imm("and",bit,D(0))
        skip="flip_origin_normal_"+new
        B(7,skip)
        c.move(M(2,IMG+extent),D(0))
        c.quick(1,D(0),sub=True)
        G(hot,D(1));c.alu("sub",D(1),0)
        B(9,"flip_origin_refuse")
        S(D(0),new)
        L(skip)
    for logical,hot,key in ((8,"newhx","originx"),(12,"newhy","originy")):
        c.move(M(2,REC+logical),D(0))
        G(hot,D(1));c.alu("sub",D(1),0)
        B(9,"flip_origin_refuse")
        S(D(0),key)

    # A true single-Bob second read; no pair or second active Bob is
    # required. All provenance must match before publishing 80 bytes.
    L(RECHECK)
    record_and_chip(RECHECK_REC,RECHECK_IMG)
    for off in range(0,24,4):
        c.move(M(2,REC+off),D(4))
        c.alu("cmp",M(2,RECHECK_REC+off),4)
        B(6,"flip_origin_refuse")
    for off in range(0,36,4):
        c.move(M(2,IMG+off),D(4))
        c.alu("cmp",M(2,RECHECK_IMG+off),4)
        B(6,"flip_origin_refuse")
    source_hotspot(True)
    G("ident",D(3));pc_call(flip_read_entry)
    c.move(A(7),A(2))
    c.alu("cmp",M(2,F["mode"]),3)
    B(6,"flip_origin_refuse")
    G("output",A(1))
    for off in range(0,24,4):
        c.move(M(2,REC+off),D(4));c.move(D(4),POST(1))
    for off in range(0,36,4):
        c.move(M(2,IMG+off),D(4));c.move(D(4),POST(1))
    for key in ("originx","originy","newhx","newhy","mode"):
        G(key,D(4));c.move(D(4),POST(1))
    S(I(1),"result")
    L("flip_origin_refuse")
    G("saved_a3",A(3))
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 single origin source must append in ONE P5d root")
    return native,{ENTRY:c.labels[ENTRY],RECHECK:c.labels[RECHECK]},dict(
        capacity=128,entry=c.labels[ENTRY]-len(dispatch),
        recheck=c.labels[RECHECK]-len(dispatch),
        added_bytes=len(native)-len(base),
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        output_bytes=OUTPUT_BYTES,
        output="P5d 24B + original P0j 36B + origin/hotspot 16B + mode 4B",
        source="one P0f identity_check, P0j B7 original, P0f stamped AGBO directory",
        double_check="P5d record, P0j descriptor, AGBO stamped hotspot, P5lb/B8 Flip",
        hotspot="signed AGBO WORD, mirror WIDTH-1-Hx / HEIGHT-1-Hy",
        no_second_bob=True,no_caller_geometry=True,
        no_chip_allocation=True,original_chip_untouched=True,
        public="PENDING; no B7/Col renderer or AP20 Flip/Col route",
        installable=False,gates="MC68020 CPU model only, B/C/D/DMA not executed")
