#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 0.15 PRIVATE source-epoch Flip pair -> LONG mirrored AGBO hotspots.

Consumes ONLY data previously checked by the existing source P0f/P0j
collision chain. D0/D1 are its two different source-verified IDs
1..128; A0 is that chain's trusted 120-byte original P5d+P0j pair,
A1 points to the exact two P0f-stamped signed AGBO WORD hotspot pairs;
A6 is a trusted engine-owned writable 24-byte result; A5 is AMOS owner.

Reuses current P5lb/B8 owner/epoch and the SINGLE existing P5d Flip
root/table, never an AMOS caller pointer, another Bob table, cache, DMA
or Chip allocation. Mirrors hotspots as signed LONG (WIDTH-1-HX,
HEIGHT-1-HY); cannot narrow 1..65535 image widths into WORD. Rechecks
P5lb/B8 and BOTH modes before writing output. B5 READY/DIRTY read-only
is permitted because its full screen identity is validated by the
CALLING source Col context before and after. No public AP20 token.

Returns D3=1 success/0 refusal, D2=0, all other registers preserved.
Output six LONG: HX_A,HY_A,HX_B,HY_B,MODE_A,MODE_B.
This primitive is not yet a full source Col Flip integration; its
trusted input provenance and ABI must be preserved by its caller.
Modeled MC68020 is not Runtime B/Compiler C/physical DMA.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

ENTRY="g5_015_col_source_flip_pair_hotspots_128_private_entry"
FRAME=96
OUTPUT_BYTES=24
F=dict(pair=0,hot=4,out=8,id_a=12,id_b=16,epoch=20,
       mode_a=24,mode_b=28,hax=32,hay=36,hbx=40,hby=44,
       observed_mode=48,result=52)
SOURCE_PAIR_BYTES=120
HOT_BYTES=8
assert max(F.values())+4<=FRAME

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         flip_root_entry:int,flip_table_entry:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lb_state","b8_service_root","p5k_registration_state")
    if (not source_prefix or not base.startswith(dispatch+source_prefix)
        or len(base)&1 or len(base)>=65000
        or any(k not in source_labels or not 0<=source_labels[k]<len(source_prefix)
               or source_labels[k]&1 for k in required)
        or any(not len(source_prefix)<=v<len(base)-len(dispatch) or v&1
               for v in (flip_root_entry,flip_table_entry))
        or flip_table_entry!=flip_root_entry+8
        or flip_table_entry+128*4>len(base)-len(dispatch)):
        raise ValueError("G5 Col projected hotspots require exact P5d/B8/Flip source")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(reg,key):c.move(reg,M(2,F[key]))
    def G(key,reg):c.move(M(2,F[key]),reg)
    def lea(offset,reg=0):
        at=len(c.b);delta=len(dispatch)+offset-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 Col Flip source PC32 LEA range")
        c.word(0x41fb|(reg<<9));c.word(0x0170)
        c.raw(pack(">i",delta).hex())
    def src(key,reg=0):lea(source_labels[key],reg)
    def current_epoch(recheck):
        src("p5lb_state",0)
        c.move(M(0,P5LB["owner"]),D(0))
        c.move(A(5),D(1));c.alu("cmp",D(1),0)
        B(6,"col_pair_refuse")
        c.tst(D(0));B(7,"col_pair_refuse")
        c.move(M(0,P5LB["epoch"]),D(4))
        c.tst(D(4));B(7,"col_pair_refuse")
        if recheck:
            c.alu("cmp",M(2,F["epoch"]),4);B(6,"col_pair_refuse")
        else:
            S(D(4),"epoch")
        src("b8_service_root",1)
        c.move(M(1,B8["owner"]),D(0))
        c.move(A(5),D(1));c.alu("cmp",D(1),0)
        B(6,"col_pair_refuse")
        c.move(M(1,B8["epoch"]),D(0))
        c.alu("cmp",D(4),0);B(6,"col_pair_refuse")
        # Require the SAME screen, DB and two physical BitMaps.
        for key in ("screen","db","bitmap0","bitmap1"):
            c.move(M(0,P5LB[key]),D(0))
            c.alu("cmp",M(1,B8[key]),0)
            B(6,"col_pair_refuse")
    def mode_read(ident,mode,second):
        tag="col_pair_"+ident+("_again" if second else "")
        # Absent/stale Flip configuration means original orientation 0.
        S(I(0),"observed_mode")
        lea(flip_root_entry)
        c.move(M(0,0),D(0))
        c.move(A(5),D(1));c.alu("cmp",D(1),0)
        B(6,tag+"_done")
        c.move(M(0,4),D(0));c.alu("cmp",M(2,F["epoch"]),0)
        B(6,tag+"_done")
        lea(flip_table_entry,1)
        G(ident,D(0));c.quick(1,D(0),sub=True)
        c.shift(0,2,left=True);c.raw("d3c0") # ADDA.L D0,A1
        c.move(M(1,0),D(0))
        c.imm("cmp",3,D(0));B(2,"col_pair_refuse")
        S(D(0),"observed_mode")
        L(tag+"_done")
        G("observed_mode",D(0))
        if second:
            c.alu("cmp",M(2,F[mode]),0);B(6,"col_pair_refuse")
        else:
            S(D(0),mode)

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME);c.move(A(7),A(2))
    S(A(0),"pair");S(A(1),"hot");S(A(6),"out")
    S(D(0),"id_a");S(D(1),"id_b");S(I(0),"result")
    for ident in ("id_a","id_b"):
        G(ident,D(0));c.imm("cmp",1,D(0));B(5,"col_pair_refuse")
        c.imm("cmp",128,D(0));B(2,"col_pair_refuse")
    G("id_a",D(0));c.alu("cmp",M(2,F["id_b"]),0)
    B(7,"col_pair_refuse")
    # The caller supplies only engine-owned, source-checked stack slices.
    for ptr in ("pair","hot","out"):
        G(ptr,D(0));c.tst(D(0));B(7,"col_pair_refuse")
        c.imm("and",1,D(0));B(6,"col_pair_refuse")
    G("pair",A(0))
    for off in (16,76):
        c.imm("cmp",1,M(0,off));B(6,"col_pair_refuse")
    current_epoch(False)
    mode_read("id_a","mode_a",False)
    mode_read("id_b","mode_b",False)

    # Original signed AGBO WORD hotspots come from P0f-stamped source,
    # never from AMOS pointers. Preserve the full signed LONG mirrors.
    for idx,tag in enumerate(("a","b")):
        for axis,bit,width_off,key in (
                (0,1,32,"hax" if idx==0 else "hbx"),
                (1,2,36,"hay" if idx==0 else "hby")):
            G("hot",A(1))
            c.move(M(1,4*idx+2*axis),D(0),"w")
            c.word(0x48c0) # EXT.L D0, signed WORD source hotspot
            c.move(D(0),D(5))
            G("pair",A(0))
            c.move(M(0,60*idx+width_off),D(4))
            c.imm("cmp",1,D(4));B(5,"col_pair_refuse")
            c.imm("cmp",65535,D(4));B(2,"col_pair_refuse")
            G("mode_a" if idx==0 else "mode_b",D(0))
            c.imm("and",bit,D(0))
            skip=f"col_pair_keep_{idx}_{axis}"
            B(7,skip)
            c.quick(1,D(4),sub=True)
            c.alu("sub",D(5),4);B(9,"col_pair_refuse")
            c.move(D(4),D(5))
            L(skip)
            S(D(5),key)

    # No output byte has been committed. Reverify owner+screen/epoch
    # and both source modes after calculating all four LONG coordinates.
    current_epoch(True)
    mode_read("id_a","mode_a",True)
    mode_read("id_b","mode_b",True)
    G("out",A(0))
    for name in ("hax","hay","hbx","hby","mode_a","mode_b"):
        G(name,D(4));c.move(D(4),POST(0))
    S(I(1),"result")
    L("col_pair_refuse")
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 source Flip pair projection over native AP20 limit")
    return native,{ENTRY:c.labels[ENTRY]},dict(
        capacity=128,entry=c.labels[ENTRY]-len(dispatch),
        added_bytes=len(native)-len(base),
        source_sha256=sha256(source_prefix).hexdigest(),
        native_sha256=sha256(native).hexdigest(),
        bytes=OUTPUT_BYTES,
        caller_inputs="SOURCE P0f/P0j 120B pair + 8B stamped AGBO hotspots ONLY",
        output="4 signed LONG mirrored hotspots + 2 LONG Flip modes",
        recheck="P5lb/B8 owner/epoch/physical screen + both P5d Flip modes",
        b5="READY/DIRTY permitted under source Col lifetime",
        owner="ONE P5d/Flip root, no cache or allocation",
        public=False,installable=False,
        gates="MC68020 CPU source only, not Runtime B/Compiler C/DMA D")


if __name__=="__main__":
    print("G5_015_COL_SOURCE_FLIP_PAIR_HOTSPOTS_PRIVATE",ENTRY,flush=True)
