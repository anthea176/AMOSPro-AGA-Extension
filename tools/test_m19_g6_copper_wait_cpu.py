#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Run the linked Wait in Musashi. Graphics calls are mocks, no raster proof."""
import argparse
from pathlib import Path
from struct import pack

from machine68k import Machine, CPUType, Register as R
from compiler_relocation import unpack_ap20
from m19_g6_copper_wait_source import build, locate, wait_pair

STOP, GFX, AMOS, STATE, SCREEN = 0x1800, 0x9000, 0x32000, 0x34000, 0x40000
LIST, COP, DATA, ARGS, STACK = 0x50000, 0x51000, 0x52000, 0x60000, 0x80000
END = pack(">HHH", 1, 10000, 255)
SAVED = {getattr(R, key): 0x12340000 + i for i, key in enumerate(
         "D0 D1 D4 D5 D6 D7 A0 A1 A2 A4 A5 A6".split())}
SAVED[R.A5] = AMOS


class Harness:
    def __init__(self, address, body):
        self.machine = Machine(CPUType.M68020, 2048)
        m, cpu = self.mem, self.cpu = self.machine.mem, self.machine.cpu
        self.address = address
        self.tests = 0
        m.w32(0, STACK)
        m.w32(4, address)
        cpu.execute(cpu.pulse_reset())
        m.w_block(address, body)
        self.end = self.machine.create_execute_end("cwait-return")
        for pc, fn in ((STOP, lambda op, pc: self.end),
                       (GFX-378, self.wait), (GFX-366, self.bump)):
            m.w16(pc, 0xa000 | self.machine.traps.alloc(fn))

    def initialize(self, height):
        m = self.mem
        m.w32(AMOS+456, STATE)
        m.w32(STATE, SCREEN)
        m.w32(STATE+8, GFX)
        m.w32(STATE+16, 200)  # Deliberately different requested height
        m.w16(SCREEN+14, 256)
        m.w16(SCREEN+68, 640)
        m.w16(SCREEN+70, height & 65535)
        m.w32(SCREEN+64, LIST)
        m.w32(SCREEN+342, LIST)
        m.w32(LIST+4, COP)
        m.w32(LIST+8, COP)
        m.w32(COP+12, DATA)
        m.w32(COP+16, DATA+6)
        m.w16(COP+28, 1)
        m.w16(COP+30, 64)
        m.w_block(DATA-4, b'HEAD' + END + bytes(63*6) + b'TAIL')

    def ret(self):
        cpu = self.cpu
        assert cpu.r_reg(R.A1) == LIST and cpu.r_reg(R.A6) == GFX
        for reg in (R.D0, R.D1, R.A0, R.A1):
            cpu.w_reg(reg, 0xdeadbeef)
        sp = cpu.r_sp()
        cpu.w_pc(self.mem.r32(sp))
        cpu.w_sp(sp+4)

    def wait(self, op, pc):
        v, h = self.cpu.r_reg(R.D0), self.cpu.r_reg(R.D1)
        self.calls.append((v, h))
        ptr = self.mem.r32(COP+16)
        assert DATA <= ptr <= DATA+63*6
        self.mem.w_block(ptr, pack(">HHH", 1, v, h))
        self.ret()

    def bump(self, op, pc):
        self.calls.append("bump")
        self.mem.w32(COP+16, self.mem.r32(COP+16)+6)
        self.mem.w16(COP+28, self.mem.r16(COP+28)+1)
        self.ret()

    def check(self, v, h, expected):
        m, cpu = self.mem, self.cpu
        self.calls = []
        before = m.r_block(DATA-4, 392)
        control = m.r_block(COP, 32)
        count = m.r16(COP+28)
        for reg, value in SAVED.items():
            cpu.w_reg(reg, value)
        cpu.w_reg(R.A3, ARGS)
        m.w32(ARGS, v & 0xffffffff)
        cpu.w_reg(R.D3, h & 0xffffffff)
        cpu.w_sp(STACK)
        m.w32(STACK, STOP)
        cpu.w_pc(self.address)
        assert self.machine.execute(250000).result is self.end
        assert cpu.r_reg(R.D3) == expected, (v, h, expected, self.calls)
        assert cpu.r_reg(R.D2) == 0 and cpu.r_reg(R.A3) == ARGS+4
        assert cpu.r_sp() == STACK+4
        assert all(cpu.r_reg(reg) == x for reg, x in SAVED.items())
        if expected:
            assert self.calls == [(v,h), "bump", (10000,255), "bump"]
            assert m.r16(COP+28) == count+1 and m.r32(COP+16) == DATA+6*(count+1)
            at = 4+(count-1)*6
            before = before[:at] + pack(">HHH",1,v,h) + END + before[at+12:]
        else:
            assert self.calls == [] and m.r_block(COP,32) == control
        assert m.r_block(DATA-4,392) == before
        self.tests += 1

    def exercise(self):
        for height in (-1, 0, 1, 200, 256, 257, 480, 512, 600):
            for v in (-1, 0, 199, 255, 256, 511, height-1, height, 65536, 0x80000000):
                self.initialize(height)
                self.check(v, 0, int(0 <= v < height))
        self.initialize(512)
        for v,h,ok in [(255,222,1),(256,0,1),(256,0,0),(255,2,0),(256,1,1),
                       (257,-1,0),(257,223,0),(257,65536,0),(511,222,1),(512,0,0)]:
            self.check(v,h,ok)
        self.mem.w16(SCREEN+70, 600)
        self.check(512,0,1)
        self.initialize(512)
        for i in range(62):
            self.check(256+i,0,1)
        self.check(318,0,0)
        for address, value in ((AMOS+456,0),(STATE,0),(STATE+8,0),(SCREEN+342,0),
                               (SCREEN+342,LIST+1),(SCREEN+342,LIST+2),(SCREEN+64,0)):
            self.initialize(512)
            self.mem.w32(address,value)
            self.check(256,0,0)
        self.initialize(512)
        self.mem.w16(DATA+2,9999)
        self.check(256,0,0)
        return self.tests


def check(image):
    tokens, parts, _ = unpack_ap20(image)
    group, offset = locate(tokens, parts)
    new = wait_pair()[1]
    linked = parts[group][offset:offset+len(new)]
    assert linked == new
    total = 0
    for at in (0x100000, 0x160000):
        h = Harness(at, linked)
        try:
            total += h.exercise()
        finally:
            h.machine.cleanup()
    print("G6 Copper Wait CPU PASS",total,"group",group,"offset",offset)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--vasm", type=Path, required=True)
    p.add_argument("--reference-alpha14", type=Path, required=True)
    args = p.parse_args()
    check(build(args.vasm, args.reference_alpha14))
