#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-a: private, checked P5k unbind after object-table retirement.

Append-only to the exact P5k source. This guard checks mapped B7 callback
and B5 guard BEFORE the legacy P5k unbind reads the guard pointer. It
requires the P5d owner and object-table shadows to be ALREADY retired,
and B5 to be IDLE. No public AP20 token, B8 retirement, Screen Close or
End is rebound. In particular, B5 IDLE is NOT proof of Blitter/DMA
quiescence or of the two B8 background snapshots being released.

Caller must serialize the complete future B8->P5d->P5k->B7 teardown on
the owning AMOS task; do not invoke this primitive as public Close.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5k_public_compat_128_emit import (
    emit as emit_p5k,R,MARKER,PROLOGUE,
)
from m19_p0j_swap_barrier_emit import G as B5

P5K_SOURCE_BLOB="c29ea15a3f8ab811ae96c943252183a9b587d5e8"
P5K_NATIVE_BYTES=9442
FRAME=16


def emit(bank_delta:int,guard_delta:int):
    src=Path(__file__).with_name(
        "m19_g5_p5k_public_compat_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()
    if blob!=P5K_SOURCE_BLOB:
        raise ValueError("P5k source drift: source-backed audit required")
    old,labels,parent=emit_p5k(bank_delta,guard_delta)
    if len(old)!=P5K_NATIVE_BYTES:
        raise ValueError("P5k native prefix changed")
    c=Code()
    c.raw(old.hex())
    c.labels.update(labels)
    B,L=c.branch,c.label

    L("p5l_checked_unbind_entry")
    c.raw("48e7fffe4feffff0")          # Full-register save; 16-byte frame.
    c.move(A(7),A(2))
    # Registration must belong to this exact A5 and remain intact.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,R["owner"]),D(0))
    c.tst(D(0));B(7,"p5l_refuse")
    c.move(A(5),D(1))
    c.alu("cmp",D(1),0);B(6,"p5l_refuse")

    # The table and its shadow were freed by their own P5d allocator.
    # A missing/half-freed pair is rejected without touching either root.
    for field in ("object_root","object_lifecycle_state"):
        c.lea(0,field)
        c.tst(M(0,0));B(6,"p5l_refuse")
        c.tst(M(0,4));B(6,"p5l_refuse")

    # TypeOfMem at both ends must precede EVERY B5 guard dereference.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,R["guard_ptr"]),D(0))
    c.tst(D(0));B(7,"p5l_refuse")
    c.move(D(0),D(1))
    c.imm("and",1,D(1));B(6,"p5l_refuse")
    c.move(D(0),M(2,0))
    for end in (0,23):
        c.move(M(2,0),D(0))
        if end:
            c.imm("add",end,D(0));B(5,"p5l_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5l_refuse")

    # The source-verified callback must still be mapped before unbind.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,R["callback"]),D(0))
    c.imm("cmp",8,D(0));B(5,"p5l_refuse")
    c.move(D(0),D(1))
    c.imm("and",1,D(1));B(6,"p5l_refuse")
    c.move(D(0),M(2,4))
    for delta in (-4,3):
        c.move(M(2,4),D(0))
        if delta<0:
            c.imm("sub",-delta,D(0));B(5,"p5l_refuse")
        else:
            c.imm("add",delta,D(0));B(5,"p5l_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5l_refuse")
    c.move(M(2,4),A(0))
    c.move(M(0,-4),D(0))
    c.imm("cmp",MARKER,D(0));B(6,"p5l_refuse")
    c.move(M(0,0),D(0))
    c.imm("cmp",PROLOGUE,D(0));B(6,"p5l_refuse")

    c.move(M(2,0),A(0))
    c.tst(M(0,B5["status"]));B(6,"p5l_refuse")
    # Delegate only after exact pointer/owner/idle checks pass.
    # This still does NOT prove that B8 two-page snapshots are retired.
    B(1,"p5k_unbind_after_close_entry")
    c.tst(D(3));B(7,"p5l_refuse")
    c.raw("4fef00104cdf7fff760174004e75")  # D3=1, D2=0.
    L("p5l_refuse")
    c.raw("4fef00104cdf7fff760074004e75")  # D3=0, D2=0.

    native=c.out()
    assert native.startswith(old)
    assert c.labels["p5l_checked_unbind_entry"]==len(old)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        parent_p5k_source_blob=blob,
        parent_bytes=len(old),native_bytes=len(native),
        native_sha256=sha256(native).hexdigest(),
        entry=c.labels["p5l_checked_unbind_entry"],
        proof="P5d retired, P5k A5 owner, B5 idle, mapped callback/guard",
        public="NOT LINKED; B8 two pages and Close/End remain blocked",
        dma="NOT ESTABLISHED",B_C_D="NOT EXECUTED")


if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    raw,labels,meta=emit(
        b7["p5i_b7_callback_entry"]-b7["bank_active_state"],
        b7["p5i_b7_callback_entry"]-b7["frame_guard_state"])
    print("G5_P5L_PRIVATE_CHECKED_UNBIND_SOURCE",meta,flush=True)
