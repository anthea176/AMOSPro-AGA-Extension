#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5s: private after-original-Open -> P5lm -> source B7 End -> P5r.

Single-task, source-pinned, append-only P5r native group. Reject foreign
or half-patched AMOS End callbacks before any allocation. Authenticate the
exact original AGA End via AGA State and P0c signature, complete P5lm
P5d+B8 allocation, authenticate B7 End from the P5i source callback,
then stage B7 End and invoke P5r's checked registrar.

If P5r cannot register, restore the original AGA End callback pair only
when still B7-owned, then invoke P5q's original guarded Close/postclose
rollback. Never claim an Open success if End is unarmed.

Does NOT replace public Screen Open, nor support End while B5 DIRTY/READY.
No hardware DMA claim. MC68020/68EC020 minimum; RAM-only AP20 candidate.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5r_end_callback_128_emit import (
    emit as emit_p5r,P0C_END_SOURCE_BLOB,END_SIGNATURE,
    END1,END2,END_PROLOGUE,STATE_A5,OLD_END_DELTA,
)
from m19_g5_p5k_public_compat_128_emit import R as P5K

P5R_SOURCE_BLOB="a4c1e7cbb024e02f60daf63fe5315ec2edb75f0c"
ENTRY="p5s_completed_open_end_handoff_128_entry"
FRAME=32
F=dict(callback=0,old_end=4,b7_end=8)
assert max(F.values())+4<=FRAME

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         registry_close_delta:int,swap_delta:int,close_delta:int,
         end_delta:int):
    src=Path(__file__).with_name(
        "m19_g5_p5r_end_callback_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()
    if blob!=P5R_SOURCE_BLOB:
        raise ValueError(f"G5-P5s exact qualified P5r source drift {blob}")
    previous,labels,_=emit_p5r(bank_delta,guard_delta,registry_delta,
                                registry_close_delta,swap_delta,close_delta,
                                end_delta)
    assert all(k in labels for k in (
        "p5lm_complete_open_128_entry","p5r_end_hook_arm_128_entry",
        "p5q_checked_close_128_entry","p5k_registration_state"))
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe") # End/AMOS preserved set D0-D7/A0-A6
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(0),M(7,F["callback"]))
    c.move(I(0),M(7,F["old_end"]))
    c.move(I(0),M(7,F["b7_end"]))

    # ORIGINAL AGA callback ownership must be known before P5lm allocates
    # either P5d or B8. A5+0x1d0 is mapped before dereferencing state.
    c.move(A(5),D(0))
    c.tst(D(0));B(7,"p5s_fail")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5s_fail")
    c.imm("add",END2,D(0));B(5,"p5s_fail")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5s_fail")
    c.move(M(5,STATE_A5),D(0))
    c.imm("cmp",OLD_END_DELTA,D(0));B(5,"p5s_fail")
    c.imm("sub",OLD_END_DELTA,D(0));B(5,"p5s_fail")
    c.move(D(0),M(7,F["old_end"]))
    for extra in (0,11):
        c.move(M(7,F["old_end"]),D(0))
        if extra:c.imm("add",extra,D(0));B(5,"p5s_fail")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5s_fail")
    c.move(M(7,F["old_end"]),A(0))
    for k,word in enumerate(END_SIGNATURE):
        c.imm("cmp",word,M(0,k*4));B(6,"p5s_fail")
    c.move(M(7,F["old_end"]),D(1))
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5s_fail")

    # The true B7 Screen Open has ALREADY completed. This is the single
    # source P5lm completion, with P5k boot and two B8 snapshots.
    c.move(M(7,F["callback"]),A(0))
    B(1,"p5lm_complete_open_128_entry")
    c.tst(D(3));B(7,"p5s_fail")

    # Never overwrite callbacks that changed unexpectedly during the
    # allocation transaction (even though AMOS is assumed serialized).
    c.move(M(7,F["old_end"]),D(1))
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5s_rollback_unarmed")

    # P5i source-proven B7 callback -> source B7 original End delta.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["callback"]),D(0))
    c.imm("cmp",end_delta,D(0));B(5,"p5s_rollback_unarmed")
    c.imm("sub",end_delta,D(0));B(5,"p5s_rollback_unarmed")
    c.move(D(0),M(7,F["b7_end"]))
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5s_rollback_unarmed")
    for extra in (0,3):
        c.move(M(7,F["b7_end"]),D(0))
        if extra:c.imm("add",extra,D(0));B(5,"p5s_rollback_unarmed")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5s_rollback_unarmed")
    c.move(M(7,F["b7_end"]),A(0))
    c.imm("cmp",END_PROLOGUE,M(0,0));B(6,"p5s_rollback_unarmed")

    c.move(M(7,F["b7_end"]),D(0))
    c.move(D(0),M(5,END1))
    c.move(D(0),M(5,END2))
    B(1,"p5r_end_hook_arm_128_entry")
    c.tst(D(3));B(6,"p5s_success")

    # Undo the temporary B7 hook ONLY when BOTH callbacks still point to
    # the exact source B7, never overwrite a foreign callback.
    L("p5s_rollback")
    c.move(M(7,F["b7_end"]),D(1))
    c.tst(D(1));B(7,"p5s_fail")
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5s_fail")
    c.move(M(7,F["old_end"]),D(0))
    c.move(D(0),M(5,END1))
    c.move(D(0),M(5,END2))
    # Original guarded B7 Close -> P5lb B8/P5d/P5k postclose.
    B(1,"p5q_checked_close_128_entry")
    B(0,"p5s_fail")

    # Failed after P5lm allocation but BEFORE staging B7 End: its two
    # callbacks are still original AGA End. Never strand the P5d/B8 owner.
    L("p5s_rollback_unarmed")
    c.move(M(7,F["old_end"]),D(1))
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5s_fail")
    B(1,"p5q_checked_close_128_entry")
    B(0,"p5s_fail")

    L("p5s_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5s_fail")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")

    native=c.out()
    assert native.startswith(previous)
    assert c.labels[ENTRY]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        source_p5r_blob=blob,source_p0c_blob=P0C_END_SOURCE_BLOB,
        sha256=sha256(native).hexdigest(),native_bytes=len(native),
        added_bytes=len(native)-len(previous),objects=128,
        open="ORIGINAL B7 ALREADY OPEN; P5lm P5d/B8; P5r End ARM",
        end="B7 ORIGINAL AFTER SOURCE CALLBACK AUTHENTICATION",
        rollback="RESTORE ORIGINAL AGA END IF B7-OWNED; P5q CLOSE",
        unsafe_end="DIRTY/READY/BUSY NOT SOLVED; NEVER PUBLIC",
        ap20="RAM PRIVATE ONLY; B/C/D NOT RUN")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as b7_emit
    _,b7,_=b7_emit();cb=b7["p5i_b7_callback_entry"]
    print("G5_P5S_OPEN_END_HANDOFF_PRIVATE_128_MC68020_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"],cb-b7["guarded_close_entry"],
               cb-b7["b7_end_entry"])[2],flush=True)
