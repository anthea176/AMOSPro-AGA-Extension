#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15: one-shot Aga Bob Blit on the existing P5d/B8 and B7 root.

Public function ABI (exact alpha.14): Y in D3, X and image on (A3)+;
D3=1/0, D2=0, A3 advances eight bytes on success AND refusal.

Never create a Bob object or separate painting/cache table. The original
P5i/B7 callback performs BEGIN -> Safe paint/WaitBlit -> FINISH on the
existing physical BACK page. Refuse non-IDLE B5, owner/selection drift,
bad image or coordinates BEFORE any DMA. A failure after BEGIN leaves
B5 DIRTY; no implicit Swap. CPU/Exec/DMA models are NOT Runtime B/C/D.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from amos_main_abi import main_index, rjsr
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from m68k_emit import A, Code, D, I, M, POST

ENTRY = "g5_015_bob_blit_b7_128_entry"
NAME = "aga bob blit"
SIGNATURE = "00,0,0"
FRAME = 96
F = dict(y=0, x=4, image=8, args=12, bank=16, selected_ptr=20,
         selected_head=24, callback=28, bank_ptr=32, result=36)
GETADR = rjsr(main_index("Bnk.GetAdr"))
assert max(F.values()) + 4 <= FRAME and len(GETADR) == 6


def emit(base: bytes, source_labels: dict[str, int], *,
         source_prefix: bytes, with_dispatcher: bool = True):
    dispatch = DISPATCH_V2 if with_dispatcher else b""
    required = ("p5lc_consumer_guard", "p5k_registration_state")
    if (not base.startswith(dispatch + source_prefix)
            or len(base) >= 65000 or len(base) & 1
            or any(name not in source_labels for name in required)
            or any(not 0 <= source_labels[name] < len(source_prefix)
                   for name in required)):
        raise ValueError("G5-015 Bob Blit needs the exact P5lc/P5k owner")

    c = Code()
    c.raw(base.hex())
    B, L = c.branch, c.label

    def S(src, field):
        c.move(src, M(2, F[field]))

    def G(field, dst):
        c.move(M(2, F[field]), dst)

    def call_source(label):
        at = len(c.b)
        distance = len(dispatch) + source_labels[label] - (at + 2)
        if not -(1 << 31) <= distance < (1 << 31):
            raise ValueError("G5-015 Bob Blit PC32 source overflow")
        c.raw("4ebb0170" + pack(">i", distance).hex())

    def reg_source(label):
        at = len(c.b)
        distance = len(dispatch) + source_labels[label] - (at + 2)
        if not -(1 << 31) <= distance < (1 << 31):
            raise ValueError("G5-015 Bob Blit source address overflow")
        c.raw("41fb0170" + pack(">i", distance).hex())

    def mapped(field, last):
        G(field, D(0))
        c.tst(D(0)); B(7, "blit_refuse")
        c.move(D(0), D(1)); c.imm("and", 1, D(1))
        B(6, "blit_refuse")
        c.move(D(0), A(1))
        c.raw("2c780004"); c.call_os(-534)
        c.tst(D(0)); B(7, "blit_refuse")
        if last:
            G(field, D(0)); c.imm("add", last, D(0))
            B(5, "blit_refuse")
            c.move(D(0), A(1))
            c.raw("2c780004"); c.call_os(-534)
            c.tst(D(0)); B(7, "blit_refuse")

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef); c.word(-FRAME)
    c.move(A(7), A(2))
    S(I(0), "result")
    S(D(3), "y")
    c.move(POST(3), D(0)); S(D(0), "x")
    c.move(POST(3), D(0)); S(D(0), "image")
    S(A(3), "args")

    G("image", D(0))
    c.imm("cmp", 1, D(0)); B(5, "blit_refuse")
    c.imm("cmp", 4096, D(0)); B(2, "blit_refuse")
    for field in ("x", "y"):
        G(field, D(0))
        c.imm("cmp", -32768, D(0)); B(13, "blit_refuse")
        c.imm("cmp", 32767, D(0)); B(14, "blit_refuse")

    # Reuse the already source-proven P5d, P5k, B5 and both B8 pages.
    # This gate refuses DIRTY/READY, foreign A5 and stale snapshots.
    call_source("p5lc_consumer_guard")
    c.move(A(7), A(2))
    c.tst(D(0)); B(7, "blit_refuse")
    reg_source("p5k_registration_state")
    c.move(M(0, P5K["callback"]), D(0)); S(D(0), "callback")
    c.move(M(0, P5K["bank_ptr"]), D(0)); S(D(0), "bank_ptr")
    mapped("callback", 7)
    mapped("bank_ptr", 11)
    G("callback", A(0))
    c.imm("cmp", 0x48e7efee, M(0, 0)); B(6, "blit_refuse")

    # Actual source B7 Bank Select state, never a private shadow bank.
    G("bank_ptr", A(0))
    c.move(M(0, 0), D(0)); S(D(0), "bank")
    c.imm("cmp", 5, D(0)); B(5, "blit_refuse")
    c.imm("cmp", 65535, D(0)); B(2, "blit_refuse")
    c.move(M(0, 4), D(0)); S(D(0), "selected_ptr")
    c.move(M(0, 8), D(0)); S(D(0), "selected_head")
    c.move(M(5, CUR_BANKS_A5), D(0))
    G("selected_head", D(1)); c.alu("cmp", D(1), 0)
    B(6, "blit_refuse")
    G("bank", D(0)); c.raw(GETADR.hex())
    c.move(A(7), A(2))
    c.move(A(0), D(0))
    G("selected_ptr", D(1)); c.alu("cmp", D(1), 0)
    B(6, "blit_refuse")

    # Original B7 P5I! BEGIN latches DIRTY before any Chip/Blitter write.
    G("callback", A(0)); c.move(I(0), D(5))
    c.raw("4e90")
    c.move(A(7), A(2))
    c.tst(D(3)); B(7, "blit_refuse")

    # The SAME B7 painter validates AGBO image/depth and uses
    # program_end_arm, SafePort, Chip and WaitBlit.
    G("bank", D(3)); G("image", D(0))
    G("x", D(1)); G("y", D(4))
    c.move(I(1), D(5)); G("callback", A(0))
    c.raw("4e90")
    c.move(A(7), A(2))
    c.tst(D(3)); B(7, "blit_refuse")

    # READY only after a fully successful one-shot paint. Never Swap.
    c.move(I(2), D(5)); G("callback", A(0))
    c.raw("4e90")
    c.move(A(7), A(2))
    c.tst(D(3)); B(7, "blit_refuse")
    S(I(1), "result")

    L("blit_refuse")
    G("args", A(3))
    G("result", D(3))
    c.word(0x4fef); c.word(FRAME)
    c.raw("4cdf77f7")
    c.raw("74004e75")

    raw = c.out()
    if (not raw.startswith(base) or len(raw) >= 65534 or len(raw) & 1
            or c.labels[ENTRY] != len(base)):
        raise ValueError("G5-015 Bob Blit is not append-only")
    return raw, c.labels, dict(
        sha256=sha256(raw).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(raw), added_bytes=len(raw)-len(base),
        entries={NAME: c.labels[ENTRY]-len(dispatch)},
        signatures={NAME: SIGNATURE},
        A3_consumption=8, bob_capacity=128,
        actual_painter="P5i/B7 BEGIN/PAINT/FINISH; no second table",
        frame_state="P5lc/B8 IDLE required, READY only after B7 finish",
        no_swap=True, installable=False,
        gates="MC68020 CPU model only; no real Runtime/Compiler/DMA",
    )
