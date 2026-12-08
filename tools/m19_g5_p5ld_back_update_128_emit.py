#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2a: 128 Bob private atomic BACK refresh, two physical B8 pages.

Append-only to EXACT G5-P5l-c1 native. One AMOS-call-sized primitive:
  (1) check shared P5d/P0f owner, 128 active flags and full AGBO geometry;
  (2) bind B8 once if needed, restore previously snapshotted back OR
      capture its original background exactly once when first used;
  (3) run real P5k/P5i/B7 128-object painter, require READY on success.
When all Bobs are off, restore the selected back if valid, no draw.
On failure after a possible destination write, latch B7 DIRTY via the
source-checked B7 callback (if the live context still permits it).
NO implicit Swap; original B7 guarded_swap_entry remains separate.
OS SafePort/WaitBlit/Blitter under CPU tests are MODELED, not hardware.

This is NOT a complete public Bob Update: no token, no P1e edit commit,
no public Close/End hook, no real Screen Close/End quiescence proof.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lc_consumers_128_emit import emit as emit_p5lc
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

P5LC_BLOB="3fbf04147afe10e3720917ff64a8d7cfc24ed055"
F=dict(activity=0,db=4,bit=8,had=12)
FRAME=64
READY=2

def emit(bank_delta:int,guard_delta:int):
    path=Path(__file__).with_name("m19_g5_p5lc_consumers_128_emit.py")
    raw=path.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5LC_BLOB:
        raise ValueError(f"G5-P5ld source P5lc drift {blob}")
    old,old_labels,old_meta=emit_p5lc(bank_delta,guard_delta)
    for symbol in ("p5lc_p2d_scan_128_entry","p5lc_p2d_capture_once_128_entry",
                   "p5lb_b8_bind_entry","p5lb_b8_restore_entry",
                   "p5k_bob_draw_entry","p5k_registration_state",
                   "frame_agbo_full_128_entry","b8_service_root","p5lb_state"):
        if symbol not in old_labels:
            raise ValueError("G5-P5ld missing source label "+symbol)

    c=Code();c.raw(old.hex());c.labels.update(old_labels)
    B,L=c.branch,c.label
    def S(src,field):c.move(src,M(4,F[field]))
    def G(field,dst):c.move(M(4,F[field]),dst)

    L("p5ld_p2d_update_back_128_entry")
    c.raw("48e7fffe4fefffc0") # MOVEM saved all, local 64 bytes.
    c.move(A(7),A(4))
    S(I(0),"activity");S(I(0),"had")

    B(1,"p5lc_p2d_scan_128_entry")
    c.tst(D(3));B(7,"p5ld_refuse")
    S(D(3),"activity") # D3=1 empty, 2 at least one active
    c.imm("cmp",2,D(3));B(6,"p5ld_checked_sources")
    # Full source-owned P5h AGBO gate BEFORE any B8 snapshot or pixel copy.
    B(1,"frame_agbo_full_128_entry")
    c.tst(D(3));B(7,"p5ld_refuse")

    L("p5ld_checked_sources")
    c.lea(0,"p5lb_state")
    c.tst(M(0,P5LB["owner"]));B(6,"p5ld_bound")
    c.lea(0,"b8_service_root")
    c.tst(M(0,B8["owner"]));B(6,"p5ld_refuse")
    G("activity",D(0));c.imm("cmp",2,D(0))
    B(6,"p5ld_success") # no Bob and no snapshot => nothing to do.
    B(1,"p5lb_b8_bind_entry")
    c.tst(D(3));B(7,"p5ld_refuse")
    L("p5ld_bound")
    # Repeat shared 128/B8 guard after the optional allocation; it also
    # fails closed on mixed owner, stale epoch or changed physical BitMaps.
    B(1,"p5lc_consumer_guard")
    # p5k_owner_idle inside this PRIVATE helper intentionally returns A4 as
    # its registration root; restore our local frame from the stable SP.
    # This is not a public AMOS ABI breach: the outer MOVEM preserves A4.
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5ld_refuse")

    # Read only actual B8 DBState front after TypeOfMem at both endpoints.
    c.lea(1,"b8_service_root")
    c.move(M(1,B8["db"]),D(0))
    c.tst(D(0));B(7,"p5ld_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5ld_refuse")
    S(D(0),"db")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5ld_refuse")
    G("db",D(0));c.imm("add",11,D(0));B(5,"p5ld_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5ld_refuse")
    G("db",A(0));c.move(M(0,8),D(0))
    c.tst(D(0));B(7,"p5ld_front_zero")
    c.imm("cmp",1,D(0));B(6,"p5ld_refuse")
    S(I(1),"bit") # front1, physical back0.
    B(0,"p5ld_bitmap_selected")
    L("p5ld_front_zero")
    S(I(2),"bit") # front0, physical back1.
    L("p5ld_bitmap_selected")
    c.lea(1,"b8_service_root")
    c.move(M(1,B8["valid"]),D(0))
    c.imm("cmp",3,D(0));B(2,"p5ld_refuse")
    G("bit",D(1));c.alu("and",D(1),0)
    c.tst(D(0));B(6,"p5ld_restore")
    G("activity",D(0))
    c.imm("cmp",2,D(0));B(6,"p5ld_success") # empty and no old back.
    # This first-only capture refuses if already valid, preserving decor.
    B(1,"p5lc_p2d_capture_once_128_entry")
    c.tst(D(3));B(7,"p5ld_refuse")
    B(0,"p5ld_draw")

    L("p5ld_restore")
    # Guard potential partial CPU destination writes against any later Swap.
    S(I(1),"had")
    B(1,"p5lb_b8_restore_entry")
    c.tst(D(3));B(7,"p5ld_poison")
    G("activity",D(0))
    c.imm("cmp",2,D(0));B(6,"p5ld_success") # all Bobs off, background restored.

    L("p5ld_draw")
    B(1,"p5k_bob_draw_entry") # full P5i 128+ B7 Safe/Chip/Blitter
    c.tst(D(3));B(7,"p5ld_poison")
    # Read the authenticated source guard: P5i must have published READY.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,12),A(0))
    c.move(M(0,0),D(0))
    c.imm("cmp",READY,D(0));B(6,"p5ld_poison")
    B(0,"p5ld_success")

    L("p5ld_poison")
    # The producer and consumer run in one serialized AMOS task. The
    # source-verified callback's BEGIN sets B5 DIRTY (or keeps DIRTY).
    # If Screen/End vanished it refuses; no public token is exposed.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,4),D(0));c.tst(D(0));B(7,"p5ld_refuse")
    c.move(D(0),A(0))
    c.move(I(0),D(5))
    c.raw("4e90") # JSR checked B7 callback, no absolute relocation.
    L("p5ld_refuse")
    c.raw("4fef00404cdf7fff760074004e75")
    L("p5ld_success")
    c.raw("4fef00404cdf7fff760174004e75")

    native=c.out()
    assert native.startswith(old)
    assert c.labels["p5ld_p2d_update_back_128_entry"]==len(old)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5lc_source_git_blob=P5LC_BLOB,
        prefix_bytes=len(old),native_bytes=len(native),
        sha256=sha256(native).hexdigest(),
        objects=128,snapshots=2,
        preflight="FULL P5h ALL ACTIVE AGBO BEFORE B8 COPY",
        update="FIRST B8 CAPTURE OR SAFE RESTORE THEN REAL P5k/B7 128 DRAW",
        clear="NO ACTIVE OBJECTS RESTORE BACK ONLY",
        failure="LATCH B5 DIRTY AFTER POSSIBLE PIXEL WRITE",
        swap="SEPARATE SOURCE VERIFIED B7 GUARDED SWAP; NO IMPLICIT SWAP",
        public="NOT REBOUND; P1e BANK EDIT / CLOSE END STILL UNTOUCHED",
        gates="CPU/AP20 TARGETED; B/C/D NOT RUN")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    print("G5_P5LD_PRIVATE_128_BACK_UPDATE_SOURCE",
          emit(b7["p5i_b7_callback_entry"]-b7["bank_active_state"],
               b7["p5i_b7_callback_entry"]-b7["frame_guard_state"])[2],
          flush=True)
