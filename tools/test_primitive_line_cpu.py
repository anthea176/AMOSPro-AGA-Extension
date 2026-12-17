#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Assemble prim_line and compare MC68020 + line register model with Aga Draw.

Prevalidated private back bitmap. No actual AmigaOS, DMA, timing or AMOS ABI.
The mock finishes each blit only on WaitBlit. It derives each pixel from
registers only, independently of the endpoint-based reference raster.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from random import Random
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import m68k_const as reg
from test_m15_draw_r41 import raster

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src/native/primitives/LINE_MC68020.s'
CODE, STOP, GFX, STACK = 0x300000, 0x310000, 0x340000, 0x390000
BM, ARGS, CUSTOM = 0x320000, 0x320100, 0xdff000
D = [getattr(reg, f'UC_M68K_REG_D{i}') for i in range(8)]
A = [getattr(reg, f'UC_M68K_REG_A{i}') for i in range(8)]
OWN, WAIT, DISOWN = GFX-456, GFX-228, GFX-462


def assemble(vasm):
    assert 'AGA_NATIVE_MIN_CPU: MC68020' in SRC.read_text(encoding='ascii')
    with TemporaryDirectory() as tmp:
        images = []
        for n in range(2):
            out = Path(tmp)/str(n)
            run([str(vasm.resolve()), '-m68020', '-no-opt', '-Fbin', '-quiet',
                 '-o', str(out), str(SRC)], check=True, cwd=ROOT, timeout=60)
            images.append(out.read_bytes())
        assert images[0] and images[0] == images[1]
        print('LINE_MC68020', len(images[0]), sha256(images[0]).hexdigest())
        return images[0]


class Line:
    def __init__(self, code, width, height, depth, extra=0):
        self.w, self.h, self.depth = width, height, depth
        self.pitch = (width+15)//16*2 + extra
        self.size = self.pitch * height
        self.planes = [0x10010 + i*(self.size+64) for i in range(depth)]
        assert self.planes[-1]+self.size+16 < 0x200000
        m = self.m = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        m.ctl_set_cpu_model(reg.UC_CPU_M68K_M68020)
        m.mem_map(0x10000, 0x1f0000)
        m.mem_map(CODE, 0x100000)
        m.mem_map(CUSTOM, 0x1000)
        m.mem_write(CODE, code)
        m.mem_write(BM, pack('>HHBBH8I', self.pitch, height, 0, depth, 0,
                             *self.planes, *([0]*(8-depth))))
        for addr in (OWN, WAIT, DISOWN):
            m.mem_write(addr, b'\x4e\x75')
            m.hook_add(UC_HOOK_CODE, self.os, begin=addr, end=addr)
        m.hook_add(UC_HOOK_MEM_WRITE, self.custom, begin=CUSTOM, end=CUSTOM+4095)
        self.owned = self.ready = False
        self.pending = None
        self.launches = 0
        self.octants = set()

    def os(self, m, addr, size, user):
        assert m.reg_read(A[6]) == GFX
        if addr == OWN:
            assert not self.owned
            self.owned = True
            self.ready = False
        elif addr == WAIT:
            if self.pending is not None:
                self.draw(self.pending)
                self.pending = None
            self.ready = self.owned
        elif addr == DISOWN:
            assert self.owned and self.ready and self.pending is None
            self.owned = self.ready = False
        for r in D[:2]+A[:2]:
            m.reg_write(r, 0xdeadf00d)

    def custom(self, m, access, addr, size, value, user):
        assert self.owned and self.ready and self.pending is None
        off = addr-CUSTOM
        assert size in (2,4) and not off%2
        for target in range(off, off+size, 2):
            assert target in {0x40,0x42,0x44,0x46,0x48,0x4a,0x50,0x52,0x54,
                              0x56,0x58,0x60,0x62,0x64,0x66,0x72,0x74}, hex(target)
        if off == 0x58:
            assert size == 2 and value & 63 == 2
            self.pending = (value >> 6) or 1024
            self.ready = False

    def draw(self, length):
        # Commodore HRM ch. 6, line mode. SUD selects major X, AUL
        # reverses major step, SUL reverses occasional minor step.
        def read(off, n=2):
            return int.from_bytes(self.m.mem_read(CUSTOM+off,n), 'big')

        con0, con1 = read(0x40), read(0x42)
        assert con0 & 0xf00 == 0xb00 and con1 & 0xff83 == 1
        assert read(0x44,4) == 0xffffffff and read(0x74) == 0x8000
        assert read(0x60) == self.pitch and read(0x66) == self.pitch
        assert read(0x72) in (0,0xffff)
        ptr = read(0x48,4)
        assert ptr == read(0x54,4) and not ptr%2
        base, = [p for p in self.planes if p <= ptr < p+self.size]
        phase, err, sign = con0 >> 12, read(0x52), bool(con1 & 0x40)
        assert sign == bool(err & 0x8000)
        major, minor = (-1 if con1 & 4 else 1), (-1 if con1 & 8 else 1)
        self.launches += 1
        self.octants.add(con1 & 0x1c)
        for _ in range(length):
            row, col = divmod(ptr-base,self.pitch)
            assert 0 <= row < self.h and col*8+phase < self.w
            old = int.from_bytes(self.m.mem_read(ptr,2),'big')
            a, b = 0x8000 >> phase, read(0x72)
            out = 0
            for i in range(8):
                if con0 & (1<<i):
                    out |= (a if i&4 else ~a) & (b if i&2 else ~b) & (old if i&1 else ~old)
            self.m.mem_write(ptr, pack('>H',out & 0xffff))
            step = 0 if sign else minor
            dx, dy = (major,step) if con1 & 16 else (step,major)
            word, phase = divmod(phase+dx,16)
            ptr += 2*word + dy*self.pitch
            err = (err + read(0x62 if sign else 0x64)) & 0xffff
            sign = bool(err & 0x8000)

    def check(self, points, pen, dma=None):
        m = self.m
        before = self.launches
        ref = []
        for i,base in enumerate(self.planes):
            data = bytearray((bytes(range(256))*((self.size+287)//256))[0:self.size+32])
            if i%2:
                data.reverse()
            m.mem_write(base-16,bytes(data))
            ref.append(data)
        visible = False
        for x,y in raster(*points):
            if 0 <= x < self.w and 0 <= y < self.h:
                visible = True
                pos, bit = 16+y*self.pitch+x//8, 128 >> (x%8)
                for i,data in enumerate(ref):
                    data[pos] = data[pos] | bit if pen & (1<<i) else data[pos] & ~bit
        m.mem_write(ARGS,pack('>4i',*points))
        m.mem_write(STACK,pack('>I',STOP))
        m.reg_write(reg.UC_M68K_REG_SR,0)
        for i,r in enumerate(D+A):
            m.reg_write(r,0x12340000+i)
        for r,v in zip(D[:3]+[A[0],A[1],A[6],A[7]],(pen,self.w,self.h,BM,ARGS,GFX,STACK)):
            m.reg_write(r,v)
        keep = {r:m.reg_read(r) for r in D[2:]+A[2:7]}
        m.emu_start(CODE, STOP, count=4000000)
        assert m.reg_read(reg.UC_M68K_REG_PC)==STOP and m.reg_read(A[7])==STACK+4
        assert all(m.reg_read(r)==v for r,v in keep.items())
        assert not self.owned and self.pending is None
        assert m.reg_read(D[0]) == int(visible), (points,m.reg_read(D[0]))
        if dma is not None:
            assert self.launches-before == (self.depth if dma else 0), points
        for base,data in zip(self.planes,ref):
            actual = m.mem_read(base-16,len(data))
            if actual != data:
                off = next(i for i,v in enumerate(data) if v != actual[i])
                raise AssertionError((points,pen,base,off,actual[off],data[off]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--vasm',required=True,type=Path)
    code = assemble(parser.parse_args().vasm)
    rng = Random(21)
    n = 0
    for depth in range(1,9):
        m = Line(code, 101, 89, depth, 4)
        for dx,dy in ((40,20),(20,40),(38,19),(11,27),(35,35),(0,30),(42,0)):
            for sx in (-1,1):
                for sy in (-1,1):
                    m.check((48,44,48+dx*sx,44+dy*sy), rng.randrange(1<<depth), True)
                    n += 1
        assert len(m.octants)==8
        for endpoints in ((0,0,100,68),(100,68,0,0),(50,20,50,20),
                          (-7,2,43,78),(105,-9,2,20),(-4,-4,-1,-1),
                          (50,89,100,89),(-16383,1,16383,1),(102,0,0,75)):
            for pen in (0,(1<<depth)-1):
                m.check(endpoints,pen)
                n += 1
    m = Line(code,320,256,4)
    for start in range(16):
        m.check((start,228,319-start,235),start,True)
        n += 1
    for _ in range(63):
        m.check(tuple(rng.randint(-48,360) for _ in range(4)),rng.randrange(16))
        n += 1
    m = Line(code,1030,11,2)
    m.check((0,0,1023,10),2,True)
    m.check((1024,10,0,0),1,False)
    m = Line(code,32,3,2,32764)  # unsigned BytesPerRow exceeds signed BLTCMOD
    m.check((31,2,0,0),3,False)
    print(f'PASS prim_line MC68020 {n+3} cases, register model only')


if __name__ == '__main__':
    main()
