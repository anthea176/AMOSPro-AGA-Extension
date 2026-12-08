#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5e real emitted MC68020 read-only P1e/P2d guards; modeled Exec.

The P1e and P2d operations here are PRE-FLIGHT ONLY. No AP20 link, bank
mutation, GPU/Blitter, Swap, B8 background or Close/End public execution.
"""
from __future__ import annotations

from struct import pack, unpack
from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR
from m19_g5_object_consumers_128_emit import emit, COUNT, ISLAND_BYTES
from test_m19_g5_object_lifecycle_cpu import machine, GUARD
from test_m19_p0e_object_table_native import (
    invoke, DR, AR, EXEC, STOP, STACK, OWNER, OTHER, OUTPUT, CANARY,
)

SOURCE = 0x740000
GEN = 0x53
BANK_HEAD = 0x770000
SIZE = 0x9800


def run_guard(uc, base, labels, kind, bank=10, *, owner=OWNER,
              source=SOURCE, generation=GEN, bank_head=BANK_HEAD, size=SIZE):
    assert kind in ("p1e_preflight_128_entry", "p2d_scan_128_entry")
    for n, register in enumerate(DR):
        uc.reg_write(register, 0x210000 + n)
    for n, register in enumerate(AR[:7]):
        uc.reg_write(register, 0x450000 + n * 0x100)
    uc.reg_write(AR[5], owner)
    if kind == "p1e_preflight_128_entry":
        for reg, value in ((DR[1], bank), (DR[4], source),
                           (DR[5], generation), (DR[6], bank_head),
                           (DR[7], size)):
            uc.reg_write(reg, value)
    prior = {r: uc.reg_read(r) for r in DR + AR[:7]}
    uc.reg_write(UC_M68K_REG_SR, 0x2000)
    uc.reg_write(AR[7], STACK)
    uc.mem_write(STACK, pack(">I", STOP))
    uc.emu_start(base + labels[kind], STOP, count=2_000_000)
    assert uc.reg_read(UC_M68K_REG_PC) == STOP
    assert uc.reg_read(AR[7]) == STACK + 4
    assert uc.reg_read(DR[2]) == 0
    for reg, before in prior.items():
        if reg not in (DR[2], DR[3]):
            assert uc.reg_read(reg) == before, (kind, "ABI", reg, before)
    result = uc.reg_read(DR[3])
    assert result in (0, 1, 2), result
    return result


def check():
    native, labels, meta = emit()
    assert native == emit()[0]
    assert labels["p2d_scan_128_entry"] < labels["p1e_preflight_128_entry"]
    assert meta["record_slots"] == COUNT == 128
    suffix = native[labels["p2d_scan_128_entry"]:]
    cs = Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020)
    instructions = list(cs.disasm(suffix, 0x10000))
    assert sum(i.size for i in instructions) == len(suffix)
    assert all(not i.mnemonic.startswith("dc.") for i in instructions)
    tests = 0

    for base, island in ((0x10000, 0x520000), (0x21000, 0x620000)):
        uc, os, root, shadow = machine(native, labels, base, island)
        stamps = base + labels["identity_stamp_table"]
        stamps_orig = bytes(uc.mem_read(stamps, 128 * 16))
        assert stamps_orig == bytes(128 * 16)
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 0
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry") == 0
        tests += 2

        assert invoke(uc, base, labels, "open")[0] == 1
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 1
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry") == 1
        tests += 3

        for ident, bank in ((1, 10), (64, 11), (65, 10), (127, 10), (128, 10)):
            assert invoke(uc, base, labels, "put", ident=ident,
                          bank=bank, image=3, x=ident-90, y=100-ident)[0] == 1
            if bank == 10:
                at = stamps + (ident-1) * 16
                uc.mem_write(at, pack(">IIII", SOURCE, GEN, BANK_HEAD, SIZE))
            tests += 1
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 2
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry") == 1
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry", bank=12) == 1
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry", bank=11) == 0
        tests += 4

        # The final slot (128) MUST be included; no truncated 64-slot scan.
        last = stamps + 127 * 16
        good = bytes(uc.mem_read(last, 16))
        uc.mem_write(last+4, pack(">I", GEN+1))
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry") == 0
        uc.mem_write(last, good)
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry") == 1
        tests += 2

        records = bytes(uc.mem_read(island, ISLAND_BYTES))
        before_stamps = bytes(uc.mem_read(stamps, 128*16))
        for invalid in (2, 0xffffffff):
            uc.mem_write(island + 127*24 + 16, pack(">I", invalid))
            assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 0
            assert run_guard(uc, base, labels, "p1e_preflight_128_entry") == 0
            tests += 2
        uc.mem_write(island, records)
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 2
        tests += 1

        # P0e root pointer and immutable allocation shadow must agree.
        uc.mem_write(root + 4, pack(">I", island+8))
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 0
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry") == 0
        uc.mem_write(root + 4, pack(">I", island))
        uc.mem_write(shadow + 4, pack(">I", island+16))
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 0
        uc.mem_write(shadow + 4, pack(">I", island))
        tests += 3

        assert run_guard(uc, base, labels, "p2d_scan_128_entry", owner=OTHER) == 0
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry", owner=OTHER) == 0
        os.type_calls = 0
        os.fail_type_index = 2
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 0
        assert run_guard(uc, base, labels, "p1e_preflight_128_entry") == 1  # subsequent successful TypeOfMem
        os.fail_type_index = 0
        tests += 4

        assert bytes(uc.mem_read(island, ISLAND_BYTES)) == records
        assert bytes(uc.mem_read(stamps, 128*16)) == before_stamps
        assert bytes(uc.mem_read(island-24,24)) == GUARD
        assert bytes(uc.mem_read(island+ISLAND_BYTES,24)) == GUARD
        tests += 4

        assert invoke(uc, base, labels, "reset")[0] == 1
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 1
        assert invoke(uc, base, labels, "close")[0] == 1
        assert run_guard(uc, base, labels, "p2d_scan_128_entry") == 0
        assert not os.live and os.free_calls == 1
        tests += 4

    assert tests == 2 * (2+3+5+4+2+5+3+4+4+4)
    print("G5_P5E_P1E_P2D_128_PRIVATE_MC68020_CPU_PASS", tests,
          dict(native_bytes=len(native), native_sha256=meta["native_sha256"],
               suffix_instructions=len(instructions),
               public_linkage="NOT LINKED; B/C/D NOT EXECUTED"), flush=True)


if __name__ == "__main__":
    check()
