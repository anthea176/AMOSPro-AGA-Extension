#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5g private 128-Bob AGBO v1 geometry/span preflight.

Append-only to SHA-pinned P5f. The new read-only entry calls the COMPLETE
P5f 128-ID bank/image-presence preflight before checking every active
image's metadata. It re-checks P0f source identity for each active ID,
then checks UWORD geometry, exact planar word stride, screen depth, plane
and mask lengths, non-overlapping offsets, overflow-safe payload spans,
and TypeOfMem at pixel/mask endpoints. No 320x256, 4096-side, 512-byte
stride or 8-bit source-size assumption.

Not a complete P0c bank directory/padding-bit scan; no pixel reads,
clipping or Blitter, no B7/B8 Draw/Close/End, no public AP20/Lib.
All new native work requires MC68020/68EC020 minimum.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import Code, D, A, M, I
from m19_g5_frame_preflight_128_emit import emit as emit_p5f, COUNT

P5F_BYTES = 5692
P5F_SHA256 = "80eb7b140576b590c6f08df436ad5d210a0fc06dc84fe3c14de4796c9f6508ba"
FRAME = 128
OUT = 96
F = dict(
    state=0, screen_depth=4, payload=8, payload_size=12,
    dir_bytes=16, image=20, entry=24, remaining=28,
    width=32, height=36, depth=40, stride=44, plane_bytes=48,
    total=52, pixel_off=56, pixel_len=60, mask_off=64,
    mask_len=68, flags=72, span_off=76, span_len=80, probe=84,
)
assert max(F.values())+4 <= OUT and OUT+24 <= FRAME and COUNT == 128


def emit() -> tuple[bytes, dict[str, int], dict]:
    previous, labels, _ = emit_p5f()
    assert len(previous) == P5F_BYTES
    assert sha256(previous).hexdigest() == P5F_SHA256
    c = Code()
    c.raw(previous.hex())
    c.labels.update(labels)
    B, L = c.branch, c.label

    def S(src, field):
        c.move(src, M(2, F[field]))

    def G(field, dst):
        c.move(M(2, F[field]), dst)

    def rejected_if_zero(register):
        c.tst(register)
        B(7, "geometry_128_refuse")

    # A per-image preflight is allowed ONLY as a single private, synchronous
    # read-only call. Complete P5f traversal must succeed before any metadata.
    L("frame_geometry_128_entry")
    c.raw("48e7fffe")                 # preserve D0..D7/A0..A6
    c.word(0x4fef); c.word(-FRAME)  # private 128-byte frame
    c.move(A(7), A(2))
    B(1, "frame_image_128_entry")   # previous 128 bank AND image-ID gate
    c.tst(D(3))
    B(7, "geometry_128_refuse")
    B(1, "life_preflight")          # recheck guarded live external object
    c.tst(D(0))
    B(7, "geometry_128_refuse")

    # Real AGA screen state, no fixed raster resolution. Guard the state
    # before reading the longword screen depth at offset $1C.
    c.move(M(5, 0x1c8), D(0))
    rejected_if_zero(D(0))
    c.move(D(0), D(1))
    c.imm("and", 1, D(1))
    B(6, "geometry_128_refuse")
    S(D(0), "state")
    c.move(D(0), A(1))
    c.raw("2c780004"); c.call_os(-534)
    rejected_if_zero(D(0))
    G("state", D(0))
    c.imm("add", 31, D(0))
    B(5, "geometry_128_refuse")
    c.move(D(0), A(1))
    c.raw("2c780004"); c.call_os(-534)
    rejected_if_zero(D(0))
    G("state", A(0))
    c.move(M(0, 0), D(0))          # actual Screen pointer
    rejected_if_zero(D(0))
    for offset in (12, 16):
        c.move(M(0, offset), D(0))  # long screen width/height
        c.tst(D(0))
        B(15, "geometry_128_refuse") # BLE: non-positive signed dimensions
    c.move(M(0, 28), D(0))
    c.imm("cmp", 1, D(0))
    B(5, "geometry_128_refuse")
    c.imm("cmp", 8, D(0))
    B(2, "geometry_128_refuse")
    S(D(0), "screen_depth")

    c.lea(0, "object_root")
    c.move(M(0, 4), A(4))          # P5d external table
    c.lea(3, "identity_stamp_table")  # A3 survives ExecBase loads into A6
    c.move(I(1), D(6))              # first ID
    c.move(I(COUNT), D(7))          # remaining records

    L("geometry_128_loop")
    c.move(M(4, 16), D(0))
    c.imm("cmp", 1, D(0))
    B(2, "geometry_128_refuse")    # active must be 0/1
    c.tst(D(0))
    B(7, "geometry_128_next")

    # Exact P0f Bnk.GetAdr-backed identity and original six-long record.
    c.move(D(6), D(0))
    c.move(A(2), D(1))
    c.imm("add", OUT, D(1))
    B(5, "geometry_128_refuse")
    c.move(D(1), A(1))
    B(1, "identity_check_entry")
    c.tst(D(3))
    B(7, "geometry_128_refuse")
    c.move(M(2, OUT+4), D(0))       # requested image ID
    c.imm("cmp", 1, D(0))
    B(5, "geometry_128_refuse")
    c.imm("cmp", 4096, D(0))        # AGBO image ID UWORD contract
    B(2, "geometry_128_refuse")
    S(D(0), "image")
    c.move(M(3, 0), D(0))           # independently stamped payload
    S(D(0), "payload")
    c.move(M(3, 12), D(0))          # authenticated payload length
    S(D(0), "payload_size")

    G("payload", A(0))
    c.move(I(0), D(0))
    c.move(M(0, 8), D(0), "w")      # image count 1..4096
    c.imm("cmp", 1, D(0))
    B(5, "geometry_128_refuse")
    c.imm("cmp", 4096, D(0))
    B(2, "geometry_128_refuse")
    S(D(0), "remaining")
    c.word(0xc0fc); c.word(40)      # exact MULU.W #40,D0
    c.imm("add", 32, D(0))
    S(D(0), "dir_bytes")
    G("payload", A(0))
    c.alu("cmp", M(0, 16), 0)       # AGBO directory end
    B(6, "geometry_128_refuse")
    G("payload_size", D(1))
    c.alu("cmp", D(1), 0)
    B(2, "geometry_128_refuse")    # directory must fit in payload
    G("payload", D(1))
    c.alu("add", D(1), 0)
    B(5, "geometry_128_refuse")
    c.quick(1, D(0), sub=True)      # final directory byte
    c.move(D(0), A(1))
    c.raw("2c780004"); c.call_os(-534)
    rejected_if_zero(D(0))

    G("payload", D(0))
    c.imm("add", 32, D(0))
    B(5, "geometry_128_refuse")
    S(D(0), "entry")
    L("geometry_128_find")
    G("remaining", D(0))
    rejected_if_zero(D(0))
    G("entry", A(0))
    c.move(I(0), D(0))
    c.move(M(0, 0), D(0), "w")      # per-entry UWORD image ID
    G("image", D(1))
    c.alu("cmp", D(1), 0)
    B(7, "geometry_128_found")
    G("entry", D(0))
    c.imm("add", 40, D(0))
    B(5, "geometry_128_refuse")
    S(D(0), "entry")
    G("remaining", D(0))
    c.quick(1, D(0), sub=True)
    S(D(0), "remaining")
    B(0, "geometry_128_find")

    L("geometry_128_found")
    # AGBO fields are UWORD, not pixel or screen dimensions from a test
    # fixture. No arbitrary 4096 side / 512 stride restrictions.
    for field, offset in (("width", 2), ("height", 4),
                          ("depth", 6), ("stride", 8)):
        G("entry", A(0))
        c.move(I(0), D(0))
        c.move(M(0, offset), D(0), "w")
        rejected_if_zero(D(0))
        S(D(0), field)
    G("depth", D(0))
    c.imm("cmp", 8, D(0))
    B(2, "geometry_128_refuse")
    G("screen_depth", D(1))
    c.alu("cmp", D(1), 0)
    B(6, "geometry_128_refuse")

    # The canonical 16-pixel-word planar source stride is exact.
    G("width", D(0))
    c.imm("add", 15, D(0))
    c.shift(0, 4)                   # ceil(width/16)
    c.shift(0, 1, left=True)        # 2 bytes/word
    G("stride", D(1))
    c.alu("cmp", D(1), 0)
    B(6, "geometry_128_refuse")

    G("stride", D(0))
    G("height", D(1))
    c.word(0xc0c1)                  # MULU.W D1,D0 -> exact 32-bit plane size
    rejected_if_zero(D(0))
    S(D(0), "plane_bytes")
    S(I(0), "total")
    G("depth", D(4))
    L("geometry_128_depth_sum")
    G("total", D(0))
    G("plane_bytes", D(1))
    c.alu("add", D(1), 0)
    B(5, "geometry_128_refuse")    # unsigned overflow; no 32-bit wrap
    S(D(0), "total")
    c.quick(1, D(4), sub=True)
    B(6, "geometry_128_depth_sum")

    # Preserve the data addresses/lengths and mask flag.
    for field, offset in (("pixel_off", 12), ("pixel_len", 16),
                          ("mask_off", 20), ("mask_len", 24)):
        G("entry", A(0))
        c.move(M(0, offset), D(0))
        S(D(0), field)
    G("entry", A(0))
    c.move(I(0), D(0))
    c.move(M(0, 10), D(0), "w")
    c.imm("cmp", 1, D(0))
    B(2, "geometry_128_refuse")    # only bit0 for mask present
    S(D(0), "flags")
    # Reserved per-entry LONG fields must remain zero (hotspots are valid).
    c.tst(M(0, 32))
    B(6, "geometry_128_refuse")
    c.tst(M(0, 36))
    B(6, "geometry_128_refuse")
    G("pixel_len", D(0))
    G("total", D(1))
    c.alu("cmp", D(1), 0)
    B(6, "geometry_128_refuse")
    G("pixel_off", D(0))
    S(D(0), "span_off")
    G("pixel_len", D(0))
    S(D(0), "span_len")
    B(1, "geometry_128_check_span")
    rejected_if_zero(D(0))

    G("flags", D(0))
    c.tst(D(0))
    B(7, "geometry_128_no_mask")
    G("mask_len", D(0))
    G("plane_bytes", D(1))
    c.alu("cmp", D(1), 0)
    B(6, "geometry_128_refuse")
    # Mask must follow pixel planes immediately, not alias/overlap them.
    G("pixel_off", D(0))
    G("pixel_len", D(1))
    c.alu("add", D(1), 0)
    B(5, "geometry_128_refuse")
    G("mask_off", D(1))
    c.alu("cmp", D(1), 0)
    B(6, "geometry_128_refuse")
    G("mask_off", D(0))
    S(D(0), "span_off")
    G("mask_len", D(0))
    S(D(0), "span_len")
    B(1, "geometry_128_check_span")
    rejected_if_zero(D(0))
    B(0, "geometry_128_next")

    L("geometry_128_no_mask")
    G("mask_off", D(0))
    c.tst(D(0))
    B(6, "geometry_128_refuse")
    G("mask_len", D(0))
    c.tst(D(0))
    B(6, "geometry_128_refuse")

    L("geometry_128_next")
    c.raw("d9fc00000018")          # ADDA.L #24,A4
    c.raw("d7fc00000010")          # ADDA.L #16,A3 (never A6 ExecBase)
    c.quick(1, D(6))
    c.quick(1, D(7), sub=True)
    B(6, "geometry_128_loop")
    L("geometry_128_accept")
    c.word(0x4fef); c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("geometry_128_refuse")
    c.word(0x4fef); c.word(FRAME)
    c.raw("4cdf7fff760074004e75")

    # Shared private BSR helper; no pixels read/written. Unsigned bounds:
    #   offset >= dir_end; length <= total; offset <= total-length.
    # TypeOfMem is checked at first and last byte of each accepted span.
    L("geometry_128_check_span")
    G("span_len", D(0))
    c.tst(D(0))
    B(7, "geometry_128_span_fail")
    G("span_off", D(0))
    G("dir_bytes", D(1))
    c.alu("cmp", D(1), 0)
    B(5, "geometry_128_span_fail")
    G("payload_size", D(1))
    G("span_len", D(0))
    c.alu("sub", D(0), 1)
    B(5, "geometry_128_span_fail")
    G("span_off", D(0))
    c.alu("cmp", D(0), 1)
    B(5, "geometry_128_span_fail")
    G("payload", D(0))
    G("span_off", D(1))
    c.alu("add", D(1), 0)
    B(5, "geometry_128_span_fail")
    S(D(0), "probe")
    c.move(D(0), A(1))
    c.raw("2c780004"); c.call_os(-534)
    c.tst(D(0))
    B(7, "geometry_128_span_fail")
    G("probe", D(0))
    G("span_len", D(1))
    c.alu("add", D(1), 0)
    B(5, "geometry_128_span_fail")
    c.quick(1, D(0), sub=True)
    c.move(D(0), A(1))
    c.raw("2c780004"); c.call_os(-534)
    c.tst(D(0))
    B(7, "geometry_128_span_fail")
    c.move(I(1), D(0))
    c.raw("4e75")
    L("geometry_128_span_fail")
    c.move(I(0), D(0))
    c.raw("4e75")

    out = c.out()
    assert out[:len(previous)] == previous
    assert c.labels["frame_geometry_128_entry"] == len(previous)
    assert c.labels["geometry_128_check_span"] > c.labels["geometry_128_refuse"]
    assert not len(out) & 1 and len(out) < 32766
    return out, c.labels, dict(
        native_bytes=len(out),
        native_sha256=sha256(out).hexdigest(),
        source_p5f_sha256=P5F_SHA256,
        id_count=COUNT,
        depth_indexed=(1, 8),
        image_fields="width,height,depth,stride,pixel_len,mask_len,flags,reserved",
        span_checks="overflow+directory+TypeOfMem endpoints",
        missing="full AGBO directory/padding bits, render, B8, AP20, B/C/D",
    )


if __name__ == "__main__":
    print("G5_P5G_128_AGBO_GEOMETRY_NATIVE_SOURCE_ONLY", emit()[2], flush=True)
