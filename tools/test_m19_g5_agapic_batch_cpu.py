#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P2 public Batch CPU qualification on the actual candidate AP20 image.

The MC68020 executes the public Batch stub, its descriptor preflight, and
the private copied AGAPIC v1/v2 painter.  Only AMOS/Exec/graphics services
are modeled.  A separate pixel oracle checks all physical plane bytes,
including padding, and the shared fixture checks ABI, FRONT and canaries.

Batch is deliberately not a whole-command transaction: all descriptors
are checked before drawing, but a later source-image error returns zero
after preserving the earlier writes in the inactive BACK.  Both behaviors
are tested separately.  No library or historical fixture is written.
"""
from __future__ import annotations

from dataclasses import dataclass
from struct import pack, unpack_from

from audit_ap20 import walk_tokens
from compiler_relocation import RBSR, unpack_ap20
from m19_g5_agapic_test_support import (
    DB, MODE, PublicMachine, encode_image,
)


@dataclass(frozen=True)
class Picture:
    width: int
    height: int
    depth: int
    pixels: bytes
    mask: bytes | None
    payload: bytes


def picture(width, height, depth, *, version=1, masked=True):
    """Independent indexed data; no legacy host MAX_SIDE is overridden."""
    pixels = bytes((x * 3 + y * 5 + (x // 7)) & ((1 << depth) - 1)
                   for y in range(height) for x in range(width))
    mask = (bytes(int((2 * x + y) % 5 != 0)
                  for y in range(height) for x in range(width))
            if masked else None)
    payload = encode_image(width, height, depth, pixels, mask,
                           version=version, mode_id=MODE)
    return Picture(width, height, depth, pixels, mask, payload)


def descriptor(records):
    """BOB1 record order on disk: Y, X, Bank, ImageID, Kind, Mode."""
    return (pack(">IHHII", 0x424F4231, 1, 20, len(records), 0)
            + b"".join(pack(">iiIIHH", y, x, bank, ident, kind, mode)
                       for x, y, bank, ident, kind, mode in records))


def oracle(before, records, images, *, width, height, stride):
    """Apply indexed pixels directly to independently copied planar bytes."""
    out = [bytearray(plane) for plane in before]
    for x, y, bank, ident, kind, mode in records:
        assert ident == 0 and kind == 1 and mode in (0, 1)
        image = images[bank]
        assert len(out) == image.depth
        for sy in range(max(0, -y), min(image.height, height - y)):
            for sx in range(max(0, -x), min(image.width, width - x)):
                source = sy * image.width + sx
                if mode and not image.mask[source]:
                    continue
                colour = image.pixels[source]
                dx, dy = x + sx, y + sy
                offset, bit = dy * stride + dx // 8, 0x80 >> (dx & 7)
                for plane, data in enumerate(out):
                    if colour & (1 << plane):
                        data[offset] |= bit
                    else:
                        data[offset] &= 255 ^ bit
    return tuple(bytes(plane) for plane in out)


def _snap_banks(machine):
    return {n: (p, bytes(machine.mem.r_block(p - 24, 24)),
                machine.bank_bytes(n))
            for n, p in machine.banks.items()}


def _unchanged_banks(machine, before):
    assert _snap_banks(machine) == before, "Batch changed a source/descriptor bank"


def _call(machine, count, bank=20):
    return machine.call("aga bob batch", count, (bank,))


def _positive(image, layout, images, records, *, width, height, depth,
              rows=None, flags=1, pending=0, safe_ready=True,
              require_write=True, repeat=False):
    stride = 2 * ((width + 15) // 16) + 8
    m = PublicMachine(image, layout=layout, width=width, height=height,
                      depth=depth, stride=stride, rows=rows,
                      pending=pending, safe_ready=safe_ready)
    try:
        for n, source in images.items():
            m.bank(n, source.payload, flags=flags)
        m.bank(20, descriptor(records), name=b"BOB1    ", flags=flags)
        front = m.page(front=True)
        banks = _snap_banks(m)
        count = 0
        for _ in range(2 if repeat else 1):
            before = m.page()
            expected = oracle(before, records, images, width=width,
                              height=height, stride=stride)
            assert _call(m, len(records)) == 1, (
                "valid AGAPIC Batch refused", layout, width, height, depth)
            assert m.page() == expected, "Batch planar pixels or padding differ"
            if require_write and not count:
                assert expected != before, "positive case wrote no pixels"
            assert m.page(front=True) == front, "Batch touched FRONT"
            _unchanged_banks(m, banks)
            m.guard_ok()
            count += 1
        if pending and safe_ready:
            assert m.mem.r32(DB + 20) == (pending & ~1)
        return count
    finally:
        m.close()


def _descriptor_refusals(image, layout):
    good = (1, 2, 10, 0, 1, 1)
    bad_records = [
        ((32768, 0, 10, 0, 1, 1),),
        ((-32769, 0, 10, 0, 1, 1),),
        ((0, 32768, 10, 0, 1, 1),),
        ((0, -32769, 10, 0, 1, 1),),
        ((0, 0, 4, 0, 1, 1),),
        ((0, 0, 65536, 0, 1, 1),),
        ((0, 0, 10, 1, 1, 1),),
        ((0, 0, 10, 0, 3, 1),),
        ((0, 0, 10, 0, 1, 2),),
        ((0, 0, 10, 0, 2, 1),),
        ((0, 0, 10, 4097, 2, 1),),
    ]
    # Invalid final descriptor must prevent the otherwise valid first write.
    cases = [("record", [good, *records], 2, None, 20)
             for records in bad_records]
    cases += [
        ("count zero", [good], 0, None, 20),
        ("count negative", [good], -1, None, 20),
        ("count 257", [good], 257, None, 20),
        ("bank absent", [good], 1, None, 21),
        ("bank below DATA range", [good], 1, None, 4),
        ("bank above range", [good], 1, None, 65536),
        ("signature", [good], 1, (0, b"BAD!"), 20),
        ("version", [good], 1, (4, pack(">H", 2)), 20),
        ("stride", [good], 1, (6, pack(">H", 18)), 20),
        ("count header", [good], 1, (8, pack(">I", 2)), 20),
        ("reserved header", [good], 1, (12, pack(">I", 1)), 20),
        ("envelope size", [good], 1, (-20, pack(">I", 51)), 20),
        ("envelope number LONG", [good], 1, (-16, pack(">I", 65556)), 20),
        ("envelope flags", [good], 1, (-12, pack(">H", 4)), 20),
    ]
    source = picture(9, 5, 4)
    for label, records, count, mutation, bank in cases:
        m = PublicMachine(image, layout=layout, width=37, height=13, depth=4)
        try:
            m.bank(10, source.payload)
            p = m.bank(20, descriptor(records), name=b"BOB1    ")
            if mutation:
                offset, data = mutation
                m.mem.w_block(p + offset, data)
            before, front = m.page(), m.page(front=True)
            # A deliberately malformed envelope is compared as raw bytes;
            # bank_bytes must not use that invalid claimed allocation size.
            raw = bytes(m.mem.r_block(p - 24, len(descriptor(records)) + 24))
            assert _call(m, count, bank) == 0, (layout, label)
            assert m.page() == before and m.page(front=True) == front, label
            assert bytes(m.mem.r_block(p - 24, len(raw))) == raw, label
            assert m.bank_bytes(10) == source.payload, label
            m.guard_ok()
        finally:
            m.close()
    return len(cases)


def _source_refusals(image, layout):
    source = picture(17, 7, 4, version=2)
    cases = [
        ("bad magic", source.payload, (0, b"BADPIC"), MODE),
        ("truncated source span", source.payload[:-1], None, MODE),
        ("trailing source span", source.payload + b"X", None, MODE),
        ("width zero", source.payload, (12, pack(">H", 0)), MODE),
        ("height zero", source.payload, (14, pack(">H", 0)), MODE),
        ("valid axes exceed area", source.payload,
         (12, pack(">HH", 2049, 2049)), MODE),
        ("invalid codec", source.payload, (10, pack(">H", 2)), MODE),
        ("incomplete palette", source.payload, (36, pack(">H", 0)), MODE),
        ("mode mismatch", source.payload, None, MODE ^ 0x8000),
        ("invalid displayed mode", source.payload, None, 0xFFFFFFFF),
        ("depth mismatch", picture(17, 7, 1).payload, None, MODE),
        ("mask required", picture(17, 7, 4, masked=False).payload, None, MODE),
    ]
    table = unpack_from(">I", source.payload, 20)[0]
    cases.append(("row offset before stream", source.payload,
                  (table, pack(">I", 0)), MODE))
    for label, payload, mutation, mode in cases:
        m = PublicMachine(image, layout=layout, width=37, height=13, depth=4,
                          mode_id=mode, pending=1, safe_ready=True)
        try:
            if mutation:
                payload = bytearray(payload)
                offset, data = mutation
                payload[offset:offset + len(data)] = data
                payload = bytes(payload)
            m.bank(10, payload)
            m.bank(20, descriptor([(2, 1, 10, 0, 1, 1)]), name=b"BOB1    ")
            banks = _snap_banks(m)
            before, front = m.page(), m.page(front=True)
            assert _call(m, 1) == 0, (layout, label)
            assert m.page() == before and m.page(front=True) == front, label
            assert m.mem.r32(DB + 20) == 1, "invalid source consumed Safe"
            _unchanged_banks(m, banks)
            m.guard_ok()
        finally:
            m.close()
    return len(cases)


def _late_source_and_safe(image, layout):
    source = picture(19, 7, 4, version=2)
    first = (2, 1, 10, 0, 1, 1)
    count = 0
    for bad in ("absent", "malformed"):
        records = [first, (3, 2, 11, 0, 1, 0)]
        m = PublicMachine(image, layout=layout, width=37, height=13, depth=4)
        try:
            m.bank(10, source.payload)
            if bad == "malformed":
                malformed = bytearray(source.payload)
                malformed[:6] = b"BADPIC"
                m.bank(11, bytes(malformed))
            m.bank(20, descriptor(records), name=b"BOB1    ")
            banks = _snap_banks(m)
            before, front = m.page(), m.page(front=True)
            expected = oracle(before, [first], {10: source}, width=37,
                              height=13, stride=m.stride)
            assert _call(m, 2) == 0, (layout, bad)
            assert expected != before, "late error case failed to render first entry"
            assert m.page() == expected, "late source failure lost earlier BACK writes"
            assert m.page(front=True) == front
            _unchanged_banks(m, banks)
            m.guard_ok()
            count += 1
        finally:
            m.close()
    m = PublicMachine(image, layout=layout, width=37, height=13, depth=4,
                      pending=1, safe_ready=False)
    try:
        m.bank(10, source.payload)
        m.bank(20, descriptor([first]), name=b"BOB1    ")
        banks = _snap_banks(m)
        before, front = m.page(), m.page(front=True)
        assert _call(m, 1) == 0
        assert m.page() == before and m.page(front=True) == front
        assert m.mem.r32(DB + 20) == 1
        _unchanged_banks(m, banks)
        m.guard_ok()
        count += 1
    finally:
        m.close()
    return count


def run(image: bytes, info=None):
    """Qualify both modeled public placements; return the exact case count."""
    tokens, groups, _ = unpack_ap20(image)
    row = next(r for r in walk_tokens(tokens) if r["name"] == "aga bob batch")
    assert row["signature"] == "00,0"
    assert row["function"] == 206
    stub = groups[row["function"]]
    assert stub[:6] == RBSR + pack(">HH", 248, 0), "Batch no longer routes to Bob 248"
    assert stub[6:8] == b"\x4e\x75"
    counts = {}
    for layout in ("runtime", "direct"):
        total = 0
        for depth in (1, 4, 8):
            for version in (1, 2):
                opposite = 3 - version
                wide = picture(4097, 5, depth, version=version)
                small = picture(17, 3, depth, version=opposite)
                records = [(8, 2, 10, 0, 1, 1), (4096, 8, 11, 0, 1, 0),
                           (-5, -1, 10, 0, 1, 0)]
                total += _positive(image, layout, {10: wide, 11: small}, records,
                                   width=4113, height=13, depth=depth, rows=16)
                tall = picture(7, 4097, depth, version=version)
                small = picture(9, 17, depth, version=opposite)
                records = [(3, 8, 10, 0, 1, 1), (12, 4096, 11, 0, 1, 0),
                           (-2, -3, 10, 0, 1, 0)]
                total += _positive(image, layout, {10: tall, 11: small}, records,
                                   width=25, height=4113, depth=depth, rows=4116)
        # Last representable source axis, with actual clipped edge pixels.
        for width, height, x, y in ((65535, 1, -32750, 1),
                                    (1, 65535, 1, -32750)):
            for version in (1, 2):
                source = picture(width, height, 1, version=version)
                total += _positive(image, layout, {10: source},
                                   [(x, y, 10, 0, 1, 0)],
                                   width=25, height=23, depth=1)
        # Loaded banks with FLAGS=0, Safe message and repeat semantics.
        source = picture(19, 7, 4, version=2)
        total += _positive(image, layout, {10: source}, [(1, 2, 10, 0, 1, 1)],
                           width=37, height=13, depth=4, flags=0,
                           pending=3, repeat=True)
        # A completely clipped valid image succeeds without touching pixels.
        total += _positive(image, layout, {10: source},
                           [(-32768, -32768, 10, 0, 1, 0)],
                           width=37, height=13, depth=4, require_write=False)
        # The preserved capacity256 remains usable; each entry takes its
        # normal native source validation path and Z order is observable.
        # Force pen1, so the positive capacity test cannot be a zero-pixel no-op.
        tiny = Picture(1, 1, 1, b"\x01", None,
                       encode_image(1, 1, 1, b"\x01", version=1))
        total += _positive(image, layout, {10: tiny},
                           [(i % 17, i // 17, 10, 0, 1, 0) for i in range(256)],
                           width=17, height=17, depth=1)
        total += _descriptor_refusals(image, layout)
        total += _source_refusals(image, layout)
        total += _late_source_and_safe(image, layout)
        counts[layout] = total
        print("G5_AGAPIC_BATCH_LAYOUT_PASS", layout, total, flush=True)
    assert counts["runtime"] == counts["direct"]
    total = sum(counts.values())
    print("G5_AGAPIC_BATCH_CPU_PASS", total, counts,
          "MC68020; AMOS/OS MODELED; RAM ONLY; B/C/D NOT RUN", flush=True)
    return total
