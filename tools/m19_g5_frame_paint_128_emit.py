#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5i-a: private real-B7 128-Bob frame dispatcher, MC68020.

Append-only to exact P5h 128-slot full-bank/padding CPU source. A0 supplies
the exact relocated B7 callback entry tagged 'P5I!' at A0-4, owner A5.
Calls P5h full 128-slot bank/image/padding preflight BEFORE ANY B7 Chip/DMA,
then calls original B7 through three stages:
  D5=0 begin (B5 guard DIRTY); D5=1 paint each ACTIVE original bank/image,
  D5=2 finish (B5 guard READY only after ALL 128 paints succeed).
Uses external P5d 128×24 object table; never the old 64-slot relay.

This is NOT a public AMOS function. No AP20 cross-island binding yet.
B7 callback's original Safe painter/registry are source-pinned in
m19_g5_b7_128_painter_bridge_emit.py; B7 itself is not copied here.
A failure after a partial hidden-back draw leaves B5 DIRTY and must
never be presented via Swap. Close/End and B8 two physical pages pending.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M
from m19_g5_agbo_full_128_emit import emit as emit_p5h, COUNT

P5H_BYTES=7906
P5H_SHA256="45976410ee0c56f614a4f563f4d908bab87e58a81c1437387e8c6c620f1d30b0"
FRAME=64
F=dict(callback=0,result=4,table=8,remaining=12,probe=16)

def emit() -> tuple[bytes,dict[str,int],dict]:
    prev,labels,_=emit_p5h()
    assert len(prev)==P5H_BYTES and sha256(prev).hexdigest()==P5H_SHA256
    c=Code()
    c.raw(prev.hex())
    c.labels.update(labels)
    B,L=c.branch,c.label

    L("frame_paint_128_entry")
    c.raw("48e7fffe")                # preserve all except D2/D3 result
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    c.move(A(0),M(2,F["callback"]))
    c.move(I(0),M(2,F["result"]))

    # Full 128-object P5h source identity + all-AGBO-entry geometry/padding,
    # including images unused by any Bob. Absolutely NO painter call first.
    B(1,"frame_agbo_full_128_entry")
    c.tst(D(3))
    B(7,"p5i_draw_refuse")
    B(1,"life_preflight")
    c.tst(D(0))
    B(7,"p5i_draw_refuse")
    c.lea(0,"object_root")
    c.move(M(0,4),A(4))
    c.move(A(4),M(2,F["table"]))

    # Bind ONLY the source-authenticated private B7 entry in RAM. The
    # marker allows refusal before any drawing if an unrelated callback
    # or unrelocated/half-baked B7 group was passed.
    c.move(M(2,F["callback"]),D(0))
    c.imm("cmp",8,D(0))
    B(5,"p5i_draw_refuse")
    c.move(D(0),D(1))
    c.imm("and",1,D(1))
    B(6,"p5i_draw_refuse")
    c.imm("sub",4,D(0))
    c.move(D(0),A(1))
    c.raw("2c780004")
    c.call_os(-534)                   # TypeOfMem(A0-4) marker
    c.tst(D(0))
    B(7,"p5i_draw_refuse")
    c.move(M(2,F["callback"]),D(0))
    c.imm("add",7,D(0))
    B(5,"p5i_draw_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004")
    c.call_os(-534)                   # TypeOfMem end of B7 prologue
    c.tst(D(0))
    B(7,"p5i_draw_refuse")
    c.move(M(2,F["callback"]),A(0))
    c.move(M(0,-4),D(0))
    c.imm("cmp",0x50354921,D(0))    # 'P5I!' exact private marker
    B(6,"p5i_draw_refuse")

    # The B7 callback owns fail-closed B5 Swap guard and real painter.
    # After BEGIN, any later failure keeps guard DIRTY, never READY.
    c.move(I(0),D(5))                 # begin (before first pixel)
    c.move(M(2,F["callback"]),A(0))
    c.raw("4e90")                     # JSR (A0), relocatable cross-group
    c.tst(D(3))
    B(7,"p5i_draw_refuse")

    c.move(M(2,F["table"]),A(4))
    c.move(I(COUNT),M(2,F["remaining"]))
    L("p5i_draw_next")
    c.move(M(4,16),D(0))
    c.imm("cmp",1,D(0))
    B(2,"p5i_draw_refuse")            # corrupted active flag fail closed
    c.tst(D(0))
    B(7,"p5i_draw_advance")
    c.move(M(4,0),D(3))              # original AGBO bank number
    c.move(M(4,4),D(0))              # image ID
    c.move(M(4,8),D(1))              # signed X
    c.move(M(4,12),D(4))             # signed Y
    c.move(I(1),D(5))                 # paint one Bob on Safe BACK
    c.move(M(2,F["callback"]),A(0))
    c.raw("4e90")                    # exact B7 original stage/blit callback
    c.tst(D(3))
    B(7,"p5i_draw_refuse")
    L("p5i_draw_advance")
    c.move(M(2,F["table"]),A(4))
    c.raw("d9fc00000018")            # ADDA.L #24,A4
    c.move(A(4),M(2,F["table"]))
    c.move(M(2,F["remaining"]),D(0))
    c.quick(1,D(0),sub=True)
    c.move(D(0),M(2,F["remaining"]))
    B(6,"p5i_draw_next")

    c.move(I(2),D(5))                 # finish: publish READY, never Swap
    c.move(M(2,F["callback"]),A(0))
    c.raw("4e90")
    c.tst(D(3))
    B(7,"p5i_draw_refuse")
    c.move(I(1),M(2,F["result"]))

    L("p5i_draw_refuse")
    c.move(M(2,F["result"]),D(0))
    c.tst(D(0))
    B(6,"p5i_draw_accept")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")  # restore then D3=0,D2=0
    L("p5i_draw_accept")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")  # restore then D3=1,D2=0

    raw=c.out()
    assert raw.startswith(prev)
    assert c.labels["frame_paint_128_entry"]==len(prev)
    assert len(raw)%2==0 and len(raw)<32766
    return raw,c.labels,dict(
        native_bytes=len(raw),native_sha256=sha256(raw).hexdigest(),
        source_p5h_sha256=P5H_SHA256,slots=COUNT,
        callback_marker="P5I! from exact B7-m2 append-only emitter",
        full_preflight="P5h before any Chip/Blitter effects",
        painter="REAL original B7 explicit_registry_prepare/explicit_safe_blit",
        B5_swap_guard="DIRTY before first paint, READY only after last",
        public="NOT LINKED; B8/Close/End 128 pending, B/C/D NOT RUN",
    )

if __name__=="__main__":
    print("G5_P5I_PRIVATE_128_FRAME_B7_SAFE_PAINT_DISPATCH_SOURCE_ONLY",
          emit()[2],flush=True)
