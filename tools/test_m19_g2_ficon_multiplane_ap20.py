#!/usr/bin/env python3
"""G2-P2: real MC68020 execution of the depth-aware Aga F Icon AP20 wrapper.

Uses the historical M18 test harness with AMOS/Exec traps, but overwrites
the private BitMap/State with 1..8 planes and real FICON8 compatible icons.
Checks D3/D2, A3/stack, front buffer, Safe, invalid high colours, memory
guards, and 8-plane legacy behaviour. No new installed library or WinUAE.
"""
from __future__ import annotations

from random import Random
from struct import pack
from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
from machine68k import CPUType
from m18_ficon16_model import build_bank
from m18_ficon_ap20_emit import emit_ficon_ap20
from m19_g2_ficon_multiplane_ap20_emit import (
    emit_g2_ficon_multiplane_ap20, GETADR_MARKER)
from test_opt020_p3_native_gate_a import (
    Harness, BANK_SERVICE, BANK, WIDTH, HEIGHT, STRIDE,
    STATE, BMP0, BMP1, BACK, FRONT,
)

rng = Random(0x020F1608)
POS = ((-15, 2), (-1, 1), (0, 0), (1, 3), (15, 12),
       (WIDTH - 16, HEIGHT - 16), (WIDTH - 1, HEIGHT - 1), (WIDTH, 0))


def icons_for(depth):
    limit = 1 << depth
    return (
        bytes(256),
        bytes([limit - 1]) * 256,
        bytes((19 * x + 7 * y) % limit for y in range(16)
              for x in range(16)),
        bytes((rng.randrange(limit) if (x + y) % 4 else 0)
              for y in range(16) for x in range(16)),
    )


def configure(m, depth, icons):
    payload = build_bank(icons)
    assert len(payload) == len(m.bankraw)
    m.bankraw = payload
    m.mem.w_block(BANK, payload)
    m.mem.w32(STATE + 28, depth)
    for bmp in (BMP0, BMP1):
        m.mem.w_block(bmp + 5, bytes([depth]))
        for plane in range(min(depth, 8), 8):
            m.mem.w32(bmp + 8 + 4 * plane, 0)


def paint_oracle(source, bg, depth, x, y, mode):
    result = [bytearray(p) for p in bg]
    for sy in range(16):
        for sx in range(16):
            xx, yy = x + sx, y + sy
            if not (0 <= xx < WIDTH and 0 <= yy < HEIGHT):
                continue
            colour = source[sy * 16 + sx]
            if mode and not colour:
                continue
            off, bit = yy * STRIDE + (xx >> 3), 0x80 >> (xx & 7)
            for plane in range(depth):
                if colour & (1 << plane):
                    result[plane][off] |= bit
                else:
                    result[plane][off] &= 255 ^ bit
    return tuple(bytes(p) for p in result)


def call(wrapper, *, depth, icons, icon, x, y, mode, front=0,
         state_depth=None, bmp_depth=None, bad_plane=None,
         pending=0, expect=1):
    assert wrapper.count(GETADR_MARKER) == 1
    code = wrapper.replace(GETADR_MARKER,
                           b"\x4e\xb9" + pack(">I", BANK_SERVICE))
    m = Harness(code, CPUType.M68020, "G2 AP20", front=front,
                pending=pending, safe_ready=True, attnflags=2)
    try:
        configure(m, depth, icons)
        if state_depth is not None:
            m.mem.w32(STATE + 28, state_depth)
        if bmp_depth is not None:
            for bmp in (BMP0, BMP1):
                m.mem.w_block(bmp + 5, bytes([bmp_depth]))
        if bad_plane is not None:
            for bmp in (BMP0, BMP1):
                m.mem.w32(bmp + 8 + 4 * bad_plane, 0)
        expected = (paint_oracle(icons[icon - 1], m.back_before, depth,
                                 x, y, mode) if expect else m.back_before)
        ret = m.run(x=x, y=y, mode=mode, icon=icon, bank=12, entry="wrapper")
        assert ret == expect, ("AP20 D3", depth, x, y, mode, ret, expect)
        assert m.read_planes(m.backptrs) == expected, (
            "AP20 pixels/front", depth, icon, x, y, mode, front)
        assert m.mem.r_block(BANK, len(m.bankraw)) == m.bankraw
        m.checks()
        if not expect:
            assert m.calls["getmsg"] == 0, "rejected before Safe/GetMsg"
        else:
            assert m.calls["getmsg"] == int(bool(pending)), "Safe count"
        return 1
    finally:
        m.close()


def main():
    variants = [emit_g2_ficon_multiplane_ap20(opt020=v)
                for v in (False, True)]
    for code, labels in variants:
        decoded = code.replace(GETADR_MARKER, b"\x4e\xb9" + pack(">I", BANK_SERVICE))
        instructions = list(Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN |
                               CS_MODE_M68K_020).disasm(decoded, 0x1C000))
        assert sum(x.size for x in instructions) == len(code)
        assert code.count(GETADR_MARKER) == 1
        assert {"high_row", "high_plane", "colors_representable",
                "check_pointers", "check_row", "core", "reject"} <= set(labels)
    passed = 0
    for depth in range(1, 9):
        icons = icons_for(depth)
        for code, _ in variants:
            for icon in (2, 3, 4):
                for x, y in POS:
                    for mode in (0, 1):
                        passed += call(code, depth=depth, icons=icons, icon=icon,
                                       x=x, y=y, mode=mode)
            # Alternate the front buffer and pending Safe ownership.
            passed += call(code, depth=depth, icons=icons, icon=4,
                           x=7, y=9, mode=1, front=1, pending=1)
            for args in (
                dict(state_depth=0),
                dict(state_depth=9),
                dict(bmp_depth=0),
                dict(bmp_depth=9),
                dict(bad_plane=depth - 1),
            ):
                passed += call(code, depth=depth, icons=icons, icon=4,
                               x=0, y=0, mode=0, expect=0, **args)
            if depth < 8:
                # The last source pixel has a nonrepresentable top bit.
                # Canonical FICON8 masks stay valid; no Safe consumption.
                high = list(icons)
                faulty = bytearray(high[3])
                faulty[-1] = 128
                high[3] = bytes(faulty)
                passed += call(code, depth=depth, icons=tuple(high), icon=4,
                               x=0, y=0, mode=1, pending=1, expect=0)
    # Legacy 8-plane wrapper is a strict pixel-level reference for G2.
    legacy, _ = emit_ficon_ap20(opt020=False)
    icons = icons_for(8)
    for x, y in POS:
        for mode in (0, 1):
            # Run both on identical initialized screens and source data;
            # their oracle cases also compare strict front memory and guards.
            for code in (legacy, variants[0][0], variants[1][0]):
                # The legacy implementation has no high-row labels; its
                # public signature and GETADR marker remain compatible.
                passed += call(code, depth=8, icons=icons, icon=4,
                               x=x, y=y, mode=mode)
    print("G2 FICON 1..8 PLANES AP20 MC68020 SOURCE CPU PASS", passed,
          "cases (trapped AMOS/Exec; not WinUAE or AMOS Compiler)")


if __name__ == "__main__":
    main()
