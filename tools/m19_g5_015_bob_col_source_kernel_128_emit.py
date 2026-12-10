#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE source-chained 128-Bob P0f/P0j/P2a collision.

D0/D1 = distinct Bob IDs 1..128; D4 = 0 rectangle / 1 pixel mask.
A0 -> caller-verified screen width/height (two signed positive LONGs);
A1 -> caller-verified ORIGINAL AGBO hotspot WORD pairs (8 bytes);
A4 -> current screen-owned G5 129x16 Limit table (2064 bytes).
A5 = current AMOS owner. Returns D3=-1 refused /0 miss /1 hit,
D2=0, preserving D0,D1,D4..7,A0..A6,A3 and stack.

This is ONE synchronous native path (no descriptor input):
  source P0f ID/owner/bank stamp + P0j existing Chip -> 120B stack;
  source-pinned P2a 128 geometry -> 80B stack;
  original P2a wide MC68020 mask kernel -> hit/miss;
  exact P0f double-ID source check AGAIN -> accept only unchanged pair.
No second object table, new Chip context, Blitter, Swap, public token
or installed Lib. A verified B7 Chip cache must already exist.

IMPORTANT NOT PUBLIC: source AGBO hotspot WORDs and source Limit owner/
epoch and dimensions are STILL supplied as trusted internal data, not
yet authenticated by this wrapper. FLIP Chip/mask variants are not
handled. Without those guards it is NOT a complete Aga Bob Col route.
Exec/AMOS/DMA in CPU fixtures are modeled, not actual B/C/D.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A, Code, D, I, M

ENTRY="g5_015_bob_col_source_kernel_128_private_entry"
FRAME=352
PAIR=64
DESCRIPTORS=184
RECHECK=264
OBJECT_BYTES=24
PAIR_BYTES=120
DESCRIPTOR_BYTES=80
CHECK_BYTES=48
LIMIT_BYTES=2064
F=dict(id_a=0,id_b=4,mode=8,screen=12,hot=16,limits=20,result=24,saved_a3=28)
assert DESCRIPTORS>=PAIR+PAIR_BYTES
assert RECHECK>=DESCRIPTORS+DESCRIPTOR_BYTES
assert RECHECK+CHECK_BYTES<=FRAME


def emit(base:bytes,*,source_prefix:bytes,pair_entry:int,
         chip_entry:int,geometry_entry:int,kernel_entry:int,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    offsets=(pair_entry,chip_entry,geometry_entry,kernel_entry)
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or not source_prefix or len(base)>=64000
        or any(not len(source_prefix)<=v<len(base)-len(dispatch) or v&1
               for v in offsets)
        or len(set(offsets))!=4):
        raise ValueError("G5 Col chain must use four native entries in ONE P5d/B7 root")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def scratch(off,reg=1):
        c.move(A(2),D(4))
        c.imm("add",off,D(4))
        c.move(D(4),A(reg))
    def mapped(key,size):
        G(key,D(0));c.tst(D(0));B(7,"col_source_refuse")
        c.move(D(0),D(1));c.imm("and",1,D(1))
        B(6,"col_source_refuse")
        for extra in (0,size-1):
            G(key,D(0))
            if extra:
                c.imm("add",extra,D(0))
                B(5,"col_source_refuse")
            c.move(D(0),A(1))
            c.raw("2c780004")
            c.call_os(-534) # Exec TypeOfMem, endpoints only; caller owns span
            c.tst(D(0));B(7,"col_source_refuse")

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(0),"id_a");S(D(1),"id_b");S(D(4),"mode")
    S(A(0),"screen");S(A(1),"hot");S(A(4),"limits")
    S(A(3),"saved_a3") # MOVEM AMOS mask deliberately excludes A3
    S(I(-1),"result")
    G("mode",D(0));c.imm("cmp",1,D(0))
    B(2,"col_source_refuse")
    for key,size in (("screen",8),("hot",8),("limits",LIMIT_BYTES)):
        mapped(key,size)

    # Read the two actual source P5d Bobs and their original P0j
    # per-bank already-staged Chip descriptors into private stack only.
    G("id_a",D(0));G("id_b",D(1))
    scratch(PAIR)
    pc_call(chip_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_source_refuse")

    # P2a source formatter never accepts independent caller-provided
    # 40-byte collision descriptors.
    G("id_a",D(0));G("id_b",D(1))
    scratch(PAIR,0)
    G("screen",A(1))
    G("hot",A(3))
    G("limits",A(4))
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
        no_chip_allocation=True,public="PENDING: AGBO hotspot/Limit owner/Flip and tokens",
        installable=False,
        gates="MC68020 CPU and modeled OS only; B/C/D/DMA not executed")
