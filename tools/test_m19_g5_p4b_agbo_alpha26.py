#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P4b AGBO: alpha.26 exact source/AP20 plus host geometry safety.

No new native code, no changed Lib, no WinUAE Runtime/Compiler execution.
--host exercises format/geometry/transaction invariants on all 1..8 planes.
--native reconstructs P2e from pinned MC68020 source, then compares *every*
byte of the alpha.26 named AP20 image to the sole canonical installed file.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from struct import pack_into

from compiler_relocation import repack_ap20, unpack_ap20
from m19_p0a_multi_bob_abk import (
    BobImage, ENTRY, HEADER, HOST_MAX_SIDE, MAX_BANK_BYTES, MAX_IMAGE_ID,
    MAX_PIXELS, MAX_SIDE, _build, _geometry, empty_bank, make_abk,
    pack_pixels, parse_abk, parse_payload, put_image,
)
from verify_g5_g6_alpha26_delivery import ALPHA26_SHA, LAST_GOOD_SHA, ROOT

SOURCE_SHA = "0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe"
OLD = b"0.15.0-alpha.25"
NEW = b"0.15.0-alpha.26"
MATRIX = (
    (1, 1), (15, 2), (16, 2), (17, 3), (255, 2),
    (4095, 2), (4096, 2), (4097, 2), (32767, 1), (1, 32767),
)


def reject(call, name: str) -> None:
    try:
        call()
    except ValueError:
        return
    raise AssertionError("Expected fail-closed AGBO refusal: " + name)


def host_matrix() -> None:
    assert (MAX_SIDE, HOST_MAX_SIDE) == (4096, 32767)
    assert (MAX_IMAGE_ID, MAX_PIXELS, MAX_BANK_BYTES) == (4096, 4194304, 16777216)
    cases = 0
    for depth in range(1, 9):
        for width, height in MATRIX:
            count = width * height
            max_colour = (1 << depth) - 1
            pixels = bytes(((pos * 17 + depth) ^ (pos >> 4)) & max_colour
                           for pos in range(count))
            visibility = bytes(0 if pos % 7 == 0 else 1 for pos in range(count))
            image = pack_pixels(depth, width, height, depth, pixels,
                                visibility=visibility)
            stride = 2 * ((width + 15) // 16)
            assert image.stride == stride and image.plane_bytes == stride * height
            payload = _build((image,), depth)
            bank = parse_payload(payload)
            loaded = bank.image(depth)
            assert loaded == image and bank.generation == depth
            for pos in {0, width - 1, count // 2, count - 1}:
                x, y = pos % width, pos // width
                assert loaded.colour(x, y) == pixels[pos], (depth, width, height, pos)
                assert loaded.visible(x, y) == bool(visibility[pos]), (depth, width, height, pos)
            number, flags, saved = parse_abk(make_abk(24, payload, chip_preferred=bool(depth & 1)))
            assert number == 24 and flags == (3 if depth & 1 else 1)
            assert saved.raw == payload and saved.images == (image,)
            assert parse_payload(payload).raw == payload
            cases += 1

    # Signed16 axes are a geometry limit, NOT an arbitrary 4096-pixel cap.
    for depth in range(1, 9):
        assert _geometry(32767, 1, depth) == (4096, 4096)
        assert _geometry(1, 32767, depth) == (2, 65534)
    for width, height, depth in ((0, 1, 1), (1, 0, 1),
                                  (32768, 1, 1), (1, 32768, 8),
                                  (32767, 129, 1), (4096, 1025, 1),
                                  (4097, 1024, 1), (1, 1, 0), (1, 1, 9)):
        reject(lambda w=width,h=height,d=depth: _geometry(w, h, d),
               f"invalid axes/area/depth {width}x{height}x{depth}")

    # Exactly 4 Mi-pixels are representable independently of bank memory.
    exact = BobImage(4096, 4096, 1024, 1, 512, bytes(512 * 1024))
    exact_raw = _build((exact,), 4)
    assert parse_payload(exact_raw).image(4096) == exact
    assert len(exact_raw) == HEADER.size + ENTRY.size + len(exact.planes)

    # Protected padding, directory and image-size checks: no partial mutation.
    source = pack_pixels(1, 17, 3, 3, bytes((i % 8) for i in range(51)),
                         visibility=bytes((i % 2) for i in range(51)))
    pristine = _build((source,), 7)
    assert source.stride == 4 and source.plane_bytes == 12
    corrupt = []
    bad_plane = bytearray(pristine)
    bad_plane[HEADER.size + ENTRY.size + 3] |= 1
    corrupt.append(("plane right-padding", bytes(bad_plane)))
    bad_mask = bytearray(pristine)
    bad_mask[HEADER.size + ENTRY.size + source.plane_bytes * source.depth + 3] |= 1
    corrupt.append(("mask right-padding", bytes(bad_mask)))
    bad_id = bytearray(pristine)
    pack_into(">H", bad_id, HEADER.size, 4097)
    corrupt.append(("image ID >4096", bytes(bad_id)))
    bad_length = bytearray(pristine)
    pack_into(">I", bad_length, 20, len(pristine) + 2)
    corrupt.append(("declared payload size", bytes(bad_length)))
    bad_offset = bytearray(pristine)
    pack_into(">I", bad_offset, HEADER.size + 12, HEADER.size + ENTRY.size + 2)
    corrupt.append(("non-canonical image offset", bytes(bad_offset)))
    for label, blob in corrupt:
        reject(lambda raw=blob: parse_payload(raw), label)
        assert parse_payload(pristine).image(1) == source

    # Generation exhaustion and invalid insertions must be atomic.
    exhausted = _build((source,), 0xffffffff)
    reject(lambda: put_image(exhausted, 2, 1, 1, 1, b"\x00"), "generation overflow")
    reject(lambda: put_image(pristine, 4097, 1, 1, 1, b"\x00"), "ID 4097")
    assert parse_payload(pristine).generation == 7
    print("G5_P4B_AGBO_ALPHA26_HOST_PASS",
          {"matrix":cases,"depths":list(range(1,9)),"mutations_rejected":len(corrupt),
           "signed16_axes":32767,"max_pixels":MAX_PIXELS,
           "max_payload_bytes":MAX_BANK_BYTES,"native_gate":"NOT RUN"},flush=True)


def native_source(vasm: Path) -> None:
    from m19_g5_aba_p2e_source_link import build_candidate
    from m19_g5_aba_p2d_full_layout_probe import source_native_probe
    from m19_g5_aba_p2d_geometry_overlay import overlay_g5_geometry
    from m19_g5_agbo_registry_full_source import P2D_BASE, BOB_GROUP
    from compiler_bridge_v2_probe import MAX_UNIT_BYTES

    current = (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    protected = (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert len(current) == 201184 and sha256(current).hexdigest() == ALPHA26_SHA
    assert len(protected) == 136708 and sha256(protected).hexdigest() == LAST_GOOD_SHA
    pristine, labels, _, oldsize = source_native_probe()
    wide, geom = overlay_g5_geometry(pristine, labels)
    assert oldsize == 53890 and len(wide) == 55858
    assert (geom["components"],geom["windows"],geom["changed_bytes"]) == (13,37,117)
    assert len(geom["items"]) == 13
    candidate,report = build_candidate(vasm)
    assert sha256(candidate).hexdigest() == SOURCE_SHA
    assert (report["bob_unit_bytes"],report["bob_remaining"],report["api_signatures"],
            report["native_g5_edits"],report["native_g4_edits"]) == (65310,224,120,117,16)
    tok,parts,title = unpack_ap20(candidate)
    assert title.count(OLD) == 2 and NEW not in title
    named = repack_ap20(candidate,tok,parts,title.replace(OLD,NEW))
    assert named == current, "FULL alpha.26 AP20 deviated from SOURCE rebuild"
    assert len(parts[BOB_GROUP]) == 65310
    assert MAX_UNIT_BYTES - len(parts[BOB_GROUP]) == 224
    changed = [i for i,(before,after) in enumerate(zip(pristine,wide))
               if before != after]
    assert len(changed) == 117 and all(
        parts[BOB_GROUP][P2D_BASE+i] == wide[i] for i in changed
    ), "Actual alpha.26 Bob248 lost generalized G5 windows"
    # The 257th AGBO bank refusal is source-emitted in the joined Bob group.
    begin,end = labels["registry_find_next"],labels["registry_find_broken"]
    assert parts[BOB_GROUP][P2D_BASE+begin:P2D_BASE+end] == wide[begin:end]
    assert (ROOT/"dist/AMOSPro_AGA.Lib").read_bytes() == current
    assert (ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes() == protected
    print("G5_P4B_AGBO_ALPHA26_NATIVE_SOURCE_PASS",
          {"canonical_sha256":ALPHA26_SHA,"source_p2e_sha256":SOURCE_SHA,
           "g5_components":13,"g5_windows":37,"g5_bytes":117,
           "g4_capture_bytes":16,"ap20_groups":len(parts),
           "bob_remaining":224,"no_lib_write":True,
           "native_cpu":"MC68020","WinUAE_and_Compiler":"NOT RUN"},flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--host",action="store_true")
    mode.add_argument("--native",action="store_true")
    parser.add_argument("--vasm",type=Path)
    args=parser.parse_args()
    if args.host:
        host_matrix()
    else:
        if args.vasm is None:
            parser.error("--native requires --vasm")
        native_source(args.vasm)
