#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c4a: private guarded Screen Close then 128/B8 retirement.

Append to EXACT P5lj native source. No public tokens or End callback.
Before the original B7 guarded_close_entry, validate shared P5k A5,
P5lb and B8 ownership/epoch. Then invoke exactly the original B7
Screen Close. P5lb POSTCLOSE checks Screen* NULL before either snapshot,
P5d object or P5k callback is freed. Failed Close MUST retain resources.

Only the owning AMOS task may serialize Open/Close/End. TypeOfMem and
CPU emulation cannot establish actual hardware DMA quiescence. This
entry is private; never bypass original OS Screen Close.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lj_p2d_update_swap_128_emit import emit as emit_p5lj
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

P5LJ_GIT_BLOB="6271173f9e0116b9f6d3b36a892ccbc88fd08109"
FRAME=48
CLOSE_PTR=0
ENTRY="p5lk_close_then_retire_128_entry"
CLOSE_PROLOGUE=0x48e7fffe

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         registry_close_delta:int,swap_delta:int,close_delta:int):
    predecessor=Path(__file__).with_name(
        "m19_g5_p5lj_p2d_update_swap_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(predecessor)).encode()+b"\0"+predecessor).hexdigest()
    if blob!=P5LJ_GIT_BLOB:
        raise ValueError(f"G5-P5lk source P5lj drift {blob}")
    if close_delta<8 or close_delta>=65534 or close_delta&1:
        raise ValueError("G5-P5lk invalid guarded_close source delta")
    previous,labels,_=emit_p5lj(
        bank_delta,guard_delta,registry_delta,
        registry_close_delta,swap_delta)
    assert all(x in labels for x in (
        "p5lb_b8_retire_after_close_entry","p5k_registration_state",
        "p5lb_state","b8_service_root"))
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    c.move(I(0),M(2,CLOSE_PTR))
    # No close for unregistered/foreign owners, or a stale B8 epoch.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lk_refuse");c.tst(D(0));B(7,"p5lk_refuse")
    c.lea(0,"p5lb_state")
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lk_refuse");c.tst(D(0));B(7,"p5lk_refuse")
    c.move(M(0,P5LB["epoch"]),D(0))
    c.tst(D(0));B(7,"p5lk_refuse")
    c.lea(1,"b8_service_root")
    c.alu("cmp",M(1,B8["epoch"]),0)
    B(6,"p5lk_refuse")
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lk_refuse");c.tst(D(0));B(7,"p5lk_refuse")

    # Pin original B7 guarded Close by P4b source receipt, relative
    # to the same registered authenticated B7 callback as P5k.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["callback"]),D(0))
    c.imm("cmp",close_delta,D(0))
    B(5,"p5lk_refuse")
    c.imm("sub",close_delta,D(0))
    B(5,"p5lk_refuse")
    c.move(D(0),M(2,CLOSE_PTR))
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"p5lk_refuse")
    for end in (0,3):
        c.move(M(2,CLOSE_PTR),D(0))
        if end:
            c.imm("add",end,D(0));B(5,"p5lk_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5lk_refuse")
    c.move(M(2,CLOSE_PTR),A(0))
    c.imm("cmp",CLOSE_PROLOGUE,M(0,0))
    B(6,"p5lk_refuse")

    # The original instruction ABI returns no numeric result. P5lb is
    # the authoritative post-close check: it refuses if Screen* is live.
    c.move(M(2,CLOSE_PTR),A(0))
    c.raw("4e90")
    B(1,"p5lb_b8_retire_after_close_entry")
    c.tst(D(3));B(7,"p5lk_refuse")
    L("p5lk_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5lk_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    native=c.out()
    assert native.startswith(previous)
    assert c.labels[ENTRY]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5lj_git_blob=P5LJ_GIT_BLOB,prefix_bytes=len(previous),
        added_bytes=len(native)-len(previous),native_bytes=len(native),
        sha256=sha256(native).hexdigest(),slots=128,
        close="SOURCE B7 guarded_close_entry, not replaced",
        retire="SOURCE P5lb postclose B8 both pages -> P5d -> P5k",
        close_delta=close_delta,public="PRIVATE; NO OPEN/END REBIND",
        os_dma="MODELED ONLY",BCD="NOT EXECUTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LK_PRIVATE_128_GUARDED_CLOSE_THEN_POSTCLOSE_RETIRE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"],cb-b7["guarded_close_entry"])[2],
          flush=True)
