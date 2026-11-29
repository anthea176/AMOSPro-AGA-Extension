#!/usr/bin/env python3
"""S2j private geometry oracle; no AMOS API or DMA execution."""
from dataclasses import dataclass

MIN, MAX = -(1 << 31), (1 << 31) - 1
SCREEN = (0, 0, 320, 256)
EMPTY = (0, 0, 0, 0)


def number(value, low=MIN, high=MAX):
    if type(value) is not int or not low <= value <= high:
        raise ValueError("invalid integer")
    return value


def intersection(a, b):
    l, t = max(a[0], b[0]), max(a[1], b[1])
    r, d = min(a[2], b[2]), min(a[3], b[3])
    return EMPTY if l >= r or t >= d else (l, t, r, d)


def limit(x, y, w, h):
    """Four zeroes clear; otherwise positive size, checked signed endpoints."""
    for v in (x, y, w, h):
        number(v)
    if (x, y, w, h) == EMPTY:
        return None
    number(w, 1, MAX)
    number(h, 1, MAX)
    return intersection(SCREEN, (x, y, number(x + w), number(y + h)))


def effective(global_limit=None, individual_limit=None):
    a = SCREEN if global_limit is None else global_limit
    b = SCREEN if individual_limit is None else individual_limit
    return intersection(a, b)


def dimensions(w, h, mode):
    if type(w) is not int or w not in (16, 32, 64):
        raise ValueError("invalid width")
    number(h, 1, 256)
    number(mode, 0, 3)


@dataclass(frozen=True)
class Placement:
    status: int
    x: int
    y: int
    dx: int
    dy: int
    clip: tuple

    @property
    def words(self):
        return (self.x, self.y, self.dx, self.dy, *self.clip)


def geometry(x, y, hx, hy, w, h, mode, clip=SCREEN):
    """Input hotspot is signed16, reflected hotspot calculated in signed32."""
    dimensions(w, h, mode)
    number(x); number(y)
    number(hx, -32768, 32767); number(hy, -32768, 32767)
    l, t, r, b = clip
    number(l, 0, 320); number(r, l, 320)
    number(t, 0, 256); number(b, t, 256)
    ox = number(x - (w - 1 - hx if mode & 1 else hx))
    oy = number(y - (h - 1 - hy if mode & 2 else hy))
    visible = intersection((ox, oy, ox + w, oy + h), clip)
    if visible == EMPTY:
        return Placement(3, 0, 0, 0, 0, EMPTY)
    px = max(0, min(ox, 320 - w))
    py = max(0, min(oy, 256 - h))
    local = (visible[0] - px, visible[1] - py,
             visible[2] - px, visible[3] - py)
    dx, dy = ox - px, oy - py
    status = 1 if (dx, dy, local) == (0, 0, (0, 0, w, h)) else 2
    return Placement(status, px, py, dx, dy, local)


def plane(raw, w, h, mode, dx, dy, clip):
    """MSB-first plane, output size fixed, outside pixels transparent."""
    dimensions(w, h, mode)
    n = w // 8
    if type(raw) is not bytes or len(raw) != n * h:
        raise ValueError("invalid plane extent")
    number(dx, 1 - w, w - 1); number(dy, 1 - h, h - 1)
    l, t, r, b = clip
    number(l, 0, w); number(r, l, w)
    number(t, 0, h); number(b, t, h)
    out = bytearray(len(raw))
    if l == r or t == b:
        return bytes(out)
    if not (0 <= l - dx <= r - dx <= w and
            0 <= t - dy <= b - dy <= h):
        raise ValueError("clip reads outside source")
    for yy in range(t, b):
        sy = yy - dy
        if mode & 2:
            sy = h - 1 - sy
        for xx in range(l, r):
            sx = xx - dx
            if mode & 1:
                sx = w - 1 - sx
            if raw[sy * n + sx // 8] & (128 >> (sx % 8)):
                out[yy * n + xx // 8] |= 128 >> (xx % 8)
    return bytes(out)
