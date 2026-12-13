#!/usr/bin/env python3
"""Build original Signal AGA HWARF hero sprites into native AGBO v1 Amiga banks.

Input: 5x5 PNG walk and hammer/slam sheets supplied by the demo author.
Output: 2 AGBO banks (35/36), one palette-only ILBM, one offset manifest.
MC68020 runtime uses Aga Bob Bank/Blit; this is only an offline asset builder.
Requires Pillow + numpy; it does not touch the AGA native extension or Lib.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image

SCALE = 0.4
COLS = ROWS = 5
HDR = struct.Struct(">4s4H5I")
ENTRY = struct.Struct(">6H4I2h2I")
ABK = struct.Struct(">4sHHI8s")
ART_COLORS = 247
SCENE_COLORS = [(0, 0, 0), (12, 24, 48), (22, 56, 90),
                (42, 132, 175), (110, 211, 240), (255, 176, 55),
                (240, 246, 255), (255, 255, 255)]
EXPECTED_SHA = {
    "WALK": "30bb1823e502cf8744e39a3a263bb173911d93eef462b41982445a62c3051c24",
    "SLAM": "11df8a9e94a23f6ca77fd3df604b93d1db12bce34e4c53eaa29a4b554501ae58",
}


def read_frames(path: Path, ax: int, ay: int, green: bool) -> list[dict]:
    im = Image.open(path).convert("RGBA")
    raw = np.asarray(im).copy()
    if green:
        background = raw[0, 0, :3].copy()
        raw[np.all(raw[:, :, :3] == background, axis=2), 3] = 0
    im = Image.fromarray(raw, "RGBA")
    result = []
    for i in range(COLS * ROWS):
        x, y = i % COLS, i // COLS
        box = (round(x * im.width / COLS), round(y * im.height / ROWS),
               round((x + 1) * im.width / COLS),
               round((y + 1) * im.height / ROWS))
        cell = im.crop(box)
        alpha = cell.getchannel("A").point(lambda a: 255 if a >= 48 else 0)
        bounds = alpha.getbbox()
        if bounds is None:
            raise ValueError(f"{path} frame {i+1} is empty")
        frame = cell.crop(bounds)
        w, h = frame.size
        frame = frame.resize((max(1, round(w*SCALE)), max(1, round(h*SCALE))),
                             Image.Resampling.NEAREST)
        result.append(dict(rgba=frame,
                           dx=round((bounds[0]-ax)*SCALE),
                           dy=round((bounds[1]-ay)*SCALE)))
    return result


def pack_planes(colors: np.ndarray, visible: np.ndarray):
    height, width = colors.shape
    stride = 2 * ((width + 15) // 16)
    plane_size = stride * height
    planes = bytearray(plane_size * 8)
    mask = bytearray(plane_size)
    for y in range(height):
        for x in range(width):
            col = int(colors[y, x])
            off = y*stride + x//8
            bit = 128 >> (x & 7)
            if visible[y, x]:
                mask[off] |= bit
            for p in range(8):
                if col & (1 << p):
                    planes[p*plane_size + off] |= bit
    return bytes(planes), bytes(mask), stride


def pack_bank(bank: int, entries: list[dict]) -> bytes:
    data_start = HDR.size + len(entries)*ENTRY.size
    result = bytearray(data_start)
    cursor = data_start
    for i, frame in enumerate(entries):
        colors = frame["colors"]
        visible = frame["visible"]
        height, width = colors.shape
        planes, mask, stride = pack_planes(colors, visible)
        ENTRY.pack_into(result, HDR.size+i*ENTRY.size,
                        i+1, width, height, 8, stride, 1,
                        cursor, len(planes), cursor+len(planes), len(mask),
                        0, 0, 0, 0)
        result.extend(planes)
        result.extend(mask)
        cursor += len(planes)+len(mask)
    HDR.pack_into(result, 0, b"AGBO", 1, 0, len(entries), ENTRY.size,
                  HDR.size, data_start, cursor, 1, 0)
    assert len(result) == cursor
    return ABK.pack(b"AmBk", bank, 1, len(result)+8, b"AGABOBS ") + result


def palette_iff(palette: list[tuple[int, int, int]]) -> bytes:
    bmhd = struct.pack(">HHhhBBBBHBBhh",320,256,0,0,8,0,0,0,0,1,1,320,256)
    def chunk(tag, data):
        return tag + struct.pack(">I",len(data)) + data + (
            b"\0" if len(data) % 2 else b"")
    form = b"ILBM" + chunk(b"BMHD", bmhd)
    form += chunk(b"CMAP", bytes(c for color in palette for c in color))
    return b"FORM" + struct.pack(">I",len(form)) + form


def build(walk: Path, slam: Path, output: Path, check_inputs: bool = True):
    sources = {"WALK": walk, "SLAM": slam}
    if check_inputs:
        for name, path in sources.items():
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            if sha != EXPECTED_SHA[name]:
                raise ValueError(f"{name} source PNG differs; offsets need review")
    sheets = {
        "WALK": read_frames(walk,128,198,True),
        "SLAM": read_frames(slam,216,365,False),
    }
    # Quantize both sources together, with index 0 exclusively transparent.
    mosaic = Image.new("RGB",(1024,1024),(0,0,0))
    xx = yy = max_h = 0
    for label in ("WALK","SLAM"):
        for frame in sheets[label]:
            rgba = np.asarray(frame["rgba"])
            visible = rgba[:,:,3] >= 48
            pixels = np.zeros_like(rgba[:,:,:3])
            pixels[visible] = rgba[:,:,:3][visible]
            image = Image.fromarray(pixels,"RGB")
            if xx+image.width>1024:
                xx=0
                yy+=max_h
                max_h=0
            if yy+image.height>1024:
                raise ValueError("Too many sample pixels")
            mosaic.paste(image,(xx,yy))
            xx+=image.width
            max_h=max(max_h,image.height)
    master = mosaic.quantize(colors=ART_COLORS,method=Image.Quantize.MEDIANCUT,
                             dither=Image.Dither.NONE)
    raw_palette = master.getpalette()
    palette = [(0,0,0)] + [tuple(raw_palette[3*i:3*i+3])
                            for i in range(ART_COLORS)] + SCENE_COLORS
    assert len(palette)==256
    output.mkdir(parents=True,exist_ok=True)
    manifest = {}
    for label, bank in (("WALK",35),("SLAM",36)):
        locations = []
        for frame in sheets[label]:
            rgba = np.asarray(frame["rgba"])
            visible = rgba[:,:,3]>=48
            indexed = np.asarray(frame["rgba"].convert("RGB").quantize(
                palette=master,dither=Image.Dither.NONE),dtype=np.uint8)
            frame["colors"] = np.where(visible,indexed+1,0).astype(np.uint8)
            frame["visible"] = visible
            locations.append({"dx":frame["dx"],"dy":frame["dy"],
                              "w":indexed.shape[1],"h":indexed.shape[0]})
        data = pack_bank(bank,sheets[label])
        (output/f"HWARF_{label}.ABK").write_bytes(data)
        manifest[label] = {"bank":bank,"frames":locations,
                           "bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
    iff=palette_iff(palette)
    (output/"HWARF_HERO_PALETTE.IFF").write_bytes(iff)
    manifest["PALETTE"]={"bytes":len(iff),"sha256":hashlib.sha256(iff).hexdigest()}
    (output/"HWARF_HERO_FRAMES.json").write_text(json.dumps(manifest,indent=2)+"\n")
    for label in ("WALK","SLAM"):
        for key in ("dx","dy"):
            print(label,key,",".join(str(f[key]) for f in manifest[label]["frames"]))
    return manifest


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--walk",type=Path,required=True)
    parser.add_argument("--slam",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(build(args.walk,args.slam,args.out),indent=2))
