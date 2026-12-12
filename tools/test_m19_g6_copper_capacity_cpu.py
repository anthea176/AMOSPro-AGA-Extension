#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise all six linked Copper bodies in Musashi with mocked OS calls."""
import argparse
from pathlib import Path
from struct import pack
from machine68k import Machine, CPUType, Register as R
from compiler_relocation import unpack_ap20
from m19_g6_copper_capacity_source import build, route, pairs, CAPACITY, USEFUL
from test_m19_g6_copper_wait_cpu import (
    STOP, GFX, AMOS, STATE, SCREEN, LIST, COP, DATA, ARGS, STACK, END, SAVED)

EXEC, INTUI = 0xb000, 0xd000
SIZE = 6 * CAPACITY


class Harness:
    def __init__(self, base, bodies):
        self.machine = Machine(CPUType.M68020, 2048)
        m, cpu = self.mem, self.cpu = self.machine.mem, self.machine.cpu
        m.w32(0, STACK)
        m.w32(4, base)
        cpu.execute(cpu.pulse_reset())
        m.w32(4, EXEC)
        m.w32(AMOS+456, STATE)
        m.w32(STATE, SCREEN)
        m.w32(STATE+4, INTUI)
        m.w32(STATE+8, GFX)
        m.w16(SCREEN+70, 512)
        self.entries = {}
        for i, (name, body) in enumerate(bodies.items()):
            self.entries[name] = base + 1024*i
            m.w_block(self.entries[name], body)
        self.end = self.machine.create_execute_end("copper-return")
        self.trap(STOP, lambda op, pc: self.end)
        for pc, name in ((EXEC-198,"alloc"),(EXEC-210,"free"),(GFX-594,"init"),
                         (GFX-378,"wait"),(GFX-372,"move"),(GFX-366,"bump"),
                         (GFX-270,"tof"),(GFX-546,"release"),
                         (INTUI-378,"make"),(INTUI-390,"rethink")):
            self.trap(pc, lambda op, pc, n=name: self.service(n))
        self.allocated = self.initialized = False
        self.fail = None
        self.tests = 0

    def trap(self, address, fn):
        self.mem.w16(address, 0xa000 | self.machine.traps.alloc(fn))

    def service(self, name):
        m, c = self.mem, self.cpu
        d0, d1, a0, a1 = [c.r_reg(r) for r in (R.D0, R.D1, R.A0, R.A1)]
        self.calls.append(name)
        ret = 0
        if name == "alloc":
            assert not self.allocated and (d0, d1) == (12, 0x10001)
            if self.fail != name:
                m.w_block(LIST, bytes(12))
                self.allocated = True
                ret = LIST
        elif name == "init":
            assert self.allocated and a0 == LIST and d0 == 1024
            if self.fail != "init":
                self.initialized = True
                m.w32(LIST+4, COP)
                m.w32(LIST+8, COP)
                m.w32(COP+12, DATA)
                m.w32(COP+16, DATA)
                m.w16(COP+28, 0)
                m.w16(COP+30, d0)
                m.w_block(DATA-4, b'HEAD'+bytes(SIZE)+b'TAIL')
                ret = 0 if self.fail == "partial" else COP
        elif name in ("wait","move","bump"):
            assert a1 == LIST and self.initialized
            n = m.r16(COP+28)
            ptr = m.r32(COP+16)
            assert n < CAPACITY and ptr == DATA+6*n
            if name == "bump":
                m.w16(COP+28, n+1)
                m.w32(COP+16, ptr+6)
            elif name == "wait":
                m.w_block(ptr, pack(">HHH", 1, d0, d1))
            else:
                assert 0xdff180 <= d0 <= 0xdff1be and d0 % 2 == 0 and d1 <= 4095
                m.w_block(ptr, pack(">HHH", 0, d0-0xdff000, d1))
        elif name == "release":
            assert self.initialized and a0 == COP and m.r32(SCREEN+64) == 0
            self.initialized = False
        elif name == "free":
            assert self.allocated and not self.initialized and (a1, d0) == (LIST, 12)
            self.allocated = False
        elif name in ("make","rethink"):
            ret = int(self.fail == name)
        for reg in (R.D1, R.A0, R.A1):
            c.w_reg(reg, 0xdeadbeef)
        c.w_reg(R.D0, ret)
        sp = c.r_sp()
        c.w_pc(m.r32(sp))
        c.w_sp(sp+4)

    def call(self, name, *args, ok=1):
        m, c = self.mem, self.cpu
        self.calls = []
        before = m.r_block(DATA-4, SIZE+8)
        control = m.r_block(COP, 32)
        count = m.r16(COP+28)
        c.w_sp(STACK)
        m.w32(STACK, STOP)
        for r, value in SAVED.items():
            c.w_reg(r, value)
        c.w_reg(R.A3, ARGS)
        c.w_reg(R.D3, args[-1] if args else 0x1234)
        if args:
            m.w32(ARGS, args[0])
        c.w_pc(self.entries[name])
        assert self.machine.execute(500000).result is self.end
        assert c.r_reg(R.D3) == ok, (name,args,ok,self.calls,count)
        assert c.r_reg(R.D2) == 0 and c.r_sp() == STACK+4
        assert c.r_reg(R.A3) == ARGS + (4 if args else 0)
        assert all(c.r_reg(r) == val for r,val in SAVED.items())
        if args and ok:
            assert self.calls == [name,"bump","wait","bump"]
            pos = 4+6*(count-1)
            item = pack(">HHH", int(name == "wait"), *args)
            assert m.r_block(DATA-4,SIZE+8) == before[:pos]+item+END+before[pos+12:]
            assert m.r16(COP+28) == count+1 and m.r32(COP+16) == DATA+6*(count+1)
        elif name in ("wait","move","end"):
            assert not self.calls and m.r_block(DATA-4,SIZE+8) == before
            assert m.r_block(COP,32) == control
        self.tests += 1

    def detached(self):
        assert not self.allocated and not self.initialized
        assert self.mem.r32(SCREEN+64) == self.mem.r32(SCREEN+342) == 0

    def exercise(self):
        m = self.mem
        for failure in ("alloc","init","partial"):
            self.fail = failure
            self.call("clear",ok=0)
            self.detached()
        self.fail = None
        m.w32(SCREEN+64, 0xdead)
        self.call("clear",ok=0)
        assert not self.calls and m.r32(SCREEN+64) == 0xdead
        m.w32(SCREEN+64,0)
        self.call("clear")
        self.call("clear")
        assert not self.calls and m.r16(COP+28) == 1
        self.call("end",ok=0)
        self.call("wait",512,0,ok=0)
        self.call("move",0x106,0,ok=0)
        self.call("move",0x180,4096,ok=0)
        m.w16(COP+30,64)
        self.call("wait",0,0,ok=0)
        self.call("move",0x180,0,ok=0)
        m.w16(COP+30,1024)
        for line in range(1,512):
            self.call("wait",line,0)
            self.call("move",0x180,line)
        assert m.r16(COP+28) == USEFUL+1 == 1023
        self.call("wait",511,2,ok=0)
        self.call("move",0x180,0,ok=0)
        self.call("on",ok=0)
        self.call("end")
        self.call("on")
        assert self.calls == ["make","rethink"]
        self.fail = "rethink"
        self.call("off",ok=0)
        assert m.r32(SCREEN+64) == LIST and self.initialized
        self.fail = None
        self.call("off")
        assert self.calls == ["make","rethink","tof","release","free"]
        self.detached()
        self.call("clear")
        self.call("wait",255,0)
        for i in range(1020):
            self.call("move",0x1be,i)
        self.call("wait",254,222,ok=0)
        self.call("wait",256,0)
        self.call("move",0x180,0,ok=0)
        self.call("end")
        self.call("off")
        self.detached()
        self.call("clear")
        self.call("wait",0,0)
        self.call("end")
        self.call("move",0x180,0,ok=0)
        self.call("on")
        self.call("wait",1,0,ok=0)
        self.call("off")
        self.detached()
        return self.tests


def check(image):
    tokens, parts, _ = unpack_ap20(image)
    bodies = {}
    for key, (_, new) in pairs().items():
        group, pos = route(tokens, parts, key)
        bodies[key] = parts[group][pos:pos+len(new)]
        assert bodies[key] == new
    total = 0
    for at in (0x100000, 0x160000):
        h = Harness(at, bodies)
        try:
            total += h.exercise()
        finally:
            h.machine.cleanup()
    print("G6 CAPACITY CPU PASS",total,"calls, 1022 useful, 1023 refused, OS mocks only")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--vasm", type=Path, required=True)
    p.add_argument("--reference-alpha14", type=Path, required=True)
    args = p.parse_args()
    check(build(args.vasm, args.reference_alpha14))
