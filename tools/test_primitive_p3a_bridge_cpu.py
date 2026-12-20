#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P3A AP20 runtime/direct layouts with exact managed Chip and DMA model.

This tests the real native candidate through the existing relocation model,
not an AMOS Compiler executable or actual graphics.library.
"""
import argparse
from pathlib import Path
from unittest.mock import patch

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.m68k_const import UC_CPU_M68K_M68020

import build_primitives_in_memory as builder
import test_m5_generic as generic
import test_m19_g015_alpha26_g12_cpu as abi
from test_m5_generic import AR, DR, DB, EXEC
from test_primitive_bridge_cpu import Machine, invoke, W, H, LINE, QUAD, COORDS
from test_primitive_area_cpu import Blitter, SCRATCH
from test_primitive_line_cpu import Line, raster
from test_primitive_quad_cpu import coverage

ALLOC, FREE = EXEC-198, EXEC-210
CANARY = b'\x5a' * 8


class Managed(Machine):
    def __init__(self, image, depth, front, pending, ready):
        super().__init__(image, depth, front, pending, ready)
        self.u = self.uc
        self.capacity = self.peak = self.words = 0
        self.block = 0
        self.allocs = self.frees = self.attempts = 0
        self.fail = self.not_chip = False
        self.line = False
        self.last_size = 0
        for vector in (ALLOC, FREE):
            self.uc.mem_write(vector, b'\x4e\x75')
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.scratch_write,
                         begin=SCRATCH-8, end=SCRATCH+131072+7)

    def write_guard(self, uc, access, addr, size, value, user):
        super().write_guard(uc, access, addr, size, value, user)
        assert not self.owned and self.pending is None and self.waits, (
            'CPU target write without DMA fence', hex(addr))

    def scratch_write(self, uc, access, addr, size, value, user):
        assert self.block == SCRATCH
        assert SCRATCH <= addr and addr+size <= SCRATCH+self.capacity
        assert self.pending is None and self.waits, 'CPU scratch write while DMA busy'

    def custom(self, *args):
        if self.line:
            return Line.custom(self, *args)
        assert self.block == SCRATCH and not self.not_chip
        return Blitter.custom(self, *args)

    def draw(self, length):
        if self.line:
            return Line.draw(self, length)
        assert self.block == SCRATCH
        return Blitter.dma(self, length)

    def os_call(self, uc, address, size, user):
        if address in (ALLOC, FREE):
            assert self.a(6) == EXEC
            assert not self.owned and self.pending is None and not self.get(DB+20)&1
            if address == ALLOC:
                assert not self.block and not self.line
                n, flags = self.d(0), self.d(1)
                # Mandatory MEMF_CHIP, optionally MEMF_NO_EXPUNGE or MEMF_CLEAR.
                assert flags&2 and not flags & ~(2|0x10000|0x80000000), hex(flags)
                assert 0 < n <= 131072 and not n%2
                self.attempts += 1
                self.last_size = n
                result = 0
                if not self.fail:
                    self.capacity = n
                    self.block = result = SCRATCH
                    self.allocs += 1
                    uc.mem_write(SCRATCH-8, CANARY+b'\xa7'*n+CANARY)
            else:
                assert self.block == SCRATCH and self.a(1) == self.block
                assert self.d(0) == self.capacity
                assert uc.mem_read(SCRATCH-8,8) == CANARY
                assert uc.mem_read(SCRATCH+self.capacity,8) == CANARY
                self.block = result = 0
                self.frees += 1
            uc.reg_write(DR[0], result)
            for reg in (DR[1], AR[0], AR[1]):
                uc.reg_write(reg, 0xdeadbeef)
            return
        if address == EXEC-534 and self.block and self.block <= self.a(1) < self.block+self.capacity:
            assert self.a(6) == EXEC
            uc.reg_write(DR[0], 0 if self.not_chip else 2)
            for reg in (DR[1], AR[0], AR[1]):
                uc.reg_write(reg, 0xdeadbeef)
            return
        return super().os_call(uc, address, size, user)

    def check(self, pc, args, pixels, launches, attempts, allocs):
        before = (self.attempts, self.allocs, self.frees)
        self.waits = self.plane_writes = 0
        invoke(self, pc, args, pixels, self.launches+launches)
        assert self.block == 0
        assert (self.attempts, self.allocs, self.frees) == (
            before[0]+attempts, before[1]+allocs, before[2]+allocs)
        assert self.allocs == self.frees


def run(image):
    tokens, parts, _ = abi.unpack_ap20(image)
    rows = {r["name"]: r for r in abi.walk_tokens(tokens) if r["signature"]}
    assert abi.route(parts, rows, LINE) == (264,267,0)
    assert abi.route(parts, rows, QUAD) == (266,267,4)
    count = 0
    coords = COORDS[QUAD]
    points = coverage(list(zip(coords[::2],coords[1::2])),W,H)
    for layout in ("runtime", "direct"):
        for depth in range(1,9):
            for front in (0,1):
                m = Managed(image, depth, front, 3, False)
                pc = abi.install(m, parts, rows, QUAD, layout)
                args = coords + (0xa5 & ((1<<depth)-1),)
                m.check(pc,args,set(),0,0,0)
                assert m.get(DB+20)==3 and m.safe_calls==1 and not m.waits
                m.safe_ready = True
                m.check(pc,args,points,depth+2,1,1)
                assert m.get(DB+20)==2 and m.safe_calls==2
                # Rectangle clipped to W x H, word pitch 6 bytes.
                assert m.last_size == ((W+15)//16)*2*H
                for fail, not_chip in ((True,False),(False,True),(False,False)):
                    m.fail,m.not_chip = fail,not_chip
                    hw = not(fail or not_chip)
                    m.check(pc,args[:-1]+(0,),points,depth+2 if hw else 0,1,int(not fail))
                    assert m.safe_calls==2 and m.get(DB+20)==2
                count += 5

                # Reject malformed and empty geometry before allocation.
                for reject in (args[:-1]+(-1,), (1,1)*4+(0,),
                               (-7,-7,-3,-7,-3,-3,-7,-3,0)):
                    m.check(pc,reject,set(),0,0,0)
                    count += 1

                # Bbox intersects top-left but every integer sample is outside.
                # A clear-only DMA must be fenced and allocation freed even
                # though the primitive returns 0 (nothing rendered).
                empty = (-4,1,1,-4,2,-3,-3,2,0)
                assert not coverage(list(zip(empty[:-1:2],empty[1:-1:2])),W,H)
                m.check(pc,empty,set(),1,1,1)
                count += 1

                # Preserve Line dispatch, no allocation in either mode.
                m.line = True
                linepc = abi.install(m, parts, rows, LINE, layout)
                line = COORDS[LINE]
                m.check(linepc,line+(1,),set(raster(*line)),depth,0,0)
                count += 1
    print('P3A managed bridge PASS', count, 'public AP20 calls, 1..8 planes,',
          'runtime/direct simulated, guarded ownership, allocation and refusal')
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    vasm = parser.parse_args().vasm.resolve()
    parent = builder.active()
    image, _ = builder.build_p3a(parent,vasm)
    with patch.object(generic,'UC_CPU_M68K_M68000',UC_CPU_M68K_M68020):
        run(image)
    assert builder.active() == parent


if __name__ == '__main__':
    main()
