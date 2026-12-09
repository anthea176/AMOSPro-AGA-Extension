#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15: execute native Bob Blit (no persistent Bob) on real B7 bytes.

Unicorn MC68020; Exec, SafePort, graphics and DMA are mocked. Test source
painting and AMOS ABI, NOT real WinUAE Runtime B or Compiler C.
"""
from __future__ import annotations

from struct import pack
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5ah_rjsr_witness_b7_getter_emit import RJSR
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_agbo_b8_128_emit import emit as agbo_emit
from m19_g5_015_bob_blit_128_emit import emit, ENTRY, NAME
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_p0d_safe_bank_blit_native import oracle
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0j_swap_barrier_gate_a import READY
from test_m5_generic import AMOS, DR, AR, STACK, STOP

ARG = 0x5C000


def prepare(layout):
    m, _ = loaded(layout)
    cb = m.labels["p5i_b7_callback_entry"]
    raw, labels, _ = p5li_emit(
        m.bank_delta, m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    marker = len(raw)
    agbo, _, _ = agbo_emit(
        raw+RJSR, labels, source_prefix=raw, b7_labels=m.labels,
        rjsr_at=marker, with_dispatcher=False)
    code, all_labels, meta = emit(
        agbo, labels, source_prefix=raw, with_dispatcher=False)
    assert code.startswith(agbo) and meta["bob_capacity"] == 128
    patched = bytearray(code)
    patched[marker:marker+6] = bytes.fromhex("4eb9")+pack(">I", m.entry)
    m.uc.mem_write(m.frame_base, relocate(bytes(patched), m.frame_base, {}, m.uc))
    m.uc.ctl_remove_cache(m.frame_base, m.frame_base+len(code))
    m.frame_labels.update(all_labels)
    return m, meta


def blit(m, image, x, y, *, owner=AMOS, count=35000000):
    for i, reg in enumerate(DR):
        m.uc.reg_write(reg, 0x184000+i)
    for i, reg in enumerate(AR[:7]):
        m.uc.reg_write(reg, 0x44000+256*i)
    m.uc.reg_write(AR[5], owner)
    m.uc.reg_write(AR[3], ARG)
    m.uc.reg_write(DR[3], y & 0xFFFFFFFF)
    m.put(ARG, x & 0xFFFFFFFF)
    m.put(ARG+4, image & 0xFFFFFFFF)
    original = {r: m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR, 0x2000)
    m.uc.reg_write(AR[7], STACK)
    m.put(STACK, STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY], STOP, count=count)
    except Exception as exc:
        raise AssertionError(("G5 Bob Blit native", str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-14:], m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC) == STOP
    assert m.a(7) == STACK+4
    assert m.a(3) == ARG+8
    for reg, value in original.items():
        if reg in (DR[2], DR[3], AR[3]):
            continue
        assert m.uc.reg_read(reg) == value, ("AMOS register",reg)
    assert m.d(2) == 0 and m.d(3) in (0, 1)
    return m.d(3)


def check():
    count = 0
    for layout in ("interpreted", "compiled"):
        m, receipt = prepare(layout)
        assert tuple(receipt["signatures"]) == (NAME,)
        assert blit(m, 1, 5, 7) == 0  # P5d/P5k not booted.
        assert m.public_compat("p5k_boot_entry") == 1
        # The source-linked fixture can retain the P0a bank selected at
        # construction. Explicitly select bank 10; do not assume NONE.
        assert m.run_select(10) == 1
        before = m.read_back()
        front = tuple(bytes(m.uc.mem_read(p, len(before[i])))
                      for i, p in enumerate(m.screen_planes))
        assert blit(m, 0, 5, 7) == 0
        assert blit(m, 4097, 5, 7) == 0
        assert blit(m, 1, 32768, 7) == 0
        assert blit(m, 1, 5, -32769) == 0
        assert blit(m, 1, 5, 7, owner=AMOS+0x2000) == 0
        assert m.read_back() == before and m.status() == 0
        count += 7

        img = parse_payload(m.bank_payload(10)).image(1)
        expected = oracle(before, img, 5, 7)
        assert blit(m, 1, 5, 7) == 1, (layout, m.calls[-12:])
        assert m.status() == READY and m.read_back() == expected
        assert tuple(bytes(m.uc.mem_read(p, len(before[i])))
                     for i, p in enumerate(m.screen_planes)) == front
        assert blit(m, 1, 5, 7) == 0  # READY: cannot draw twice.
        assert m.read_back() == expected
        count += 5

        assert m.invoke_guard("swap") == 1 and m.status() == 0
        assert m.run_select(11) == 1
        before = m.read_back()
        img = parse_payload(m.bank_payload(11)).image(1)
        expected = oracle(before, img, -2, 1)
        assert blit(m, 1, -2, 1) == 1
        assert m.read_back() == expected
        assert m.status() == READY
        count += 4

    print("G5_015_PUBLIC_BOB_BLIT_P5D_B8_B7_128_MC68020_CPU_PASS", count,
          dict(layouts=2, immediate=True, source_B7=True, no_implicit_swap=True,
               A3_eight_bytes=True, READY_blocks_reentry=True,
               snapshots_preserved=True, OS_DMA="MODELED",
               B_C_D="NOT EXECUTED"), flush=True)
    return count


if __name__ == "__main__":
    check()
