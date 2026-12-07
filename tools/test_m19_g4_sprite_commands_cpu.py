#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 P10: advertised Sprite/Limit/Flip/Col entries on one linked image.

Reuse only the qualified native CPU/OS fixture. The expected pixels and
collisions below are calculated from original planar bank data, without
the native geometry helpers or the historical 320x256 raster oracle.
Runtime/direct are CPU placement models; AMOS B/C/D are not run.
"""
from __future__ import annotations

import gc
from dataclasses import dataclass

from test_m19_g4_sprite_public_api_cpu import G4Public, signed_word
from test_m19_s3a2_public_pointer_gate_a import CHANNELS, FAST_TABLE
from test_m19_s2d_public_display_gate_a import GFX, VP


EMPTY = (0, 0, 0, 0)


def intersection(a, b):
    result = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    return result if result[0] < result[2] and result[1] < result[3] else EMPTY


@dataclass(frozen=True)
class Published:
    """Independent screen-space view of immutable original bank pixels."""
    image: object
    origin: tuple
    rect: tuple
    mode: int
    physical: tuple
    key: int
    local: tuple

    def bit(self, x, y, plane):
        if not (self.rect[0] <= x < self.rect[2] and
                self.rect[1] <= y < self.rect[3]):
            return False
        im = self.image
        sx, sy = x - self.origin[0], y - self.origin[1]
        if self.mode & 1:
            sx = im.width - 1 - sx
        if self.mode & 2:
            sy = im.height - 1 - sy
        assert 0 <= sx < im.width and 0 <= sy < im.height
        offset = plane * im.stride * im.height + sy * im.stride + sx // 8
        return bool(im.planes[offset] & (128 >> (sx % 8)))

    def opaque(self, x, y):
        return any(self.bit(x, y, plane) for plane in range(self.image.depth))

    def raster(self, plane):
        im = self.image
        raw = bytearray(im.stride * im.height)
        px, py = self.physical
        for y in range(self.rect[1], self.rect[3]):
            for x in range(self.rect[0], self.rect[2]):
                if self.bit(x, y, plane):
                    xx, yy = x - px, y - py
                    assert 0 <= xx < im.width and 0 <= yy < im.height
                    raw[yy * im.stride + xx // 8] |= 128 >> (xx % 8)
        return bytes(raw)


def expected(im, x, y, mode, screen, clip):
    hx = im.width - 1 - im.hotspot_x if mode & 1 else im.hotspot_x
    hy = im.height - 1 - im.hotspot_y if mode & 2 else im.hotspot_y
    ox, oy = x - hx, y - hy
    rect = intersection((ox, oy, ox + im.width, oy + im.height),
                        intersection(screen, clip))
    if rect == EMPTY:
        return Published(im, (ox, oy), EMPTY, mode, (0, 0), 0x80000000, EMPTY)
    px = max(0, min(ox, screen[2] - im.width))
    py = max(0, min(oy, screen[3] - im.height))
    key = ((ox - px) & 65535) << 16 | ((oy - py) & 65535)
    local = rect[0] - px, rect[1] - py, rect[2] - px, rect[3] - py
    return Published(im, (ox, oy), rect, mode, (px, py), key, local)


class Commands(G4Public):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.views = {}

    @property
    def screen(self):
        return 0, 0, self.screen_w, self.screen_h

    def channel(self, n):
        matches = [c for c in CHANNELS if self.get(self.record(c) + 96) == n]
        assert len(matches) == 1, ('logical sprite owner', n, matches)
        return matches[0]

    def published(self, ch, ident, x, y, mode=0, clip=None):
        im = self.original(ch, ident)
        view = expected(im, x, y, mode, self.screen,
                        self.screen if clip is None else clip)
        r = self.record(ch)
        l, t, rr, b = view.local
        assert self.get(r + 196) == mode
        assert self.get(r + 176) == view.key, ('published key', ch, x, y, view)
        assert self.get(r + 200) == l << 16 | rr
        assert self.get(r + 204) == t << 16 | b
        n = self.get(r + 96)
        assert self.coords(n) == (x, y, ident, ch // 2)
        assert self.get(r + 24) == 31 and self.get(r + 104) == ident
        planes = [view.raster(i) for i in range(im.depth)]
        for part, offset in enumerate((52, 56) if im.depth == 4 else (52,)):
            ext = self.get(r + offset)
            data, width, height, attached = self.ext[ext]
            assert (width, height, attached) == (im.width, im.height, bool(part))
            assert self.get(FAST_TABLE + 4 * (ch + part)) == ext
            assert self.pointer(ch + part) == data
            assert (signed_word(self.word(ext + 6)),
                    signed_word(self.word(ext + 8))) == view.physical
            want = b''.join(planes[2 * part][row * im.stride:(row + 1) * im.stride] +
                            planes[2 * part + 1][row * im.stride:(row + 1) * im.stride]
                            for row in range(height))
            assert self.read(data + 2 * im.stride, len(want)) == want, (
                'independent planar pixels', self.screen, ch, x, y, mode, clip)
            assert self.read(data + 3, 1)[0] >> 7 == int(attached)
            assert self.read(data + im.stride + 1, 1)[0] >> 7 == int(attached)
            assert self.read(data + (height + 1) * im.stride * 2,
                             im.stride * 2) == bytes(im.stride * 2)
        if im.depth == 2:
            assert all(not self.get(r + i) for i in (8, 56, 76))
        self.owned()
        self.views[n] = view
        return view

    def check_sprite(self, n, ident, x, y, mode=0, clip=None):
        return self.published(self.channel(n), ident, x, y, mode, clip)

    def stable(self):
        return (self.witness(), self.os_pointer(), self.read(GFX + 166, 1),
                tuple(self.snapshot_channel(c) for c in CHANNELS))

    def refuse(self, call, *, result=None):
        before = self.stable()
        actual = call()
        assert actual <= 0 if result is None else actual == result, (
            'expected refusal', actual, result)
        assert self.stable() == before, 'refusal changed published state or ownership'

    def collisions(self, a, b, want=None):
        av, bv = self.views[a], self.views[b]
        overlap = intersection(av.rect, bv.rect)
        calculated = (int(overlap != EMPTY),
                      int(any(av.opaque(x, y) and bv.opaque(x, y)
                              for y in range(overlap[1], overlap[3])
                              for x in range(overlap[0], overlap[2]))))
        if want is not None:
            assert calculated == want, ('fixture collision', calculated, want)
        before = self.stable()
        for mode, value in enumerate(calculated):
            assert self.col(a, b, mode) == value, ('collision', a, b, mode, value)
            assert self.col(b, a, mode) == value, ('reverse collision', a, b, mode, value)
            assert self.stable() == before, 'collision wrote observable state'
        return calculated


def command_cycle(image, info, layout, width, geometry, colors):
    placement = 'runtime' if layout == 'runtime' else 'direct'
    m = Commands(image, info, layout, width, 40, placement)
    w, h = geometry
    m.screen_geometry(w, h, colors)
    m.case_label = ('G4-P10 commands', placement, width, geometry, colors)
    pointer = m.os_pointer()
    global_args = (w - 40, h - 24, 48, 32)
    global_clip = (w - 40, h - 24, w, h)
    # A limit may exist before any Sprite. It must not publish or reserve DMA.
    assert m.limits(0, *global_args) == 1
    assert m.get(m.root()) == 0 and not m.ext and not m.ext_events
    assert m.os_pointer() == pointer
    m.refuse(lambda: m.limits(17, w - 20, h - 15, 7, 5), result=0)
    x, y = w - 12, h - 10
    assert m.sprite(n=17, image=1, x=x, y=y) == 1
    m.check_sprite(17, 1, x, y, clip=global_clip)
    assert m.sprite(n=42, image=7, x=x, y=y) == 1
    m.check_sprite(42, 7, x, y, clip=global_clip)
    a, b = m.channel(17), m.channel(42)
    assert a != b
    m.collisions(17, 42, want=(1, 1))

    # Pending limits are intentionally distinct from the committed raster.
    local_args = (w - 20, h - 15, 7, 5)
    local_clip = (w - 20, h - 15, w - 13, h - 10)
    other, events = m.peer(b), tuple(m.ext_events)
    assert m.limits(17, *local_args) == 1
    assert m.peer(b) == other and tuple(m.ext_events) == events
    m.check_sprite(17, 1, x, y, clip=global_clip)
    m.collisions(17, 42, want=(1, 1))
    both = intersection(global_clip, local_clip)
    for mode in (1, 2, 3):
        assert m.flip(17, mode) == 1
        m.check_sprite(17, 1, x, y, mode, both)
        assert m.peer(b) == other
        m.collisions(17, 42)
    # True four-argument Change preserves the current flip and local bounds.
    assert m.sprite(n=17, image=2, x=x - 4, y=y) == 1
    m.check_sprite(17, 2, x - 4, y, 3, both)
    assert m.peer(b) == other
    m.collisions(17, 42)
    assert m.limits(17, 0, 0, 0, 0) == 1
    m.collisions(17, 42)
    assert m.flip(17, 0) == 1
    m.check_sprite(17, 2, x - 4, y, 0, global_clip)
    assert m.limits(0, 0, 0, 0, 0) == 1
    m.check_sprite(17, 2, x - 4, y, 0, global_clip)
    assert m.sprite(n=17, image=1, x=x, y=y) == 1
    m.check_sprite(17, 1, x, y)
    assert m.flip(42, 3) == 1
    m.check_sprite(42, 7, x, y, 3)
    m.collisions(17, 42)

    # Explicitly distinguish rectangle collision from pixel collision. Pick
    # source-derived opaque/transparent pixels beyond the old screen bounds.
    av, bv = m.views[17], m.views[42]
    overlap = intersection(av.rect, bv.rect)
    points = {}
    for yy in range(max(256, overlap[1]), overlap[3]):
        for xx in range(max(320, overlap[0]), overlap[2]):
            points.setdefault(bool(av.opaque(xx, yy) and bv.opaque(xx, yy)), (xx, yy))
    assert set(points) == {False, True}, ('opaque/transparent endpoint fixture', points)
    for opaque in (True, False):
        xx, yy = points[opaque]
        assert m.limits(17, xx, yy, 1, 1) == 1
        m.collisions(17, 42)
        assert m.flip(17, 0) == 1
        m.check_sprite(17, 1, x, y, 0, (xx, yy, xx + 1, yy + 1))
        m.collisions(17, 42, want=(1, int(opaque)))

    # An out-of-screen desired bound commits a blank only on the next Move.
    assert m.limits(0, w + 1, h + 1, 1, 1) == 1
    m.collisions(17, 42, want=(1, 0))
    assert m.sprite(n=17, image=1, x=x, y=y) == 1
    m.check_sprite(17, 1, x, y, clip=EMPTY)
    m.collisions(17, 42, want=(0, 0))
    assert m.limits(17, 0, 0, 0, 0) == 1
    assert m.limits(0, 0, 0, 0, 0) == 1
    assert m.sprite(n=17, image=1, x=w - 3, y=h - 2) == 1
    m.check_sprite(17, 1, w - 3, h - 2)
    m.collisions(17, 42)

    # Invalid IDs, zero/negative sizes, signed endpoint overflows and a
    # mismatched ViewPort must preserve both published peers and ownership.
    for args in ((65, 0, 0, 1, 1), (-1, 0, 0, 1, 1),
                 (0, 0, 0, 0, 1), (17, 0, 0, -1, 1),
                 (0, 2147483647, 0, 1, 1),
                 (17, 0, 2147483647, 1, 1)):
        m.refuse(lambda args=args: m.limits(*args), result=0)
    for n in (0, 65):
        m.refuse(lambda n=n: m.sprite(n=n, image=1, x=x, y=y))
    m.refuse(lambda: m.sprite(n=17, image=4097, x=x, y=y))
    m.refuse(lambda: m.sprite(n=17, image=1, x=-2147483648, y=y))
    m.refuse(lambda: m.flip(17, 4), result=0)
    m.refuse(lambda: m.col(17, 42, 2), result=-1)
    m.put16(VP + 24, w - 1)
    m.refuse(lambda: m.limits(0, *global_args), result=0)
    m.refuse(lambda: m.sprite(n=17, image=2, x=x, y=y))
    m.put16(VP + 24, w)
    assert m.os_pointer() == pointer
    assert m.off(17) == 1 and m.off(42) == 1
    m.empty_wide()
    assert m.os_pointer() == pointer
    del m
    gc.collect()
    print('G4_PUBLIC_COMMANDS_CYCLE_MC68020_PASS', placement, width, w, h, colors,
          'Sprite4/Limit/Flip/Col; independent pixels; atomic refusals', flush=True)
    return 1


def seventh_channel(image, info, layout, width, geometry, colors):
    placement = 'runtime' if layout == 'runtime' else 'direct'
    m = Commands(image, info, layout, width, 40, placement)
    w, h = geometry
    m.screen_geometry(w, h, colors)
    m.case_label = ('G4-P10 seventh', placement, width, geometry, colors)
    pointer = m.os_pointer()
    x, y = w - 20, h - 12
    # Allocate all six ordinary channels using the advertised entry only.
    for ch in range(2, 8):
        ident = 2 * (ch // 2) - 1
        assert m.sprite(n=ch, image=ident, x=x, y=y) == 1
        assert m.channel(ch) == ch
        m.check_sprite(ch, ident, x, y)
    assert m.get(m.root()) == 6
    m.refuse(lambda: m.sprite(n=1, image=1, x=x, y=y))
    # Intuition's conditional channel remains unavailable if its soft
    # reservation changes, even with compatible RGB data in image 11.
    soft = m.read(GFX + 448, 1)
    m.uc.mem_write(GFX + 448, b'\x03')
    m.refuse(lambda: m.sprite(n=1, image=11, x=x, y=y))
    m.uc.mem_write(GFX + 448, soft)
    assert m.sprite(n=1, image=11, x=x, y=y) == 1
    assert m.channel(1) == 1
    m.check_sprite(1, 11, x, y)
    assert m.get(m.root()) == 7 and m.read(GFX + 166, 1) == b'\xff'
    m.collisions(1, 2)
    m.refuse(lambda: m.sprite(n=64, image=11, x=x, y=y))
    peers = {c: m.peer(c) for c in range(2, 8)}
    clip = (w - 25, h - 18, w - 7, h - 4)
    assert m.limits(0, w - 25, h - 18, 18, 14) == 1
    m.collisions(1, 2)
    assert m.flip(1, 3) == 1
    m.check_sprite(1, 11, x, y, 3, clip)
    assert all(m.peer(c) == old for c, old in peers.items())
    local = (w - 20, h - 10, w - 15, h - 6)
    assert m.limits(1, w - 20, h - 10, 5, 4) == 1
    assert m.sprite(n=1, image=12, x=w - 18, y=h - 9) == 1
    m.check_sprite(1, 12, w - 18, h - 9, 3, intersection(clip, local))
    m.collisions(1, 2)
    assert all(m.peer(c) == old for c, old in peers.items())
    assert m.os_pointer() == pointer
    for n in (1, 2, 3, 4, 5, 6, 7):
        assert m.off(n) == 1
    assert m.get(m.root()) == 0
    assert m.limits(0, 0, 0, 0, 0) == 1
    m.empty_wide()
    assert m.os_pointer() == pointer
    del m
    gc.collect()
    print('G4_PUBLIC_SEVENTH_COMMANDS_MC68020_PASS', placement, width, w, h, colors,
          'seven Sprite4 allocations; conditional pointer ownership', flush=True)
    return 1


def run(image, info):
    """Run six bounded scenarios on the caller's single authenticated image."""
    Commands.SOURCE_SYMBOLS = info['source_symbols']
    count = 0
    for layout in ('runtime', 'compiled'):
        for width, geometry, colors in ((32, (352, 288), 16),
                                        (64, (640, 480), 256)):
            count += command_cycle(image, info, layout, width, geometry, colors)
    for layout, width, geometry, colors in (
            ('runtime', 32, (352, 288), 16),
            ('compiled', 64, (640, 480), 256)):
        count += seventh_channel(image, info, layout, width, geometry, colors)
    print('G4_PUBLIC_COMMANDS_TRANSACTION_MC68020_PASS', count,
          'OS MODELED; AMOS B/C/D NOT RUN', flush=True)
    return count
