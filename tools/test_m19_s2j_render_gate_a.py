#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2j-P2a adapter against the independent P1 pixel oracle and existing OS ABI mocks."""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path
from m19_s1_agsp_bank import set_hotspot
from m19_s2j_geometry import EMPTY, SCREEN, geometry, plane as oracle_plane
from test_m19_s2d_ext_prepare_cpu import BAD39, EXT0, EXT1, make, plane
from test_m19_s2f_cache_gate_a import Machine


def words(mode, dx, dy, clip):
    l, t, r, b = clip
    return mode, dx, dy, l << 16 | r, t << 16 | b


def key(mode, placement):
    # Position is not in the raster key; caller also compares source identity.
    # Keep the logical orientation separately when the DMA raster is empty.
    return (0, 0, 0, 0, 0) if placement.status == 3 else words(
        mode, placement.dx, placement.dy, placement.clip)


def render(m, p, n, mode, dx, dy, clip, *, failure=None, oom=False):
    im = m.im
    m.mode = failure or 'ok'
    m.fail_alloc = oom
    planes = [oracle_plane(plane(im, i), im.width, im.height, mode,
                           dx, dy, clip) for i in range(im.depth)]
    m.expected = im.width, im.height, im.depth, planes
    got = m.call(4, p, (n, *words(mode, dx, dy, clip)))
    failed = failure is not None or oom
    expected = (0, 0) if failed else (EXT0, EXT1 if im.depth == 4 else 0)
    assert got == expected, (mode, dx, dy, clip, failure, oom, got, m.events)
    assert m.alloc == {p: n} and m.read(p, n) == m.cached
    assert m.live == (set() if failed else
                      ({EXT0, EXT1} if im.depth == 4 else {EXT0}))
    # Only the test harness retires these detached results.
    m.live.clear()
    scratch = (mode, dx, dy, clip) != (0, 0, 0, (0, 0, im.width, im.height))
    allocs = [e for e in m.events if isinstance(e, tuple)]
    want = [('AllocVec', len(im.planes))] if scratch else []
    if scratch and not oom:
        want.append(('FreeVec', len(im.planes)))
    assert allocs == want, (allocs, want)
    m.mode = 'ok'


def cases(code):
    count = 0
    for w, h, colors, version in product((16, 32, 64), (1, 7, 256),
                                          (3, 15), (39, 40)):
        payload = set_hotspot(make(w, h, colors), 17, -3, 8)
        m = Machine(code, payload, version)
        p, n = m.create()
        assert m.call(12, p, (n,))[0] == 1
        m.erase()  # All future rendering must use only the immutable original.
        for mode in range(4):
            hx = w - 1 + 3 if mode & 1 else -3
            hy = h - 1 - 8 if mode & 2 else 8
            for ox, oy, limit in ((0, 0, SCREEN), (-3, -2, SCREEN),
                                  (319, 255, SCREEN),
                                  (25, 31, (28, 31, 36, 36)),
                                  (25, 31, EMPTY)):
                placement = geometry(ox + hx, oy + hy, -3, 8, w, h, mode, limit)
                k = key(mode, placement)
                if placement.status == 3:
                    render(m, p, n, 0, 0, 0, EMPTY)
                    assert k == (0, 0, 0, 0, 0)
                else:
                    render(m, p, n, mode, placement.dx, placement.dy, placement.clip)
                count += 1
        if h < 256:
            a = geometry(50, 0, 0, 0, w, h, 0)
            b = geometry(51, 0, 0, 0, w, h, 0)
            assert key(0, a) == key(0, b)
            assert key(0, a) != key(1, geometry(50+w-1, 0, 0, 0, w, h, 1))
            assert key(0, a) != key(0, geometry(50, 0, 0, 0, w, h, 0, (51, 0, 320, 256)))
        assert m.call(8, p, (n,))[0] == 1 and not m.alloc
        assert m.call(12, p, (n,))[0] == 0
    print('S2J_DETACHED_RENDER_PASS', count, flush=True)

    negative = 0
    for w, version in product((16, 32, 64), (39, 40)):
        m = Machine(code, make(w, 7, 15), version)
        p, n = m.create()
        m.erase()
        for failure, oom in [('oom1', False), ('oom2', False),
                             ('bad_stride', False), (None, True)]:
            render(m, p, n, 3, 0, 0, (3, 1, w-1, 6),
                   failure=failure, oom=oom)
            negative += 1
        if version == 39:
            for failure in BAD39:
                render(m, p, n, 3, 0, 0, (3, 1, w-1, 6), failure=failure)
                negative += 1
        for mode, dx, dy, clip in (
                (4, 0, 0, (0, 0, w, 7)), (-1, 0, 0, EMPTY),
                (0, w, 0, EMPTY), (0, -w, 0, EMPTY),
                (0, 0, 7, EMPTY), (0, 0, -7, EMPTY),
                (0, 0, 0, (0, 0, w+1, 7)),
                (0, 0, 0, (0, 0, w, 8)),
                (0, 0, 0, (7, 0, 6, 7)),
                (0, 0, 0, (0, 3, w, 2)),
                (1, 1, 0, (0, 0, w, 7)),
                (2, 0, -1, (0, 0, w, 7))):
            assert m.call(4, p, (n, *words(mode, dx, dy, clip))) == (0, 0)
            assert not m.events and not m.live and m.alloc == {p: n}
            assert m.read(p, n) == m.cached
            negative += 1
        for ptr, size in ((0, n), (p+1, n), (p, n-2), (p, n+2)):
            assert m.call(4, ptr, (size, *words(0, 0, 0, EMPTY))) == (0, 0)
            assert not m.events and not m.live and m.alloc == {p: n}
            negative += 1
        assert m.call(8, p, (n,))[0] == 1 and not m.alloc
    print('S2J_DETACHED_RENDER_REFUSALS_PASS', negative, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary', required=True, type=Path)
    code = p.parse_args().binary.read_bytes()
    cases(code)
    print('S2J_DETACHED_RENDER_GATE_A_PASS', len(code), sha256(code).hexdigest(), flush=True)
