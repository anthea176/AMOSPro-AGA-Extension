#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Compare CPU spans and exclusive area fill using the same half-plane oracle.
Model register effects only. Instruction/transfer counts are not A1200 cycles.
"""
import argparse
from pathlib import Path
from statistics import median
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from test_primitive_quad_cpu import A, D, EXEC, GFX, Test, assemble, cube, suite

CUSTOM = 0xdff000
SCRATCH = 0x300000
OWN, WAIT, DISOWN = GFX-456, GFX-228, GFX-462


class Blitter(Test):
    scratch = SCRATCH
    capacity = 131072
    chip = True

    def __init__(self, code, pc):
        super().__init__(code, pc)
        self.u.mem_map(CUSTOM, 4096)
        for addr in (OWN, DISOWN):
            self.u.mem_write(addr, b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE, self.os, begin=addr, end=addr)
        self.u.hook_add(UC_HOOK_MEM_WRITE, self.custom, begin=CUSTOM, end=CUSTOM+4095)
        self.pending = None
        self.owned = self.ready = False
        self.launches = self.words = self.peak = 0

    def prepare(self):
        self.u.reg_write(A[4], self.scratch)
        self.u.reg_write(D[5], self.capacity)
        self.u.mem_write(SCRATCH-8, b'\xdb'*8)
        self.u.mem_write(SCRATCH+self.capacity, b'\xdb'*8)

    def run(self, *args, **kw):
        pixels = super().run(*args, **kw)
        assert not self.owned and self.pending is None
        for p in (SCRATCH-8, SCRATCH+self.capacity):
            assert self.u.mem_read(p, 8)==b'\xdb'*8
        return pixels

    def os(self, u, pc, size, user):
        if pc == EXEC-534 and SCRATCH <= u.reg_read(A[1]) < SCRATCH+self.capacity:
            assert u.reg_read(A[6]) == EXEC
            u.reg_write(D[0], 2 if self.chip else 0)
        elif pc in (OWN, DISOWN, WAIT):
            assert u.reg_read(A[6]) == GFX
            if pc == OWN:
                assert not self.owned
                self.owned = True
            elif pc == DISOWN:
                assert self.owned and self.ready and self.pending is None
                self.owned = self.ready = False
            else:
                self.waits += 1
                if self.pending is not None:
                    self.dma(self.pending)
                    self.pending = None
                self.ready = self.owned
            u.reg_write(D[0], 0xdeadbeef)
        else:
            return super().os(u, pc, size, user)
        for reg in (A[0], A[1], D[1]):
            u.reg_write(reg, 0xdeadbeef)

    def custom(self, u, access, addr, size, value, user):
        assert self.owned and self.ready and self.pending is None
        off = addr-CUSTOM
        assert size in (2,4) and off%2 == 0
        for target in range(off, off+size, 2):
            assert target in {0x40,0x42,0x44,0x46,0x48,0x4a,0x50,0x52,0x54,
                              0x56,0x58,0x60,0x64,0x66}, hex(target)
        if off == 0x58:
            assert size == 2
            self.pending = value
            self.ready = False

    def dma(self, size):
        # Commodore HRM ch. 6. Only the three specific channel configurations
        # are modeled. Reject other control words rather than approximating.
        u = self.u
        def read(off, n=2):
            return int.from_bytes(u.mem_read(CUSTOM+off,n), 'big')
        width, rows = (size & 63) or 64, (size >> 6) or 1024
        pitch = 2*width
        length = pitch*rows
        self.peak = max(self.peak, length)
        self.launches += 1
        assert length <= self.capacity
        con, direction = read(0x40), read(0x42)
        dst = read(0x54,4)
        if con == 0x100:
            assert direction==0 and dst==SCRATCH and read(0x66)==0
            u.mem_write(dst, bytes(length))
            self.words += width*rows
            return
        assert read(0x44,4)==0xffffffff and read(0x64)==0
        src = read(0x50,4)
        if con == 0x9f0:
            assert direction==0x12 and src==dst==SCRATCH+length-2 and read(0x66)==0
            # Descending exclusive fill is a prefix XOR starting at bit 0
            # of the last word. Carry resets for each row, not each word.
            for row in range(rows):
                ptr = dst - row*pitch - pitch + 2
                bits = int.from_bytes(u.mem_read(ptr,pitch),'big')
                shift = 1
                while shift < 16*width:
                    bits ^= bits << shift
                    shift *= 2
                u.mem_write(ptr,(bits & ((1<<(16*width))-1)).to_bytes(pitch,'big'))
            self.words += 2*width*rows
            return
        assert con in (0xbfa,0xb0a) and direction==0 and src==SCRATCH
        assert dst==read(0x48,4) and read(0x60)==read(0x66) and not dst%2
        step = pitch+read(0x66)
        assert any(p<=dst and dst+(rows-1)*step+pitch<=p+self.size for p in self.planes)
        for row in range(rows):
            ptr = dst+row*step
            mask = int.from_bytes(u.mem_read(src+row*pitch,pitch),'big')
            old = int.from_bytes(u.mem_read(ptr,pitch),'big')
            new = old | mask if con==0xbfa else old & ~mask
            u.mem_write(ptr,new.to_bytes(pitch,'big'))
        self.words += 3*width*rows


def boundaries(area):
    for w,h in ((1024,4),(16,1024),(257,33),(15,1),(1025,4),(16,1025)):
        face = [(0,0),(w,0),(w,h),(0,h)]
        capacity = ((w+15)//16)*2*h
        for short in (0,1):
            m = Blitter(area,0x40000)
            m.capacity = capacity-short
            fail = short or w>1024 or h>1024
            m.run(face,w=w,h=h,refuse='scratch' if fail else '')
            assert m.launches == (0 if fail else 6)
    for scratch,chip in ((SCRATCH,False),(SCRATCH+1,True),(0x100000,True),(0,True)):
        m = Blitter(area,0x40000)
        m.scratch,m.chip = scratch,chip
        m.run([(0,0),(32,0),(32,16),(0,16)],refuse='scratch')
        assert not m.launches


def compare(cpu, area):
    # Same 12 synthetic poses, 4 planes. Count executed instructions in
    # the native block only. Excludes ROM, AMOS and all DMA wait time.
    for cls, code in ((Test,cpu),(Blitter,area)):
        m = cls(code,0x40000)
        counts = []
        def count(u,pc,size,user):
            counts[-1] += 1
        m.u.hook_add(UC_HOOK_CODE,count,begin=m.pc,end=m.pc+len(code)-1)
        for deg in range(0,360,30):
            counts.append(0)
            for i,face in enumerate(cube(deg)):
                m.run(face,w=320,h=256,pen=1+i)
        print(cls.__name__, 'instructions/pose min median max',min(counts),median(counts),max(counts),
              'DMA launches, 16-bit transfers, max scratch bytes',
              getattr(m,'launches',0),getattr(m,'words',0),getattr(m,'peak',0))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--vasm', required=True, type=Path)
    vasm = parser.parse_args().vasm
    area = assemble(vasm,'-DPRIM_BLITTER=1')
    boundaries(area)
    suite(area,Blitter)
    compare(assemble(vasm),area)
