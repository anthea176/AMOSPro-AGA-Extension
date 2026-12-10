#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE source-chained 128-Bob P0f/P0j/P2a collision.

D0/D1 = distinct Bob IDs 1..128; D4 = 0 rectangle / 1 pixel mask.
A0/A1/A4 = ignored legacy private arguments. Geometry and Limit are
read from the current source-owned AGA/B8 screen; AGBO hotspots are native.
A5 = current AMOS owner. Returns D3=-1 refused /0 miss /1 hit,
D2=0, preserving D0,D1,D4..7,A0..A6,A3 and stack.

This is ONE synchronous native path (no descriptor input):
  source P0f ID/owner/bank stamp + P0j existing Chip -> 120B stack;
  source-pinned P2a 128 geometry -> 80B stack;
  original P2a wide MC68020 mask kernel -> hit/miss;
  exact P0f double-ID source check AGAIN -> accept only unchanged pair.
No second object table, new Chip context, Blitter, Swap, public token
or installed Lib. A verified B7 Chip cache must already exist.

Original AGBO hotspot WORDs are read from the exact P0f-verified bank
stamp, using the original image ID and checked directory. The source
stamp and hotspot are rechecked after collision. The live P5lb/B8
screen and Limit epoch/physical pages are checked before and after the
query. No caller geometry/hotspot/Limit pointer is dereferenced.
Flip Chip variants and B7 render clipping remain pending. NOT PUBLIC.
Exec/AMOS/DMA in CPU fixtures are modeled, not actual B/C/D.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A, Code, D, I, M
from m19_g5_015_limit_context_128_emit import CONTEXT_BYTES

ENTRY="g5_015_bob_col_source_kernel_128_private_entry"
FRAME=448
PAIR=64
DESCRIPTORS=184
RECHECK=264
OBJECT_BYTES=24
PAIR_BYTES=120
DESCRIPTOR_BYTES=80
CHECK_BYTES=48
HOTSPOTS=32
STAMP_A=312
STAMP_B=328
CONTEXT=344
CONTEXT_AGAIN=CONTEXT+CONTEXT_BYTES
F=dict(id_a=0,id_b=4,mode=8,screen=12,hot=16,limits=20,result=24,saved_a3=28)
assert DESCRIPTORS>=PAIR+PAIR_BYTES
assert RECHECK>=DESCRIPTORS+DESCRIPTOR_BYTES
assert RECHECK+CHECK_BYTES<=STAMP_A
assert STAMP_B+16<=CONTEXT
assert CONTEXT_AGAIN+CONTEXT_BYTES<=FRAME


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,pair_entry:int,
         chip_entry:int,geometry_entry:int,kernel_entry:int,context_entry:int,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    offsets=(pair_entry,chip_entry,geometry_entry,kernel_entry,context_entry)
    required=("stamp_verify_entry","identity_stamp_table")
    if any(k not in source_labels or not 0<=source_labels[k]<len(source_prefix)
           for k in required):
        raise ValueError("G5 Col requires source P0f stamp verifier/table")
    if source_labels["identity_stamp_table"]+128*16>len(source_prefix):
        raise ValueError("G5 Col source stamp table extent invalid")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or not source_prefix or len(base)>=64000
        or any(not len(source_prefix)<=v<len(base)-len(dispatch) or v&1
               for v in offsets)
        or len(set(offsets))!=5):
        raise ValueError("G5 Col chain must use four native entries in ONE P5d/B7 root")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea_source(key):
        at=len(c.b);delta=len(dispatch)+source_labels[key]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("41fb0170"+pack(">i",delta).hex())
    def scratch(off,reg=1):
        c.move(A(2),D(4))
        c.imm("add",off,D(4))
        c.move(D(4),A(reg))
    def live_context(where):
        scratch(where)
        pc_call(context_entry)
        c.move(A(7),A(2));c.tst(D(3))
        B(7,"col_source_refuse")

    def source_hotspot(id_key,record,stamp,hot,*,recheck=False):
        # The P0f/P0j pair has already checked these IDs and source banks.
        # Save the exact 16-byte P0f stamp on the first read, never a
        # caller-provided bank pointer. Reverify that SAME stamp on both
        # reads (including AMOS bank length and generation).
        if not recheck:
            G(id_key,D(0))
            c.quick(1,D(0),sub=True)
            c.word(0xc0fc);c.word(16)
            pc_lea_source("identity_stamp_table")
            c.word(0xd1c0) # ADDA.L D0,A0
            for off in range(0,16,4):
                c.move(M(0,off),D(4))
                c.move(D(4),M(2,stamp+off))
        scratch(stamp)
        c.move(M(2,record),D(0)) # original bank from checked P0f record
        pc_call(source_labels["stamp_verify_entry"])
        c.tst(D(3));B(7,"col_source_refuse")

        # stamp_verify_entry proves the original mapped payload, count,
        # exact data_start, generation and bank length. Enforce the
        # remaining AGBO v1 directory header fields before scanning.
        c.move(M(2,stamp),A(0))
        c.move(I(0),D(0));c.move(M(0,10),D(0),"w")
        c.imm("cmp",40,D(0));B(6,"col_source_refuse")
        c.move(M(0,12),D(0))
        c.imm("cmp",32,D(0));B(6,"col_source_refuse")
        c.move(I(0),D(7));c.move(M(0,8),D(7),"w")
        c.move(A(0),D(0));c.imm("add",32,D(0))
        B(5,"col_source_refuse");c.move(D(0),A(0))
        scan="col_hot_scan_"+id_key+("_again" if recheck else "")
        found=scan+"_found"
        L(scan)
        c.tst(D(7));B(7,"col_source_refuse")
        c.move(I(0),D(0));c.move(M(0,0),D(0),"w")
        c.alu("cmp",M(2,record+4),0)
        B(7,found)
        c.move(A(0),D(0));c.imm("add",40,D(0))
        B(5,"col_source_refuse");c.move(D(0),A(0))
        c.quick(1,D(7),sub=True);B(0,scan)
        L(found)
        # Bind the directory entry to the P0j Chip descriptor, not
        # merely an image ID. Hotspot X/Y are signed words at +28/+30,
        # copied bit-exactly for the original signed P2a formatter.
        for agbo,chip in ((2,8),(4,12),(8,16),(6,20)):
            c.move(I(0),D(0));c.move(M(0,agbo),D(0),"w")
            c.alu("cmp",M(2,record+24+chip),0)
            B(6,"col_source_refuse")
        c.move(M(0,28),D(0))
        if recheck:
            c.alu("cmp",M(2,hot),0)
            B(6,"col_source_refuse")
        else:
            c.move(D(0),M(2,hot))

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(0),"id_a");S(D(1),"id_b");S(D(4),"mode")
    # A0/A1/A4 are deliberately ignored; only native context is used.
    S(A(3),"saved_a3") # MOVEM AMOS mask deliberately excludes A3
    S(I(-1),"result")
    G("mode",D(0));c.imm("cmp",1,D(0))
    B(2,"col_source_refuse")
    live_context(CONTEXT)

    # Read the two actual source P5d Bobs and their original P0j
    # per-bank already-staged Chip descriptors into private stack only.
    G("id_a",D(0));G("id_b",D(1))
    scratch(PAIR)
    pc_call(chip_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_source_refuse")

    source_hotspot("id_a",PAIR,STAMP_A,HOTSPOTS)
    source_hotspot("id_b",PAIR+60,STAMP_B,HOTSPOTS+4)

    # P2a source formatter never accepts independent caller-provided
    # 40-byte collision descriptors.
    G("id_a",D(0));G("id_b",D(1))
    scratch(PAIR,0)
    scratch(CONTEXT,1) # live width/height at offsets 0/4
    scratch(HOTSPOTS,3)
    c.move(M(2,CONTEXT+8),A(4)) # current-epoch table or 0
    scratch(DESCRIPTORS,6)
    pc_call(geometry_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_source_refuse")

    # Compare current clipped source geometry and REAL Chip mask bits.
    G("mode",D(0))
    scratch(DESCRIPTORS,0)
    scratch(DESCRIPTORS+40,1)
    pc_call(kernel_entry)
    c.move(A(7),A(2))
    c.imm("cmp",1,D(3));B(2,"col_source_refuse")
    S(D(3),"result")

    # Reject source bank/ID/stamp changes observed after the pixel
    # comparison. Check P0f records against the actual 120B pair.
    G("id_a",D(0));G("id_b",D(1))
    scratch(RECHECK)
    pc_call(pair_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_source_refuse")
    for obj,verified in ((PAIR,RECHECK),
                         (PAIR+60,RECHECK+OBJECT_BYTES)):
        for off in range(0,OBJECT_BYTES,4):
            c.move(M(2,obj+off),D(4))
            c.alu("cmp",M(2,verified+off),4)
            B(6,"col_source_refuse")
    source_hotspot("id_a",PAIR,STAMP_A,HOTSPOTS,recheck=True)
    source_hotspot("id_b",PAIR+60,STAMP_B,HOTSPOTS+4,recheck=True)
    live_context(CONTEXT_AGAIN)
    for off in range(0,CONTEXT_BYTES,4):
        c.move(M(2,CONTEXT+off),D(4))
        c.alu("cmp",M(2,CONTEXT_AGAIN+off),4)
        B(6,"col_source_refuse")
    B(0,"col_source_return")

    L("col_source_refuse")
    S(I(-1),"result")
    L("col_source_return")
    G("saved_a3",A(3)) # restore caller A3 on every success/refusal
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 P0f/P0j/P2a chain must append to ONE native group")
    return native,{ENTRY:c.labels[ENTRY]},dict(
        entry=c.labels[ENTRY]-len(dispatch),
        added_bytes=len(native)-len(base),
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        capacity=128,source_pair_bytes=PAIR_BYTES,
        collision_descriptor_bytes=DESCRIPTOR_BYTES,
        mode_values=(0,1),recheck_original_p0f=True,
        no_caller_descriptors=True,source_chip_resolver=True,
        original_mask_kernel=True,one_source_owner=True,
        no_chip_allocation=True,source_hotspots=True,recheck_source_hotspots=True,
        no_caller_hotspot_pointer=True,
        source_screen_limit=True,recheck_screen_limit=True,
        no_caller_screen_limit_pointer=True,
        public="PENDING: B7 render clipping/Flip and tokens",
        installable=False,
        gates="MC68020 CPU and modeled OS only; B/C/D/DMA not executed")
