#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5x: 128 Bob Auto Update mode and guarded Swap, RAM-only native.

Append strictly to source-pinned P5t-b's independent third AP20 group.
The Auto Update mode is a private owner+epoch-bound flag, not a second
Bob table. In mode 1, Swap dispatches the ORIGINAL source P5lj 128-Bob
B8 BACK refresh followed by the genuine B7 guarded Swap. In mode 0,
Swap calls the exact original B7 guarded Swap without drawing.

Mode changes require fully IDLE B5; the authenticated P5t-b End pair,
current owner and P5lb/B8 epoch are checked before either entry. The
mode root is static (no allocations); a stale epoch never resurrects
auto update after End/Open. Failures never force a Swap or clear DIRTY.

Public AMOS-shaped D3 mode (0/1), numeric D2/D3 return, no A3 pops.
The AP20 public tokens are staged ONLY in a disposable RAM candidate.
No installed library, true Compiler, AmigaOS DMA or hardware claim.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M
from m19_g5_p5tb_dirty_ready_end_128_emit import (
    emit as emit_p5tb, ARM as OLD_ARM, CALLBACK, ROOT as TB_ROOT,
    R as TB_R, F as TB_F, FRAME as TB_FRAME,
)
from m19_g5_p5t_private_close_split_128_emit import _source as source_p5ta
from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
from m19_g5_p5r_end_callback_128_emit import END_CALLBACK, END1, END2
from m19_p0j_swap_barrier_emit import G as B5

MODE = "p5x_auto_update_mode_128_entry"
SWAP = "p5x_guarded_auto_swap_128_entry"
ROOT = "p5x_auto_update_root"
R = dict(owner=0, epoch=4, enabled=8)
FRAME = 128
FX = dict(target=72, input=76, result=80, p5lj=84, bridge=88)
B7_END_BRIDGE_PROLOGUE = 0x48e7fffe
B7_SWAP_PROLOGUE = 0x48e7efee
P5LJ_PROLOGUE = 0x48e7fffe
assert max(TB_F.values()) + 4 <= min(FX.values())
assert max(FX.values()) + 4 <= FRAME
assert TB_FRAME == 112


def emit() -> tuple[bytes, dict[str, int], dict]:
    source, old_labels, previous = emit_p5tb()
    _, source_labels, _, b7_deltas = source_p5ta()
    if (len(source) != previous["native_bytes"]
            or sha256(source).hexdigest() != previous["sha256"]
            or source_labels[END_CALLBACK] <=
            source_labels["p5lj_p2d_update_then_swap_128_entry"]):
        raise ValueError("G5-P5x source P5t-b/P5s provenance changed")
    p5lj_delta = (source_labels[END_CALLBACK] -
                  source_labels["p5lj_p2d_update_then_swap_128_entry"])
    b7_swap_delta = b7_deltas[4]
    _, b7, _ = emit_b7()  # exact P5t-a source-pinned B7 lineage
    b7_callback = b7["p5i_b7_callback_entry"]
    b7_end_bridge_delta = b7_callback - b7["program_end_bridge_entry"]
    if not (0 < p5lj_delta < 32766 and
            8 <= b7_swap_delta < 32766 and not b7_swap_delta & 1
            and 8 <= b7_end_bridge_delta < 65535
            and not b7_end_bridge_delta & 1
            and b7_callback - b7["guarded_swap_entry"] == b7_swap_delta):
        raise ValueError("G5-P5x source-checked B7/P5lj deltas invalid")
    c = Code()
    c.raw(source.hex())
    c.labels.update(old_labels)
    B,L = c.branch,c.label

    def frame():
        c.raw("48e7fffe")
        c.word(0x4fef); c.word(-FRAME)
        c.move(A(7),A(2))

    def status(ok:bool):
        c.word(0x4fef); c.word(FRAME)
        c.raw("4cdf7fff"+("760174004e75" if ok
                          else "760074004e75"))

    def checked_target(prologue:int):
        # FX target is sourced exclusively from verified callbacks and
        # exact P5s/B7 delta receipts. Check both mapped endpoints.
        c.move(M(2,FX["target"]),D(0))
        c.tst(D(0)); B(7,"p5x_refuse")
        c.move(D(0),D(1))
        c.imm("and",1,D(1));B(6,"p5x_refuse")
        for extra in (0,3):
            c.move(M(2,FX["target"]),D(0))
            if extra:
                c.imm("add",extra,D(0));B(5,"p5x_refuse")
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534) # Exec TypeOfMem
            c.tst(D(0));B(7,"p5x_refuse")
        c.move(M(2,FX["target"]),A(4))
        c.imm("cmp",prologue,M(4,0));B(6,"p5x_refuse")

    # AMOS function Aga Bob Auto Update(0/1) : D3 is exactly one mode
    # argument, and A3 remains untouched. It MUST NOT draw or Swap.
    L(MODE)
    frame()
    c.move(D(3),M(2,FX["input"]))
    B(1,"p5x_live")
    c.tst(D(0));B(7,"p5x_refuse")
    c.move(M(2,FX["input"]),D(0))
    c.imm("cmp",1,D(0));B(2,"p5x_refuse") # BHI => 2 or negative
    c.move(M(2,TB_F["guard"]),A(0))
    c.tst(M(0,B5["status"]));B(6,"p5x_refuse")
    c.lea(0,ROOT)
    c.move(A(5),M(0,R["owner"]))
    c.move(M(2,TB_F["epoch"]),D(0))
    c.move(D(0),M(0,R["epoch"]))
    c.move(M(2,FX["input"]),D(0))
    c.move(D(0),M(0,R["enabled"]))
    B(0,"p5x_accept")

    # AMOS function Aga Swap : when mode enabled call true P5lj update
    # then source guarded B7 Swap. Otherwise just original guarded Swap.
    L(SWAP)
    frame()
    B(1,"p5x_live")
    c.tst(D(0));B(7,"p5x_refuse")
    c.lea(0,ROOT)
    c.move(M(0,R["owner"]),D(0))
    c.tst(D(0));B(7,"p5x_plain_swap") # never configured
    c.move(A(5),D(1))
    c.alu("cmp",D(1),0);B(6,"p5x_refuse")
    c.move(M(0,R["epoch"]),D(0))
    c.alu("cmp",M(2,TB_F["epoch"]),0)
    B(6,"p5x_plain_swap") # stale prior End/Open => disabled
    c.move(M(0,R["enabled"]),D(0))
    c.imm("cmp",1,D(0));B(2,"p5x_refuse")
    c.tst(D(0));B(7,"p5x_plain_swap")
    # Verified P5r End callback in original group263 points past P5lj.
    # A same-group BSR is impossible here, so use source-pinned pointer.
    c.move(M(2,TB_F["p5r"]),D(0))
    c.imm("cmp",p5lj_delta,D(0));B(5,"p5x_refuse")
    c.imm("sub",p5lj_delta,D(0));B(5,"p5x_refuse")
    c.move(D(0),M(2,FX["target"]))
    checked_target(P5LJ_PROLOGUE)
    # P5lj's B7 painter invokes the ORIGINAL P0c program_end_arm_entry.
    # That source bridge refuses our P5t-b End callback as foreign.
    # Pre-validate the real B7 program_end_bridge_entry, then transfer
    # both End slots to the authenticated ORIGINAL AGA End for the exact
    # serialized painter call. P5lj may arm the B7 bridge while painting.
    c.move(M(2,FX["target"]),D(0))
    c.move(D(0),M(2,FX["p5lj"]))
    c.move(M(2,TB_F["b7cb"]),D(0))
    c.imm("cmp",b7_end_bridge_delta,D(0));B(5,"p5x_refuse")
    c.imm("sub",b7_end_bridge_delta,D(0));B(5,"p5x_refuse")
    c.move(D(0),M(2,FX["target"]))
    c.move(D(0),M(2,FX["bridge"]))
    checked_target(B7_END_BRIDGE_PROLOGUE)
    c.move(M(2,TB_F["oldend"]),D(0))
    for at in (END1,END2):
        c.move(D(0),M(5,at))
    c.move(M(2,FX["p5lj"]),A(4))
    B(0,"p5x_auto_call_swap")

    L("p5x_plain_swap")
    # Keep historical semantics with AUTO=0. The source P5lj already
    # checked this same B7 Swap prologue and pointer offset.
    c.move(M(2,TB_F["b7cb"]),D(0))
    c.imm("cmp",b7_swap_delta,D(0));B(5,"p5x_refuse")
    c.imm("sub",b7_swap_delta,D(0));B(5,"p5x_refuse")
    c.move(D(0),M(2,FX["target"]))
    checked_target(B7_SWAP_PROLOGUE)
    L("p5x_call_swap")
    c.raw("4e94") # plain mode: source guarded B7 Swap, no paint
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"p5x_refuse")
    B(1,"p5x_normalize_swapped_idle")
    c.tst(D(0));B(7,"p5x_refuse")
    B(0,"p5x_accept")

    L("p5x_auto_call_swap")
    c.raw("4e94") # source P5lj -> P5ld -> real B7/P0c painter
    c.move(A(7),A(2))
    c.move(D(3),M(2,FX["result"]))
    # Historical B7 guarded Swap clears ONLY status, retaining its
    # five pre-swap identity longs (including the OLD front).
    # P5t-b requires fully disarmed IDLE, not that stale partial state.
    # Normalize ONLY after original Swap success and after verifying
    # the exact old guard identity + new DB physical front.
    c.tst(D(3));B(7,"p5x_after_auto_swap")
    B(1,"p5x_normalize_swapped_idle")
    c.tst(D(0));B(7,"p5x_refuse")
    L("p5x_after_auto_swap")
    # The real B7 may have installed its original P0c End bridge.
    # Never overwrite foreign callbacks, even on a failed partial paint.
    c.lea(0,TB_ROOT)
    c.move(M(0,TB_R["p5r"]),A(0))
    B(1,"p5tb_live_context")
    c.tst(D(0));B(7,"p5x_refuse")
    c.lea(0,TB_ROOT)
    c.move(M(0,TB_R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5x_refuse")
    c.move(M(0,TB_R["epoch"]),D(0))
    c.alu("cmp",M(2,TB_F["epoch"]),0)
    B(6,"p5x_refuse")
    # Both slots must still be source-owned: P0c bridge or original
    # AGA End. A half-patched pair or alien callback is never touched.
    c.move(M(5,END1),D(0))
    c.alu("cmp",M(5,END2),0);B(6,"p5x_refuse")
    c.move(M(2,FX["bridge"]),D(1))
    c.alu("cmp",D(1),0);B(7,"p5x_rearm")
    c.move(M(2,TB_F["oldend"]),D(1))
    c.alu("cmp",D(1),0);B(6,"p5x_refuse")
    L("p5x_rearm")
    c.lea(0,CALLBACK)
    for at in (END1,END2):
        c.move(A(0),M(5,at))
    # Fail-closed B5 DIRTY survives a paint error; never force Swap.
    c.tst(M(2,FX["result"]));B(7,"p5x_refuse")
    B(0,"p5x_accept")

    L("p5x_refuse"); status(False)
    L("p5x_accept"); status(True)

    # Authenticate the whole live P5t-b End/Close lifetime first. The
    # existing source helper verifies B5 IDLE/DIRTY/READY physical
    # identity, P5k/B8/P5lb owner and epoch and B7/P0c signatures.
    L("p5x_live")
    c.lea(0,TB_ROOT)
    c.move(M(0,TB_R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5x_not_live");c.tst(D(0));B(7,"p5x_not_live")
    c.move(M(0,TB_R["p5r"]),D(0))
    c.tst(D(0));B(7,"p5x_not_live")
    c.move(D(0),A(0))
    B(1,"p5tb_live_context")
    c.tst(D(0));B(7,"p5x_not_live")
    c.lea(0,CALLBACK)
    c.move(A(0),D(1))
    for at in (END1,END2):
        c.move(M(5,at),D(0))
        c.alu("cmp",D(1),0);B(6,"p5x_not_live")
    c.lea(0,TB_ROOT)
    c.move(M(0,TB_R["epoch"]),D(0))
    c.alu("cmp",M(2,TB_F["epoch"]),0)
    B(6,"p5x_not_live")
    c.move(I(1),D(0));c.raw("4e75")
    L("p5x_not_live")
    c.move(I(0),D(0));c.raw("4e75")

    # Narrow compatibility for original P0j/B7 guarded Swap:
    # B7 sets status=IDLE but intentionally leaves owner/state/db/front/
    # screen from the BEFORE-SWAP physical page. P5tb treats this as
    # partial IDLE and refuses (appropriate for an unknown caller).
    # Only OUR verified successful B7/P5lj Swap may clear these fields.
    # Never clear DIRTY, READY, BUSY or foreign/stale guard identity.
    L("p5x_normalize_swapped_idle")
    c.move(M(2,TB_F["db"]),A(1))
    c.move(M(1,8),D(0)) # new physical front after source original Swap
    c.imm("cmp",1,D(0));B(2,"p5x_normalize_no")
    c.move(M(2,TB_F["front"]),D(1))
    c.alu("cmp",D(1),0);B(7,"p5x_normalize_no")
    c.move(M(2,TB_F["guard"]),A(0))
    c.tst(M(0,B5["status"]));B(6,"p5x_normalize_no")
    c.tst(M(0,B5["owner"]));B(7,"p5x_normalize_zero")
    for key,field in (("owner",None),("state","state"),
                      ("db","db"),("front","front"),("screen","screen")):
        c.move(M(0,B5[key]),D(0))
        src=A(5) if field is None else M(2,TB_F[field])
        c.move(src,D(1))
        c.alu("cmp",D(1),0);B(6,"p5x_normalize_no")
    # All five historical BEFORE-SWAP identifiers match the current
    # authenticated source P5tb context. Clear after successful Swap.
    for key in ("owner","state","db","front","screen"):
        c.move(I(0),M(0,B5[key]))
    B(0,"p5x_normalize_yes")
    L("p5x_normalize_zero")
    for key in ("state","db","front","screen"):
        c.tst(M(0,B5[key]));B(6,"p5x_normalize_no")
    L("p5x_normalize_yes")
    c.move(I(1),D(0));c.raw("4e75")
    L("p5x_normalize_no")
    c.move(I(0),D(0));c.raw("4e75")
    L(ROOT);c.raw("00"*12)

    native=c.out()
    assert native.startswith(source) and old_labels[OLD_ARM]==c.labels[OLD_ARM]
    assert c.labels[MODE] == len(source)
    assert c.labels[ROOT]+12 == len(native)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        parent_sha256=previous["sha256"],parent_bytes=len(source),
        sha256=sha256(native).hexdigest(),native_bytes=len(native),
        added_bytes=len(native)-len(source),
        p5lj_callback_delta=p5lj_delta,b7_swap_delta=b7_swap_delta,
        b7_program_end_bridge_delta=b7_end_bridge_delta,
        entries={MODE:c.labels[MODE],SWAP:c.labels[SWAP]},
        slots=128,mode="0=original guarded Swap; 1=P5lj BACK 128+guarded Swap",
        identity="P5tb owner/End pair/epoch/B5 and source-pinned P5r/B7",
        stale="epoch mismatch disables old mode without allocation",
        handoff="P5tb -> source original AGA End -> B7/P0c paint -> P5tb",
        idle="source B7 status-only Swap normalized after verified front toggle and pre-swap guard identity",
        public="RAM STAGE ONLY; Open/Close/End still not unified",
        Gates="TARGETED MC68020/AP20 ONLY; B/C/D/DMA NOT RUN")


if __name__=="__main__":
    print("G5_P5X_128_AUTO_UPDATE_SWAP_MC68020_SOURCE",emit()[2],flush=True)
