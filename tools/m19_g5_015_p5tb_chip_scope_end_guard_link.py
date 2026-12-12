#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Fail-closed G5/0.15 P5tb End/Close while a Flip Chip scope is borrowed.

P0d Flip CLEAR can refuse after its private MEMF_CHIP mirror was ARM-ed.
The serialized painter correctly does NOT FreeMem then: P0d may still
hold a DMA borrower. Historical P5tb End/Close has no knowledge of the
104-byte B7 scope and must NOT retire the shared screen owner until all
temporary Flip payload words are zero.

Insert two reversible 4-byte BRA.W veneers AFTER the original native
MOVEM prologue of the existing P5tb End callback and P5tb Close, then
append ONE common MC68020 guard to the SAME G5 128-Bob AP20 group.
Keep the original first 4-byte callback signatures unchanged.
Derive the scope from the source-verified P5k B7 callback, require both
TypeOfMem endpoints, the exact G5F! magic and ALL 25 payload LONGs zero.
An armed scope, pending descriptor, bad pointer or corrupted magic
refuses both End and Close BEFORE any OS/destroy path; all resources,
AMOS callback slots and B8 ownership remain untouched for recovery.

Recovery runs only on an authenticated same-owner B7 scope: DISARM
before using the existing canonical Chip-retirement code, WaitBlit then
FreeMem with exact size; on failure leave the ticket and refuse Close.
Corrupt/fabricated scopes remain fail-closed. No fresh Chip allocator,
no new Bob cache or second table. Source-pinned emitters untouched.
RAM-only; AMOS/Compiler/OS/DMA must be qualified separately.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_g5_p5tb_dirty_ready_end_128_emit import (
    CALLBACK, CLOSE, FRAME,
)
from m19_g5_015_flip_b7_scope_emit import MAGIC, SCOPE_BYTES, S
from m19_p0j_swap_barrier_emit import STATE_A5
from m19_g5_015_flip_chip_retire_128_emit import ENTRY as CHIP_RETIRE

SAVE=bytes.fromhex("48e7fffe")
ALLOC=bytes.fromhex("4fef")+pack(">h",-FRAME)
BRANCH_BYTES=4
PAYLOAD_LONGS=(SCOPE_BYTES-4)//4
assert FRAME==112 and PAYLOAD_LONGS==25

def link(native:bytes, *,p5s:bytes,p5s_labels:dict,
         p5z:bytes,p5z_labels:dict,
         b7_callback_offset:int,b7_scope_offset:int,
         retire_entry:int,prior_b7_delta_patch:dict)->tuple[bytes,dict]:
    dispatch=DISPATCH_V2
    if (not native.startswith(dispatch+p5s)
        or len(native)&1 or len(native)>=65534
        or sha256(native).hexdigest()!=prior_b7_delta_patch["patched_sha256"]
        or "p5k_registration_state" not in p5s_labels
        or CALLBACK not in p5z_labels or CLOSE not in p5z_labels
        or not p5s or not p5z or len(p5s)<10000
        or not len(p5s)<=retire_entry<len(native)-len(dispatch)
        or retire_entry&1
        or not prior_b7_delta_patch["source_p5tb_end_unchanged"]):
        raise ValueError("G5 P5tb scope guard source/receipt mismatch")
    delta=b7_scope_offset-b7_callback_offset
    if (delta<=0 or delta>65534 or delta&1
            or b7_scope_offset+SCOPE_BYTES>65534):
        raise ValueError("G5 Flip scope must be in same source B7 group")
    prefix=len(dispatch)+len(p5s)
    target_cb=prefix+p5z_labels[CALLBACK]
    target_close=prefix+p5z_labels[CLOSE]
    old=SAVE+ALLOC
    if (target_cb==target_close or target_cb&1 or target_close&1
        or target_cb< len(dispatch)+len(p5s)
        or target_close>=len(dispatch)+len(p5s)+len(p5z)
        or any(native[t:t+len(old)]!=old
               for t in (target_cb,target_close))):
        raise ValueError("G5 P5tb callback/Close original prologue drift")

    c=Code();c.raw(native.hex())
    B,L=c.branch,c.label
    def jmp(at_dst):
        here=len(c.b)
        displacement=at_dst-(here+2)
        if not -(1<<31)<=displacement<(1<<31):
            raise ValueError("G5 End/Close re-entry PC32 overflow")
        c.raw("4efb0170"+pack(">i",displacement).hex())
    def call_retire():
        here=len(c.b)
        dst=len(dispatch)+retire_entry
        pc32=dst-(here+2)
        if not -(1<<31)<=pc32<(1<<31):
            raise ValueError("G5 Chip retire PC32 pointer overflow")
        c.raw("4ebb0170"+pack(">i",pc32).hex())
    def p5k():
        here=len(c.b)
        dst=len(dispatch)+p5s_labels["p5k_registration_state"]
        delta32=dst-(here+2)
        if not -(1<<31)<=delta32<(1<<31):
            raise ValueError("G5 P5k PC32 source relocation overflow")
        c.raw("41fb0170"+pack(">i",delta32).hex())
    def type_of_mem(extra):
        c.move(D(4),D(0))
        if extra:
            c.imm("add",extra,D(0));B(5,"g5_scope_guard_bad")
        c.move(D(0),A(1))
        c.raw("2c780004") # ExecBase from AbsExecBase
        c.call_os(-534) # TypeOfMem(A1)
        c.tst(D(0));B(7,"g5_scope_guard_bad")

    L("g5_scope_end_entry_guard")
    B(1,"g5_scope_guard_check")
    c.tst(D(0));B(7,"g5_scope_end_refuse")
    c.raw(ALLOC.hex()) # execute original LEA -FRAME(SP),SP
    jmp(target_cb+len(SAVE)+len(ALLOC))
    L("g5_scope_end_refuse")
    c.raw("4cdf7fff4e75") # End callback preserves every original register

    L("g5_scope_close_entry_guard")
    B(1,"g5_scope_guard_check")
    c.tst(D(0));B(7,"g5_scope_close_refuse")
    c.raw(ALLOC.hex())
    jmp(target_close+len(SAVE)+len(ALLOC))
    L("g5_scope_close_refuse")
    c.raw("4cdf7fff760074004e75") # private numeric Close -> D3=D2=0

    L("g5_scope_guard_check")
    # P5k registration root is the actual single P5d/P0f source owner.
    p5k()
    c.move(M(0,4),D(0)) # original source P5i! B7 callback
    c.tst(D(0));B(7,"g5_scope_guard_bad")
    c.imm("add",delta,D(0));B(5,"g5_scope_guard_bad")
    c.move(D(0),D(4)) # save pointer in callee-saved D4
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"g5_scope_guard_bad") # 68k LONG alignment
    type_of_mem(0)
    type_of_mem(SCOPE_BYTES-1)
    c.move(D(4),A(0))
    c.imm("cmp",MAGIC,M(0,0));B(6,"g5_scope_guard_bad")
    c.raw("41e80004") # LEA 4(A0),A0: skip immutable G5F! magic
    c.move(I(PAYLOAD_LONGS),D(7))
    L("g5_scope_guard_zero_loop")
    c.move(POST(0),D(0))
    c.tst(D(0));B(6,"g5_scope_guard_recover")
    c.quick(1,D(7),sub=True);B(6,"g5_scope_guard_zero_loop")
    c.move(I(1),D(0));c.raw("4e75")

    # A nonzero source B7 scope may retain the P2b MEMF_CHIP mirror
    # after a refused P0d CLEAR. This is the ONLY durable 36B receipt.
    # Disarm owner BEFORE graphics.library WaitBlit; the P0d hook can
    # no longer borrow the mirror. Then call the existing SAME-GROUP
    # canonical P2b retirement: P5lb/B8 epoch, both CHIP endpoints,
    # original graphics base, WaitBlit -> FreeMem and zero 36B on success.
    # On a transient retirement refusal, leave the original scope payload
    # (owner already zero) for a later safe retry; NEVER close B8/End.
    L("g5_scope_guard_recover")
    c.move(D(4),A(0))                # real B7 scope, checked above
    c.move(M(0,S["state"]),D(0))
    c.tst(D(0));B(7,"g5_scope_guard_bad")
    c.alu("cmp",M(5,STATE_A5),0);B(6,"g5_scope_guard_bad")
    c.move(M(0,S["owner"]),D(0))
    c.tst(D(0));B(7,"g5_scope_recover_owner_disarmed")
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"g5_scope_guard_bad")
    L("g5_scope_recover_owner_disarmed")
    c.move(M(0,S["ident"]),D(0))
    c.imm("cmp",1,D(0));B(5,"g5_scope_guard_bad")
    c.imm("cmp",128,D(0));B(2,"g5_scope_guard_bad")
    c.move(I(0),M(0,S["owner"]))     # DISARM FIRST; prevents any new P0d borrow
    c.raw("41ec"+pack(">h",S["mirror"]).hex()) # LEA mirror(A4),A0
    call_retire()
    c.imm("cmp",1,D(3));B(6,"g5_scope_guard_bad")
    # Canonical retire has already waited for Blitter and freed exact
    # CHIP allocation, and zeroed its 36B descriptor. Only now zero the
    # remaining durable B7 ticket (25 LONGs); then normal P5tb Close/End
    # is allowed to perform its original ownership and callback checks.
    c.move(D(4),A(0))
    c.raw("41e80004")
    c.move(I(PAYLOAD_LONGS),D(7))
    L("g5_scope_recover_clear")
    c.move(I(0),POST(0))
    c.quick(1,D(7),sub=True);B(6,"g5_scope_recover_clear")
    c.move(I(1),D(0));c.raw("4e75")
    L("g5_scope_guard_bad")
    c.move(I(0),D(0));c.raw("4e75")

    assembled=c.out()
    if (len(assembled)&1 or len(assembled)>=65534
        or any(c.labels[key]&1 for key in
            ("g5_scope_end_entry_guard","g5_scope_close_entry_guard",
             "g5_scope_guard_check"))):
        raise ValueError("G5 P5tb scope End/Close guard exceeds single AP20")
    patches=[]
    for entry,label in (
        (target_cb,"g5_scope_end_entry_guard"),
        (target_close,"g5_scope_close_entry_guard")):
        at=entry+len(SAVE)
        displacement=c.labels[label]-(at+2)
        if not -(1<<15)<=displacement<(1<<15):
            raise ValueError("G5 P5tb scope BRA.W displacement outside PC16")
        old_4=assembled[at:at+BRANCH_BYTES]
        new_4=bytes.fromhex("6000")+pack(">h",displacement)
        if old_4!=ALLOC:
            raise ValueError("G5 source frame LEA changed before guard veneer")
        patches.append((at,old_4,new_4))
    changed=bytearray(assembled)
    for at,old_4,new_4 in patches:
        changed[at:at+4]=new_4
    fixed=bytes(changed)
    receipt=dict(
        patch_bytes=2*BRANCH_BYTES,
        added_bytes=len(fixed)-len(native),
        source_b7_scope_delta=delta,
        public_callback_prologues_unchanged=True,
        p5tb_original_frame_replayed=True,
        p5tb_guard_zero_payload_longs=PAYLOAD_LONGS,
        checked_scope_magic=MAGIC,
        checked_scope_endpoints=True,
        close_refuses_with_live_chip=True,
        end_refuses_with_live_chip=True,
        no_chip_mutation_or_free=False,
        recovery_uses_original_p2b_retire=True,
        recovery_waitblit_before_freemem=True,
        recovery_disarm_owner_before_dma_wait=True,
        recovery_keeps_chip_on_failure=True,
        recovery_requires_source_state_and_id=True,
        retire_entry=retire_entry,
        windows=tuple((at,old.hex(),new.hex())
                      for at,old,new in patches),
        original_sha256=sha256(native).hexdigest(),
        source_p5s_sha256=sha256(p5s).hexdigest(),
        source_p5z_sha256=sha256(p5z).hexdigest(),
        sha256=sha256(fixed).hexdigest(),
        native_bytes=len(fixed),
        installable=False,
        gates="RAM MC68020 with modeled OS; B/C/D/DMA not executed")
    if undo(fixed,receipt)!=native:
        raise ValueError("G5 End/Close scope guard reversible witness failed")
    return fixed,receipt

def undo(native:bytes,receipt:dict)->bytes:
    if sha256(native).hexdigest()!=receipt["sha256"]:
        raise ValueError("G5 P5tb scope guard patched SHA drift")
    if len(native)-receipt["added_bytes"]<=0:
        raise ValueError("G5 P5tb scope guard extent drift")
    before=bytearray(native[:len(native)-receipt["added_bytes"]])
    for at,old,new in receipt["windows"]:
        old_4=bytes.fromhex(old);new_4=bytes.fromhex(new)
        if (len(old_4)!=4 or len(new_4)!=4
            or before[at:at+4]!=new_4):
            raise ValueError("G5 scope guard restore instruction drift")
        before[at:at+4]=old_4
    original=bytes(before)
    if sha256(original).hexdigest()!=receipt["original_sha256"]:
        raise ValueError("G5 P5tb scope original SHA mismatch")
    return original
