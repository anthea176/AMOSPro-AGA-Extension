#!/usr/bin/env python3
"""G5 AGBO host-format boundaries. NOT native CPU, AMOS Runtime or Compiler.

Source contract: m19_p0a_multi_bob_abk.py, untouched. The test only builds
deterministic in-memory payloads and checks transactional rejection.
"""
from __future__ import annotations

from dataclasses import replace
from struct import pack_into

from m19_p0a_multi_bob_abk import (
    BobImage, ENTRY, HEADER, MAX_BANK_BYTES, MAX_IMAGE_ID, MAX_PIXELS,
    _build, empty_bank, parse_payload,
)

ONE = BobImage(1, 1, 1, 1, 2, b"\x00\x00")


def image(ident: int, width: int, height: int, depth: int,
          *, masked: bool = False) -> BobImage:
    stride = 2 * ((width + 15) // 16)
    plane_size = stride * height
    return BobImage(ident, width, height, depth, stride,
                    bytes(plane_size * depth),
                    bytes(plane_size) if masked else None)


def many(count: int = MAX_IMAGE_ID) -> bytes:
    assert 1 <= count <= MAX_IMAGE_ID
    return _build(tuple(replace(ONE, image_id=i)
                        for i in range(1, count+1)), 7)


def exact_max_bank_images() -> tuple[BobImage, ...]:
    # 3*4096*1024*8/8 + 4096*1023*8/8 + 2*1856 + 2*56
    # + (32 + 6*40) = 16,777,216 exactly.
    return (
        image(1, 4096, 1024, 8),
        image(2, 4096, 1024, 8),
        image(3, 4096, 1024, 8),
        image(4, 4096, 1023, 8),
        image(5, 1, 1856, 1),
        image(6, 1, 56, 1),
    )


def reject(action, label: str) -> None:
    try:
        action()
    except ValueError:
        return
    raise AssertionError(("should reject", label))


def change(raw: bytes, at: int, fmt: str, value: int) -> bytes:
    out = bytearray(raw)
    pack_into(fmt, out, at, value)
    return bytes(out)


def main() -> None:
    tests = 0

    assert len(empty_bank()) == HEADER.size == 32
    assert (ENTRY.size, MAX_IMAGE_ID, MAX_PIXELS, MAX_BANK_BYTES) == (
        40, 4096, 4194304, 16777216)
    tests += 2

    for count in (4095, 4096):
        raw = many(count)
        assert len(raw) == 32+42*count
        parsed = parse_payload(raw)
        assert len(parsed.images) == count
        assert parsed.images[0].image_id == 1
        assert parsed.images[-1].image_id == count
        assert parsed.generation == 7
        tests += 5

    full = many()
    assert len(full) == 172064
    assert parse_payload(full).image(4096).planes == b"\x00\x00"
    tests += 2

    reject(lambda: _build(tuple(replace(ONE, image_id=i)
                                for i in range(1, 4098)), 7),
           "4097 images")
    reject(lambda: _build((replace(ONE, image_id=0),), 7), "image ID 0")
    reject(lambda: _build((replace(ONE, image_id=4097),), 7),
           "image ID 4097")
    reject(lambda: parse_payload(change(full, 8, ">H", 4097)),
           "header count 4097")
    tests += 4

    last = HEADER.size+(4096-1)*ENTRY.size
    for at, fmt, value, label in (
        (last, ">H", 4095, "duplicate final image ID"),
        (last, ">H", 1, "unsorted final image ID"),
        (last+10, ">H", 2, "invalid last mask flags"),
        (last+12, ">I", HEADER.size, "overlap last plane"),
        (last+32, ">I", 1, "last reserved field"),
    ):
        reject(lambda at=at,fmt=fmt,value=value:
               parse_payload(change(full, at, fmt, value)), label)
        tests += 1
    reject(lambda: parse_payload(full[:-1]), "truncated last byte")
    reject(lambda: parse_payload(full+b"\0"), "trailing byte")
    reject(lambda: parse_payload(full[:-1]+b"\x01"),
           "nonzero final image padding")
    tests += 3

    small_mask = _build((image(1,17,2,8,masked=True),), 2)
    assert parse_payload(small_mask).image(1).mask is not None
    reject(lambda: parse_payload(small_mask[:-1]+b"\x01"),
           "nonzero final independent mask padding")
    tests += 2

    max_area = image(1, 4096, 1024, 1)
    assert max_area.width*max_area.height == MAX_PIXELS
    raw_area = _build((max_area,), 2)
    assert len(raw_area) == 32+40+524288
    assert parse_payload(raw_area).image(1).plane_bytes == 524288
    reject(lambda: _build((image(1,4096,1025,1),), 2),
           "source area > 4 Mi-pixels")
    tests += 4

    exact_images = exact_max_bank_images()
    exact = _build(exact_images, 23)
    assert len(exact) == MAX_BANK_BYTES
    parsed = parse_payload(exact)
    assert len(parsed.images) == 6 and parsed.generation == 23
    assert parsed.image(4).height == 1023
    assert parsed.image(6).height == 56
    tests += 4
    too_large = exact_images[:-1] + (image(6,1,57,1),)
    reject(lambda: _build(too_large,23), "16 MiB plus 2 bytes")
    assert len(exact) == MAX_BANK_BYTES
    reject(lambda: parse_payload(exact+b"\0\0"),
           "oversized payload after exact 16 MiB")
    tests += 3

    print("G5_AGBO_HOST_FORMAT_BOUNDS_PASS", tests,
          "assertion groups; 4096 images, last-entry corruption, mask padding,",
          "4Mi pixels, exact 16MiB acceptance and 16MiB+2 rejection;",
          "NO native CPU / WinUAE / Compiler", flush=True)


if __name__ == "__main__":
    main()
