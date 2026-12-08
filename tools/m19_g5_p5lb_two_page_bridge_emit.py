#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-b: source-pinned P5k/P5l-a and real B8 two-page private lifecycle.

Exactly ONE P5d/P0f 128-object owner is retained. The existing B8 MC68020
Safe/WaitBlit, page-select, snapshot pool, capture and restore are included
BYTE EXACT as a separate suffix in the SAME relocatable native group.

Private entries bind, capture/restore, retire AFTER a real Screen Close/End.
The binding records owner, OS Screen/DB/physical BitMaps and B8 epoch.
Any stale epoch, switched pages or foreign owner refuses without copying.
Retirement checks B8 two-page release, then frees P5d and P5l unbinds.

NO public AMOS tokens, NO automatic Swap, NO public Close/End patch.
An actual OS/DMA quiescence guarantee remains the responsibility of the
eventual serialized public Screen Close/End integration, NOT this wrapper.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5l_checked_unbind_emit import emit as emit_p5la
from m19_b8_safe_lifecycle_emit import emit_b8_safe_lifecycle
from m19_b8_page_manager_emit import R as B8
from m19_b8_snapshot_pool_emit import R as POOL

P5LA_BLOB="143d0dd3b5e64aa418619c35c88098314a85debe"
B8_SAFE_BLOB="f4c5b28fa26d5139fa8a31e89ee62f5b6138ce8c"
FRAME=64
# Snapshot of selected source-verified B8 service identity, NOT a new Bob table.
R=dict(owner=0,epoch=4,screen=8,db=12,bitmap0=16,bitmap1=20)
ROOT_BYTES=24


def _pin(name,expected):
    raw=Path(__file__).with_name(name).read_bytes()
    actual=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if actual!=expected:
        raise ValueError(f"G5-P5l-b source drift: {name} {actual}")


def emit(bank_delta:int,guard_delta:int):
    _pin("m19_g5_p5l_checked_unbind_emit.py",P5LA_BLOB)
    _pin("m19_b8_safe_lifecycle_emit.py",B8_SAFE_BLOB)
    old,old_labels,old_meta=emit_p5la(bank_delta,guard_delta)
    b8,b8_labels=emit_b8_safe_lifecycle()
    assert not (set(old_labels)&set(b8_labels)), "native source label collision"
    c=Code()
    c.raw(old.hex());c.labels.update(old_labels)
    b8_start=len(c.b)
    c.raw(b8.hex())
    c.labels.update({k:b8_start+v for k,v in b8_labels.items()})
    B,L=c.branch,c.label

    def state(reg=0):c.lea(reg,"p5lb_state")
    def service(reg=1):c.lea(reg,"b8_service_root")
    def prologue(name):
        L(name)
        c.raw("48e7fffe4fefffc0")  # Full AMOS register save, 64B frame.
        c.move(A(7),A(4))
    def fail():B(0,"p5lb_refuse")
    def success():B(0,"p5lb_success")
    def validate_live(label):
        B(1,"p5k_owner_idle")
        c.tst(D(0));B(7,label)
        state()
        c.move(M(0,R["owner"]),D(0))
        c.move(A(5),D(1));c.alu("cmp",D(1),0)
        B(6,label);c.tst(D(0));B(7,label)
        service()
        for key in ("owner","epoch","screen","db","bitmap0","bitmap1"):
            c.move(M(1,B8[key]),D(0))
            c.alu("cmp",M(0,R[key]),0)
            B(6,label)
        c.move(M(1,B8["valid"]),D(0))
        c.imm("cmp",3,D(0));B(2,label)

    # Bind ONLY an empty B8 pool, after successful P5k boot with B5 IDLE.
    prologue("p5lb_b8_bind_entry")
    B(1,"p5k_owner_idle");c.tst(D(0));B(7,"p5lb_refuse")
    state();c.tst(M(0,R["owner"]));B(6,"p5lb_refuse")
    service();c.tst(M(1,B8["owner"]));B(6,"p5lb_refuse")
    B(1,"b8_service_bind_entry")
    c.tst(D(3));B(7,"p5lb_refuse")
    # Successful B8 bind has allocated both pages transactionally.
    service()
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lb_bind_rollback")
    c.move(M(1,B8["epoch"]),D(0));c.tst(D(0))
    B(7,"p5lb_bind_rollback")
    c.tst(M(1,B8["valid"]));B(6,"p5lb_bind_rollback")
    c.move(M(1,B8["bitmap0"]),D(0))
    c.alu("cmp",M(1,B8["bitmap1"]),0)
    B(7,"p5lb_bind_rollback")
    state()
    for key in ("owner","epoch","screen","db","bitmap0","bitmap1"):
        service()
        c.move(M(1,B8[key]),D(0))
        state()
        c.move(D(0),M(0,R[key]))
    success()
    L("p5lb_bind_rollback")
    B(1,"b8_service_close_entry")
    fail()

    # Real B8 SafePort + WaitBlit + physical-page snapshot paths.
    for name,target in (("capture","b8_service_safe_capture_entry"),
                        ("restore","b8_service_safe_restore_entry")):
        prologue("p5lb_b8_"+name+"_entry")
        validate_live("p5lb_refuse")
        B(1,target)
        c.tst(D(3));B(7,"p5lb_refuse")
        success()

    # May run ONLY after the original B7 Screen Close / AMOS End finished.
    # B8 postclose refuses a still-live Screen and preserves both snapshots.
    prologue("p5lb_b8_retire_after_close_entry")
    state()
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lb_refuse");c.tst(D(0));B(7,"p5lb_refuse")
    service()
    c.move(M(1,B8["epoch"]),D(0))
    c.alu("cmp",M(0,R["epoch"]),0);B(6,"p5lb_refuse")
    c.tst(D(0));B(7,"p5lb_refuse")
    c.move(M(1,B8["owner"]),D(0))
    B(7,"p5lb_b8_already_retired")
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lb_refuse")
    for key in ("screen","db","bitmap0","bitmap1"):
        c.move(M(1,B8[key]),D(0))
        c.alu("cmp",M(0,R[key]),0)
        B(6,"p5lb_refuse")
    L("p5lb_b8_already_retired")
    B(1,"b8_service_postclose_entry")
    c.tst(D(3));B(7,"p5lb_refuse")
    # The native B8 close has to retire BOTH snapshots (not only the back).
    service()
    for key in ("owner","screen","db","bitmap0","bitmap1","bytes","valid"):
        c.tst(M(1,B8[key]));B(6,"p5lb_refuse")
    c.lea(1,"b8_pool_root")
    for off in POOL.values():
        c.tst(M(1,off));B(6,"p5lb_refuse")
    # Keep one original P5d allocation, not two copies of the Bob table.
    c.lea(0,"object_root")
    c.move(M(0,0),D(0))
    B(7,"p5lb_object_already_retired")
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lb_refuse")
    c.tst(M(0,4));B(7,"p5lb_refuse")
    B(1,"object_close_entry")
    c.tst(D(3));B(7,"p5lb_refuse")
    B(0,"p5lb_p5d_retired")
    L("p5lb_object_already_retired")
    c.tst(M(0,4));B(6,"p5lb_refuse")
    c.lea(0,"object_lifecycle_state")
    c.tst(M(0,0));B(6,"p5lb_refuse")
    c.tst(M(0,4));B(6,"p5lb_refuse")
    L("p5lb_p5d_retired")
    B(1,"p5l_checked_unbind_entry")
    c.tst(D(3));B(7,"p5lb_refuse")
    state()
    for off in R.values():
        c.move(I(0),M(0,off))
    success()

    L("p5lb_refuse")
    c.raw("4fef00404cdf7fff760074004e75")  # D3=0, D2=0.
    L("p5lb_success")
    c.raw("4fef00404cdf7fff760174004e75") # D3=1, D2=0.
    L("p5lb_state")
    c.raw("00"*ROOT_BYTES)

    native=c.out()
    assert native.startswith(old+b8)
    assert c.labels["p5lb_b8_bind_entry"]==len(old)+len(b8)
    assert c.labels["p5lb_state"]+ROOT_BYTES==len(native)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        native_bytes=len(native),native_sha256=sha256(native).hexdigest(),
        source_p5la_bytes=len(old),source_b8_bytes=len(b8),
        b8_offset=b8_start,private_b8_page_slots=2,bob_objects=128,
        entry_offsets={k:c.labels[k] for k in (
            "p5lb_b8_bind_entry","p5lb_b8_capture_entry",
            "p5lb_b8_restore_entry","p5lb_b8_retire_after_close_entry")},
        public="NO TOKENS REBOUND; P1e/P2d PUBLIC STILL 64",
        b8_close="AFTER original Screen Close/End ONLY; DMA modeled",
        B_C_D="NOT EXECUTED")


if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    raw,labels,meta=emit(
        b7["p5i_b7_callback_entry"]-b7["bank_active_state"],
        b7["p5i_b7_callback_entry"]-b7["frame_guard_state"])
    print("G5_P5LB_NATIVE_B8_TWO_PAGE_PRIVATE_SOURCE",meta,flush=True)
