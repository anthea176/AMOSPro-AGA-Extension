#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 G2 Cache Blit and G1 drawing/palette CPU Gate A.

Execute authenticated active AP20 entries and groups on MC68020.
Independent pixel oracles, ABI, two modeled relocations and OS traps.
AGPC remains the documented 16x16x8 masked format: 1..7 screen planes
are refusal tests, not newly supported features. No production edits,
Lib writes, actual Runtime B, AMOS Compiler C or hardware D.
"""
from __future__ import annotations

import argparse
import sys
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from types import ModuleType
from unittest.mock import patch

from audit_ap20 import walk_tokens
from compiler_relocation import RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from verify_g5_g6_alpha26_delivery import ROOT, ALPHA26_SHA, LAST_GOOD_SHA
from amos_link_test_support import relocate
import test_m5_generic as generic
from test_m5_generic import AR, DR, AMOS, STATE, DB, BITMAP, STACK, STOP, GFX
from unicorn.m68k_const import (
    UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR,
)

BASE = 0x400000
ARGS = 0x58000
GUARD = b"G12_ALPHA26_GUARD"


def active():
    raw = (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    assert len(raw) == 201184 and sha256(raw).hexdigest() == ALPHA26_SHA
    protected = (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert sha256(protected).hexdigest() == LAST_GOOD_SHA
    tok, parts, _ = unpack_ap20(raw)
    assert len(parts) == 260
    rows = {r["name"]: r for r in walk_tokens(tok) if r["signature"]}
    return raw, parts, rows


def route(parts, rows, name):
    row = rows[name]
    entry, = [v for v in (row["function"], row["instruction"]) if v > 1]
    stub = parts[entry]
    assert stub[:2] == RBSR and stub[6:8] == b"\x4e\x75", name
    group, offset = unpack_from(">HH", stub, 2)
    assert parts[group].startswith(DISPATCH_V2)
    assert 0 <= offset < len(parts[group])-len(DISPATCH_V2)
    return entry, group, offset


def install(m, parts, rows, name, layout, *, source_body=None):
    entry, group, offset = route(parts, rows, name)
    unit = parts[group]
    assert len(unit) <= 65534
    base = BASE if layout == "runtime" else BASE+0x20000
    m.uc.mem_write(base, unit)
    if source_body is not None:
        start = len(DISPATCH_V2)+offset
        assert unit[start:start+len(source_body)] == source_body
        # Resolve ONLY the source-authenticated body's AMOS main marker.
        # Other exact group bytes remain untouched and are not executed.
        m.uc.mem_write(base+start, relocate(source_body, base+start, {}, m.uc))
    # Distinct public caller per route also avoids stale translated code
    # when Set/Get are repeatedly invoked within the same Unicorn VM.
    pc = base-0x4000+entry*0x20
    if layout == "runtime":
        stub = pack(">HhHH", 0x6100, base-pc-2, offset, 0x4e75)
    else:
        assert layout == "direct"
        stub = pack(">HIHH", 0x4eb9, base, offset, 0x4e75)
    m.uc.mem_write(pc, stub)
    return pc


def call(m, pc, args):
    assert args
    for i, r in enumerate(DR):
        m.uc.reg_write(r, 0x61230000+i)
    for i, r in enumerate(AR[:7]):
        m.uc.reg_write(r, 0x40000+i*256)
    m.uc.reg_write(AR[5], AMOS)
    m.uc.reg_write(AR[3], ARGS)
    for i, arg in enumerate(reversed(args[:-1])):
        m.put(ARGS+i*4, arg)
    m.uc.reg_write(DR[3], args[-1] & 0xffffffff)
    saved = {r: m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR, 0x2000)
    m.uc.reg_write(AR[7], STACK)
    m.put(STACK, STOP)
    m.uc.emu_start(pc, STOP, count=5000000)
    assert m.uc.reg_read(UC_M68K_REG_PC) == STOP, "no RTS"
    assert m.a(7) == STACK+4, "stack drift"
    assert m.a(3) == ARGS+4*(len(args)-1), "GetP"
    assert m.d(2) == 0, "integer result"
    for r, value in saved.items():
        if r not in (DR[2], DR[3], AR[3]):
            assert m.uc.reg_read(r) == value, ("ABI", r)
    return m.d(3)


def cache_tests(raw, parts, rows):
    from test_m19_p28_r88_gate_a import (
        AgpcMachine, oracle, CACHES, MODE_ID, WIDTH, HEIGHT, PIXELS, ALPHA,
        BANK, pack_image, cache_from_agapic,
    )
    from m19_p28_agpc_ap20_emit import emit_agpc_ap20
    from test_m19_g2_ficon_chip_ap20 import build as fixture_build
    # The already-qualified G23 historical FICON fixture supplies the
    # inherited CaptureMachine's OS hooks only. Its legacy builder accepts
    # alpha.26; R88's historical R82 builder does not. No native Cache
    # instruction comes from this fixture.
    historical, _ = fixture_build()
    assert len(unpack_ap20(historical)[1]) == 63
    body, labels = emit_agpc_ap20()
    entry, group, offset = route(parts, rows, "aga cache blit")
    assert (entry, group, offset+len(DISPATCH_V2), len(body)) == (
        208, 248, 0x1464, 0x1b7e-0x1464)
    start = offset+len(DISPATCH_V2)
    assert parts[group][start:start+len(body)] == body
    print("G12_ALPHA26_CACHE_SOURCE_IDENTITY_PASS", len(body),
          sha256(body).hexdigest(), flush=True)

    def case(layout, *, cache=CACHES[0], front=0, pending=0,
             ready=True, chip=True, screen_mode=MODE_ID, depth=8,
             bank=11, x=1, y=2, mode=1, ok=True, mutation=None):
        m = AgpcMachine(historical, cache=cache, front=front,
                        pending=pending, safe_ready=ready, chip=chip,
                        screen_mode_id=screen_mode)
        if depth != 8:
            m.put(STATE+28, depth)
            m.put(STATE+20, 1 << depth)
            for bitmap in (BITMAP, BITMAP+0x100):
                m.uc.mem_write(bitmap+5, bytes([depth]))
                for p in range(depth, 8):
                    m.put(bitmap+8+4*p, 0)
        if mutation:
            mutation(m)
        m.uc.mem_write(BANK+len(cache), GUARD)
        bank_before = bytes(m.uc.mem_read(BANK-24, 24+len(cache)))
        before = m.snapshot()
        pc = install(m, parts, rows, "aga cache blit", layout,
                     source_body=body)
        result = call(m, pc, (bank, x, y, mode))
        assert result == int(ok), (layout, depth, bank, x, y, mode,
                                   result, m.gfx_calls, m.os_calls)
        assert [bytes(m.uc.mem_read(p, m.plane_size)) for p in m.frontplanes
                ] == m.front_before
        assert m.alloc_count == m.free_count == m.reserve_count == m.erase_count == 0
        assert bytes(m.uc.mem_read(BANK-24, 24+len(cache))) == bank_before
        assert bytes(m.uc.mem_read(BANK+len(cache), len(GUARD))) == GUARD
        visible = -16 < x < WIDTH and -16 < y < HEIGHT
        if ok:
            assert [bytearray(v) for v in m.snapshot()] == oracle(
                before, x, y, mode, m.stride)
            assert sum(v[0] == "WaitBlit" for v in m.gfx_calls) == int(visible)
            assert sum(v[0] == "InitRastPort" for v in m.gfx_calls) == int(visible)
            assert m.getmsg_calls == int(bool(pending & 1) and visible)
            assert m.get(DB+20) == (pending & ~1 if visible else pending)
        else:
            assert m.snapshot() == before
            assert not any(v[0] in ("masked", "opaque", "WaitBlit")
                           for v in m.gfx_calls)
            if depth != 8:
                assert m.getmsg_calls == 0 and m.get(DB+20) == pending
        assert m.get(DB+8) == front
        return 1

    counts = dict(positive=0, refusals=0, low_depth=0)
    for layout in ("runtime", "direct"):
        for cache in CACHES:
            for mode in (0, 1):
                for x, y in ((0, 0), (1, 7), (15, 0), (-15, -1), (-1, 2),
                             (49, 7), (64, 42), (65, 1), (-16, 5), (17, 42)):
                    counts["positive"] += case(layout, cache=cache, mode=mode,
                                               x=x, y=y, front=x&1)
        for config in (
            dict(bank=4), dict(bank=10), dict(mode=2), dict(mode=-1),
            dict(x=32768), dict(y=-32769), dict(chip=False),
            dict(cache=cache_from_agapic(pack_image(16, 16, 8, PIXELS))),
            dict(cache=CACHES[1], screen_mode=MODE_ID+1),
            dict(cache=CACHES[1], screen_mode=0xffffffff),
            dict(pending=1, ready=False),
            dict(mutation=lambda m: m.uc.mem_write(BANK-8, b"FICHIP8 ")),
            dict(mutation=lambda m: m.put(BANK-20, len(m.payload)+17)),
            dict(mutation=lambda m: m.uc.mem_write(BANK+6, b"\x00\x02")),
            dict(mutation=lambda m: m.uc.mem_write(BANK+32, bytes(4))),
        ):
            counts["refusals"] += case(layout, ok=False, **config)
        for depth in range(1, 8):
            for front in (0, 1):
                counts["low_depth"] += case(layout, depth=depth, front=front,
                                            pending=3, ok=False)
        counts["positive"] += case(layout, pending=3)
        counts["positive"] += case(layout, x=65, y=0, pending=1, ready=False)
    assert counts == dict(positive=84, refusals=30, low_depth=28)
    print("G12_ALPHA26_CACHE_BLIT_EXACT_CPU_PASS", counts,
          "16x16x8 independent-alpha; 1..7 planes REFUSED by existing API;"
          " no new DMA or WinUAE proof", flush=True)


def front_guard(m, front):
    ptrs = []
    for p in range(m.meta["depth"]):
        addr = 0xa00000+p*0x40000
        m.put(BITMAP+front*0x100+8+4*p, addr)
        m.uc.mem_write(addr, b"\x33"*m.plane_size+GUARD)
        ptrs.append(addr)
    for p in m.planes:
        m.uc.mem_write(p+m.plane_size, GUARD)
    return ptrs


def guard_ok(m, ptrs, front):
    for p in ptrs:
        assert bytes(m.uc.mem_read(p, m.plane_size+len(GUARD))) == (
            b"\x33"*m.plane_size+GUARD)
    for p in m.planes:
        assert bytes(m.uc.mem_read(p+m.plane_size, len(GUARD))) == GUARD
    assert m.get(DB+8) == front


def primitive_tests(raw, parts, rows, *, expected_group=145):
    from test_m15_plot_r40 import PlotMachine
    from test_m15_draw_r41 import DrawMachine, raster
    from test_m15_box_r42 import BoxMachine, reference_box, verify_bitmap
    from test_m12_blit_safe_r27 import SafeCopyMachine
    from test_m6_blit_fill_r14 import expected_fill

    class RasterFill(PlotMachine):
        """Current Fill/Clear route: stack RastPort + RectFill/SetRast.

        The R14 per-plane BltBitMap mock is not the current OS ABI.
        Model actual inclusive RectFill coordinates and delayed writes.
        """
        def __init__(self, binary, **kwargs):
            super().__init__(binary, **kwargs)
            self.rect = None
            self.raster_pen = None
            self.jam1 = False
            for lvo in (-306, -234):
                self.uc.mem_write(GFX+lvo, b"\x4e\x75")

        def os_call(self, uc, address, size, user):
            if address == GFX-342:
                assert self.a(1) == self.rp
                assert self.get(self.rp+4) == self.expected_bitmap
                self.raster_pen = self.d(0)
                assert 0 <= self.raster_pen < (1 << self.meta["depth"])
                self.calls.append(address)
                return self._ret()
            if address == GFX-354:
                assert self.a(1) == self.rp and self.d(0) == 0
                self.jam1 = True
                self.calls.append(address)
                return self._ret()
            if address in (GFX-306, GFX-234):
                assert self.a(1) == self.rp
                assert self.get(self.rp+4) == self.expected_bitmap
                assert not (self.get(DB+20) & 1)
                assert self.rect is None
                if address == GFX-306:
                    assert self.jam1 and self.raster_pen is not None
                    x1, y1, x2, y2 = (self.d(i) for i in range(4))
                    assert 0 <= x1 <= x2 < self.meta["width"]
                    assert 0 <= y1 <= y2 < self.meta["height"]
                    self.rect = (x1, y1, x2-x1+1, y2-y1+1, self.raster_pen)
                else:
                    self.rect = (0, 0, self.stride*8,
                                 self.meta["height"], self.d(0))
                self.calls.append(address)
                return self._ret()
            if address == GFX-228:
                assert self.rect is not None
                x, y, w, h, pen = self.rect
                for p, ptr in enumerate(self.planes):
                    buf = bytearray(uc.mem_read(ptr, self.plane_size))
                    for yy in range(y, y+h):
                        for xx in range(x, x+w):
                            bit = 128 >> (xx & 7)
                            at = yy*self.stride+xx//8
                            if pen & (1 << p):
                                buf[at] |= bit
                            else:
                                buf[at] &= 255^bit
                    uc.mem_write(ptr, bytes(buf))
                self.rect = None
                self.waits += 1
                self.calls.append(address)
                return self._ret()
            return super().os_call(uc, address, size, user)

    specs = (
        ("aga plot", PlotMachine, 3),
        ("aga draw", DrawMachine, 5),
        ("aga box", BoxMachine, 5),
        ("aga blit copy", SafeCopyMachine, 6),
        ("aga blit fill", RasterFill, 5),
        ("aga blit clear", RasterFill, 4),
    )
    expected_routes = {name: route(parts, rows, name) for name, _, _ in specs}
    assert all(g == expected_group for _, g, _ in expected_routes.values())
    print("G12_ALPHA26_G1_PUBLIC_ROUTES", expected_routes, flush=True)
    total = 0
    geometries = ((65, 43), (320, 200), (320, 256), (352, 288))

    def copy_oracle(before, args, stride):
        sx, sy, dx, dy, w, h = args
        result = []
        for plane in before:
            out = bytearray(plane)
            for y in range(h):
                for x in range(w):
                    src_x, dst_x = sx+x, dx+x
                    bit = 128 >> (dst_x & 7)
                    at = (dy+y)*stride+dst_x//8
                    v = plane[(sy+y)*stride+src_x//8] & (128 >> (src_x&7))
                    out[at] = out[at] | bit if v else out[at] & (255^bit)
            result.append(bytes(out))
        return result

    for layout in ("runtime", "direct"):
        for depth in range(1, 9):
            width, height = geometries[(depth-1)%len(geometries)]
            pen = (1 << depth)-1
            for front in (0, 1):
                for name, cls, argc in specs:
                    for pending, ready, valid in ((0, False, True),
                                                   (3, True, True),
                                                   (3, False, False)):
                        m = cls(raw, width=width, height=height, depth=depth,
                                front=front, pending=pending, safe_ready=ready)
                        ptrs = front_guard(m, front)
                        before = m.snapshot()
                        pc = install(m, parts, rows, name, layout)
                        expected = None
                        if name == "aga plot":
                            m.x, m.y, m.pen = width-1, height-1, pen
                            args = (m.x, m.y, pen)
                            points = {(m.x, m.y)}
                        elif name == "aga draw":
                            m.pen = pen
                            args = (-3, 4, width+3, 4, pen)
                            points = {(x, y) for x, y in raster(*args[:4])
                                      if 0 <= x < width and 0 <= y < height}
                        elif name == "aga box":
                            m.pen = pen
                            args = (width-1, 12, -3, 2, pen)
                            points = reference_box(*args[:4], width, height)
                        elif name == "aga blit copy":
                            args = (1, 3, 7, 5, 17, 13)
                            expected = copy_oracle(before, args, m.stride)
                        else:
                            rect = (3, 2, 19, 11)
                            fill_pen = pen if name == "aga blit fill" else 0
                            args = rect+(pen,) if name == "aga blit fill" else rect
                            expected = [expected_fill(p, *rect, fill_pen, i, m.stride)
                                        for i, p in enumerate(before)]
                        assert len(args) == argc
                        assert call(m, pc, args) == int(valid), (
                            name, layout, depth, front, pending, ready)
                        after = m.snapshot()
                        assert getattr(m, "rect", None) is None
                        if valid:
                            if expected is not None:
                                assert after == expected, (name, layout, depth)
                            else:
                                verify_bitmap(before, after, points, pen, depth, m.stride)
                            assert m.waits > 0
                        else:
                            assert after == before and not m.waits
                        assert m.get(DB+20) == (pending & ~1 if valid else pending)
                        guard_ok(m, ptrs, front)
                        total += 1
                # One invalid pen for each actual primitive, no paint or wait.
                for name, cls, _ in specs:
                    if name not in ("aga plot", "aga draw", "aga box", "aga blit fill"):
                        continue
                    m = cls(raw, width=width, height=height, depth=depth, front=front)
                    ptrs = front_guard(m, front)
                    before = m.snapshot()
                    m.pen = 1 << depth
                    args = ((2, 2, m.pen) if name == "aga plot" else
                            (2, 2, 5, 5, m.pen))
                    assert call(m, install(m, parts, rows, name, layout), args) == 0
                    assert m.snapshot() == before and not m.waits
                    guard_ok(m, ptrs, front)
                    total += 1
    assert total == 704
    print("G12_ALPHA26_G1_PRIMITIVES_EXACT_CPU_PASS", total,
          "six commands, 1..8 planes, geometry/pen/Safe/FRONT/ABI; OS MOCK",
          flush=True)


def palette_tests(raw, parts, rows):
    from test_m13_palette_r28 import PaletteMachine
    n = 0
    for layout in ("runtime", "direct"):
        for depth in range(1, 9):
            m = PaletteMachine(raw, depth=depth)
            for pen in (0, (1 << depth)-1):
                for rgb in ((0, 0, 0), (18, 164, 251), (255, 0, 255)):
                    assert call(m, install(m, parts, rows, "aga palette set", layout),
                                (pen, *rgb)) == 1
                    assert m.palette_rgb[pen] == tuple(v*0x01010101 for v in rgb)
                    assert call(m, install(m, parts, rows, "aga palette get", layout),
                                (pen,)) == int.from_bytes(bytes(rgb), "big")
                    n += 2
            old = (m.rgb_writes, m.rgb_reads, list(m.palette_rgb))
            for args in ((1 << depth, 0, 0, 0), (-1, 0, 0, 0),
                         (0, 256, 0, 0), (0, 0, 0, -1)):
                assert call(m, install(m, parts, rows, "aga palette set", layout), args) == 0
                n += 1
            for pen in (-1, 1 << depth):
                assert call(m, install(m, parts, rows, "aga palette get", layout),
                            (pen,)) == 0xffffffff
                n += 1
            assert old == (m.rgb_writes, m.rgb_reads, m.palette_rgb)
            assert m.plane_writes == 0
    assert n == 288
    print("G12_ALPHA26_G1_PALETTE_EXACT_CPU_PASS", n,
          "indexed RGB24 set/get/limits, 1..8 planes, ColorMap MOCK", flush=True)


def adapted(module, changes):
    source = Path(module.__file__).read_text()
    for before, after in changes:
        assert source.count(before) == 1, before
        source = source.replace(before, after)
    result = ModuleType("_alpha26_" + module.__name__)
    result.__file__ = module.__file__
    exec(compile(source, module.__file__, "exec"), vars(result))
    return result


def writer_tests(raw):
    import test_m19_p2d_l1_safeport_gate_a as l1
    import test_m19_p2d_l2b_pattern_gate_a as l2b
    # Reuse known independent writer oracles; the only edits are to the
    # in-memory fixture's historic CORE group ID (not the native code).
    l1a = adapted(l1, (
        ("self.u.mem_write(GROUP,parts[142])",
         "self.u.mem_write(GROUP,parts[145])"),
        ("assert group==142", "assert group==145"),
    ))
    with patch.dict(sys.modules, {l1.__name__: l1a}):
        pattern = adapted(l2b, (
            ("== (142, 0x00764)", "== (145, 0x00764)"),
        ))
    totals = dict(back_fill=0, pattern=0)
    for layout in ("runtime", "compiled"):
        for front in (0, 1):
            for depth in range(1, 9):
                for flags, ready, port, ok, calls, waits in (
                    (0, None, True, True, 0, 0),
                    (3, 0, True, True, 1, 0),
                    (3, 2, True, True, 3, 2),
                    (3, None, True, False, 4, 3),
                    (3, 0, False, False, 0, 0),
                ):
                    m = l1a.Machine(raw, layout, front, depth, flags, ready, port)
                    totals["back_fill"] += l1a.check(m, "back", flags, ok, calls, waits)
                    m = pattern.PatternMachine(raw, layout, front, depth, flags, ready, port)
                    totals["pattern"] += pattern.check(m, flags, ok, calls, waits)
                single = pattern.PatternMachine(raw, layout, front, depth, 0, single=True)
                totals["pattern"] += pattern.check(single, 0, True, 0, 0, draw_page=front)
    assert totals == dict(back_fill=160, pattern=192)
    print("G12_ALPHA26_G1_WRITERS_EXACT_CPU_PASS", totals,
          "SafePort bounded wait, both pages, single buffer Pattern, MOCK OS",
          flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("cache", "g1"), required=True)
    args = parser.parse_args()
    raw, parts, rows = active()
    # Existing fixture base defaults to 68000; configure EVERY new test VM
    # explicitly as MC68020. The legacy fixture implementation is unedited.
    with patch.object(generic, "UC_CPU_M68K_M68000", UC_CPU_M68K_M68020):
        if args.suite == "cache":
            cache_tests(raw, parts, rows)
        else:
            primitive_tests(raw, parts, rows)
            palette_tests(raw, parts, rows)
            writer_tests(raw)
    assert active()[0] == raw
    print("G12_ALPHA26_EXACT_GATE_A_TARGETED_PASS", args.suite, flush=True)


if __name__ == "__main__":
    main()
