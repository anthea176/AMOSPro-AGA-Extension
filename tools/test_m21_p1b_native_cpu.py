#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""M21-P1b source VASM + real MC68020 instructions with fake OS calls.

Tests one Intuition-owned STANDARD screen and a DETACHED owned second
Bitmap/RasInfo, failed allocations and retryable CloseScreen failures.
No DPF publication, no real AmigaOS/WinUAE/AMOS execution.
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

SRC = Path(__file__).resolve().parents[1] / "src/native/m21/M21_P1B_DPF_PREPARE_MC68020.s"
CODE, STOP, GFX, INTUI = 0x100000, 0x10000, 0x24000, 0x26000
CTX, SCREEN, RAS1, BMP1, BMP2, STACK = 0x50000, 0x56000, 0x57000, 0x58000, 0x59000, 0xf00000
D = (UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2, UC_M68K_REG_D3,
     UC_M68K_REG_D4, UC_M68K_REG_D5, UC_M68K_REG_D6, UC_M68K_REG_D7)
A = (UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2, UC_M68K_REG_A3,
     UC_M68K_REG_A4, UC_M68K_REG_A5, UC_M68K_REG_A6, UC_M68K_REG_A7)
OS_VECTORS = {(INTUI-612): "open", (INTUI-66): "close", (GFX-792): "mode",
              (GFX-918): "alloc", (GFX-960): "attr",
              (GFX-228): "wait", (GFX-924): "free"}


def assemble(vasm: Path) -> bytes:
    assert SRC.read_text(encoding="ascii").startswith("; AGA_NATIVE_MIN_CPU: MC68020\n")
    with TemporaryDirectory(prefix="m21_p1b_") as folder:
        paths = []
        for iteration in range(2):
            out = Path(folder) / f"p1b_{iteration}.bin"
            run([str(vasm), "-Fbin", "-m68020", "-no-opt", "-quiet",
                 "-o", str(out), str(SRC)], check=True, timeout=100)
            paths.append(out.read_bytes())
        assert paths[0] == paths[1], "Non-reproducible VASM output"
        assert paths[0][:2] == b"\x60\x00" and paths[0][4:6] == b"\x60\x00", "Entry 0/4 ABI broken"
        assert 32 <= len(paths[0]) < 4096
        print("M21_P1B_VASM_REPRO_PASS", len(paths[0]), sha256(paths[0]).hexdigest(), flush=True)
        return paths[0]


@dataclass
class Config:
    mode: int = 0x21000
    w1: int = 320
    h1: int = 256
    d1: int = 4
    w2: int = 352
    h2: int = 288
    d2: int = 4


class Machine:
    def __init__(self, binary: bytes, config: Config = None):
        self.binary = binary
        self.config = config or Config()
        self.uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0, 0x1000000)
        self.uc.mem_write(CODE, binary)
        self.uc.mem_write(STOP, b"\x4e\x71")
        for addr in OS_VECTORS:
            self.uc.mem_write(addr, b"\x4e\x75")
        self.uc.mem_write(GFX+16, pack(">H", 960))
        self.uc.mem_write(GFX+20, pack(">H", 40))
        self.uc.mem_write(INTUI+16, pack(">H", 612))
        self.uc.mem_write(INTUI+20, pack(">H", 40))
        self.memput(SCREEN+44+36, RAS1)
        self.memput(RAS1+4, BMP1)
        self.uc.mem_write(BMP1, pack(">HHBBH", 40, 256, 0, 4, 0))
        c = self.config
        for off, val in ((32, c.mode), (36, c.w1), (40, c.h1), (44, c.d1),
                         (48, c.w2), (52, c.h2), (56, c.d2)):
            self.memput(CTX+off, val)
        self.events = []
        self.bitmap_alive = self.screen_alive = False
        self.fail_open = self.fail_alloc = self.fail_mode = False
        self.fail_close_once = False
        self.fail_bitmap_attr = ""
        self.mode_already_dual = False
        self.uc.hook_add(UC_HOOK_CODE, self.os_call, begin=min(OS_VECTORS), end=max(OS_VECTORS))

    def memput(self, address: int, value: int):
        self.uc.mem_write(address, pack(">I", value & 0xffffffff))

    def read(self, address: int):
        return unpack(">I", self.uc.mem_read(address, 4))[0]

    def reg(self, register):
        return self.uc.reg_read(register)

    def set(self, register, value):
        self.uc.reg_write(register, value & 0xffffffff)

    def os_call(self, uc, address, size, user):
        if address not in OS_VECTORS:
            return
        func = OS_VECTORS[address]
        self.events.append(func)
        if func in ("open", "close"):
            assert self.reg(A[6]) == INTUI
        else:
            assert self.reg(A[6]) == GFX
        if func == "open":
            assert self.reg(A[0]) == 0
            tags, ptr = {}, self.reg(A[1])
            for _ in range(10):
                tag = self.read(ptr)
                if tag == 0:
                    break
                tags[tag] = self.read(ptr+4)
                ptr += 8
            else:
                raise AssertionError("OpenScreen tags are unterminated")
            c = self.config
            assert tags == {0x80000023:c.w1, 0x80000024:c.h1,
                            0x80000025:c.d1, 0x80000032:c.mode,
                            0x80000028:tags[0x80000028], 0x8000003b:1}
            assert tags[0x80000028] != 0
            result = 0 if self.fail_open else SCREEN
            if result:
                self.screen_alive = True
                self.uc.mem_write(SCREEN+44+32, pack(">H", 0x400 if self.mode_already_dual else 0))
        elif func == "close":
            assert self.reg(A[0]) == SCREEN and self.screen_alive
            if self.fail_close_once:
                self.fail_close_once = False
                result = 0
            else:
                self.screen_alive = False
                result = 1
        elif func == "mode":
            assert self.reg(A[0]) == SCREEN+44
            result = 0xffffffff if self.fail_mode else self.config.mode
        elif func == "alloc":
            c = self.config
            assert (self.reg(D[0]),self.reg(D[1]),self.reg(D[2]),self.reg(D[3])) == (c.w2,c.h2,c.d2,3)
            assert self.reg(A[0]) == 0
            result = 0 if self.fail_alloc else BMP2
            if result:
                self.bitmap_alive = True
                stride = (c.w2 + 31) // 32 * 4
                self.uc.mem_write(BMP2, pack(">HHBBH", stride, c.h2, 0, c.d2, 0))
        elif func == "attr":
            assert self.reg(A[0]) == BMP2 and self.bitmap_alive
            c, which = self.config, self.reg(D[1])
            result = {0:c.h2,4:c.d2,8:c.w2,12:10}[which]
            if self.fail_bitmap_attr == "width" and which == 8: result = c.w2-1
            if self.fail_bitmap_attr == "height" and which == 0: result = c.h2-1
            if self.fail_bitmap_attr == "depth" and which == 4: result = 5
            if self.fail_bitmap_attr == "flags" and which == 12: result = 2
            if self.fail_bitmap_attr == "stride" and which == 12:
                self.uc.mem_write(BMP2, b"\x00\x00")
        elif func == "wait":
            assert not self.screen_alive and self.bitmap_alive
            result = 0
        elif func == "free":
            assert self.reg(A[0]) == BMP2 and self.bitmap_alive and not self.screen_alive
            self.bitmap_alive = False
            result = 0
        else:
            raise AssertionError("Unsupported OS call")
        self.set(D[0], result)
        self.set(D[1], 0xdeadbeef)
        self.set(A[0], 0xbad000)
        self.set(A[1], 0xbad100)

    def call(self, entry: int):
        for i, reg in enumerate(D):
            self.set(reg, 0x12340000 + i)
        for i, reg in enumerate(A[:5]):
            self.set(reg, 0x56780000 + i)
        self.set(A[0], CTX)
        self.set(A[5], INTUI)
        self.set(A[6], GFX)
        self.set(UC_M68K_REG_SR, 0x2000)
        self.set(A[7], STACK)
        self.memput(STACK, STOP)
        before = {reg: self.reg(reg) for reg in D[2:] + A[:7]}
        self.uc.emu_start(CODE + entry, STOP, count=1000000)
        assert self.reg(UC_M68K_REG_PC) == STOP
        assert self.reg(A[7]) == STACK + 4
        for reg, value in before.items():
            assert self.reg(reg) == value, (reg, hex(value), hex(self.reg(reg)))
        return tuple(v if v < 0x80000000 else v-0x100000000 for v in (self.reg(D[0]), self.reg(D[1])))


class NativeTests(unittest.TestCase):
    binary = b""

    def test_prepare_close_and_reopen_independent_strides(self):
        for c in (Config(), Config(0x11000, 320, 200, 2, 384, 288, 3),
                  Config(0x29000, 640, 256, 4, 704, 288, 4)):
            with self.subTest(c=c):
                m = Machine(self.binary, c)
                self.assertEqual(m.call(0), (1, 0))
                self.assertEqual(m.read(CTX), 1)
                self.assertEqual(m.read(CTX+4), SCREEN)
                self.assertEqual(m.read(CTX+8), BMP2)
                self.assertEqual(m.read(CTX+12), SCREEN+44)
                self.assertEqual(m.read(CTX+16), RAS1)
                self.assertEqual(m.read(CTX+64), 0)
                self.assertEqual(m.read(CTX+68), BMP2)
                self.assertEqual(m.read(CTX+72), 0)
                self.assertEqual(m.read(CTX+76), c.w2)
                self.assertEqual(m.read(CTX+80), c.h2)
                self.assertEqual(m.read(CTX+84), c.d2)
                self.assertEqual(m.read(CTX+88), 10)
                self.assertGreaterEqual(m.read(CTX+92)*8, c.w2)
                self.assertEqual(m.read(RAS1), 0)  # second RasInfo NOT linked yet
                self.assertEqual(m.call(4), (1, 0))
                self.assertEqual(m.read(CTX), 0)
                self.assertFalse(m.screen_alive or m.bitmap_alive)
                self.assertEqual(m.events[-3:], ["close", "wait", "free"])
                self.assertEqual(m.call(4), (0, 1))
                self.assertEqual(m.call(0), (1, 0))
                self.assertEqual(m.call(4), (1, 0))

    def test_preflight_bad_requests_no_os_calls(self):
        configs = [
            Config(d1=0), Config(d1=5), Config(d2=0), Config(d2=5),
            Config(w1=0), Config(w1=32768), Config(h1=0), Config(h1=32768),
            Config(w2=200), Config(h2=180), Config(w2=32768), Config(h2=32768),
        ]
        for c in configs:
            with self.subTest(c=c):
                m = Machine(self.binary, c)
                self.assertEqual(m.call(0), (0, 1))
                self.assertFalse(m.events)
                self.assertEqual(m.read(CTX), 0)

    def test_open_refuse_and_screen_validation_rollback(self):
        for flag, reason in (("fail_open", 2),("fail_mode",3),("mode_already_dual",3)):
            m = Machine(self.binary)
            setattr(m, flag, True)
            self.assertEqual(m.call(0), (0, reason))
            self.assertEqual(m.read(CTX), 0)
            self.assertFalse(m.screen_alive or m.bitmap_alive)
            if flag != "fail_open": self.assertEqual(m.events[-1], "close")

    def test_alloc_and_attribute_failures_are_fully_rolled_back(self):
        for fault in ("alloc", "width", "height", "depth", "flags", "stride"):
            with self.subTest(fault=fault):
                m = Machine(self.binary)
                if fault == "alloc":m.fail_alloc=True
                else:m.fail_bitmap_attr=fault
                self.assertEqual(m.call(0), (0, 4 if fault == "alloc" else 5))
                self.assertEqual(m.read(CTX), 0)
                self.assertFalse(m.screen_alive or m.bitmap_alive)
                if fault != "alloc": self.assertEqual(m.events[-3:],["close","wait","free"])

    def test_close_refusal_is_retryable_and_never_frees_pf2(self):
        m = Machine(self.binary)
        self.assertEqual(m.call(0), (1, 0))
        m.fail_close_once=True
        self.assertEqual(m.call(4), (-211, 6))
        self.assertEqual(m.read(CTX), 2)
        self.assertEqual(m.read(CTX+8), BMP2)
        self.assertTrue(m.screen_alive and m.bitmap_alive)
        self.assertEqual(m.call(0), (0, 1))  # never reopen when cleanup pending
        self.assertEqual(m.call(4), (1, 0))
        self.assertEqual(m.read(CTX), 0)
        self.assertFalse(m.screen_alive or m.bitmap_alive)

    def test_failed_alloc_close_refusal_keeps_state(self):
        m = Machine(self.binary)
        m.fail_alloc = m.fail_close_once = True
        self.assertEqual(m.call(0), (-211, 6))
        self.assertEqual(m.read(CTX), 2)
        self.assertTrue(m.screen_alive)
        self.assertFalse(m.bitmap_alive)
        self.assertEqual(m.call(4), (1, 0))
        self.assertEqual(m.read(CTX), 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vasm", type=Path, required=True)
    opt = parser.parse_args()
    NativeTests.binary = assemble(opt.vasm)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("M21_P1B_MC68020_PREP_CLOSE_MOCK_PASS", result.testsRun,
          "no actual Intuition screen/display created", flush=True)


if __name__ == "__main__":
    main()
