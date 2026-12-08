#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2b3b: PRIVATE B7 Chip-cache retirement via ORIGINAL checked code.

Never FreeVec a guessed pointer. The source-pinned B7 native group248
contains registry_close_entry, which iterates the *real* per-bank B7
registry and calls checked_release_entry. That invokes graphics.library
WaitBlit BEFORE freeing Chip and metadata. No hand-coded DMA release.

A5=AMOS owner, P5d owner live, B5 IDLE and B8 coherency required via
the existing P5lc guard. Derive callback, root, B7 close entry and live
GfxBase from SOURCE-VERIFIED labels and AGA state; TypeOfMem before read.
D2=0 / D3=1 success or 0 refusal; other AMOS registers preserved.
An explicit private operation, NOT an implicit side effect of P1e.
Still no real WinUAE Runtime B/Compiler C/DMA hardware proof, and
no public AP20 token or Lib modified.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lg_p1e_empty_edge_128_emit import emit as emit_p5lg
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_p0j_swap_barrier_emit import STATE_A5

P5LG_GIT_BLOB="1c7591f390e6e4a00e422a24b4a857ec0d49115a"
FRAME=128
F={name:i*4 for i,name in enumerate((
    "callback","registry","close_entry","state","gfx","result"
))}
assert max(F.values())+4<=FRAME

def emit(bank_delta:int,guard_delta:int,registry_delta:int,close_delta:int):
    predecessor=Path(__file__).with_name("m19_g5_p5lg_p1e_empty_edge_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(predecessor)).encode()+b"\0"+predecessor).hexdigest()
    if blob!=P5LG_GIT_BLOB:
        raise ValueError(f"G5-P5lh P5lg source drift {blob}")
    if not (8<=registry_delta<=65534 and 8<=close_delta<=65534
            and not (registry_delta&1 or close_delta&1)):
        raise ValueError("G5-P5lh B7 source-backed registry/close offsets invalid")
    original,labels,_=emit_p5lg(bank_delta,guard_delta,registry_delta)
    assert all(x in labels for x in ("p5lc_consumer_guard","p5k_registration_state"))
    c=Code();c.raw(original.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def mapped(key,last):
        G(key,D(0))
        c.tst(D(0));B(7,"p5lh_refuse")
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5lh_refuse")
        c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5lh_refuse")
        if last:
            G(key,D(0));c.imm("add",last,D(0));B(5,"p5lh_refuse")
            c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,"p5lh_refuse")

    L("p5lh_b7_retire_chip_128_entry")
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(I(0),"result")
    # Full registered owner/B5 IDLE/P5d life/B8 screen+epoch gate.
    B(1,"p5lc_consumer_guard")
    c.move(A(7),A(2))
    c.tst(D(0));B(7,"p5lh_refuse")

    # Callback was checked for marker + prologue by p5k_owner_idle.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["callback"]),D(0))
    S(D(0),"callback")
    c.imm("sub",registry_delta,D(0));B(5,"p5lh_refuse")
    S(D(0),"registry");mapped("registry",7)
    G("registry",A(0))
    c.move(M(0,0),D(0));c.tst(D(0));B(7,"p5lh_registry_unowned")
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lh_refuse")
    B(0,"p5lh_registry_owner_ok")
    L("p5lh_registry_unowned")
    c.tst(M(0,4));B(6,"p5lh_refuse") # no root owner with live node
    L("p5lh_registry_owner_ok")

    # AGA program's REAL graphics.library base, not an invented pointer.
    c.move(M(5,STATE_A5),D(0));S(D(0),"state")
    mapped("state",11)
    G("state",A(0));c.move(M(0,8),D(0))
    S(D(0),"gfx")
    mapped("gfx",3)

    # Real B7 registry_close entry derived from the exact P4b native
    # source receipt relative to the P5i callback, not a hardcoded LVO.
    G("callback",D(0))
    c.imm("sub",close_delta,D(0));B(5,"p5lh_refuse")
    S(D(0),"close_entry")
    mapped("close_entry",3)
    G("close_entry",A(0))
    c.imm("cmp",0x48e7efee,M(0,0))
    B(6,"p5lh_refuse") # original registry_close MOVEM prologue

    # True B7 registry_close includes checked_release + WaitBlit for
    # EACH active cached bank before unlink/FreeVec. A4 is the validated
    # graphics.library base expected by that original native code.
    G("gfx",A(4))
    G("close_entry",A(0))
    c.raw("4e90") # JSR (A0), original B7 close, not memory patch
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"p5lh_refuse")
    G("registry",A(0));c.tst(M(0,4));B(6,"p5lh_refuse")
    c.tst(M(0,0));B(6,"p5lh_refuse")
    S(I(1),"result")
    L("p5lh_refuse")
    G("result",D(0));c.tst(D(0));B(6,"p5lh_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    L("p5lh_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")

    native=c.out()
    assert native.startswith(original)
    assert c.labels["p5lh_b7_retire_chip_128_entry"]==len(original)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5lg_git_blob=P5LG_GIT_BLOB,slots=128,
        native_bytes=len(native),added_bytes=len(native)-len(original),
        sha256=sha256(native).hexdigest(),
        source_registry_delta=registry_delta,source_close_delta=close_delta,
        actual_release="ORIGINAL B7 registry_close/checked_release/WaitBlit",
        stage="EXPLICIT PRIVATE PRE-P1e CACHE RETIRE ONLY",
        public="UNBOUND; NO LIB INSTALL",BCD="NOT TESTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LH_B7_CHECKED_CHIP_RETIREE_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"])[2],
          flush=True)
