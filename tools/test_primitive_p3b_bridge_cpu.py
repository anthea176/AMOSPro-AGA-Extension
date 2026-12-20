#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P3B persistent DBState-owned arena; actual AP20 code, modeled relocations.

The allocation lifecycle itself is tested separately; here the fixture
models an already-open DBState and observes all calls and memory effects.
Counts are not A1200 cycles or real AMOS Runtime/Compiler validation.
"""
import argparse
from pathlib import Path
from unittest.mock import patch

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.m68k_const import UC_CPU_M68K_M68020

import build_primitives_in_memory as builder
import test_m5_generic as generic
import test_m19_g015_alpha26_g12_cpu as abi
import test_primitive_area_cpu as area
from test_m5_generic import AR, DR, DB, EXEC
from test_primitive_bridge_cpu import Machine, invoke, W, H, LINE, QUAD, COORDS
from test_primitive_line_cpu import Line, raster
from test_primitive_quad_cpu import coverage

ARENA = DB + 52
CAP = ((W + 15) // 16) * 2 * H
CANARY = b'\x5a' * 16
ALLOC_VECTORS = (EXEC-198, EXEC-210, EXEC-684, EXEC-690)


class Persistent(Machine):
    def __init__(self, image, depth, front, pending=3, ready=False):
        super().__init__(image, depth, front, pending, ready)
        self.u = self.uc
        self.capacity = CAP
        self.peak = self.words = self.scratch_writes = 0
        self.not_chip = None
        self.line = self.alias = False
        self.uc.mem_write(DB+24,bytes(range(24)))  # unrelated owner/C2P fields
        self.put(DB+48, self.capacity)
        # Distinct initial contents; the real DMA clear must not rely on
        # zeroed Chip memory when an arena has already been used.
        self.uc.mem_write(ARENA, b'\xa7'*CAP + CANARY)
        for vector in ALLOC_VECTORS:
            self.uc.mem_write(vector, b'\x4e\x75')
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.scratch_write,
                         begin=ARENA, end=ARENA+CAP+len(CANARY)-1)

    def write_guard(self, uc, access, addr, size, value, user):
        super().write_guard(uc, access, addr, size, value, user)
        assert not self.owned and self.pending is None and self.waits, (
            'CPU target write without DMA fence', hex(addr))

    def scratch_write(self, uc, access, addr, size, value, user):
        if self.alias:
            # Fault injection points a backplane at the arena. Only the CPU
            # fallback is allowed to write this plane (no DMA to the arena).
            assert self.pending is None and not self.owned and self.waits
            assert addr + size <= ARENA + self.size
            return
        assert ARENA <= addr and addr+size <= ARENA+self.capacity
        assert self.pending is None and self.waits and not self.owned, (
            'scratch not exclusively available for CPU crossings', hex(addr))
        self.scratch_writes += 1

    def custom(self, *args):
        if self.line:
            return Line.custom(self, *args)
        assert not self.alias and self.not_chip is None
        return area.Blitter.custom(self, *args)

    def draw(self, length):
        if self.line:
            return Line.draw(self, length)
        assert not self.alias and self.not_chip is None
        return area.Blitter.dma(self, length)

    def os_call(self, uc, address, size, user):
        assert address not in ALLOC_VECTORS, (
            'drawing unexpectedly allocated or freed memory', hex(address))
        if address == EXEC-534 and ARENA <= self.a(1) < ARENA+CAP:
            assert self.a(6) == EXEC
            offset = self.a(1)-ARENA
            result = 0 if self.not_chip == 'all' or (
                self.not_chip == 'tail' and offset > 0) else 2
            uc.reg_write(DR[0], result)
            for reg in (DR[1], AR[0], AR[1]):
                uc.reg_write(reg, 0xdeadbeef)
            return
        return super().os_call(uc, address, size, user)

    def check(self, pc, args, pixels, launches):
        self.waits = self.plane_writes = self.scratch_writes = 0
        prefix = bytes(self.uc.mem_read(DB, 52))
        initial = bytes(self.uc.mem_read(ARENA, CAP+len(CANARY)))
        invoke(self, pc, args, pixels, self.launches+launches)
        after = bytes(self.uc.mem_read(DB, 52))
        # Safe pending flags alone may change; descriptor and all other
        # owner metadata (including C2P fields) must remain intact.
        assert prefix[:20] == after[:20] and prefix[24:] == after[24:]
        if not self.alias:
            assert self.uc.mem_read(ARENA+CAP, len(CANARY)) == CANARY
            if not launches or self.line:
                assert self.uc.mem_read(ARENA, CAP+len(CANARY)) == initial
                assert self.scratch_writes == 0
            else:
                assert self.peak <= self.capacity


def run(image):
    tokens, parts, _ = abi.unpack_ap20(image)
    rows = {r['name']: r for r in abi.walk_tokens(tokens) if r['signature']}
    assert abi.route(parts, rows, LINE) == (264,267,0)
    assert abi.route(parts, rows, QUAD) == (266,267,4)
    count = dma_calls = 0
    large = COORDS[QUAD]
    small = (3,3,14,3,14,9,3,9)
    empty = (-4,1,1,-4,2,-3,-3,2)
    points = coverage(list(zip(large[::2],large[1::2])),W,H)
    small_points = coverage(list(zip(small[::2],small[1::2])),W,H)
    assert points and small_points
    assert not coverage(list(zip(empty[::2],empty[1::2])),W,H)
    with patch.object(area, 'SCRATCH', ARENA):
        for layout in ('runtime','direct'):
            for depth in range(1,9):
                for front in (0,1):
                    m = Persistent(image,depth,front)
                    pc = abi.install(m,parts,rows,QUAD,layout)
                    args = large+(0xa5 & ((1<<depth)-1),)
                    m.check(pc,args,set(),0)
                    assert m.get(DB+20)==3 and m.safe_calls==1 and not m.waits
                    m.safe_ready = True
                    m.check(pc,args,points,depth+2)
                    assert m.get(DB+20)==2 and m.safe_calls==2 and m.scratch_writes
                    assert m.peak == CAP
                    # Vary mask dimensions and pen; back-to-back use cannot
                    # carry stale crossing bits from the previous face.
                    for face,pixels,pen in ((small,small_points,0),
                            (large,points,(1<<depth)-1),
                            (small,small_points,(1<<depth)-1),
                            (large,points,0)):
                        m.check(pc,face+(pen,),pixels,depth+2)
                        assert m.scratch_writes
                    count += 6
                    dma_calls += 5
                    for capacity,not_chip in ((0,None),(CAP-1,None),
                                              (0xffffffff,None),
                                              (CAP,'all'),(CAP,'tail')):
                        m.capacity,m.not_chip = capacity,not_chip
                        m.put(DB+48,capacity)
                        m.check(pc,args,points,0)
                        assert m.waits == 1 and not m.scratch_writes
                        count += 1
                    # Recover the same arena without new allocation.
                    m.capacity,m.not_chip = CAP,None
                    m.put(DB+48,CAP)
                    m.check(pc,args,points,depth+2)
                    count += 1
                    dma_calls += 1
                    # Invalid, invisible, and clear-only geometry.
                    for reject in (args[:-1]+(-1,), (1,1)*4+(0,),
                                   (-7,-7,-3,-7,-3,-3,-7,-3,0)):
                        m.check(pc,reject,set(),0)
                        count += 1
                    m.check(pc,empty+(0,),set(),1)
                    count += 1
                    dma_calls += 1
                    assert m.get(DB+20)==2 and m.safe_calls==2
                    m.line = True
                    linepc = abi.install(m,parts,rows,LINE,layout)
                    line = COORDS[LINE]
                    m.check(linepc,line+(1,),set(raster(*line)),depth)
                    count += 1

                    # Independent alias fixture: force the backplane to
                    # overlap arena bytes, even though no real allocator
                    # should ever produce this situation. CPU still draws
                    # correct opaque coverage after DMA refusal.
                    a = Persistent(image,depth,front,pending=0)
                    a.alias = True
                    a.planes[0] = ARENA
                    a.put(a.expected_bitmap+8,ARENA)
                    a.uc.mem_write(ARENA,b'\xa7'*a.size+abi.GUARD)
                    apc = abi.install(a,parts,rows,QUAD,layout)
                    a.check(apc,args,points,0)
                    assert a.waits == 1 and a.launches == 0
                    count += 1
    assert count==576 and dma_calls==224, (count,dma_calls)
    print('P3B persistent bridge PASS',count,'public AP20 calls,',dma_calls,
          'Quad DMA calls, 1..8 planes, both pages and modeled runtime/direct;',
          'zero per-call allocation/free, capacity, Chip, alias, guards, fences, Line')
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    vasm = parser.parse_args().vasm.resolve()
    parent = builder.active()
    image,_ = builder.build_p3b(parent,vasm)
    with patch.object(generic,'UC_CPU_M68K_M68000',UC_CPU_M68K_M68020):
        run(image)
    assert builder.active()==parent


if __name__ == '__main__':
    main()
