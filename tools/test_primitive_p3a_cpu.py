#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P3A private dispatch: exact coverage plus synchronized DMA or CPU fallback.

The DMA model decodes real assembled register writes; the independent
half-plane oracle checks every byte including guards and row padding.
These tests do not model chipset timing or execute a real graphics.library.
"""
import argparse
from pathlib import Path

from unicorn import UC_HOOK_MEM_WRITE
from test_primitive_quad_cpu import A, D, Test, assemble
from test_primitive_area_cpu import Blitter, SCRATCH
from test_primitive_p2_cpu import edge_cases


class Hybrid(Blitter):
    """Fixed true Chip arena; arbitrary caller pointer/capacity is untrusted."""

    backing = 131072

    def __init__(self, code, pc):
        super().__init__(code, pc)
        self.u.hook_add(UC_HOOK_MEM_WRITE, self.cpu_write,
                        begin=0x100000, end=SCRATCH+self.backing+7)

    def prepare(self):
        self.u.reg_write(A[4], self.scratch)
        self.u.reg_write(D[5], self.capacity & 0xffffffff)
        self.u.mem_write(SCRATCH-8, b'\xdb'*8)
        self.u.mem_write(SCRATCH+self.backing, b'\xdb'*8)
        if 0 <= self.capacity <= self.backing:
            self.u.mem_write(SCRATCH+self.capacity, b'\xdb'*8)

    def run(self, *args, **kw):
        pixels = Test.run(self, *args, **kw)
        assert not self.owned and self.pending is None
        checks = [SCRATCH-8, SCRATCH+self.backing]
        if 0 <= self.capacity <= self.backing:
            checks.append(SCRATCH+self.capacity)
        for p in checks:
            assert self.u.mem_read(p, 8)==b'\xdb'*8
        return pixels

    def cpu_write(self, u, access, addr, size, value, user):
        # No direct writes to the planar target or scratch before WaitBlit.
        # Python model writes performed by OS hooks are not CPU instructions.
        if (any(p <= addr < p+self.size for p in self.planes) or
                SCRATCH <= addr < SCRATCH+self.backing):
            assert self.waits, ('CPU write before DMA fence', hex(addr))
            assert self.pending is None, ('CPU write during DMA', hex(addr))

    def checked(self, points, *, dma, **kwargs):
        starts = self.launches
        pixels = self.run(points, **kwargs)
        expected = 2+kwargs.get('depth',4) if dma else 0
        assert pixels, (points, kwargs)
        assert self.launches-starts == expected, (points, kwargs, self.launches-starts, expected)
        assert self.waits > 0
        return pixels


def matrix(code):
    calls = fast = fallback = 0
    for pc in (0x40000, 0x81002):
        m = Hybrid(code, pc)
        for depth in range(1,9):
            for pen in (0, (1<<depth)-1, 0xa5 & ((1<<depth)-1)):
                for w,h in ((1,1),(319,201),(352,288),(640,512),(1280,256)):
                    # Small geometry inside wide surfaces must still be DMA-eligible.
                    x,y = max(0,w-73), max(0,h-13)
                    face = [(x,y),(w,y),(w,h),(x,h)]
                    m.checked(face, dma=True, w=w,h=h,depth=depth,pen=pen)
                    fast += 1
                    m.scratch = 0
                    m.checked(face, dma=False, w=w,h=h,depth=depth,pen=pen)
                    fallback += 1
                    m.scratch = SCRATCH
                for w,h in ((1025,4),(16,1025),(16383,4),(32,2048)):
                    # Legacy 64-word / 1024-row constraints qualify only DMA.
                    # The complete CPU coverage must be identical.
                    face = [(0,0),(w,0),(w,h),(0,h)]
                    m.checked(face, dma=False, w=w,h=h,depth=depth,pen=pen)
                    fallback += 1
            for w,h in ((1024,4),(16,1024),(257,33),(15,1)):
                face = [(0,0),(w,0),(w,h),(0,h)]
                m.capacity = ((w+15)//16)*2*h
                m.checked(face,dma=True,w=w,h=h,depth=depth,pen=0)
                fast += 1
                m.capacity -= 1
                m.checked(face,dma=False,w=w,h=h,depth=depth,pen=0)
                fallback += 1
            m.capacity = m.backing
            face = [(1,0),(37,1),(35,18),(0,17)]
            for scratch,capacity,chip in (
                (0,m.backing,True), (SCRATCH+1,m.backing,True),
                (0x100000,m.backing,True), (SCRATCH,m.backing,False),
                (SCRATCH,0,True), (SCRATCH,-1,True),
                (0xfffffffe,m.backing,True),
            ):
                m.scratch,m.capacity,m.chip = scratch,capacity,chip
                m.checked(face,dma=False,w=37,h=18,depth=depth,pen=1)
                fallback += 1
            m.scratch,m.capacity,m.chip = SCRATCH,m.backing,True
            # Rejected public guards must never touch even the scratch.
            for why in ('safe','stride','flags','fast','width','depth','pen','coords'):
                before = m.launches
                m.run([(16384,0)]+face[1:] if why=='coords' else face,
                      depth=depth,pen=(1<<depth) if why=='pen' else 1,refuse=why)
                assert m.launches == before
            # No DMA on a degenerate polygon, even with usable scratch.
            before = m.launches
            assert not m.run([(1,1)]*4,depth=depth,pen=1)
            assert m.launches == before
        calls += m.n
    print('P3A hybrid PASS', calls, 'checked calls;', fast, 'DMA /',fallback,
          'CPU fallback; 1..8 planes, two placements, full planar oracle')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    vasm = parser.parse_args().vasm
    code = assemble(vasm,'-DPRIM_P2=1','-DPRIM_BLITTER=1','-DPRIM_HYBRID=1')
    matrix(code)
    edge_cases(code,Hybrid)


if __name__ == '__main__':
    main()
