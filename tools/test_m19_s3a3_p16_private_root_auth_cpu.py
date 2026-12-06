#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P16: exercise the exact, doubly assembled LIFE root guard on MC68020.

This CPU test checks the *private guard* only. The AP20 RBSR trampoline is
checked by the real P16 builder, not executed as a raw 68k opcode here.
No AMOS Runtime/Compiler, OS ownership, Copper PC or DMA proof.
"""
import argparse
import tempfile
from pathlib import Path
from struct import pack

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import *

from build_m19_s3a3_p16_private_entry_ap20_in_memory import (
    SOURCE, standalone, verified_source
)

ROOT = 0x80000
STACK = 0x1e0000
STOP = 0x30000
D = (UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2,
     UC_M68K_REG_D3, UC_M68K_REG_D4, UC_M68K_REG_D5,
     UC_M68K_REG_D6, UC_M68K_REG_D7)
A = (UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2,
     UC_M68K_REG_A3, UC_M68K_REG_A4, UC_M68K_REG_A5,
     UC_M68K_REG_A6)
CASES = (
    "valid", "valid_owner_busy", "null", "odd",
    "wrong_magic", "v14", "v16", "wrong_type", "empty_type"
)


def exercise(code, base, mode):
    u = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0, 0x200000)
    u.mem_write(base, code)
    u.mem_write(ROOT-56, bytes(56+2080))
    u.mem_write(ROOT-8, pack(">I", 0x41475350))
    u.mem_write(ROOT-4, pack(">I", 0x000f0858))
    u.mem_write(ROOT-42, pack(">H", 1))
    if mode == "wrong_magic":
        u.mem_write(ROOT-8, pack(">I", 0x41475351))
    if mode == "v14":
        u.mem_write(ROOT-4, pack(">I", 0x000e0854))
    if mode == "v16":
        u.mem_write(ROOT-4, pack(">I", 0x0010085c))
    if mode == "wrong_type":
        u.mem_write(ROOT-42, pack(">H", 2))
    if mode == "empty_type":
        u.mem_write(ROOT-42, pack(">H", 0))
    if mode == "valid_owner_busy":
        u.mem_write(ROOT+2076, pack(">I", 0x000b0000))
    before = bytes(u.mem_read(ROOT-56, 56+2080))
    before_code = bytes(u.mem_read(base, len(code)))
    for i, register in enumerate(D):
        u.reg_write(register, (0x12340000 + i * 0x10101) & 0xffffffff)
    a0 = 0 if mode == "null" else ROOT + 1 if mode == "odd" else ROOT
    u.reg_write(A[0], a0)
    for i, register in enumerate(A[1:], 1):
        u.reg_write(register, 0x90000 + i * 0x100)
    expected_d = tuple(u.reg_read(reg) for reg in D[1:])
    expected_a = tuple(u.reg_read(reg) for reg in A)
    u.mem_write(STACK-4, pack(">I", STOP))
    u.reg_write(UC_M68K_REG_A7, STACK-4)
    u.emu_start(base, STOP, count=200)
    assert u.reg_read(UC_M68K_REG_PC) == STOP, (hex(base), mode, "PC")
    expected = 1 if mode in ("valid", "valid_owner_busy") else 0
    assert u.reg_read(D[0]) == expected, (hex(base), mode, "D0")
    assert tuple(u.reg_read(reg) for reg in D[1:]) == expected_d
    assert tuple(u.reg_read(reg) for reg in A) == expected_a
    assert u.reg_read(UC_M68K_REG_A7) == STACK  # RTS consumes the 4-byte return address
    assert bytes(u.mem_read(ROOT-56, 56+2080)) == before
    assert bytes(u.mem_read(base, len(code))) == before_code
    return True


def negative_source_provenance(native):
    verified_source(native)
    with tempfile.TemporaryDirectory(prefix="m19_p16_negative_") as folder:
        folder = Path(folder)
        raw = (native / SOURCE).read_bytes()
        for old, new in ((b"$000f0858", b"$000e0854"),
                         (b"moveq #1,d0", b"moveq #2,d0")):
            assert old in raw
            (folder / SOURCE).write_bytes(raw.replace(old, new))
            try:
                verified_source(folder)
            except AssertionError:
                continue
            raise AssertionError("altered P16 source was accepted")
    return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", required=True, type=Path)
    parser.add_argument("--source-dir", type=Path, default=Path("src/native/m19_s3"))
    args = parser.parse_args()
    native = args.source_dir.resolve()
    code = standalone(args.vasm.resolve(), native)
    assert len(code) > 30
    n = 0
    for base in (0x10000, 0x12000):
        for case in CASES:
            exercise(code, base, case)
            n += 1
    assert negative_source_provenance(native) == 2
    print("M19_P16_PRIVATE_ROOT_AUTH_CPU_MC68020_PASS", n,
          "cases 2 source-negative mutations; not AP20 runtime or DMA")


if __name__ == "__main__":
    main()
