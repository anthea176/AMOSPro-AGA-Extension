#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5f source-only private 128-object P0h/P0j preflight on MC68020.

Append-only to the source-pinned G5-P5e object/identity/consumer unit.
Both entries run original P0f Bnk.GetAdr-backed per-object identity checks
on ALL active records, in ID order, before any graphics side effect.

frame_bank_128_entry checks every active bank source and the guarded
external object table. frame_image_128_entry additionally checks the
presence of each image ID in the validated AGBO v1 directory.

This is NOT the full P0j image geometry, depth, range, pixel, Chip, B8,
or Draw preflight; the existing public 64-Bob B7 code is untouched.
Never wire these entries into public AP20 or installed Close/End yet.

ABI: A5=owner, D2=0, D3=1 only if all 128 pass; all other
AMOS-visible registers and stack preserved. CPU020/Exec/AMOS mocked in
targeted tests; no actual WinUAE/Compiler or DMA claim.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M
from m19_g5_object_consumers_128_emit import emit as emit_p5e, COUNT

FRAME = 64
OUTPUT = 32
SLOT_BYTES = 24
STAMP_BYTES = 16
DIRECTORY_OFFSET = 32
DIRECTORY_STRIDE = 40
MAX_IMAGES = 4096
assert COUNT == 128


def emit() -> tuple[bytes, dict[str, int], dict]:
    prior, labels, meta = emit_p5e()
    assert len(prior) == 5426
    assert sha256(prior).hexdigest() == (
        "c54c6fde84fc1f5b7af19275bbe8f545479bcaab773ac712d3e87982d7f56e91"
    )
    c = Code()
    c.raw(prior.hex())
    c.labels.update(labels)
    B, L = c.branch, c.label

    L("frame_bank_128_entry")
    c.raw("48e7fffe")                # preserve D0..D7 and A0..A6
    c.move(I(0), D(5))             # 0 = bank stamp only
    B(0, "frame_128_common")
    L("frame_image_128_entry")
    c.raw("48e7fffe")
    c.move(I(1), D(5))             # 1 = also verify image-ID presence
    L("frame_128_common")
    c.word(0x4fef); c.word(-FRAME) # 64-byte private stack frame
    c.move(A(7), A(2))
    c.move(D(5), M(2, 0))          # save mode: life_preflight uses D5
    B(1, "life_preflight")         # real P5d-a ownership/TypeOfMem guard
    c.tst(D(0)); B(7, "frame_128_refuse")
    c.lea(0, "object_root")
    c.move(M(0, 4), A(4))         # external 128 x 24 records, validated
    c.lea(6, "identity_stamp_table")
    c.move(I(1), D(6))             # stable object ID, 1..128
    c.move(I(COUNT), D(7))
    L("frame_128_loop")
    c.move(M(4, 16), D(0))        # raw active flag from current record
    c.imm("cmp", 1, D(0))
    B(2, "frame_128_refuse")      # unsigned active >1 (incl. negative)
    c.tst(D(0)); B(7, "frame_128_next")

    c.move(D(6), D(0))
    c.move(A(2), D(1))
    c.imm("add", OUTPUT, D(1))
    B(5, "frame_128_refuse")
    c.move(D(1), A(1))
    B(1, "identity_check_entry")   # real P0f Bnk.GetAdr+stamp, P5d-a P0e
    c.tst(D(3)); B(7, "frame_128_refuse")
    c.tst(M(2, 0)); B(7, "frame_128_next")  # mode in private frame

    # Identity Check has validated this stamp against the live AMOS
    # source payload, generation, list head, end bounds and AGBO envelope.
    # Check IMAGE PRESENCE only; no assumption on geometry/depth/stride.
    c.move(M(2, OUTPUT + 4), D(4))  # object image ID, unsigned LONG
    c.imm("cmp", 1, D(4)); B(5, "frame_128_refuse")
    c.imm("cmp", MAX_IMAGES, D(4)); B(2, "frame_128_refuse")
    c.move(M(6, 0), A(0))           # verified AGBO payload pointer
    c.move(I(0), D(1))
    c.move(M(0, 8), D(1), "w")      # AGBO image count, 1..4096
    c.imm("cmp", 1, D(1)); B(5, "frame_128_refuse")
    c.imm("cmp", MAX_IMAGES, D(1)); B(2, "frame_128_refuse")
    c.move(A(0), D(0))
    c.imm("add", DIRECTORY_OFFSET, D(0))
    B(5, "frame_128_refuse")
    c.move(D(0), A(0))
    L("frame_128_image_scan")
    c.move(I(0), D(0))
    c.move(M(0, 0), D(0), "w")      # image ID stored as UWORD
    c.alu("cmp", D(4), 0)
    B(7, "frame_128_next")          # equal
    c.raw("d1fc00000028")         # ADDA.L #40,A0
    c.quick(1, D(1), sub=True)
    B(6, "frame_128_image_scan")
    B(0, "frame_128_refuse")      # image absent: fail BEFORE drawing

    L("frame_128_next")
    c.raw("d9fc00000018")         # ADDA.L #24,A4
    c.raw("ddfc00000010")         # ADDA.L #16,A6
    c.quick(1, D(6))               # next ID, <=129 (no wrap)
    c.quick(1, D(7), sub=True)
    B(6, "frame_128_loop")

    L("frame_128_accept")
    c.word(0x4fef); c.word(FRAME)
    c.raw("4cdf7fff760174004e75")  # restore; D3=1, D2=0
    L("frame_128_refuse")
    c.word(0x4fef); c.word(FRAME)
    c.raw("4cdf7fff760074004e75")  # restore; D3=0, D2=0

    result = c.out()
    assert result.startswith(prior)
    assert c.labels["frame_bank_128_entry"] == len(prior)
    assert c.labels["frame_image_128_entry"] > len(prior)
    assert all(c.labels[k] % 2 == 0 for k in (
        "frame_bank_128_entry", "frame_image_128_entry",
        "frame_128_loop", "frame_128_image_scan", "frame_128_accept",
    ))
    assert len(result) < 32766 and not len(result) & 1
    return result, c.labels, dict(
        native_bytes=len(result),
        native_sha256=sha256(result).hexdigest(),
        source_p5e_sha256=sha256(prior).hexdigest(),
        max_slots_private=COUNT,
        checked_steps=("P5d-a ownership+memory", "P0f live bank identity",
                       "AGBO v1 image directory ID presence"),
        image_geometry="NOT CHECKED",
        public_ap20="NOT LINKED; B7/B8/pixels/Close unchanged",
        gates="TARGETED MC68020 ONLY; B/C/D NOT EXECUTED",
    )


if __name__ == "__main__":
    print("G5_P5F_FRAME_BANK_IMAGE_128_NATIVE_SOURCE_ONLY", emit()[2], flush=True)
