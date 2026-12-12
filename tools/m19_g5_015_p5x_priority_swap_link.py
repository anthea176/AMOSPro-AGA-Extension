#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Bind the ALREADY-ROUTED source P5x AutoSwap to real G5 Priority/Flip.

No new AP20 group/entry/table/cache, no changed AMOS tokens. P5s/P5z
(P5tb/P5x), original P5r and source End callback MUST be co-located in
the one G5 128-Bob native group as established by the source P5aa emit.

Source P5x authenticates the real P5r callback, determines the source
P5lj painter target from its source-local offset and authenticates its
48e7fffe prologue before transferring the End pair to the original
B7 P0c path. It subsequently restores P5tb End, checks B5 IDLE /
DIRTY and normalizes pre-Swap guard identities on an actual Swap.

The old P5lj target lacks the new G5 sorted B7 Limit/Planes/Flip path.
Patch ONLY its two source-verified 6-byte immediate instructions:
    CMPI.L #old_back_delta,D0 -> CMPI.L #0,D0
    SUBI.L #old_back_delta,D0 -> ADDI.L #new_front_delta,D0
The existing BCS following ADDI catches unsigned pointer wrap.
P5x's original TypeOfMem endpoints, P5lj-compatible 48e7fffe
prologue, End pair transition, guarded Swap and failure path remain
byte-for-byte SOURCE IDENTICAL. The new target is G5's mode-aware
Priority Update+Swap (which reads 0..3 screen-epoch priority and
executes the real serialized B7/Flip painter).

This is a candidate source-proven 12-byte RAM patch, NOT an edit of
the source-pinned historical P5x/P5y/P5z or an installed library.
Preserve the old 12 bytes in a receipt for independent reversal/audit.
No claim of AMOS Interpreter/Compiler/hardware DMA tests.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5r_end_callback_128_emit import END_CALLBACK
from m19_g5_p5x_auto_update_swap_128_emit import MODE,SWAP

CMPI_D0=bytes.fromhex("0c80")
SUBI_D0=bytes.fromhex("0480")
ADDI_D0=bytes.fromhex("0680")
REQUIRED_PROLOGUE=bytes.fromhex("48e7fffe")
PATCH_BYTES=12

def link(native:bytes, *,p5s:bytes,p5s_labels:dict,
         p5z:bytes,p5z_labels:dict,target_entry:int,
         source_p5x_delta:int)->tuple[bytes,dict]:
    dispatch=DISPATCH_V2
    source_prefix=dispatch+p5s+p5z
    if (not native.startswith(source_prefix) or len(native)&1
        or len(native)>=65534 or not p5s or not p5z
        or END_CALLBACK not in p5s_labels
        or "p5lj_p2d_update_then_swap_128_entry" not in p5s_labels
        or SWAP not in p5z_labels or MODE not in p5z_labels
        or "p5x_plain_swap" not in p5z_labels
        or p5z_labels[MODE]>=p5z_labels[SWAP]
        or p5z_labels[SWAP]>=p5z_labels["p5x_plain_swap"]
        or not 0<source_p5x_delta<32766):
        raise ValueError("G5 P5x link source P5s/P5z provenance mismatch")
    old_delta=(p5s_labels[END_CALLBACK]-
               p5s_labels["p5lj_p2d_update_then_swap_128_entry"])
    if old_delta!=source_p5x_delta:
        raise ValueError("G5 P5x source callback -> P5lj delta drift")
    p5r=len(dispatch)+p5s_labels[END_CALLBACK]
    target=len(dispatch)+target_entry
    new_delta=target-p5r
    if (not 0<new_delta<65534 or target&1 or target>=len(native)
        or native[target:target+len(REQUIRED_PROLOGUE)]!=REQUIRED_PROLOGUE
        or p5r&1 or p5r>=len(dispatch)+len(p5s)):
        raise ValueError("G5 P5x mode-aware target identity/prologue changed")
    start=len(dispatch)+len(p5s)+p5z_labels[SWAP]
    stop=len(dispatch)+len(p5s)+p5z_labels["p5x_plain_swap"]
    window=native[start:stop]
    old_cmp=CMPI_D0+pack(">i",old_delta)
    old_sub=SUBI_D0+pack(">i",old_delta)
    if (window.count(old_cmp)!=1 or window.count(old_sub)!=1
        or window.index(old_sub)<=window.index(old_cmp)):
        raise ValueError("G5 P5x exact CMPI/SUBI source instruction pair missing")
    cmp_at=start+window.index(old_cmp)
    sub_at=start+window.index(old_sub)
    # P5x source has BCS.W after BOTH instructions. Do not remove
    # either decision or any of the original End/Swap identity checks.
    if (native[cmp_at+6:cmp_at+8]!=bytes.fromhex("6500")
        or native[sub_at+6:sub_at+8]!=bytes.fromhex("6500")
        or sub_at-cmp_at<10):
        raise ValueError("G5 P5x source unsigned-carry reject branches drift")
    new_cmp=CMPI_D0+pack(">i",0)
    new_add=ADDI_D0+pack(">i",new_delta)
    changed=(native[:cmp_at]+new_cmp+
             native[cmp_at+6:sub_at]+new_add+native[sub_at+6:])
    receipt=dict(
        patch_bytes=PATCH_BYTES,
        windows=((cmp_at,old_cmp.hex(),new_cmp.hex()),
                 (sub_at,old_sub.hex(),new_add.hex())),
        p5s_sha256=sha256(p5s).hexdigest(),
        p5z_sha256=sha256(p5z).hexdigest(),
        parent_sha256=sha256(native).hexdigest(),
        patched_sha256=sha256(changed).hexdigest(),
        p5x_mode_entry=len(p5s)+p5z_labels[MODE],
        p5x_swap_entry=len(p5s)+p5z_labels[SWAP],
        old_p5lj_delta=old_delta,
        new_priority_dispatch_delta=new_delta,
        p5r_source_entry=p5s_labels[END_CALLBACK],
        priority_swap_target=target_entry,
        exact_b7_end_pair_unchanged=True,
        fail_closed_carry=True,
        public_tokens_unchanged=True,
        no_extra_allocation=True,installable=False,
        gates="RAM source/AP20/MC68020 only; no real B/C/D/DMA")
    if undo(changed,receipt)!=native:
        raise ValueError("G5 P5x source patch reverse witness failed")
    return changed,receipt

def undo(patched:bytes,receipt:dict)->bytes:
    if sha256(patched).hexdigest()!=receipt["patched_sha256"]:
        raise ValueError("G5 P5x reverse incorrect patched SHA")
    raw=bytearray(patched)
    for at,oldhex,newhex in receipt["windows"]:
        old,new=bytes.fromhex(oldhex),bytes.fromhex(newhex)
        if (len(old)!=6 or len(new)!=6 or
            bytes(raw[at:at+6])!=new):
            raise ValueError("G5 P5x reverse instruction identity mismatch")
        raw[at:at+6]=old
    result=bytes(raw)
    if sha256(result).hexdigest()!=receipt["parent_sha256"]:
        raise ValueError("G5 P5x reverse original SHA mismatch")
    return result
