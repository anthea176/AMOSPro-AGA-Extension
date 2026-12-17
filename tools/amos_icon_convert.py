#!/usr/bin/env python3
"""Convert classic standalone AMOS AmIc icon banks to AGAPIC / AGAPAL.

No dependencies beyond Python and the repository's m16_agapic codec.
All output is generated locally; no input assets are bundled.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import struct

from m16_agapic import (
    MAX_PIXELS, MAX_SIDE, make_abk, pack_image, parse_abk, unpack_image,
)

MAX_INPUT = 16 * 1024 * 1024
MAX_SLOTS = 4096
ICON_HEADER = struct.Struct(">HHHhh")
ABK_HEADER = struct.Struct(">4sHHI8s")
DATA_LENGTH_FLAG = 0x80000000


@dataclass(frozen=True)
class Icon:
    id: int
    width: int
    height: int
    depth: int
    hotspot_x: int
    hotspot_y: int
    planar: bytes

    @property
    def empty(self):
        return self.width == 0

    def pixels(self):
        """Decode plane-major data, most-significant pixel bit first."""
        stride = self.width // 8
        plane_size = stride * self.height
        result = bytearray(self.width * self.height)
        for plane in range(self.depth):
            for y in range(self.height):
                for byte_index in range(stride):
                    value = self.planar[plane * plane_size + y * stride + byte_index]
                    for bit in range(8):
                        if value & (128 >> bit):
                            result[y * self.width + byte_index * 8 + bit] |= 1 << plane
        return bytes(result)


@dataclass(frozen=True)
class IconBank:
    icons: tuple[Icon, ...]
    palette: tuple[int, ...]

    def get(self, icon_id):
        if not 1 <= icon_id <= len(self.icons):
            raise ValueError(f"icon ID {icon_id} outside bank")
        return self.icons[icon_id - 1]


def parse_icons(raw):
    """Strict standalone AmIc parser; preserve holes and original IDs."""
    if len(raw) < 70 or len(raw) > MAX_INPUT or raw[:4] != b"AmIc":
        raise ValueError("not a supported standalone AmIc icon bank")
    count = struct.unpack_from(">H", raw, 4)[0]
    if not 1 <= count <= MAX_SLOTS:
        raise ValueError("icon count out of range")
    end = len(raw) - 64
    pos = 6
    icons = []
    for icon_id in range(1, count + 1):
        if pos + ICON_HEADER.size > end:
            raise ValueError(f"truncated header: icon {icon_id}")
        words, h, depth, hx, hy = ICON_HEADER.unpack_from(raw, pos)
        pos += ICON_HEADER.size
        w = words * 16
        if not (w or h or depth):
            if hx or hy:
                raise ValueError(f"nonzero hotspot on empty icon {icon_id}")
        elif not (1 <= w <= MAX_SIDE and 1 <= h <= MAX_SIDE
                  and 1 <= depth <= 5 and w * h <= MAX_PIXELS):
            raise ValueError(f"unsupported geometry: icon {icon_id}")
        size = words * 2 * h * depth
        if pos + size > end:
            raise ValueError(f"truncated planes: icon {icon_id}")
        icons.append(Icon(icon_id, w, h, depth, hx, hy, raw[pos:pos + size]))
        pos += size
    if pos != end:
        raise ValueError("unexpected data before 32-colour palette")
    palette = struct.unpack_from(">32H", raw, end)
    if any(v > 0xFFF for v in palette):
        raise ValueError("palette is not RGB12")
    return IconBank(tuple(icons), palette)


def _depth(source, target):
    value = source if target is None else target
    if not 1 <= value <= 8 or value < source:
        raise ValueError("target depth must preserve source planes (1..8)")
    return value


def _native_data_envelope(binary):
    """Match AMOS Save: length bit 31 marks a permanent DATA bank.

    The legacy host AGAPIC codec expects the unflagged envelope, so perform
    its strict verification on that form before setting the on-disk marker.
    The native Load path otherwise creates a WORK bank (observed flags 0).
    """
    magic, bank, flags, length, name = ABK_HEADER.unpack_from(binary)
    if magic != b"AmBk" or flags not in (1, 3) or length != len(binary) - 12:
        raise ValueError("invalid unflagged DATA envelope")
    return ABK_HEADER.pack(magic, bank, flags, length | DATA_LENGTH_FLAG, name) + binary[20:]


def _picture(w, h, depth, pixels, bank_number, transparent=None):
    if transparent is not None and not 0 <= transparent < (1 << depth):
        raise ValueError("transparent index outside target depth")
    mask = None if transparent is None else bytes(p != transparent for p in pixels)
    binary = make_abk(bank_number, pack_image(w, h, depth, pixels, mask))
    # Decode the serialized bank, not the pre-serialization buffer.
    _, _, image = parse_abk(binary)
    if (image.width, image.height, image.depth) != (w, h, depth):
        raise ValueError("serialized image geometry mismatch")
    if unpack_image(image) != (pixels, mask):
        raise ValueError("serialized pixel/mask roundtrip mismatch")
    return _native_data_envelope(binary)


def convert_image(bank, icon_id, bank_number, depth=None, transparent=None):
    icon = bank.get(icon_id)
    if icon.empty:
        raise ValueError("cannot export an empty image")
    return _picture(icon.width, icon.height, _depth(icon.depth, depth),
                    icon.pixels(), bank_number, transparent)


def convert_atlas(bank, first, last, cell_w, cell_h, bank_number, depth=None,
                  allow_empty=False):
    """One horizontal row of fixed cells, indexed by original ID minus first.

    Only zero-valued padding may be cropped. Empty slots are explicit opt-in.
    The atlas is opaque, including zero, so a cell can erase old text pixels.
    """
    if not 1 <= first <= last <= len(bank.icons):
        raise ValueError("invalid atlas ID range")
    w = (last - first + 1) * cell_w
    if not (1 <= cell_w <= MAX_SIDE and 1 <= cell_h <= MAX_SIDE
            and 1 <= w <= MAX_SIDE and w * cell_h <= MAX_PIXELS):
        raise ValueError("atlas geometry exceeds codec limits")
    icons = bank.icons[first - 1:last]
    used_depth = max((i.depth for i in icons), default=0) or 1
    target_depth = _depth(used_depth, depth)
    pixels = bytearray(w * cell_h)
    for index, icon in enumerate(icons):
        if icon.empty:
            if not allow_empty:
                raise ValueError(f"empty slot {icon.id}; use --allow-empty")
            continue
        if icon.hotspot_x or icon.hotspot_y:
            raise ValueError(f"nonzero hotspot on atlas icon {icon.id}")
        src = icon.pixels()
        for y in range(icon.height):
            for x in range(icon.width):
                p = src[y * icon.width + x]
                if x < cell_w and y < cell_h:
                    pixels[y * w + index * cell_w + x] = p
                elif p:
                    raise ValueError(f"nonzero pixel outside cell: icon {icon.id}")
    return _picture(w, cell_h, target_depth, bytes(pixels), bank_number)


def convert_palette(bank, bank_number, count=32):
    """One AGAPAL v1 slot, RGB12 expanded exactly by nibble replication."""
    if not 5 <= bank_number <= 65535 or not 1 <= count <= 32:
        raise ValueError("invalid bank number or palette count")
    rgb = bytes(((v >> shift) & 15) * 17
                for v in bank.palette[:count] for shift in (8, 4, 0))
    payload = (struct.pack(">6sHHHI", b"AGAPAL", 1, 1, 0, 0)
               + struct.pack(">IHH", 24, count, 0) + rgb.ljust(768, b"\0"))
    return _native_data_envelope(
        ABK_HEADER.pack(b"AmBk", bank_number, 1, len(payload) + 8, b"AGAPAL  ") + payload
    )


def metadata(bank):
    return {"count": len(bank.icons), "palette_rgb12": list(bank.palette),
            "icons": [{"id": i.id, "width": i.width, "height": i.height,
                       "depth": i.depth, "hotspot": [i.hotspot_x, i.hotspot_y],
                       "empty": i.empty} for i in bank.icons]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("inspect")
    image = sub.add_parser("image")
    image.add_argument("id", type=int)
    image.add_argument("--depth", type=int)
    image.add_argument("--transparent", type=int)
    atlas = sub.add_parser("atlas")
    for arg in ("first", "last", "cell_width", "cell_height"):
        atlas.add_argument(arg, type=int)
    atlas.add_argument("--depth", type=int)
    atlas.add_argument("--allow-empty", action="store_true")
    palette = sub.add_parser("palette")
    palette.add_argument("--count", type=int, default=32)
    for p in (image, atlas, palette):
        p.add_argument("output", type=Path)
        p.add_argument("--bank", type=int, required=True)
    args = parser.parse_args()
    try:
        if args.input.stat().st_size > MAX_INPUT:
            raise ValueError("input exceeds 16 MiB limit")
        bank = parse_icons(args.input.read_bytes())
        if args.command == "inspect":
            print(json.dumps(metadata(bank), indent=2))
            return
        if args.command == "image":
            binary = convert_image(bank, args.id, args.bank, args.depth, args.transparent)
        elif args.command == "atlas":
            binary = convert_atlas(bank, args.first, args.last, args.cell_width,
                                   args.cell_height, args.bank, args.depth, args.allow_empty)
        else:
            binary = convert_palette(bank, args.bank, args.count)
        # Exclusive create: never overwrite the input or an existing resource.
        with args.output.open("xb") as f:
            f.write(binary)
        print(f"{args.output}: {len(binary)} bytes, AMOS bank {args.bank}")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
