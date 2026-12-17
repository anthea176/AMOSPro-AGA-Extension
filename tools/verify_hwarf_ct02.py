#!/usr/bin/env python3
"""Compare CT02 captured AGAPIC v1 pixels with locally supplied source banks.

Never uploads or distributes graphics. Run after real AMOS Runtime/Compiler.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
import tempfile

from m16_agapic import make_abk, pack_image, parse_abk, unpack_image


def read_picture(path, geometry):
    raw = path.read_bytes()
    # Native AMOS Save may set bit 31 of the on-disk length field.
    # Mask ONLY that flag; the codec still checks all sizes and metadata.
    if len(raw) >= 20 and raw[:4] == b"AmBk":
        length = struct.unpack_from(">I", raw, 8)[0]
        if length & 0x80000000:
            raw = raw[:8] + struct.pack(">I", length & 0x7FFFFFFF) + raw[12:]
    _, _, picture = parse_abk(raw)
    if (picture.width, picture.height, picture.depth) != geometry or picture.masked:
        raise ValueError(f"{path.name}: wrong capture geometry/depth/mask")
    return unpack_image(picture)[0]


def draw(dest, dw, dh, src, sw, sh, dx, dy):
    # Independent indexed-pixel oracle: source pen 0 is opaque.
    for y in range(sh):
        for x in range(sw):
            if 0 <= dx+x < dw and 0 <= dy+y < dh:
                dest[(dy+y)*dw+dx+x] = src[y*sw+x]


def expectations(logo, font):
    a = bytearray([15]) * (320*80)
    draw(a, 320, 80, logo, 224, 71, 53, 4)
    b = bytearray([1]) * (320*32)
    for i in range(50):
        glyph = b"".join(font[y*250+i*5:y*250+i*5+5] for y in range(8))
        draw(b, 320, 32, glyph, 5, 8, 35+i*5, 4)
    for i, x in ((0,-2),(1,318)):
        glyph = b"".join(font[y*250+i*5:y*250+i*5+5] for y in range(8))
        draw(b, 320, 32, glyph, 5, 8, x, 16)
    return bytes(a), bytes(b)


def compare(expected, actual, label, width):
    if len(actual) != len(expected):
        raise ValueError(f"{label}: different pixel count")
    for idx, (e, a) in enumerate(zip(expected, actual)):
        if e != a:
            y, x = divmod(idx, width)
            raise ValueError(f"{label}: mismatch x={x} y={y}, expected={e}, actual={a}")
    print(f"{label}: PIXEL PASS {len(expected)}")


def verify(source_dir, capture_dir, mode):
    logo = read_picture(source_dir / "HWARF_LOGO4.ABK", (224,71,4))
    font = read_picture(source_dir / "HWARF_FONT1.ABK", (250,8,1))
    exp_logo, exp_font = expectations(logo, font)
    for name, geometry, expected in (("LOGO", (320,80,4), exp_logo),
                                     ("FONT", (320,32,1), exp_font)):
        path = capture_dir / f"CT02_{name}_{mode}.ABK"
        actual = read_picture(path, geometry)
        compare(expected, actual, f"{mode} {name}", geometry[0])
    print(f"{mode}: TOTAL PIXEL PASS 35840 (no runtime/visual claim from this tool alone)")


def self_test():
    # Entirely synthetic, asymmetric data. Validate coordinates, clipping and pen 0.
    logo = bytes((x+3*y)%8 for y in range(71) for x in range(224))
    font = bytes((x+y)%2 for y in range(8) for x in range(250))
    a,b = expectations(logo,font)
    assert a[3*320+53] == 15 and a[4*320+52] == 15
    assert a[4*320+53] == 0 and a[74*320+276] == logo[-1]
    assert a[75*320+276] == 15
    assert b[4*320+34] == 1 and b[4*320+35] == font[0]
    assert b[4*320+284] == font[249] and b[4*320+285] == 1
    assert b[16*320] == font[2] and b[16*320+2] == font[4]
    assert b[16*320+317] == 1 and b[16*320+318] == font[5]
    assert b[16*320+319] == font[6]
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        for name,w,h,depth,pix in [
            ("HWARF_LOGO4.ABK",224,71,4,logo),("HWARF_FONT1.ABK",250,8,1,font),
            ("CT02_LOGO_R.ABK",320,80,4,a),("CT02_FONT_R.ABK",320,32,1,b),
        ]:
            raw = make_abk(23,pack_image(w,h,depth,pix))
            # Exercise native Save high-bit flag on a synthetic captured bank.
            if name.startswith("CT02"):
                length = struct.unpack_from(">I",raw,8)[0] | 0x80000000
                raw = raw[:8]+struct.pack(">I",length)+raw[12:]
            (folder/name).write_bytes(raw)
        verify(folder,folder,"R")
        try:
            compare(a,bytes([a[0]^1])+a[1:],"deliberate mismatch",320)
        except ValueError:
            pass
        else:
            raise AssertionError("corruption accepted")
    print("CT02 synthetic self-test PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    parser.add_argument("--capture-dir", type=Path)
    parser.add_argument("--mode", choices=["I","R","C"])
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.source_dir is None or args.capture_dir is None or args.mode is None:
        parser.error("provide --source-dir --capture-dir --mode or --self-test")
    try:
        verify(args.source_dir,args.capture_dir,args.mode)
    except (OSError,ValueError) as exc:
        parser.exit(1,f"FAIL: {exc}\n")


if __name__ == "__main__":
    main()
