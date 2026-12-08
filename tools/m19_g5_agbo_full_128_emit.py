#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5h private full-bank AGBO v1 validation for 128 persistent Bobs.

SOURCE ONLY: exact P5g native prefix, no public AP20, Blitter, Swap, Close.
The frame entry first executes the complete P5g 128-object geometry gate.
It then validates every image entry (including images NOT used by a Bob)
in each *distinct active bank*, exactly once per frame: strict sorted IDs,
contiguous planar/mask payloads, exact final length, real UWORD geometry
and exact stride/length, overflow/TypeOfMem spans, and every padding word
in every plane and independent mask. No historical 4096 side/512 stride.

All code MC68020/68EC020 minimum. Mocked OS/AMOS in targeted CPU tests
is NOT actual WinUAE Runtime, Compiler, Amiga DMA/Chip or public rendering.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M
from m19_g5_frame_geometry_128_emit import emit as emit_p5g
from m19_g5_frame_preflight_128_emit import COUNT

P5G_BYTES = 6752
P5G_SHA256 = "589d065af52e1bfd2f3eab7d990cbe68443aeb5023c46a5be2aec080efb7937e"
FRAME = 160
# Maintain P5g frame offsets used by its exact geometry_128_check_span helper.
F = dict(
    previous_id=0, cursor=4, payload=8, payload_size=12, dir_bytes=16,
    remaining=20, entry=24, width=28, height=32, depth=36, stride=40,
    plane_bytes=44, pixel_bytes=48, mask_flag=52, padmask=56,
    pad_ptr=60, pad_rows=64, pad_planes=68, mask_bytes=72,
    span_off=76, span_len=80, probe=84,
)
assert max(F.values()) + 4 <= FRAME and COUNT == 128


def emit() -> tuple[bytes, dict[str, int], dict]:
    previous, labels, _ = emit_p5g()
    assert len(previous) == P5G_BYTES
    assert sha256(previous).hexdigest() == P5G_SHA256
    c = Code()
    c.raw(previous.hex())
    c.labels.update(labels)
    B, L = c.branch, c.label

    def S(src, field):
        c.move(src, M(2, F[field]))

    def G(field, dst):
        c.move(M(2, F[field]), dst)

    def wrong_if_zero():
        c.tst(D(0))
        B(7, "p5h_bank_fail")

    def compare_word(offset, value):
        G("entry", A(0))
        c.imm("cmp", value, M(0, offset), "w")
        B(6, "p5h_bank_fail")

    # Publicly inaccessible frame entry. Every earlier P5g preflight
    # must pass BEFORE we dereference any independent AGBO payload.
    L("frame_agbo_full_128_entry")
    c.raw("48e7fffe")
    c.word(0x4fef); c.word(-FRAME)
    c.move(A(7), A(2))
    B(1, "frame_geometry_128_entry")
    c.tst(D(3))
    B(7, "p5h_frame_refuse")
    B(1, "life_preflight")
    c.tst(D(0))
    B(7, "p5h_frame_refuse")
    c.lea(0, "object_root")
    c.move(M(0, 4), A(4))       # validated external P5d 128×24
    c.lea(3, "identity_stamp_table") # A3 never A6 (ExecBase)
    c.move(I(COUNT), D(7))

    L("p5h_frame_loop")
    c.move(M(4, 16), D(0))
    c.imm("cmp", 1, D(0))
    B(2, "p5h_frame_refuse")
    c.tst(D(0))
    B(7, "p5h_frame_next")
    # Scan only PRIOR active slots for a repeated source bank number.
    # No extra persistent allocation, so at most one full directory/padding
    # scan per bank per frame even for 128 objects sharing a bank.
    c.move(M(4, 0), D(4))
    c.lea(0, "object_root")
    c.move(M(0, 4), A(0))
    L("p5h_previous_bank")
    c.move(A(0), D(0))
    c.move(A(4), D(1))
    c.alu("cmp", D(1), 0)
    B(7, "p5h_unique_bank")
    c.imm("cmp", 1, M(0, 16))
    B(6, "p5h_previous_next")
    c.move(M(0, 0), D(0))
    c.alu("cmp", D(4), 0)
    B(7, "p5h_frame_next")   # verified earlier, don't rescan
    L("p5h_previous_next")
    c.raw("d1fc00000018")   # ADDA.L #24,A0
    B(0, "p5h_previous_bank")
    L("p5h_unique_bank")
    c.move(M(3, 0), D(0))   # P0f validated source payload
    c.move(M(3, 12), D(1))  # P0f validated length
    B(1, "p5h_bank_full")
    c.tst(D(0))
    B(7, "p5h_frame_refuse")

    L("p5h_frame_next")
    c.raw("d9fc00000018")   # ADDA.L #24,A4
    c.raw("d7fc00000010")   # ADDA.L #16,A3
    c.quick(1, D(7), sub=True)
    B(6, "p5h_frame_loop")
    L("p5h_frame_accept")
    c.word(0x4fef); c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5h_frame_refuse")
    c.word(0x4fef); c.word(FRAME)
    c.raw("4cdf7fff760074004e75")

    # Private BSR helper, input D0=payload ptr, D1=payload size.
    # Preserves D6/D7/A3/A4 used by frame traversal.
    L("p5h_bank_full")
    S(D(0), "payload")
    S(D(1), "payload_size")
    G("payload", A(0))
    c.imm("cmp", 0x4147424f, M(0, 0)) # AGBO
    B(6, "p5h_bank_fail")
    c.imm("cmp", 1, M(0, 4), "w")     # version
    B(6, "p5h_bank_fail")
    c.tst(M(0, 6), "w")              # flags
    B(6, "p5h_bank_fail")
    c.imm("cmp", 40, M(0, 10), "w")  # directory entry size
    B(6, "p5h_bank_fail")
    c.imm("cmp", 32, M(0, 12))       # directory offset
    B(6, "p5h_bank_fail")
    G("payload_size", D(0))
    c.alu("cmp", M(0, 20), 0)       # total stored
    B(6, "p5h_bank_fail")
    c.tst(M(0, 24))                # generation
    B(7, "p5h_bank_fail")
    c.tst(M(0, 28))                # reserved
    B(6, "p5h_bank_fail")
    c.move(I(0), D(0))
    c.move(M(0, 8), D(0), "w")      # complete directory length
    c.imm("cmp", 1, D(0))
    B(5, "p5h_bank_fail")
    c.imm("cmp", 4096, D(0))        # format ID bound, not Bob count
    B(2, "p5h_bank_fail")
    S(D(0), "remaining")
    c.word(0xc0fc); c.word(40)
    c.imm("add", 32, D(0))
    S(D(0), "dir_bytes")
    G("payload", A(0))
    c.alu("cmp", M(0, 16), 0)
    B(6, "p5h_bank_fail")
    G("payload_size", D(1))
    c.alu("cmp", D(1), 0)
    B(2, "p5h_bank_fail")
    # Whole bank needs at least one pixel byte after directory.
    c.alu("cmp", D(1), 0)
    B(4, "p5h_bank_fail")         # BCC is NOT correct for equality
    S(D(0), "cursor")              # contiguous cursor starts at dir end
    S(I(0), "previous_id")
    G("payload", D(0))
    c.imm("add", 32, D(0))
    B(5, "p5h_bank_fail")
    S(D(0), "entry")

    L("p5h_bank_entry")
    G("remaining", D(0))
    c.tst(D(0))
    B(7, "p5h_bank_done")
    G("entry", A(0))
    c.move(I(0), D(0))
    c.move(M(0, 0), D(0), "w")
    G("previous_id", D(1))
    c.alu("cmp", D(1), 0)
    B(3, "p5h_bank_fail")         # <= predecessor: unsorted or duplicate
    c.imm("cmp", 4096, D(0))
    B(2, "p5h_bank_fail")
    S(D(0), "previous_id")

    for field, offset in (("width", 2), ("height", 4),
                          ("depth", 6), ("stride", 8)):
        G("entry", A(0))
        c.move(I(0), D(0))
        c.move(M(0, offset), D(0), "w")
        wrong_if_zero()
        S(D(0), field)
    G("depth", D(0))
    c.imm("cmp", 8, D(0))
    B(2, "p5h_bank_fail")

    G("width", D(0))
    c.imm("add", 15, D(0))
    c.shift(0, 4)
    c.shift(0, 1, left=True)
    G("stride", D(1))
    c.alu("cmp", D(1), 0)
    B(6, "p5h_bank_fail")
    G("stride", D(0))
    G("height", D(1))
    c.word(0xc0c1)                 # 16x16 -> 32
    S(D(0), "plane_bytes")
    S(I(0), "pixel_bytes")
    G("depth", D(4))
    L("p5h_pixel_size_loop")
    G("pixel_bytes", D(0))
    G("plane_bytes", D(1))
    c.alu("add", D(1), 0)
    B(5, "p5h_bank_fail")         # unsigned overflow
    S(D(0), "pixel_bytes")
    c.quick(1, D(4), sub=True)
    B(6, "p5h_pixel_size_loop")

    G("entry", A(0))
    c.move(I(0), D(0))
    c.move(M(0, 10), D(0), "w")
    c.imm("cmp", 1, D(0))
    B(2, "p5h_bank_fail")         # flags only MASK
    S(D(0), "mask_flag")
    c.tst(M(0, 32))
    B(6, "p5h_bank_fail")
    c.tst(M(0, 36))
    B(6, "p5h_bank_fail")
    G("cursor", D(0))
    c.alu("cmp", M(0, 12), 0)
    B(6, "p5h_bank_fail")
    G("pixel_bytes", D(0))
    c.alu("cmp", M(0, 16), 0)
    B(6, "p5h_bank_fail")
    # Previously validated P0f bank bounds; recheck every unused image.
    G("cursor", D(0))
    S(D(0), "span_off")
    G("pixel_bytes", D(0))
    S(D(0), "span_len")
    B(1, "geometry_128_check_span")
    c.tst(D(0))
    B(7, "p5h_bank_fail")

    # The last UWORD of every row in every plane contains unused low
    # bits for widths not divisible by 16. Compute (1<<unused)-1 without
    # any fixed 320-wide approximation or arbitrary stride upper bound.
    G("width", D(0))
    c.imm("and", 15, D(0))
    c.tst(D(0))
    B(7, "p5h_padding_aligned")
    c.move(I(16), D(1))
    c.alu("sub", D(0), 1)
    c.move(I(0), D(5))
    L("p5h_padding_mask_loop")
    c.shift(5, 1, left=True)
    c.quick(1, D(5))
    c.quick(1, D(1), sub=True)
    B(6, "p5h_padding_mask_loop")
    S(D(5), "padmask")
    B(0, "p5h_padding_ready")
    L("p5h_padding_aligned")
    S(I(0), "padmask")
    L("p5h_padding_ready")
    G("depth", D(4))
    B(1, "p5h_padding_span")
    c.tst(D(0))
    B(7, "p5h_bank_fail")
    G("cursor", D(0))
    G("pixel_bytes", D(1))
    c.alu("add", D(1), 0)
    B(5, "p5h_bank_fail")
    G("payload_size", D(1))
    c.alu("cmp", D(1), 0)
    B(2, "p5h_bank_fail")
    S(D(0), "cursor")

    G("mask_flag", D(0))
    c.tst(D(0))
    B(7, "p5h_no_mask")
    G("entry", A(0))
    G("cursor", D(0))
    c.alu("cmp", M(0, 20), 0)
    B(6, "p5h_bank_fail")
    G("plane_bytes", D(0))
    c.alu("cmp", M(0, 24), 0)
    B(6, "p5h_bank_fail")
    G("cursor", D(0))
    S(D(0), "span_off")
    G("plane_bytes", D(0))
    S(D(0), "span_len")
    B(1, "geometry_128_check_span")
    c.tst(D(0))
    B(7, "p5h_bank_fail")
    c.move(I(1), D(4))
    B(1, "p5h_padding_span")
    c.tst(D(0))
    B(7, "p5h_bank_fail")
    G("cursor", D(0))
    G("plane_bytes", D(1))
    c.alu("add", D(1), 0)
    B(5, "p5h_bank_fail")
    G("payload_size", D(1))
    c.alu("cmp", D(1), 0)
    B(2, "p5h_bank_fail")
    S(D(0), "cursor")
    B(0, "p5h_bank_advance")

    L("p5h_no_mask")
    G("entry", A(0))
    c.tst(M(0, 20))
    B(6, "p5h_bank_fail")
    c.tst(M(0, 24))
    B(6, "p5h_bank_fail")
    L("p5h_bank_advance")
    G("entry", D(0))
    c.imm("add", 40, D(0))
    B(5, "p5h_bank_fail")
    S(D(0), "entry")
    G("remaining", D(0))
    c.quick(1, D(0), sub=True)
    S(D(0), "remaining")
    B(0, "p5h_bank_entry")

    L("p5h_bank_done")
    G("cursor", D(0))
    G("payload_size", D(1))
    c.alu("cmp", D(1), 0)
    B(6, "p5h_bank_fail")           # no trailing/orphan bytes
    c.move(I(1), D(0))
    c.raw("4e75")
    L("p5h_bank_fail")
    c.move(I(0), D(0))
    c.raw("4e75")

    # Helper accepts D4=#planes (depth, or 1 for independent mask),
    # span_off points to already checked contiguous pixel/mask bytes.
    # D6,D7/A3,A4 remain untouched. Returns D0=1 or 0.
    L("p5h_padding_span")
    G("padmask", D(0))
    c.tst(D(0))
    B(7, "p5h_padding_ok")        # width divisible by 16: no padding
    S(D(4), "pad_planes")
    G("payload", D(0))
    G("span_off", D(1))
    c.alu("add", D(1), 0)
    B(5, "p5h_padding_bad")
    G("stride", D(1))
    c.quick(2, D(1), sub=True)
    c.alu("add", D(1), 0)
    B(5, "p5h_padding_bad")
    S(D(0), "pad_ptr")
    L("p5h_padding_plane")
    G("height", D(0))
    S(D(0), "pad_rows")
    L("p5h_padding_row")
    G("pad_ptr", A(0))
    c.move(I(0), D(0))
    c.move(M(0, 0), D(0), "w")
    G("padmask", D(1))
    c.alu("and", D(1), 0)
    c.tst(D(0))
    B(6, "p5h_padding_bad")
    G("pad_rows", D(0))
    c.quick(1, D(0), sub=True)
    S(D(0), "pad_rows")
    c.tst(D(0))
    B(7, "p5h_padding_plane_done")
    G("pad_ptr", D(0))
    G("stride", D(1))
    c.alu("add", D(1), 0)
    B(5, "p5h_padding_bad")
    S(D(0), "pad_ptr")
    B(0, "p5h_padding_row")
    L("p5h_padding_plane_done")
    G("pad_planes", D(0))
    c.quick(1, D(0), sub=True)
    S(D(0), "pad_planes")
    c.tst(D(0))
    B(7, "p5h_padding_ok")
    # Current pointer is the LAST row's last word in this plane.
    # Advancing by one stride reaches the FIRST row's last word in the
    # next plane; adding plane_bytes here would skip (height-1) rows.
    G("pad_ptr", D(0))
    G("stride", D(1))
    c.alu("add", D(1), 0)
    B(5, "p5h_padding_bad")
    S(D(0), "pad_ptr")
    B(0, "p5h_padding_plane")
    L("p5h_padding_ok")
    c.move(I(1), D(0))
    c.raw("4e75")
    L("p5h_padding_bad")
    c.move(I(0), D(0))
    c.raw("4e75")

    out = c.out()
    assert out[:len(previous)] == previous
    assert c.labels["frame_agbo_full_128_entry"] == len(previous)
    assert c.labels["p5h_bank_full"] > c.labels["p5h_frame_refuse"]
    assert c.labels["p5h_padding_span"] > c.labels["p5h_bank_fail"]
    assert not len(out) & 1 and len(out) < 32766
    return out, c.labels, dict(
        native_bytes=len(out),
        native_sha256=sha256(out).hexdigest(),
        source_p5g_sha256=P5G_SHA256,
        slots=COUNT,
        full_bank="all image IDs, strict ordering, contiguous data, trailing bytes",
        padding="every row, plane, independent mask, including unused images",
        scans="once per distinct active AGBO bank, no persistent allocations",
        public="NOT LINKED; B7/B8/P1e/P2d/Close unchanged",
        gates="TARGETED MC68020 ONLY; B/C/D NOT EXECUTED",
    )


if __name__ == "__main__":
    print("G5_P5H_PRIVATE_FULL_AGBO_128_SOURCE_ONLY", emit()[2], flush=True)
