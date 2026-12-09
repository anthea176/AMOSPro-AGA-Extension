#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c6 private Open-completion transaction, NOT public Screen Open.

Only after original B7 Screen Open has created a verified live screen,
A0 must be the source-pinned P5i callback and A5 its AMOS owner.
Sequence: source-authenticate callback and guarded Close; P5k boot the
single 128 P5d owner; bind B8 two physical snapshots atomically.
If B8 bind fails, call ORIGINAL B7 guarded Close; ONLY after Screen*
is NULL use P5ll postclose rollback, returning failure. If boot fails,
P5k already rolled P5d back; original B7 Close is attempted as well.
Failed Close or failed rollback stays refused; NO forced freeing.
No public Open/Close/End token, no output Lib, DMA unproven.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5ll_unbound_open_rollback_emit import emit as emit_p5ll
from m19_g5_p5k_public_compat_128_emit import MARKER,PROLOGUE,R as P5K
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_b8_snapshot_pool_emit import R as POOL

PREDECESSOR_BLOB="68095f0c3baa040801665d38f9a7431a545177bd"
ENTRY="p5lm_complete_open_128_entry"
FRAME=48
CALLBACK=0
CLOSE_PTR=4
CLOSE_PROLOGUE=0x48e7fffe

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         registry_close_delta:int,swap_delta:int,close_delta:int):
    src=Path(__file__).with_name(
        "m19_g5_p5ll_unbound_open_rollback_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()
    if blob!=PREDECESSOR_BLOB:
        raise ValueError(f"G5-P5lm source P5ll drift {blob}")
    if close_delta<8 or close_delta>=65534 or close_delta&1:
        raise ValueError("G5-P5lm invalid B7 guarded Close delta")
    previous,labels,_=emit_p5ll(bank_delta,guard_delta,
        registry_delta,registry_close_delta,swap_delta,close_delta)
    assert all(x in labels for x in (
        "p5k_boot_entry","p5lb_b8_bind_entry",
        "p5ll_abort_unbound_open_after_close_128_entry"))
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    c.move(A(0),M(2,CALLBACK))
    c.move(I(0),M(2,CLOSE_PTR))

    # Authenticate original B7 callback and source-discovered original
    # Close BEFORE allocating a single P5d or B8 page.
    c.move(M(2,CALLBACK),D(0))
    c.imm("cmp",8,D(0));B(5,"p5lm_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5lm_refuse")
    for displacement in (-4,3):
        c.move(M(2,CALLBACK),D(0))
        if displacement<0:
            c.imm("sub",-displacement,D(0));B(5,"p5lm_refuse")
        else:
            c.imm("add",displacement,D(0));B(5,"p5lm_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5lm_refuse")
    c.move(M(2,CALLBACK),A(0))
    c.imm("cmp",MARKER,M(0,-4));B(6,"p5lm_refuse")
    c.imm("cmp",PROLOGUE,M(0,0));B(6,"p5lm_refuse")

    c.move(M(2,CALLBACK),D(0))
    c.imm("sub",close_delta,D(0));B(5,"p5lm_refuse")
    c.move(D(0),M(2,CLOSE_PTR))
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"p5lm_refuse")
    for displacement in (0,3):
        c.move(M(2,CLOSE_PTR),D(0))
        if displacement:
            c.imm("add",displacement,D(0));B(5,"p5lm_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5lm_refuse")
    c.move(M(2,CLOSE_PTR),A(0))
    c.imm("cmp",CLOSE_PROLOGUE,M(0,0))
    B(6,"p5lm_refuse")

    # Source B7 AGA state Screen* preflight BEFORE P5d allocation.
    # P5d life_preflight is NOT valid here: it requires P5d already
    # allocated. After Close Screen* NULL must refuse with zero AllocMem.
    c.move(A(5),D(0))
    c.tst(D(0));B(7,"p5lm_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"p5lm_refuse")
    c.move(A(5),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5lm_refuse")
    c.move(M(5,0x1c8),D(0)) # original B7 STATE_A5
    c.tst(D(0));B(7,"p5lm_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"p5lm_refuse")
    c.move(D(0),M(2,8))
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5lm_refuse")
    c.move(M(2,8),A(0))
    c.tst(M(0,0));B(7,"p5lm_refuse")

    # A *second* completion on a live P5k/B8 session is NOT an Open
    # allocation failure. Refuse WITHOUT closing the already live
    # screen or freeing its snapshots. The single owner must be empty.
    c.lea(0,"p5k_registration_state")
    for off in P5K.values():
        c.tst(M(0,off));B(6,"p5lm_refuse")
    c.lea(0,"p5lb_state")
    for off in P5LB.values():
        c.tst(M(0,off));B(6,"p5lm_refuse")
    c.lea(0,"b8_service_root")
    for key in ("owner","screen","db","bitmap0","bitmap1",
                "bytes","valid"):
        c.tst(M(0,B8[key]));B(6,"p5lm_refuse")
    c.lea(0,"b8_pool_root")
    for off in POOL.values():
        c.tst(M(0,off));B(6,"p5lm_refuse")

    # This is completion AFTER source B7 Screen Open, never a competing
    # Open replacement. Source P5k boot rolls its own P5d allocation back.
    c.move(M(2,CALLBACK),A(0))
    B(1,"p5k_boot_entry")
    c.tst(D(3));B(7,"p5lm_close_only")
    B(1,"p5lb_b8_bind_entry")
    c.tst(D(3));B(7,"p5lm_close_then_rollback")
    B(0,"p5lm_success")

    L("p5lm_close_then_rollback")
    c.move(M(2,CLOSE_PTR),A(0))
    c.raw("4e90")                     # original guarded B7 Screen Close
    B(1,"p5ll_abort_unbound_open_after_close_128_entry")
    # D3=1 means the cleanup worked; overall Open still failed.
    B(0,"p5lm_refuse")
    L("p5lm_close_only")
    c.move(M(2,CLOSE_PTR),A(0))
    c.raw("4e90")                     # original Close after failed P5k boot
    B(0,"p5lm_refuse")
    L("p5lm_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5lm_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    native=c.out()
    assert native.startswith(previous)
    assert c.labels[ENTRY]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5ll_source_git_blob=blob,
        native_bytes=len(native),added_bytes=len(native)-len(previous),
        sha256=sha256(native).hexdigest(),slots=128,
        open="AFTER original B7 Screen Open: P5k then B8 bind",
        failed_open="original B7 Close then checked P5ll rollback",
        public="PRIVATE; NO OPEN/END REBIND",Gates_B_C_D="NOT EXECUTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as b7_emit
    _,b7,_=b7_emit();cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LM_PRIVATE_OPEN_COMPLETION_TRANSACTION_MC68020_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"],cb-b7["guarded_close_entry"])[2],
          flush=True)
