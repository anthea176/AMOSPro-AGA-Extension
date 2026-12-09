#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c7 private 128-Bob B8 Clear BACK snapshot, no public hook.

Append-only to EXACT P5lm. A private Clear stage for a SAFE physical
back page ALREADY snapshot by B8. Authenticates common P5d/P0f 128
owner and B8 epoch via P5lc, requires B5 IDLE and valid snapshot of
the selected physical back. Uses ORIGINAL P5lb SafePort/WaitBlit
restore; on attempted restore failure latches B7 DIRTY via the
authenticated P5k callback to prevent unsafe Swap. No implicit Swap,
no Bob record mutation, no public Clear semantics for DIRTY/READY.
Only a partial replacement for historical 64-slot B8 Clear.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lm_open_completion_transaction_emit import emit as emit_p5lm
from m19_b8_page_manager_emit import R as B8
from m19_g5_p5k_public_compat_128_emit import R as P5K

P5LM_GIT_BLOB="375b1cfccbdd01d3bd8c149826d263f886595026"
ENTRY="p5ln_clear_safe_back_128_entry"
FRAME=48
F=dict(bit=0,db=4,valid=8)

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         registry_close_delta:int,swap_delta:int,close_delta:int):
    src=Path(__file__).with_name(
        "m19_g5_p5lm_open_completion_transaction_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()
    if blob!=P5LM_GIT_BLOB:
        raise ValueError(f"G5-P5ln source P5lm drift {blob}")
    previous,labels,_=emit_p5lm(bank_delta,guard_delta,
        registry_delta,registry_close_delta,swap_delta,close_delta)
    assert all(x in labels for x in (
        "p5lc_consumer_guard","p5lb_b8_restore_entry",
        "p5k_registration_state","b8_service_root"))
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(4))

    # P5lc confirms one 128 owner, B8 epoch, screen and B5 IDLE.
    B(1,"p5lc_consumer_guard")
    c.move(A(7),A(4))  # helper may use A4 for P5k registration root
    c.tst(D(0));B(7,"p5ln_refuse")
    c.lea(1,"b8_service_root")
    c.move(M(1,B8["db"]),D(0));c.tst(D(0));B(7,"p5ln_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5ln_refuse")
    c.move(D(0),M(4,F["db"]))
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5ln_refuse")
    c.move(M(4,F["db"]),D(0));c.imm("add",11,D(0))
    B(5,"p5ln_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5ln_refuse")
    c.move(M(4,F["db"]),A(0));c.move(M(0,8),D(0))
    c.tst(D(0));B(7,"p5ln_front_zero")
    c.imm("cmp",1,D(0));B(6,"p5ln_refuse")
    c.move(I(1),M(4,F["bit"])) # front1 -> physical back0
    B(0,"p5ln_back_selected")
    L("p5ln_front_zero")
    c.move(I(2),M(4,F["bit"])) # front0 -> physical back1
    L("p5ln_back_selected")

    c.lea(1,"b8_service_root")
    c.move(M(1,B8["valid"]),D(0))
    c.imm("cmp",3,D(0));B(2,"p5ln_refuse")
    c.move(D(0),M(4,F["valid"]))
    c.move(M(4,F["bit"]),D(1));c.alu("and",D(1),0)
    c.tst(D(0));B(7,"p5ln_refuse") # no prior snapshot, no touching pixels

    # Authenticated P5lb restore uses the original B8 SafePort/WaitBlit
    # non-front physical BitMap, never the displayed front.
    B(1,"p5lb_b8_restore_entry")
    c.tst(D(3));B(7,"p5ln_poison")
    # Clear restores pixels only. IDLE is already required; no force-reset
    # of DIRTY/READY, no hidden Swap, no stale new snapshot capture.
    B(0,"p5ln_success")

    L("p5ln_poison")
    # A failed restore can have written partial pixels. Source B7 callback
    # with mode=0 attempts guarded BEGIN/DIRTY, never fake READY/IDLE.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["callback"]),D(0));c.tst(D(0))
    B(7,"p5ln_refuse")
    c.move(D(0),A(0));c.move(I(0),D(5))
    c.raw("4e90")
    L("p5ln_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    L("p5ln_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    native=c.out()
    assert native.startswith(previous)
    assert c.labels[ENTRY]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5lm_git_blob=blob,
        native_bytes=len(native),added_bytes=len(native)-len(previous),
        sha256=sha256(native).hexdigest(),slots=128,
        clear="PRIVATE BACK RESTORE EXISTING B8 PHYSICAL SNAPSHOT ONLY",
        refused="B5 DIRTY/READY, absent snapshot, wrong owner/epoch",
        public="NO TOKENS REBOUND; 64 B8 Clear STILL PUBLIC",
        os_dma="MODELED ONLY",Gates_B_C_D="NOT EXECUTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7();cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LN_PRIVATE_BACK_CLEAR_128_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"],cb-b7["guarded_close_entry"])[2],
          flush=True)
