#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c3a: private 128-object BACK Update then checked B7 Swap.

The single P5d/P0f table and BOTH B8 physical page snapshots come from
the source-pinned P5li prefix. The original P5ld update checks all 128
Bobs, restores/captures the correct back and paints through the real B7
Safe Blitter. Only AFTER update success, this wrapper invokes the exact
B7 guarded_swap_entry located via ORIGINAL source labels.

Any failed Update aborts WITHOUT Swap; P5ld's DIRTY latch continues to
block later presentation after a possible partial write. A failed
guarded Swap is propagated; no attempt is made to force B5 IDLE.
Do not confuse a modeled graphics.library/Blitter CPU test with DMA proof.

No public AP20 token, old 64 consumers, Lib, ASC or ABK altered.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as emit_p5li
from m19_g5_p5k_public_compat_128_emit import R as P5K

P5LI_GIT_BLOB="81e4a6db0c85729e7827afb7cf83ad177da04467"
FRAME=48
CALLBACK=0
SWAP_PTR=4
ENTRY="p5lj_p2d_update_then_swap_128_entry"
SWAP_PROLOGUE=0x48e7efee

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         close_delta:int,swap_delta:int):
    raw=Path(__file__).with_name(
        "m19_g5_p5li_p1e_retire_then_edit_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5LI_GIT_BLOB:
        raise ValueError(f"G5-P5lj source P5li drift {blob}")
    if not 8<=swap_delta<=65534 or swap_delta&1:
        raise ValueError("G5-P5lj invalid source-proven B7 Swap delta")
    previous,labels,_=emit_p5li(
        bank_delta,guard_delta,registry_delta,close_delta)
    assert all(x in labels for x in (
        "p5ld_p2d_update_back_128_entry","p5k_registration_state",
        "p5lc_consumer_guard"))
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe") # AMOS register save, D2/D3 numeric returns.
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    c.move(I(0),M(2,CALLBACK))
    c.move(I(0),M(2,SWAP_PTR))
    # The source-owned P5ld restores/captures B8 physical BACK, checks
    # ALL 128 AGBO image/stamps, then sets B5 READY after real B7 paint.
    B(1,"p5ld_p2d_update_back_128_entry")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"p5lj_refuse")

    # Recover the *same* B7 registry callback P5k authenticated during
    # P5ld. Derive guarded_swap from P4b original group symbol receipt.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["callback"]),D(0))
    c.tst(D(0));B(7,"p5lj_refuse")
    c.imm("sub",swap_delta,D(0))
    B(5,"p5lj_refuse")
    c.move(D(0),M(2,SWAP_PTR))
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"p5lj_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534) # TypeOfMem before dereference
    c.tst(D(0));B(7,"p5lj_refuse")
    c.move(M(2,SWAP_PTR),D(0))
    c.imm("add",7,D(0));B(5,"p5lj_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5lj_refuse")
    c.move(M(2,SWAP_PTR),A(0))
    c.imm("cmp",SWAP_PROLOGUE,M(0,0))
    B(6,"p5lj_refuse")
    c.move(M(2,SWAP_PTR),A(0))
    c.raw("4e90")  # JSR original guarded Swap, no patched OS function.
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"p5lj_refuse")
    L("p5lj_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5lj_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    native=c.out()
    assert native.startswith(previous)
    assert labels["p5ld_p2d_update_back_128_entry"]<c.labels[ENTRY]
    assert c.labels[ENTRY]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5li_git_blob=P5LI_GIT_BLOB,
        prefix_bytes=len(previous),native_bytes=len(native),
        added_bytes=len(native)-len(previous),
        sha256=sha256(native).hexdigest(),slots=128,
        actual_update="SOURCE P5ld original B8 two page/P5k-B7 128",
        actual_swap="SOURCE B7 guarded_swap_entry",
        original_b7_swap_delta=swap_delta,
        refused_update="NO SWAP; preserve B5 DIRTY on partial draw",
        public="UNBOUND; NO LIB INSTALL",BCD="NOT TESTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LJ_PRIVATE_128_BACK_UPDATE_THEN_B7_SWAP_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"])[2],flush=True)
