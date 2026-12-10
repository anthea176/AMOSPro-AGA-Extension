#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 source-pinned P2a formatter: real P0f/P0j pair, trusted hotspots/limits.

Exec/AMOS and bank services are modeled in Unicorn MC68020, with two
independent placements. Hotspot WORDs are supplied by a HOST fixture
parsed from the original AGBO banks, not yet authenticated natively.
No claim of a completed public Col route or Gates B/C/D/DMA.
"""
from __future__ import annotations

from struct import Struct, pack, unpack
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_col_pair_128_emit import emit as pair_emit, ENTRY as PAIR_ENTRY
from m19_g5_015_bob_col_pair_chip_128_emit import emit as chip_emit, ENTRY as CHIP_ENTRY
from m19_g5_015_bob_col_pair_geometry_128_emit import (
    emit, ENTRY, source_verified_variant, OUTPUT_BYTES, HISTORICAL_SHA256)
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_015_bob_col_pair_chip_128_cpu import invoke as read_pair
from m19_p0a_multi_bob_abk import parse_payload
from test_m5_generic import AMOS, DR, AR, STACK, STOP

SCREEN = 0x58000
PAIR = 0x5D000
HOT = 0x5E000
LIMITS = 0x5F000
OUT = 0x60000
SENTINEL = b"\xA5" * OUTPUT_BYTES
DESC = Struct(">6i4I")
assert DESC.size == 40


def prepare(layout):
    m, _ = loaded(layout)
    cb = m.labels["p5i_b7_callback_entry"]
    explicit = m.labels["explicit_image_resolve_entry"]
    raw, labels, _ = p5li_emit(
        m.bank_delta, m.guard_delta,
        cb - m.labels["registry_state"],
        cb - m.labels["registry_close_entry"])
    pair, pl, _ = pair_emit(raw, labels, source_prefix=raw,
                             with_dispatcher=False)
    chip, cl, _ = chip_emit(
        pair, labels, source_prefix=raw,
        pair_entry=pl[PAIR_ENTRY], resolver_delta=cb - explicit,
        with_dispatcher=False)
    code, gl, receipt = emit(chip, source_prefix=raw,
                             with_dispatcher=False)
    assert code.startswith(chip) and receipt["max_id"] == 128
    assert receipt["output_bytes"] == 80
    m.uc.mem_write(m.frame_base, relocate(code, m.frame_base, {}, m.uc))
    m.uc.ctl_remove_cache(m.frame_base, m.frame_base + len(code))
    m.frame_labels.update(pl)
    m.frame_labels.update(cl)
    m.frame_labels.update(gl)
    return m, receipt


def run(m, a, b, pair, hotspots, *, screen=(640, 480), limits=None,
        limit_ptr=LIMITS,count=9000000):
    m.uc.mem_write(PAIR, bytes(pair))
    m.uc.mem_write(SCREEN, pack(">2I", *screen))
    m.uc.mem_write(HOT, pack(">4h", *hotspots))
    table = bytes(129 * 16) if limits is None else bytes(limits)
    assert len(table) == 129 * 16
    m.uc.mem_write(LIMITS, table)
    m.uc.mem_write(OUT, SENTINEL)
    for i, reg in enumerate(DR):
        m.uc.reg_write(reg, 0x151000 + i)
    for i, reg in enumerate(AR[:7]):
        m.uc.reg_write(reg, 0x42000 + i * 256)
    m.uc.reg_write(AR[5], AMOS)
    for reg, value in ((DR[0], a), (DR[1], b), (AR[0], PAIR),
                       (AR[1], SCREEN), (AR[3], HOT), (AR[4], limit_ptr),
                       (AR[6], OUT)):
        m.uc.reg_write(reg, value & 0xFFFFFFFF)
    saved = {reg: m.uc.reg_read(reg) for reg in DR + AR[:7]
             if reg not in (DR[2], DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR, 0x2000)
    m.uc.reg_write(AR[7], STACK)
    m.put(STACK, STOP)
    try:
        m.uc.emu_start(m.frame_base + m.frame_labels[ENTRY], STOP,
                       count=count)
    except Exception as exc:
        raise AssertionError(("G5 pair descriptor native fault",
             str(exc), hex(m.uc.reg_read(UC_M68K_REG_PC)))) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC) == STOP
    assert m.a(7) == STACK + 4
    for reg, value in saved.items():
        assert m.uc.reg_read(reg) == value, ("AMOS ABI", reg)
    assert m.d(2) == 0 and m.d(3) in (0, 1)
    return m.d(3), bytes(m.uc.mem_read(OUT, OUTPUT_BYTES))


def verify_descriptors(pair, hotspots, output, screen=(640, 480),
                       limits=None):
    for i in range(2):
        obj = unpack(">6I", pair[i * 60:i * 60 + 24])
        image = unpack(">9I", pair[i * 60 + 24:i * 60 + 60])
        x, y = obj[2:4]
        hx, hy = hotspots[2 * i:2 * i + 2]
        origin_x, origin_y = x - hx, y - hy
        width, height, stride, mask = image[2], image[3], image[4], image[1]
        l, t = max(0, origin_x), max(0, origin_y)
        r, b = min(screen[0], origin_x + width), min(screen[1], origin_y + height)
        if limits is not None:
            for zone in (0, (65, 128)[i]):
                off = zone * 16
                zone_rect = unpack(">4i", limits[off:off + 16])
                if zone_rect != (0, 0, 0, 0):
                    l, t = max(l, zone_rect[0]), max(t, zone_rect[1])
                    r, b = min(r, zone_rect[2]), min(b, zone_rect[3])
        if l >= r or t >= b:
            l = t = r = b = 0
        actual = DESC.unpack(output[i * 40:(i + 1) * 40])
        expected = (l, t, r, b, origin_x, origin_y,
                    width, height, stride, mask)
        assert actual == expected, (i, actual, expected)


def check():
    assert len(HISTORICAL_SHA256) == 64
    assert len(source_verified_variant()) > 0
    checks = 2
    for layout in ("interpreted", "compiled"):
        m, receipt = prepare(layout)
        assert receipt["public"].startswith("PENDING")
        assert m.public_compat("p5k_boot_entry") == 1
        for ident, bank, x, y in ((65, 10, 27, 41), (128, 11, 33, 43)):
            assert m.run_select(bank) == 1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident, image=1, x=x, y=y) == 1
        assert m.public_compat("p5k_bob_draw_entry") == 1
        checks += 6
        ok, pair = read_pair(m, 65, 128)
        assert ok == 1 and len(pair) == 120
        a = parse_payload(m.bank_payload(10)).image(1)
        b = parse_payload(m.bank_payload(11)).image(1)
        hot = (a.hotspot_x, a.hotspot_y, b.hotspot_x, b.hotspot_y)
        status, out = run(m, 65, 128, pair, hot)
        assert status == 1
        verify_descriptors(pair, hot, out)
        checks += 4

        limits = bytearray(129 * 16)
        limits[:16] = pack(">4i", 25, 30, 200, 200)
        limits[128 * 16:129 * 16] = pack(">4i", 31, 40, 100, 100)
        status, out = run(m, 65, 128, pair, hot, limits=limits)
        assert status == 1
        verify_descriptors(pair, hot, out, limits=limits)
        checks += 3
        status,out=run(m,65,128,pair,hot,limits=limits,limit_ptr=0)
        assert status==1
        verify_descriptors(pair,hot,out)
        checks+=2

        assert run(m, 65, 128, pair, hot, screen=(0, 480)) == (0, SENTINEL)
        assert run(m, 65, 128, pair, hot, screen=(0xFFFFFFFF, 480)) == (0, SENTINEL)
        checks += 2
        for ai, bi in ((0, 128), (65, 129), (65, 65)):
            assert run(m, ai, bi, pair, hot) == (0, SENTINEL)
            checks += 1
        # CPU-only negative fixture: intentionally corrupted trusted input.
        forged = bytearray(pair)
        forged[8:12] = pack(">I", 0x7FFFFFFF)
        assert run(m, 65, 128, forged, (-32768, 0, 0, 0)) == (
            0, SENTINEL)
        checks += 1
        forged = bytearray(pair)
        forged[8:12] = pack(">I", 0x7FFFFFFF)
        assert run(m, 65, 128, forged, (-1, 0, 0, 0)) == (
            0, SENTINEL)
        checks += 1
    print("G5_015_P2A_SOURCE_GEOMETRY_128_MC68020_CPU_PASS", checks,
          dict(layouts=2, bank_provenance="real P0f/P0j source pair",
               hotspots="trusted host fixture, native authentication pending",
               global_local_limit="trusted 129-entry fixture",
               original_emitter_unchanged=True, signed_overflow=True,
               public="PENDING", BCD_DMA="NOT EXECUTED"), flush=True)
    return checks


if __name__ == "__main__":
    check()
