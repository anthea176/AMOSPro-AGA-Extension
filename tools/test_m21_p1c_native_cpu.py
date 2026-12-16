#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""M21-P1c VASM + true MC68020 instructions, mocked V39 OS/rollback.

Runs exact isolated modules P1b -> P1c attach -> detach -> P1b close.
Neither opens a physical screen nor proves dual playfield or 4+4 AGA.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory
import unittest

import test_m21_p1b_native_cpu as p1b
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A6, UC_M68K_REG_PC, UC_M68K_REG_SR

SRC = Path(__file__).resolve().parents[1] / "src/native/m21/M21_P1C_DPF_ATTACH_MC68020.s"
EXEC = 0x20000
P1C_CODE = p1b.CODE + 0x10000  # distinct executable address; no Unicorn TB-cache alias
CANDIDATE = 0x8400
p1b.OS_VECTORS.update({
    EXEC-132: "forbid", EXEC-138: "permit",
    p1b.GFX-756: "data", p1b.GFX-270: "tof",
    p1b.INTUI-378: "make", p1b.INTUI-390: "rethink",
})


def assemble(vasm: Path, *, aga44: bool = False) -> bytes:
    assert SRC.read_text(encoding="ascii").startswith("; AGA_NATIVE_MIN_CPU: MC68020\n")
    with TemporaryDirectory(prefix="m21_p1c_") as folder:
        results = []
        for n in range(2):
            out = Path(folder) / f"p1c_{n}.bin"
            args=[str(vasm), "-Fbin", "-m68020", "-no-opt", "-quiet"]
            if aga44:
                args.append("-DM21_P1E_AGA44=1")
            args += ["-o", str(out), str(SRC)]
            run(args, check=True, timeout=100)
            results.append(out.read_bytes())
        assert results[0] == results[1]
        assert results[0][:2] == b"\x60\x00" and results[0][4:6] == b"\x60\x00"
        assert 32 <= len(results[0]) < 4096
        print("M21_P1C_VASM_REPRO_PASS",
              "M21E44_CHIP_ONLY" if aga44 else "LEGACY_BASELINE",
              len(results[0]),sha256(results[0]).hexdigest(),flush=True)
        if not aga44:
            assert len(results[0])==944
            assert sha256(results[0]).hexdigest() == "880452d6fca2b9fca455fe2a9758af0cd2ddad2ede42ee68b0aa6b6782a2243b", "Old P1c 68k baseline must be byte-identical"
        return results[0]


class Machine(p1b.Machine):
    binary_b = b""
    binary_c = b""
    binary_aga44 = b""

    def __init__(self, *, depth1=2, depth2=1, mode=0x8000):
        c = p1b.Config(mode=mode, w1=640, h1=256, d1=depth1,
                       w2=704, h2=288, d2=depth2)
        super().__init__(self.binary_b, c)
        self.memput(4, EXEC)
        # NDK V39 gfxbase.i gb_ChipRevBits0=$EC, AA_ALICE=$04, AA_LISA=$08.
        # Default modeled chipset is non-AGA until explicitly set.
        self.uc.mem_write(p1b.GFX+236, b"\x00")
        self.uc.mem_write(EXEC+16, pack(">H", 900))
        self.uc.mem_write(EXEC+20, pack(">H", 40))
        self.forbidden = 0
        self.make_fail = 0
        self.rethink_fail = 0
        self.display_flags = 2
        self.available = True
        self.max_depth = 8
        self.modeid_in_db = 0x8400
        self.display_size = 56
        self.dimensions_size = 88
        self.set_hide_on_rethink = False
        self.data_calls = 0
        self.waits = 0

    def os_call(self, uc, address, size, user):
        name = p1b.OS_VECTORS.get(address)
        if name in ("open", "close", "mode", "alloc", "attr", "wait", "free"):
            assert self.forbidden == 0
            return super().os_call(uc, address, size, user)
        if name is None:
            return
        self.events.append(name)
        if name == "forbid":
            assert self.reg(p1b.A[6]) == EXEC and self.forbidden == 0, (name, hex(self.reg(p1b.A[6])), self.forbidden, self.events)
            self.forbidden += 1
            result = 0
        elif name == "permit":
            assert self.reg(p1b.A[6]) == EXEC and self.forbidden == 1, (name, hex(self.reg(p1b.A[6])), self.forbidden, self.events)
            self.forbidden -= 1
            result = 0
        elif name == "data":
            assert self.reg(p1b.A[6]) == p1b.GFX and not self.forbidden
            assert self.reg(p1b.A[0]) == 0
            buffer = self.reg(p1b.A[1])
            length, tag, mode = self.reg(p1b.D[0]), self.reg(p1b.D[1]), self.reg(p1b.D[2])
            assert mode == self.modeid_in_db
            assert (length, tag) in ((64, 0x80000000), (88, 0x80001000))
            payload = bytearray(length)
            payload[:4] = pack(">I", tag)
            if tag == 0x80000000:
                payload[16:18] = pack(">H", 0 if self.available else 1)
                payload[18:22] = pack(">I", self.display_flags)
                result = self.display_size
            else:
                payload[16:18] = pack(">H", self.max_depth)
                result = self.dimensions_size
            self.uc.mem_write(buffer, bytes(payload))
            self.data_calls += 1
        elif name == "make":
            assert self.reg(p1b.A[6]) == p1b.INTUI and not self.forbidden
            assert self.reg(p1b.A[0]) == p1b.SCREEN and self.screen_alive
            result = int(self.make_fail > 0)
            if self.make_fail:
                self.make_fail -= 1
        elif name == "rethink":
            assert self.reg(p1b.A[6]) == p1b.INTUI and not self.forbidden
            assert self.screen_alive
            if self.set_hide_on_rethink:
                w = int.from_bytes(self.uc.mem_read(p1b.SCREEN+44+32, 2), "big")
                self.uc.mem_write(p1b.SCREEN+44+32, pack(">H", w | 0x2000))
            result = int(self.rethink_fail > 0)
            if self.rethink_fail:
                self.rethink_fail -= 1
        elif name == "tof":
            assert self.reg(p1b.A[6]) == p1b.GFX and not self.forbidden
            self.waits += 1
            result = 0
        else:
            raise AssertionError(name)
        self.set(UC_M68K_REG_D0, result)
        self.set(UC_M68K_REG_D1, 0xdeadbeef)
        self.set(UC_M68K_REG_A0, 0xbad000)
        self.set(UC_M68K_REG_A1, 0xbad100)

    def prepare(self):
        assert super().call(0) == (1, 0)
        # Never overwrite previously executed 68k: Unicorn retains decoded
        # translation blocks across uc.mem_write() into the same PC.
        self.uc.mem_write(P1C_CODE, self.binary_c)
        self.memput(p1b.CTX+60, CANDIDATE)

    def close_from_p1b(self):
        return super().call(4)

    def call(self, entry):
        # Same ABI/register checks as the P1b Machine, with a different
        # never-before-executed code base, not a mutable code overlay.
        for i, reg in enumerate(p1b.D):
            self.set(reg, 0x12340000 + i)
        for i, reg in enumerate(p1b.A[:5]):
            self.set(reg, 0x56780000 + i)
        self.set(p1b.A[0], p1b.CTX)
        self.set(p1b.A[5], p1b.INTUI)
        self.set(p1b.A[6], p1b.GFX)
        self.set(UC_M68K_REG_SR, 0x2000)
        self.set(p1b.A[7], p1b.STACK)
        self.memput(p1b.STACK, p1b.STOP)
        before = {reg: self.reg(reg) for reg in p1b.D[2:] + p1b.A[:7]}
        self.uc.emu_start(P1C_CODE + entry, p1b.STOP, count=1000000)
        assert self.reg(UC_M68K_REG_PC) == p1b.STOP
        assert self.reg(p1b.A[7]) == p1b.STACK + 4
        for reg, value in before.items():
            assert self.reg(reg) == value, (reg, hex(value), hex(self.reg(reg)))
        values = (self.reg(p1b.D[0]), self.reg(p1b.D[1]))
        return tuple(v if v < 0x80000000 else v - 0x100000000 for v in values)

    def vpmodes(self):
        return int.from_bytes(self.uc.mem_read(p1b.SCREEN+44+32,2), "big")


class NativeTests(unittest.TestCase):
    def new(self, *, aga44=False, **kw):
        m = Machine(**kw)
        if aga44:
            m.binary_c = Machine.binary_aga44  # separate native 68k variant
        m.prepare()
        return m

    def test_roundtrip_repeated_and_no_premature_free(self):
        for d1, d2 in ((1,1),(2,1),(3,3),(4,4)):
            with self.subTest(depths=(d1,d2)):
                m = self.new(depth1=d1, depth2=d2)
                if d1 + d2 > 6:
                    m.display_flags = 2 | 0x10000  # even if DB advertises AA
                    m.uc.mem_write(p1b.GFX+236, b"\x0f")  # both physical AGA chips
                self.assertEqual(m.call(0), (1,0))
                self.assertEqual(m.read(p1b.CTX), 3)
                self.assertEqual(m.read(p1b.RAS1), p1b.CTX+64)
                self.assertEqual(m.vpmodes() & 0x400, 0x400)
                self.assertEqual(m.call(0), (0,1))
                self.assertTrue(m.bitmap_alive)
                self.assertEqual(m.call(4), (1,0))
                self.assertEqual(m.read(p1b.RAS1), 0)
                self.assertEqual(m.vpmodes() & 0x400, 0)
                self.assertEqual(m.read(p1b.CTX), 1)
                self.assertTrue(m.bitmap_alive and m.screen_alive)
                self.assertEqual(m.waits, 2)
                self.assertEqual(m.call(0), (1,0))
                self.assertEqual(m.call(4), (1,0))
                self.assertEqual(m.close_from_p1b(), (1,0))
                self.assertFalse(m.screen_alive or m.bitmap_alive)
                self.assertEqual(m.forbidden,0)
                self.assertEqual(m.events.count("free"),1)

    def test_extended_and_non_matching_mode_ids_never_publish(self):
        for standard, candidate in ((0x21000,0x21400),(0x8000,0x20008400),
                                     (0x8000,0x8000),(0x8000,0x8500)):
            with self.subTest(mode=(standard,candidate)):
                m = self.new(mode=standard)
                m.memput(p1b.CTX+60,candidate)
                self.assertEqual(m.call(0),(0,2))
                self.assertEqual(m.read(p1b.CTX),1)
                self.assertEqual(m.read(p1b.RAS1),0)
                self.assertFalse(any(x in m.events for x in ("forbid","make","rethink")))
                self.assertEqual(m.close_from_p1b(),(1,0))

    def test_caps_and_depth_refusal(self):
        for change in (
            lambda m: setattr(m,"display_flags",0),
            lambda m: setattr(m,"display_flags",2|8),
            lambda m: setattr(m,"display_flags",2|0x1000),
            lambda m: setattr(m,"display_flags",2|0x80000000),
            lambda m: setattr(m,"available",False),
            lambda m: setattr(m,"max_depth",1),
            lambda m: setattr(m,"display_size",21),
            lambda m: setattr(m,"dimensions_size",17),
        ):
            m = self.new()
            change(m)
            self.assertEqual(m.call(0),(0,2))
            self.assertEqual(m.read(p1b.CTX),1)
            self.assertFalse(any(x == "forbid" for x in m.events))
            self.assertEqual(m.close_from_p1b(),(1,0))
        m = self.new(depth1=4,depth2=4)
        self.assertEqual(m.call(0),(0,2)) # >6 requires both AGA chipset flags
        self.assertEqual(m.close_from_p1b(),(1,0))

    def test_legacy_4plus4_aga_chip_fallback_actual_winuae_flags(self):
        # User WinUAE: legacy $00000400, DIPF=$001CEAE2 without
        # DIPF_IS_AA ($00010000), MaxDepth=8; P1c formerly reason2.
        flags=0x001CEAE2
        self.assertEqual(flags & 0x00010000, 0)
        self.assertNotEqual(flags & 0x00000002, 0)
        for chips, permitted in ((0x00,False),(0x04,False),(0x08,False),
                                 (0x03,False),(0x0c,True),(0x0f,True)):
            with self.subTest(chiprev=chips):
                m=self.new(aga44=True,depth1=4,depth2=4,mode=0)
                m.memput(p1b.CTX+60,0x00000400)
                m.modeid_in_db=0x00000400
                m.display_flags=flags
                m.max_depth=8
                m.uc.mem_write(p1b.GFX+236,bytes([chips]))
                self.assertEqual(m.call(0),(1,0) if permitted else (0,2))
                self.assertEqual(m.read(p1b.CTX),3 if permitted else 1)
                self.assertEqual(m.read(p1b.RAS1),
                                 p1b.CTX+64 if permitted else 0)
                if permitted:
                    self.assertEqual(m.call(4),(1,0))
                self.assertEqual(m.close_from_p1b(),(1,0))
                self.assertFalse(m.bitmap_alive or m.screen_alive)

    def test_legacy_4plus4_aga_chips_do_not_override_mode_guard(self):
        # AGA hardware alone is insufficient: malformed/absent DPF,
        # unavailable or under-depth DisplayInfo stays rejected.
        for change in (
            lambda m:setattr(m,"max_depth",7),
            lambda m:setattr(m,"available",False),
            lambda m:setattr(m,"display_flags",0x001CEAE0),
            lambda m:setattr(m,"display_flags",0x001CFAE2),
            lambda m:setattr(m,"dimensions_size",17),
            lambda m:setattr(m,"display_size",21),
        ):
            m=self.new(aga44=True,depth1=4,depth2=4,mode=0)
            m.memput(p1b.CTX+60,0x400)
            m.modeid_in_db=0x400
            m.display_flags=0x001CEAE2
            m.uc.mem_write(p1b.GFX+236,b"\x0c")
            change(m)
            self.assertEqual(m.call(0),(0,2))
            self.assertEqual(m.read(p1b.CTX),1)
            self.assertFalse(any(x in m.events for x in ("forbid","make","rethink")))
            self.assertEqual(m.close_from_p1b(),(1,0))

    def test_legacy_4plus3_requires_separate_proof(self):
        m=self.new(aga44=True,depth1=4,depth2=3,mode=0)
        m.memput(p1b.CTX+60,0x400)
        m.modeid_in_db=0x400
        m.display_flags=0x001CEAE2
        m.uc.mem_write(p1b.GFX+236,b"\x0c")
        self.assertEqual(m.call(0),(0,2)) # ONLY 8-plane fallback
        self.assertEqual(m.close_from_p1b(),(1,0))

    def test_make_and_rethink_attach_failure_clean_rollback(self):
        for fail in ("make_fail","rethink_fail"):
            with self.subTest(fail=fail):
                m = self.new()
                setattr(m,fail,1)
                self.assertEqual(m.call(0),(0,4))
                self.assertEqual(m.read(p1b.CTX),1)
                self.assertEqual(m.read(p1b.RAS1),0)
                self.assertEqual(m.vpmodes() & 0x400,0)
                self.assertTrue(m.bitmap_alive and m.screen_alive)
                self.assertEqual(m.waits,2)
                self.assertEqual(m.close_from_p1b(),(1,0))

    def test_failed_rollback_retains_ownership_then_retries(self):
        m = self.new()
        m.make_fail = 2  # initial publish AND first restoration fail
        self.assertEqual(m.call(0),(-211,5))
        self.assertEqual(m.read(p1b.CTX),4)
        self.assertEqual(m.close_from_p1b(),(0,1))
        self.assertEqual(m.call(4),(1,0))
        self.assertEqual(m.close_from_p1b(),(1,0))

    def test_detach_failure_retains_all_resources(self):
        m = self.new()
        self.assertEqual(m.call(0),(1,0))
        m.rethink_fail = 1
        self.assertEqual(m.call(4),(-211,5))
        self.assertEqual(m.read(p1b.CTX),4)
        self.assertEqual(m.read(p1b.RAS1),0)
        self.assertTrue(m.bitmap_alive and m.screen_alive)
        self.assertEqual(m.close_from_p1b(),(0,1))
        self.assertEqual(m.call(4),(1,0))
        self.assertEqual(m.close_from_p1b(),(1,0))

    def test_external_pointer_mutation_is_not_overwritten(self):
        m = self.new()
        m.memput(p1b.RAS1, 0x666666)
        self.assertEqual(m.call(0),(0,3))
        self.assertEqual(m.read(p1b.RAS1),0x666666)
        self.assertEqual(m.read(p1b.CTX),1)
        m.memput(p1b.RAS1,0)
        self.assertEqual(m.call(0),(1,0))
        m.memput(p1b.RAS1,0x777777)
        self.assertEqual(m.call(4),(-211,5))
        self.assertEqual(m.read(p1b.RAS1),0x777777)
        self.assertEqual(m.close_from_p1b(),(0,1))
        m.memput(p1b.RAS1,p1b.CTX+64)
        self.assertEqual(m.call(4),(1,0))
        self.assertEqual(m.close_from_p1b(),(1,0))

    def test_intuition_hide_flags_survive_detach(self):
        m = self.new()
        m.set_hide_on_rethink = True
        self.assertEqual(m.call(0),(1,0))
        self.assertEqual(m.vpmodes() & 0x2400,0x2400)
        self.assertEqual(m.call(4),(1,0))
        self.assertEqual(m.vpmodes() & 0x2400,0x2000)
        self.assertEqual(m.close_from_p1b(),(1,0))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vasm", type=Path, required=True)
    opt = parser.parse_args()
    Machine.binary_b = p1b.assemble(opt.vasm)
    Machine.binary_c = assemble(opt.vasm)
    Machine.binary_aga44 = assemble(opt.vasm, aga44=True)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("M21_P1C_MC68020_DPF_ATTACH_MOCK_PASS", result.testsRun,
          "real 68k instructions, fake OS; no actual video/WinUAE", flush=True)


if __name__ == "__main__":
    main()
