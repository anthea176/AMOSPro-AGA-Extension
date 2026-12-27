#!/usr/bin/env python3
"""Conservative two-page geometry oracle for the DPF2C ASC, not an Amiga emulator."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASC = ROOT / 'tests/proto/hwarf_dpf2c/HWARF_DPF2C_TEST.asc'
s = ASC.read_text(encoding='ascii')
for fragment in (
    'For _PASS=1 To 4',
    'If _PASS=2 or _PASS=3',
    '_X=8+(_I mod 100)',
    '_OLDX=8+((_I-2) mod 100)',
    '_CX=_OLDX-(_OLDX mod 16)',
    'Aga Blit Clear(_CX,12,160,131)',
    'Aga Blit Quad(_X,12,_X+130,40,_X+115,142,_X+8,112,12)',
    'Aga Blit Clear(0,0,320,200)',
    '_OFFSET=200',
):
    assert fragment in s, fragment

# Every potentially touched pixel, including endpoints, represented by
# its conservative bounding rectangle. A row is a 320-bit integer.
def rect(x, y, w, h):
    assert 0 <= x < x+w <= 320 and 0 <= y < y+h <= 256
    return ((1 << w)-1) << x, range(y, y+h)


def fill(page, x, y, w, h, visible):
    mask, rows = rect(x, y, w, h)
    for row in rows:
        page[row] = (page[row] | mask) if visible else (page[row] & ~mask)


# Both possible starting back-page indices; wrap 99 -> 0 occurs twice.
# Every pass starts with both quad regions cleared but text preserved.
frames = 0
for start in (0, 1):
    for p in range(1, 5):
        a = [[0]*256 for _ in range(2)]
        b = [[0]*256 for _ in range(2)]
        for pages in (a, b):
            for page in pages:
                fill(page, 0, 228, 320, 8, True)
        for i in range(1, 201):
            page = (start+i-1) % 2
            x = 8+i % 100
            oldx = 8+(i-2) % 100 if i > 2 else x
            cx = oldx-oldx % 16
            assert cx <= oldx and oldx+130 < cx+160
            assert 142 < 12+131 and 12+131 <= 200 < 228
            fill(a[page], 0, 0, 320, 200, False)
            fill(b[page], cx, 12, 160, 131, False)
            for pages in (a, b):
                fill(pages[page], x, 12, 131, 131, True)
            assert a == b, (start, p, i)
            frames += 1
print(f'DPF2C_GEOMETRY_PASS {frames} frames, both page parities, conservative bounds')
