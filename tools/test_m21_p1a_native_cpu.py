#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Assemble and execute M21-P1a 68k with mocked graphics.library.

This verifies real MC68020 instructions, LVO ABI, bounds, registers and
rollback-free read-only behavior. It does NOT run real AmigaOS or WinUAE.
Builds only temporary -Fbin proof bytes; never changes installed Lib/ASC.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from subprocess import run
from tempfile import TemporaryDirectory
import unittest

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import (
    UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR,
    UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2,
    UC_M68K_REG_D3, UC_M68K_REG_D4, UC_M68K_REG_D5,
    UC_M68K_REG_D6, UC_M68K_REG_D7, UC_M68K_REG_A0,
    UC_M68K_REG_A1, UC_M68K_REG_A2, UC_M68K_REG_A3,
    UC_M68K_REG_A4, UC_M68K_REG_A5, UC_M68K_REG_A6, UC_M68K_REG_A7,
)

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src/native/m21/M21_P1A_DPF_MODE_SCAN_MC68020.s"
CODE, STOP, GFX, TABLE, STACK = 0x100000, 0x10000, 0x24000, 0x60000, 0xf00000
LVO_NEXT, LVO_GET = -732, -756
REG_D = [UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2,
         UC_M68K_REG_D3, UC_M68K_REG_D4, UC_M68K_REG_D5,
         UC_M68K_REG_D6, UC_M68K_REG_D7]
REG_A = [UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2,
         UC_M68K_REG_A3, UC_M68K_REG_A4, UC_M68K_REG_A5,
         UC_M68K_REG_A6, UC_M68K_REG_A7]
VOLATILE = (UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_A0, UC_M68K_REG_A1)


@dataclass(frozen=True)
class Mode:
    id: int
    flags: int
    depth: int
    available: bool = True
    disp_bytes: int = 56
    dims_bytes: int = 88
    disp_tag: int = 0x80000000
    dims_tag: int = 0x80001000


def assemble(vasm: Path) -> bytes:
    assert SRC.read_text(encoding="ascii").startswith("; AGA_NATIVE_MIN_CPU: MC68020\n")
    with TemporaryDirectory(prefix="m21_p1a_") as folder:
        paths = []
        for iteration in range(2):
            out = Path(folder) / f"p1a_{iteration}.bin"
            run([str(vasm), "-Fbin", "-m68020", "-no-opt", "-quiet",
                 "-o", str(out), str(SRC)], check=True, timeout=100)
            paths.append(out.read_bytes())
        assert paths[0] == paths[1], "Non-reproducible VASM output"
        assert 32 <= len(paths[0]) < 4096
        print("M21_P1A_VASM_REPRO_PASS", len(paths[0]), sha256(paths[0]).hexdigest(), flush=True)
        return paths[0]


class Machine:
    def __init__(self, binary: bytes, modes: list[Mode], capacity=8,
                 gfx_version=39, table_address=TABLE, lib_address=GFX):
        self.modes, self.next_index = modes, 0
        self.last = None
        self.next_calls = self.data_calls = 0
        self.uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0, 0x1000000)
        self.uc.mem_write(CODE, binary)
        self.uc.mem_write(STOP, b"\x4e\x71")
        for offset in (LVO_NEXT, LVO_GET):
            self.uc.mem_write(GFX+offset, b"\x4e\x75")
        self.uc.mem_write(GFX+16, pack(">H", 756))
        self.uc.mem_write(GFX+20, pack(">H", gfx_version))
        self.uc.mem_write(TABLE, b"\xa5" * (64 * 12))
        for i, reg in enumerate(REG_D):
            self.uc.reg_write(reg, 0x11000000 + i)
        for i, reg in enumerate(REG_A[:-1]):
            self.uc.reg_write(reg, 0x22000000 + i)
        self.uc.reg_write(UC_M68K_REG_A6, lib_address)
        self.uc.reg_write(UC_M68K_REG_A0, table_address)
        self.uc.reg_write(UC_M68K_REG_D0, capacity)
        self.uc.reg_write(UC_M68K_REG_SR, 0x2000)
        self.uc.reg_write(UC_M68K_REG_A7, STACK)
        self.uc.mem_write(STACK, pack(">I", STOP))
        self.before = {reg: self.uc.reg_read(reg) for reg in REG_D[3:] + REG_A[:-1]}
        self.uc.hook_add(UC_HOOK_CODE, self.os_call, begin=GFX+LVO_GET, end=GFX+LVO_NEXT)

    def set(self, register, value):
        self.uc.reg_write(register, value & 0xffffffff)

    def get(self, register):
        return self.uc.reg_read(register)

    def u32(self, address):
        return unpack(">I", self.uc.mem_read(address, 4))[0]

    def os_call(self, uc, address, size, user):
        if address == GFX + LVO_NEXT:
            previous = self.get(REG_D[0])
            if self.next_index == 0:
                assert previous == 0xffffffff
            else:
                assert previous == self.last
            if self.next_index < len(self.modes):
                result = self.modes[self.next_index].id
                self.last = result
                self.next_index += 1
            else:
                result = 0xffffffff
            self.next_calls += 1
        elif address == GFX + LVO_GET:
            assert self.get(REG_A[0]) == 0  # full ID with null handle
            size, tag, modeid = (self.get(REG_D[0]), self.get(REG_D[1]), self.get(REG_D[2]))
            assert (size, tag) in ((64, 0x80000000), (88, 0x80001000))
            assert self.modes
            mode = self.modes[self.next_index - 1]
            assert modeid == mode.id
            destination = self.get(REG_A[1])
            payload = bytearray(size)
            if tag == 0x80000000:
                payload[:4] = pack(">I", mode.disp_tag)
                payload[16:18] = pack(">H", 0 if mode.available else 1)
                payload[18:22] = pack(">I", mode.flags)
                result = mode.disp_bytes
            else:
                payload[:4] = pack(">I", mode.dims_tag)
                payload[16:18] = pack(">H", mode.depth)
                result = mode.dims_bytes
            self.uc.mem_write(destination, bytes(payload))
            self.data_calls += 1
        else:
            raise AssertionError(f"Unexpected OS call {address:#x}")
        # Amiga library ABI: OS may clobber D0,D1,A0,A1.
        self.set(REG_D[0], result)
        self.set(REG_D[1], 0xdeadbeef)
        self.set(REG_A[0], 0xbad000)
        self.set(REG_A[1], 0xbad100)

    def run(self):
        self.uc.emu_start(CODE, STOP, count=2000000)
        assert self.get(UC_M68K_REG_PC) == STOP
        assert self.get(REG_A[7]) == STACK + 4
        for reg, before in self.before.items():
            assert self.get(reg) == before, (reg, hex(before), hex(self.get(reg)))
        result = tuple(self.get(reg) if self.get(reg) < 0x80000000
                       else self.get(reg) - 0x100000000 for reg in REG_D[:3])
        data = bytes(self.uc.mem_read(TABLE, 64*12))
        return result, data


class NativeTests(unittest.TestCase):
    binary = b""

    def test_32bit_mode_ids_and_true_os_results(self):
        modes = [Mode(0x00000400, 2, 6), Mode(0x00021400, 0x10002, 8),
                 Mode(0x00021000, 0x10000, 8)]
        m = Machine(self.binary, modes)
        self.assertEqual(m.run()[0], (2, 3, 0))
        data = bytes(m.uc.mem_read(TABLE, 24))
        self.assertEqual(data, pack(">IIHHIIHH",
                                    0x400, 2, 6, 0, 0x21400, 0x10002, 8, 0))
        self.assertEqual((m.next_calls, m.data_calls), (4, 5))

    def test_no_modes(self):
        m = Machine(self.binary, [])
        self.assertEqual(m.run()[0], (0, 0, 0))
        self.assertEqual(m.data_calls, 0)

    def test_bad_args_never_write_or_call_os(self):
        for cap, addr, status in ((0, TABLE, -1), (65, TABLE, -1),
                                  (8, 0, -1), (8, TABLE+1, -1),
                                  (8, TABLE, -2)):
            m = Machine(self.binary, [Mode(0x21400, 2, 8)], cap,
                        gfx_version=38 if status == -2 else 39,
                        table_address=addr)
            self.assertEqual(m.run()[0], (0, 0, status))
            self.assertEqual((m.next_calls, m.data_calls), (0, 0))
            self.assertEqual(bytes(m.uc.mem_read(TABLE, 768)), b"\xa5" * 768)

    def test_capacity_bounded_and_partial(self):
        m = Machine(self.binary, [Mode(i + 0x21000, 2, 8) for i in range(80)], 1)
        self.assertEqual(m.run()[0], (1, 1, 1))
        m = Machine(self.binary, [Mode(i + 0x21000, 2, 8) for i in range(80)], 64)
        self.assertEqual(m.run()[0], (64, 64, 1))
        self.assertEqual(m.data_calls, 128)

    def test_all_rejections(self):
        bad = [Mode(1, 0, 8), Mode(2, 2|8, 8), Mode(3, 2|0x1000, 8),
               Mode(4, 2|0x80000000, 8), Mode(5, 2, 8, False),
               Mode(6, 2, 0), Mode(7, 2, 9),
               Mode(8, 2, 8, True, 21), Mode(9, 2, 8, True, 56, 17),
               Mode(10, 2, 8, True, 56, 88, 0xbeef),
               Mode(11, 2, 8, True, 56, 88, 0x80000000, 0xbeef)]
        m = Machine(self.binary, bad)
        self.assertEqual(m.run()[0], (0, 11, 0))
        self.assertEqual(bytes(m.uc.mem_read(TABLE, 768)), b"\xa5" * 768)

    def test_duplicate_and_budget(self):
        m = Machine(self.binary, [Mode(0x400, 2, 6), Mode(0x400, 2, 6)])
        self.assertEqual(m.run()[0], (1, 1, 2))  # repeated ID is not a new visited ID
        m = Machine(self.binary, [Mode(i, 0, 8) for i in range(1100)])
        self.assertEqual(m.run()[0], (0, 1024, 2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vasm", type=Path, required=True)
    opt = parser.parse_args()
    NativeTests.binary = assemble(opt.vasm)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("M21_P1A_MC68020_MOCKED_OS_PASS", result.testsRun,
          "real 68k under Unicorn; not AmigaOS/WinUAE", flush=True)


if __name__ == "__main__":
    main()
