#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c5: private incomplete Open rollback AFTER actual Screen Close.

This routine is NOT Open or Screen Close. It must only run on the SAME
AMOS task AFTER original B7 guarded Screen Close has actually completed.
It recovers the case P5k boot succeeded but B8 two-snapshot bind failed
transactionally. Both B8 service/pool and P5lb must be wholly empty.
Only then retire P5d 128 objects and P5k registration through original
source helpers. Fail closed if Screen* still exists; NO free on live DMA.

No public token, no End callback, no installed Lib. OS, DMA unproven.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lk_close_retire_128_emit import emit as emit_p5lk
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_b8_snapshot_pool_emit import R as POOL

P5LK_SOURCE_BLOB="bba9b8a453656eae67e7d4d9aee59ee21f7738ed"
ENTRY="p5ll_abort_unbound_open_after_close_128_entry"
FRAME=32
SCREEN_A5=0x1c8

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         registry_close_delta:int,swap_delta:int,close_delta:int):
    src=Path(__file__).with_name(
        "m19_g5_p5lk_close_retire_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()
    if blob!=P5LK_SOURCE_BLOB:
        raise ValueError(f"G5-P5ll source P5lk drift {blob}")
    old,labels,_=emit_p5lk(bank_delta,guard_delta,registry_delta,
                            registry_close_delta,swap_delta,close_delta)
    assert all(x in labels for x in (
        "p5l_checked_unbind_entry","object_close_entry",
        "object_root","p5k_registration_state","p5lb_state",
        "b8_service_root","b8_pool_root"))
    c=Code();c.raw(old.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(4))
    # No postclose recovery of another owner or a half-bound B8 pool.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5ll_refuse");c.tst(D(0));B(7,"p5ll_refuse")
    c.lea(0,"p5lb_state")
    for off in P5LB.values():
        c.tst(M(0,off));B(6,"p5ll_refuse")
    c.lea(0,"b8_service_root")
    for key in ("owner","screen","db","bitmap0","bitmap1",
                "bytes","valid"):
        c.tst(M(0,B8[key]));B(6,"p5ll_refuse")
    c.lea(0,"b8_pool_root")
    for off in POOL.values():
        c.tst(M(0,off));B(6,"p5ll_refuse")

    # A5->AGA State remains live after original Close; check mapping
    # before reading Screen*. NULL is required, not just B5 IDLE.
    c.move(A(5),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5ll_refuse")
    c.move(M(5,SCREEN_A5),D(0))
    c.tst(D(0));B(7,"p5ll_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"p5ll_refuse")
    c.move(D(0),M(4,0))
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5ll_refuse")
    c.move(M(4,0),A(0))
    c.tst(M(0,0));B(6,"p5ll_refuse") # Screen still open.
    # Before freeing P5d, require source-authenticated P5k callback
    # and B5 IDLE. Otherwise P5l checked-unbind could refuse AFTER
    # the object allocation was already freed: fail without side effects.
    B(1,"p5k_owner_idle")
    c.tst(D(0));B(7,"p5ll_refuse")
    c.lea(0,"object_root")
    c.tst(M(0,0));B(7,"p5ll_refuse") # This is recovery of live P5d.
    c.move(A(5),D(1));c.alu("cmp",M(0,0),1)
    B(6,"p5ll_refuse")
    c.tst(M(0,4));B(7,"p5ll_refuse")
    B(1,"object_close_entry")
    c.tst(D(3));B(7,"p5ll_refuse")
    B(1,"p5l_checked_unbind_entry")
    c.tst(D(3));B(7,"p5ll_refuse")
    L("p5ll_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5ll_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    native=c.out()
    assert native.startswith(old) and c.labels[ENTRY]==len(old)
    assert not len(native)&1 and len(native)<32766
    return native,c.labels,dict(
        p5lk_source_git_blob=blob,
        native_bytes=len(native),added_bytes=len(native)-len(old),
        sha256=sha256(native).hexdigest(),objects=128,
        recovery="ONLY AFTER original B7 Close, empty B8/P5lb",
        action="original P5d Close then checked P5k unbind",
        public="NOT REBOUND",BC_D="NOT EXECUTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LL_PRIVATE_UNBOUND_OPEN_ROLLBACK_POSTCLOSE_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"],cb-b7["guarded_close_entry"])[2],
          flush=True)
