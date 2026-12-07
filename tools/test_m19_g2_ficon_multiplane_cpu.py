#!/usr/bin/env python3
"""G2 native FICON8 16x16 / 1..8 destination planes: MC68020 Gate A.

Executes actual bytes emitted by the new source with machine68k Musashi.
Independent pixel oracle, legacy depth-8 comparison, reject/no writes,
registers, stack, guard bytes, arbitrary X/Y and opt020 BFINS variant.
No AMOS AP20 wrapper, no actual Blitter, no WinUAE Runtime/Compiler claim.
"""
from __future__ import annotations

from random import Random
from struct import pack
from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
from machine68k import Machine, CPUType, Register
from m18_ficon16_model import build_bank, parse_bank
from m18_ficon16_native_shifted_emit import emit_ficon16_shifted_cpu
from m19_g2_ficon_multiplane_cpu_emit import emit_g2_ficon16_multiplane_cpu

CODE, STOP, EXEC = 0x1C000, 0x1800, 0x8000
ICON, POINTERS, PLANES, STACK = 0x20000, 0x24000, 0x30000, 0xE0000
WIDTH, HEIGHT = 65, 43
STRIDE = ((WIDTH + 15) // 16) * 2
GUARD = b"\xA7" * 16


def planar(pixels, depth):
    result = [bytearray(STRIDE * HEIGHT) for _ in range(depth)]
    for pos, value in enumerate(pixels):
        y, x = divmod(pos, WIDTH)
        bit, at = 0x80 >> (x & 7), y * STRIDE + (x >> 3)
        for plane in range(depth):
            if value & (1 << plane):
                result[plane][at] |= bit
    return result


def oracle(icon_pixels, before, x, y, mode):
    result = [bytearray(p) for p in before]
    for sy in range(16):
        for sx in range(16):
            dx, dy = x + sx, y + sy
            if not (0 <= dx < WIDTH and 0 <= dy < HEIGHT):
                continue
            colour = icon_pixels[sy * 16 + sx]
            if mode and not colour:
                continue
            at, bit = dy * STRIDE + (dx >> 3), 0x80 >> (dx & 7)
            for plane in range(len(result)):
                if colour & (1 << plane):
                    result[plane][at] |= bit
                else:
                    result[plane][at] &= 255 ^ bit
    return result


def run(code, slot, before, *, x, y, mode, depth, declared_depth=None,
        bad_plane=None, attnflags=2, width=WIDTH, height=HEIGHT, stride=STRIDE):
    assert len(slot) == 288 and 1 <= depth <= 8 and len(before) == depth
    m = Machine(CPUType.M68020, 1024)
    mem, cpu = m.mem, m.cpu
    mem.w32(0, STACK)
    mem.w32(4, CODE)
    cpu.execute(cpu.pulse_reset())
    mem.w32(4, EXEC)
    mem.w16(EXEC + 0x128, attnflags)
    end = m.create_execute_end("g2-ficon-end")
    tid = m.traps.alloc(lambda _opcode, _pc: end)
    mem.w16(STOP, 0xA000 | tid)
    mem.w_block(CODE, code)
    mem.w_block(ICON - 16, GUARD)
    mem.w_block(ICON, slot + GUARD)
    plane_ptrs = [PLANES + i * 0x3000 for i in range(8)]
    for i, addr in enumerate(plane_ptrs):
        if i >= depth:
            mem.w32(POINTERS + 4 * i, 0)
            continue
        mem.w32(POINTERS + 4 * i, 0 if bad_plane == i else addr)
        mem.w_block(addr - 16, GUARD)
        mem.w_block(addr, bytes(before[i]) + GUARD)
    vals = {
        Register.A0: ICON, Register.A1: POINTERS,
        Register.A2: 0x71000, Register.A3: 0x71004,
        Register.A4: 0x71008, Register.A5: 0x7100C,
        Register.A6: 0x71010,
        Register.D0: x & 0xFFFFFFFF, Register.D1: y & 0xFFFFFFFF,
        Register.D2: stride, Register.D3: mode & 0xFFFFFFFF,
        Register.D4: width, Register.D5: height,
        Register.D6: (depth if declared_depth is None else declared_depth) & 0xFFFFFFFF,
        Register.D7: 0x789ABCDE,
    }
    for reg, value in vals.items():
        cpu.w_reg(reg, value)
    cpu.w_sp(STACK)
    mem.w32(STACK, STOP)
    cpu.w_pc(CODE)
    try:
        try:
            event = m.execute(5_000_000)
        except Exception as error:
            raise AssertionError(("G2 native exception", str(error),
                                  hex(cpu.r_pc()), depth, x, y, mode)) from error
        assert event.result is end, ("no RTS", event, hex(cpu.r_pc()))
        assert cpu.r_sp() == STACK + 4, "stack imbalance"
        assert cpu.r_reg(Register.D2) == 0, "D2 not cleared"
        for reg, value in vals.items():
            if reg not in (Register.D2, Register.D3):
                assert cpu.r_reg(reg) == value, ("register corruption", reg)
        assert mem.r_block(ICON - 16, 16) == GUARD
        assert mem.r_block(ICON, 288 + 16) == slot + GUARD
        after = [bytearray(mem.r_block(addr, len(before[i])))
                 for i, addr in enumerate(plane_ptrs[:depth])]
        for i, addr in enumerate(plane_ptrs[:depth]):
            assert mem.r_block(addr - 16, 16) == GUARD
            assert mem.r_block(addr + len(before[i]), 16) == GUARD
        return cpu.r_reg(Register.D3), after
    finally:
        m.cleanup()


def main():
    variants = [emit_g2_ficon16_multiplane_cpu(opt020=mode)
                for mode in (False, True)]
    for raw, labels in variants:
        instructions = list(Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN |
                               CS_MODE_M68K_020).disasm(raw, CODE))
        assert sum(i.size for i in instructions) == len(raw), "invalid 020 opcodes"
        assert len(raw) < 32768 and not any(
            x.mnemonic.lower() in ("jsr", "jmp", "trap", "stop")
            for x in instructions), "invalid direct OS/flow"
        assert {"check_source_high", "source_prechecked", "check_planes",
                "plane", "skip_row", "invalid", "success"} <= set(labels)
    assert variants[0][0] != variants[1][0]
    rng = Random(0x020F1607)
    positions = ((-17, -3), (-16, 0), (-15, 2), (-1, -1), (0, 0),
                 (1, 3), (15, 2), (16, 1), (32, 7), (WIDTH - 16, 2),
                 (WIDTH - 1, HEIGHT - 1), (WIDTH, 0), (0, HEIGHT),
                 (-32768, -32768), (32767, 32767))
    cases = 0
    for depth in range(1, 9):
        palette = 1 << depth
        fixtures = (
            bytes([0] * 256),
            bytes([palette - 1] * 256),
            bytes((x * 3 + y * 5) % palette
                  for y in range(16) for x in range(16)),
            bytes((rng.randrange(palette) if (x + y) % 4 else 0)
                  for y in range(16) for x in range(16)),
        )
        bank = parse_bank(build_bank(fixtures))
        for icon_index in (1, 2, 3, 4):
            icon_slot = bank.icon(icon_index)
            for x, y in positions:
                for mode in (0, 1):
                    bg = bytes(rng.randrange(palette) for _ in range(WIDTH * HEIGHT))
                    before = planar(bg, depth)
                    expected = oracle(fixtures[icon_index - 1], before, x, y, mode)
                    baseline = None
                    for raw, _ in variants:
                        got, after = run(raw, icon_slot, before,
                                         x=x, y=y, mode=mode, depth=depth)
                        assert got == 1 and after == expected, (
                            "pixel mismatch", depth, icon_index, x, y, mode)
                        if baseline is not None:
                            assert after == baseline
                        baseline = after
                    cases += 1
        # Depth-aware safety: an invalid active plane pointer refuses,
        # whereas unused plane table entries are intentionally all NULL.
        icon_slot = bank.icon(3)
        before = planar(bytes([0] * (WIDTH * HEIGHT)), depth)
        for raw, _ in variants:
            status, after = run(raw, icon_slot, before, x=1, y=2, mode=0,
                                depth=depth, bad_plane=depth - 1)
            assert status == 0 and after == before, ("active plane", depth)
            for invalid in (0, 9, -1):
                status, after = run(raw, icon_slot, before, x=1, y=2, mode=0,
                                    depth=depth, declared_depth=invalid)
                assert status == 0 and after == before, ("depth", invalid)
        if depth < 8:
            # Even a high-colour pixel at the final row must reject
            # BEFORE any earlier low-colour row can be drawn.
            high = bytearray(fixtures[2])
            high[-1] = 128
            highbank = parse_bank(build_bank((bytes(high),) * 4))
            before = planar(bytes([7 % palette] * (WIDTH * HEIGHT)), depth)
            for raw, _ in variants:
                status, after = run(raw, highbank.icon(1), before,
                                    x=0, y=0, mode=0, depth=depth)
                assert status == 0 and after == before, ("high plane", depth)
    # Exact legacy 8-plane equivalence for a sample including high palette bits.
    legacy_raw, _ = emit_ficon16_shifted_cpu(opt020=False)
    icons = tuple(bytes(rng.randrange(256) for _ in range(256)) for _ in range(4))
    bank = parse_bank(build_bank(icons))
    for x, y in positions:
        for mode in (0, 1):
            before = planar(bytes(rng.randrange(256) for _ in range(
                WIDTH * HEIGHT)), 8)
            old_status, old_after = run(legacy_raw, bank.icon(4), before,
                                         x=x, y=y, mode=mode, depth=8)
            for raw, _ in variants:
                status, after = run(raw, bank.icon(4), before,
                                    x=x, y=y, mode=mode, depth=8)
                assert status == old_status == 1 and after == old_after, (
                    "legacy depth8 drift", x, y, mode)
    print("G2 FICON 16x16 1..8 PLANES NATIVE CPU MC68020 PASS",
          cases, "oracle cases", len(positions) * 2 * len(variants),
          "legacy depth8 comparisons")
    print("Both normal and 020 BFINS kernels; no AP20 or WinUAE/Compiler Gate")


if __name__ == "__main__":
    main()
