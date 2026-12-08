#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c1: private 128-object B7-retire -> AGBO empty-edge P1e.

Append-only to the exact source-pinned P5lh native implementation.
This internal primitive accepts the P5lg D1..D6 arguments, first calls
the actual original B7 checked_release/WaitBlit through P5lh, then the
already-qualified P5lg repack/commit. B5 must be IDLE and owner valid.

Important transaction boundary: a later P1e refusal leaves the AMOS
bank unchanged, but Chip cache retirement may already have succeeded.
That cache is reconstructible by the original B7 preparation; DO NOT
claim an atomic Bank+Chip rollback or physical DMA safety here.

No public AP20 token, legacy 64-slot rewrite, Lib or ASC change.
AMOS/Exec/graphics/Blitter effects require modeled MC68020 tests;
Gates B/C/D remain not executed.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lh_b7_retire_chip_128_emit import emit as emit_p5lh

P5LH_GIT_BLOB="b4bf8b1fe343764547e34db1809ed4cb52f40b6a"
FRAME=64
ARGS=("bank","first","last","width","height","depth")
OFF={key:4*i for i,key in enumerate(ARGS)}
ENTRY="p5li_p1e_retire_then_edit_128_entry"

def emit(bank_delta:int,guard_delta:int,registry_delta:int,close_delta:int):
    predecessor=Path(__file__).with_name(
        "m19_g5_p5lh_b7_retire_chip_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(predecessor)).encode()+b"\0"+predecessor).hexdigest()
    if blob!=P5LH_GIT_BLOB:
        raise ValueError(f"G5-P5li P5lh source drift {blob}")
    previous,labels,_=emit_p5lh(
        bank_delta,guard_delta,registry_delta,close_delta)
    assert all(name in labels for name in (
        "p5lh_b7_retire_chip_128_entry",
        "p5lg_p1e_empty_edge_128_entry",
        "p5lc_consumer_guard"))
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe") # Preserve caller registers, D2/D3 are returns.
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(4))
    for reg,key in ((1,"bank"),(2,"first"),(3,"last"),(4,"width"),
                    (5,"height"),(6,"depth")):
        c.move(D(reg),M(4,OFF[key]))
    # P5lh validates original owner/B8/B5 IDLE and performs real B7
    # checked_release (WaitBlit before FreeVec) or refuses untouched.
    B(1,"p5lh_b7_retire_chip_128_entry")
    c.move(A(7),A(4))
    c.tst(D(3));B(7,"p5li_refuse")
    # Recover all six source arguments after the B7 native service.
    for reg,key in ((1,"bank"),(2,"first"),(3,"last"),(4,"width"),
                    (5,"height"),(6,"depth")):
        c.move(M(4,OFF[key]),D(reg))
    # P5lg revalidates the bank and 128 stamps, repacks detached, then
    # publishes or performs rollback. It refuses invalid geometry/state.
    B(1,"p5lg_p1e_empty_edge_128_entry")
    c.tst(D(3));B(7,"p5li_refuse")
    L("p5li_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5li_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    native=c.out()
    assert native.startswith(previous)
    assert c.labels[ENTRY]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5lh_git_blob=P5LH_GIT_BLOB,
        prefix_bytes=len(previous),native_bytes=len(native),
        added_bytes=len(native)-len(previous),
        sha256=sha256(native).hexdigest(),slots=128,
        release="ORIGINAL B7 P5lh checked_release WaitBlit",
        edit="ORIGINAL P5lg canonical-empty P1e 128",
        rollback="BANK REFUSAL SAFE; CHIP RETIREMENT NOT ROLLED BACK",
        public="UNBOUND; NO LIB INSTALL",BCD="NOT TESTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LI_PRIVATE_P1E_RETIRE_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"])[2],
          flush=True)
