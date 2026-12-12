#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Compact G5 Col 128, reusing the SAME validated single-Bob Flip origin.

D0=A, D1=B (different Bob IDs 1..128), D4=rectangle(0)/mask(1),
A5=AMOS owner. D3=-1 invalid/changed, 0 miss, 1 hit; D2=0.
A3 and all AMOS registers other than D2/D3 are preserved.

Each of the two source P0f/P0j/AGBO/Flip records comes from the
original 80-byte single-Bob origin service, which internally rereads
P0f, Chip, AGBO hotspot and P5d Flip before publication. Read both
again AFTER the P2a mask and compare the entire 80-byte receipts.
Also snapshot/recheck original P0f bank-generation stamps, 48-byte
P5lb/B8 physical Limit context, and all three 16-byte Limit slots.
Only the original source P2a LONG geometry and Flip mask run.
No new Bob table, Chip cache, copied masks or caller-supplied pointer.

This is ONE source-linked MC68020 RAM candidate, NOT installable and
not proof of real AMOS Runtime B, Compiler C or physical DMA/Amiga D.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A, Code, D, I, M, POST
from m19_g5_015_bob_col_pair_geometry_128_emit import source_verified_variant as geometry_source
from m19_g5_015_col_flip_bit_kernel_128_emit import source_verified_variant as mask_source

ENTRY = "g5_015_col_flip_compact_origin_128_private_entry"
FRAME = 768
SNAP_A, SNAP_B = 32, 112
AGAIN_A, AGAIN_B = 192, 272
PAIR, HOT = 352, 472
CONTEXT, CONTEXT_AGAIN = 488, 536
LIMITS_SNAP, DESC, STAMPS_SNAP = 584, 632, 712
F = dict(id_a=0, id_b=4, mode=8, saved_a3=16, result=20)
assert SNAP_A+80 <= SNAP_B and SNAP_B+80 <= AGAIN_A
assert AGAIN_A+80 <= AGAIN_B and AGAIN_B+80 <= PAIR
assert PAIR+120 <= HOT and HOT+16 <= CONTEXT
assert CONTEXT+48 <= CONTEXT_AGAIN and CONTEXT_AGAIN+48 <= LIMITS_SNAP
assert LIMITS_SNAP+48 <= DESC and DESC+80 <= STAMPS_SNAP
assert STAMPS_SNAP+32 <= FRAME and FRAME%4==0


def emit(base: bytes, source_labels: dict[str, int], *, source_prefix: bytes,
         origin_entry: int, context_entry: int, geometry_entry: int,
         kernel_entry: int, with_dispatcher: bool = True):
    dispatch = DISPATCH_V2 if with_dispatcher else b""
    shift = len(dispatch)
    offsets = (origin_entry, context_entry, geometry_entry, kernel_entry)
    stamp_key = "identity_stamp_table"
    geom = geometry_source(long_hotspots=True)
    mask, _, mask_meta = mask_source()
    if (not source_prefix or not base.startswith(dispatch + source_prefix)
            or len(base)&1 or len(base)>=65534
            or stamp_key not in source_labels
            or not (0<=source_labels[stamp_key]
                    and source_labels[stamp_key]+128*16<=len(source_prefix))
            or any(not len(source_prefix)<=v<len(base)-shift or v&1 for v in offsets)
            or len(set(offsets))!=4 or geometry_entry>=kernel_entry
            or base[shift+geometry_entry:shift+geometry_entry+len(geom)]!=geom
            or base[shift+kernel_entry:shift+kernel_entry+len(mask)]!=mask
            or not mask_meta["original_mask_addressing"]
            or mask_meta["installable"] is not False):
        raise ValueError("G5 compact Col requires exact single-origin/Limit/P2a source")

    c = Code()
    c.raw(base.hex())
    B,L = c.branch,c.label

    def S(src,key): c.move(src,M(2,F[key]))
    def G(key,dst): c.move(M(2,F[key]),dst)

    def local(off, reg):
        if not 0<=off<=32767:
            raise ValueError("G5 compact Col local LEA range")
        c.word(0x41ea | (reg<<9))  # LEA (d16,A2),An
        c.word(off)

    def pc_call(entry):
        at=len(c.b)
        delta=shift+entry-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 compact Col PC32 call overflow")
        c.raw("4ebb0170"+pack(">i",delta).hex())

    def stamp_check(again):
        # The 16-byte *source* generation record is not in the 80B
        # origin receipt; preserve this separate ABA/rebank comparison.
        for key,base_off in (("id_a",0),("id_b",16)):
            G(key,D(0))
            c.quick(1,D(0),sub=True)
            c.shift(0,4,left=True)  # (ID-1) * 16
            at=len(c.b)
            delta=shift+source_labels[stamp_key]-(at+2)
            c.raw("41fb0170"+pack(">i",delta).hex())  # LEA source stamps,A0
            c.raw("d1c0")  # ADDA.L D0,A0
            for off in (0,4,8,12):
                c.move(M(0,off),D(4))
                if again:
                    c.alu("cmp",M(2,STAMPS_SNAP+base_off+off),4)
                    B(6,"col_compact_refuse")
                else:
                    c.move(D(4),M(2,STAMPS_SNAP+base_off+off))

    def limit_slots(again):
        c.move(M(2,CONTEXT+8),D(4))
        c.tst(D(4))
        tag="col_compact_limit_again_done" if again else "col_compact_limit_first_done"
        B(7,tag)  # source-validated null means no active Limit config
        for key,base_off in ((None,0),("id_a",16),("id_b",32)):
            c.move(M(2,CONTEXT+8),A(0))
            if key is not None:
                G(key,D(0))
                c.shift(0,4,left=True)  # ID * 16, slot0 is global
                c.raw("d1c0")  # ADDA.L D0,A0
            for off in (0,4,8,12):
                c.move(M(0,off),D(4))
                if again:
                    c.alu("cmp",M(2,LIMITS_SNAP+base_off+off),4)
                    B(6,"col_compact_refuse")
                else:
                    c.move(D(4),M(2,LIMITS_SNAP+base_off+off))
        L(tag)

    def origin(ident,where):
        G(ident,D(3))
        local(where,0)
        pc_call(origin_entry)
        c.move(A(7),A(2))
        c.imm("cmp",1,D(3))
        B(6,"col_compact_refuse")

    def copy_pair(where, out, tag):
        local(where,0)
        local(out,1)
        c.move(I(15),D(7))
        L(tag)
        c.move(POST(0),POST(1))  # 15 LONGs: 24B P0f + 36B P0j
        c.quick(1,D(7),sub=True)
        B(6,tag)

    def check_receipt(where, again, tag):
        local(where,0)
        local(again,1)
        c.move(I(20),D(7))
        L(tag)
        c.move(POST(0),D(4))
        c.alu("cmp",POST(1),4)
        B(6,"col_compact_refuse")
        c.quick(1,D(7),sub=True)
        B(6,tag)

    L(ENTRY)
    c.raw("48e7efee")  # same original AMOS register-save convention
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(0),"id_a");S(D(1),"id_b");S(D(4),"mode")
    S(A(3),"saved_a3");S(I(-1),"result")
    for key in ("id_a","id_b"):
        G(key,D(0))
        c.imm("cmp",1,D(0));B(5,"col_compact_refuse")
        c.imm("cmp",128,D(0));B(2,"col_compact_refuse")
    G("id_a",D(0));G("id_b",D(1))
    c.alu("cmp",D(1),0);B(7,"col_compact_refuse")
    G("mode",D(0))
    c.imm("cmp",1,D(0));B(2,"col_compact_refuse")

    # Source P5lb/B8 screen + epoch, real dimensions, and Limit owner.
    local(CONTEXT,1)
    pc_call(context_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_compact_refuse")
    limit_slots(False)

    # Reuse the ALREADY-LINKED source Flip origin for BOTH Bob IDs.
    # It validates the original P0f record, P0j Chip descriptor,
    # bank stamp, original AGBO hotspot and Flip mode twice per call.
    origin("id_a",SNAP_A)
    origin("id_b",SNAP_B)
    stamp_check(False)

    copy_pair(SNAP_A,PAIR,"col_compact_pair_a")
    copy_pair(SNAP_B,PAIR+60,"col_compact_pair_b")
    for idx,at in enumerate((SNAP_A+68,SNAP_A+72,SNAP_B+68,SNAP_B+72)):
        c.move(M(2,at),D(4))
        c.move(D(4),M(2,HOT+4*idx))

    G("id_a",D(0));G("id_b",D(1))
    local(PAIR,0);local(CONTEXT,1);local(HOT,3)
    c.move(M(2,CONTEXT+8),A(4))
    local(DESC,6)
    pc_call(geometry_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_compact_refuse")

    G("mode",D(0));local(DESC,0);local(DESC+40,1)
    c.move(M(2,SNAP_A+76),D(1))  # source-checked Flip A
    c.move(M(2,SNAP_B+76),D(4))  # source-checked Flip B
    pc_call(kernel_entry)
    c.move(A(7),A(2))
    c.imm("cmp",1,D(3));B(2,"col_compact_refuse")
    S(D(3),"result")

    # Final source and physical-state recheck AFTER the masked pixels.
    origin("id_a",AGAIN_A)
    origin("id_b",AGAIN_B)
    check_receipt(SNAP_A,AGAIN_A,"col_compact_compare_a")
    check_receipt(SNAP_B,AGAIN_B,"col_compact_compare_b")
    stamp_check(True)
    local(CONTEXT_AGAIN,1)
    pc_call(context_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_compact_refuse")
    local(CONTEXT,0);local(CONTEXT_AGAIN,1)
    c.move(I(12),D(7))
    L("col_compact_compare_context")
    c.move(POST(0),D(4))
    c.alu("cmp",POST(1),4)
    B(6,"col_compact_refuse")
    c.quick(1,D(7),sub=True)
    B(6,"col_compact_compare_context")
    limit_slots(True)
    B(0,"col_compact_return")

    L("col_compact_refuse")
    S(I(-1),"result")
    L("col_compact_return")
    G("saved_a3",A(3))
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 compact single-source Col over AP20 limit: base=%d new=%d" %
                         (len(base),len(native)))
    return native,{ENTRY:c.labels[ENTRY]},dict(
        capacity=128,entry=c.labels[ENTRY]-shift,
        added_bytes=len(native)-len(base),
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        source_pair_bytes=120,collision_descriptor_bytes=80,
        checked_origin_bytes=80,checked_origin_calls=4,
        atomic_single_native_entry=True,
        source_chip_rechecked=True,flip_modes_rechecked=True,
        limit_three_slots_rechecked=True,
        original_bank_stamps_rechecked=True,
        one_source_owner=True,no_extra_cache=True,
        original_mask_kernel=True,projected_long_hotspots=True,
        source_hotspots=True,recheck_source_hotspots=True,
        source_screen_limit=True,recheck_screen_limit=True,
        no_caller_descriptors=True,no_caller_hotspot_pointer=True,
        capacity_bytes=len(native),installable=False,
        gates="RAM MC68020 modeled only; not A integral, B/C/D/real DMA")


if __name__=="__main__":
    print("G5_015_COMPACT_COL_FLIP_SOURCE_ONLY", ENTRY, FRAME)
