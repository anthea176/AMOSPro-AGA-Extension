#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""M21-P1f assembled MC68020 renderer on Unicorn (mock memory).

Proves PF1 horizontal pixels, PF2 vertical bands/local-0 transparency,
independent strides, Chip writes restricted to the visible 320x200 clip,
register preservation and negative state gate. It cannot prove DMA,
AmigaOS, PAL timing or absence of tearing.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from subprocess import run
from tempfile import TemporaryDirectory
import unittest

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import (
    UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR,
    UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2, UC_M68K_REG_D3,
    UC_M68K_REG_D4, UC_M68K_REG_D5, UC_M68K_REG_D6, UC_M68K_REG_D7,
    UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2, UC_M68K_REG_A3,
    UC_M68K_REG_A4, UC_M68K_REG_A5, UC_M68K_REG_A6, UC_M68K_REG_A7,
)

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "src/native/m21/M21_P1F_SCROLL_MC68020.s"
WRAPPER = ROOT / "src/native/m21/M21_P1F_SCROLLTEST_MC68020.s"
CODE, STOP, GFX = 0x100000, 0x10000, 0x24000
RI1, CTX, FRAME, LINE = 0x54000, 0x51000, 0x51200, 0x51300
BM1, BM2, P1, P2, STACK = 0x58000, 0x59000, 0x800000, 0x880000, 0xF00000
D = (UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
     UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A = (UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
     UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6,UC_M68K_REG_A7)
ENTRIES = {"run":0,"pf1":4,"pf2":8}
PIXELS_PF1 = (1,3,7,15,14,12,8,0)
PIXELS_PF2 = (0,5,10,15)
BINARY = b""


def assemble(vasm: Path) -> bytes:
    assert HELPER.read_text(encoding="ascii").startswith("; AGA_NATIVE_MIN_CPU: MC68020")
    assert WRAPPER.read_text(encoding="ascii").startswith("; AGA_NATIVE_MIN_CPU: MC68020")
    source = """; AGA_NATIVE_MIN_CPU: MC68020
m21d_context equ $51000
m21d_gfxbase equ $51100
m21f_frame equ $51200
m21f_linebuf equ $51300
M21X_RUN: bra.w m21f_run
M21X_PF1: bra.w m21f_draw_pf1
M21X_PF2: bra.w m21f_draw_pf2
    include "src/native/m21/M21_P1F_SCROLL_MC68020.s"
"""
    with TemporaryDirectory(prefix="m21f_cpu_") as folder:
        src = Path(folder) / "p1f_assembled.s"
        src.write_text(source, encoding="ascii")
        blobs = []
        for n in range(2):
            out = Path(folder) / f"m21f_{n}.bin"
            run([str(vasm),"-Fbin","-m68020","-no-opt","-quiet",
                 "-o",str(out),str(src)],cwd=ROOT,check=True,timeout=100)
            blobs.append(out.read_bytes())
        assert blobs[0] == blobs[1], "P1f MC68020 helper not reproducible"
        assert all(blobs[0][i:i+2]==b"\x60\x00" for i in (0,4,8))
        print(f"M21_P1F_CPU_VASM_REPRO_PASS bytes={len(blobs[0])} sha256={sha256(blobs[0]).hexdigest()}",flush=True)
        return blobs[0]


class Machine:
    def __init__(self, *, stride1=40, stride2=44):
        self.stride1, self.stride2 = stride1, stride2
        self.uc = Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0,0x1000000)
        self.uc.mem_write(CODE,BINARY)
        self.uc.mem_write(STOP,b"\x4e\x71")
        self.put(CTX,3)
        self.put(CTX+16,RI1)
        self.put(CTX+8,BM2)
        self.put(RI1+4,BM1)
        self.put(0x51100,GFX)
        self.uc.mem_write(BM1,pack(">H",stride1))
        self.uc.mem_write(BM2,pack(">H",stride2))
        for bm,base,stride,height in ((BM1,P1,stride1,200),(BM2,P2,stride2,224)):
            for plane in range(4):
                addr=base+plane*0x4000
                self.put(bm+8+plane*4,addr)
                self.uc.mem_write(addr,b"\xee"*(stride*height))
                self.uc.mem_write(addr+stride*height,b"\xcc")
        self.uc.mem_write(LINE,b"\x7a"*40)

    def put(self,addr,value):
        self.uc.mem_write(addr,pack(">I",value&0xffffffff))

    def get(self,addr):
        return unpack(">I",self.uc.mem_read(addr,4))[0]

    def call(self,kind,frame=0):
        self.put(FRAME,frame)
        for i,reg in enumerate(D):self.uc.reg_write(reg,0x12340000+i)
        for i,reg in enumerate(A[:7]):self.uc.reg_write(reg,0x56780000+i)
        self.uc.reg_write(UC_M68K_REG_SR,0x2000)
        self.uc.reg_write(UC_M68K_REG_A7,STACK)
        self.put(STACK,STOP)
        keep={r:self.uc.reg_read(r) for r in D[2:]+A[2:7]}
        self.uc.emu_start(CODE+ENTRIES[kind],STOP,count=1500000)
        assert self.uc.reg_read(UC_M68K_REG_PC)==STOP
        assert self.uc.reg_read(UC_M68K_REG_A7)==STACK+4
        for reg,expected in keep.items():
            assert self.uc.reg_read(reg)==expected,(kind,reg,expected)
        return self.uc.reg_read(UC_M68K_REG_D0)

    def pen(self,pf,x,y):
        base,stride = (P1,self.stride1) if pf==1 else (P2,self.stride2)
        result=0
        for plane in range(4):
            addr=base+plane*0x4000+y*stride+x//8
            result|=((self.uc.mem_read(addr,1)[0]>>(7-(x%8)))&1)<<plane
        return result

    def padding(self):
        for plane in range(4):
            b1=P1+plane*0x4000
            b2=P2+plane*0x4000
            assert self.uc.mem_read(b1+self.stride1*200,1)==b"\xcc"
            assert self.uc.mem_read(b2+self.stride2*224,1)==b"\xcc"
            assert self.uc.mem_read(b2+self.stride2*200,1)==b"\xee"
            for y in (0,31,199):
                assert self.uc.mem_read(b2+y*self.stride2+40,self.stride2-40)==b"\xee"*(self.stride2-40)
            if self.stride1>40:
                for y in (0,31,199):
                    assert self.uc.mem_read(b1+y*self.stride1+40,self.stride1-40)==b"\xee"*(self.stride1-40)


class TestCPU(unittest.TestCase):
    def test_horizontal_and_vertical_pixel_oracle(self):
        for stride1,stride2 in ((40,44),(44,48)):
            m=Machine(stride1=stride1,stride2=stride2)
            for frame in (0,1,7,8,16,31,63,64,127,191):
                with self.subTest(frame=frame,strides=(stride1,stride2)):
                    m.call("pf1",frame)
                    m.call("pf2",frame)
                    for x in (0,1,7,8,15,32,63,64,79,159,318,319):
                        for y in (0,1,15,16,31,32,63,64,99,199):
                            self.assertEqual(m.pen(1,x,y),PIXELS_PF1[((x+frame)//8)&7])
                            self.assertEqual(m.pen(2,x,y),PIXELS_PF2[(((y+frame)&63)//16)])
                    m.padding()
            self.assertEqual(m.pen(2,0,(64-(191&63))&63),0)
            print(f"M21_P1F_CPU_PIXELS_PASS stride1={stride1} stride2={stride2}",flush=True)

    def test_state_guard_rejects_before_writes(self):
        m=Machine()
        m.put(CTX,1)
        self.assertEqual(m.call("run",0),0)
        self.assertEqual(m.uc.mem_read(P1,1),b"\xee")
        self.assertEqual(m.uc.mem_read(P2,1),b"\xee")
        self.assertEqual(m.get(FRAME),0)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    args=parser.parse_args()
    BINARY=assemble(args.vasm)
    unittest.main(argv=["m21p1f"],verbosity=2)
