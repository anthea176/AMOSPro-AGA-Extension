#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""M21 P2a private resolver, exact alpha35 Line/Quad, RectFill/SetRast model."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from subprocess import run
from tempfile import TemporaryDirectory
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import m68k_const as reg
from test_primitive_line_cpu import Line, A, D, GFX, STACK, STOP, ARGS, CUSTOM, OWN, WAIT, DISOWN
from test_primitive_quad_cpu import coverage
from test_m15_draw_r41 import raster
from build_quad_compiler_alpha35 import build
from build_primitives_in_memory import ROOT
from compiler_relocation import unpack_ap20

SRC = ROOT / 'src/native/m21/M21_P2A_DRAW_TARGET_MC68020.s'
CTX, BM1, BM2, EXEC = 0x321000, 0x321100, 0x321200, 0x350000
SELECT, LINE, QUAD, FILL, CLEAR = range(0,20,4)
INIT, SET, RECT, APEN, DRMD = [GFX+n for n in (-198,-234,-306,-342,-354)]
GEN = 0x5678


def assemble(vasm):
    with TemporaryDirectory() as work:
        paths = [Path(work)/str(i) for i in range(2)]
        for p in paths:
            run([str(vasm), '-Fbin', '-m68020', '-no-opt', '-quiet',
                 '-DPRIM_P2=1', '-o', str(p), str(SRC)], cwd=ROOT, check=True)
        a,b = [p.read_bytes() for p in paths]
    assert a==b
    image=build(vasm)
    assert image==(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    native=unpack_ap20(image)[1][269]
    assert a[-1494:]==native[-1494:], 'exact alpha35 kernel'
    print('P2a assembled twice',len(a),sha256(a).hexdigest(),
          'alpha35 kernel suffix exact',sha256(a[-1494:]).hexdigest(),flush=True)
    return a


class Surface:
    def __init__(self, bm, base, w, h, depth, extra, rows_extra):
        self.bm,self.w,self.h,self.depth=bm,w,h,depth
        self.pitch=(w+15)//16*2+extra
        self.rows=h+rows_extra
        self.size=self.pitch*self.rows
        self.planes=[base+16+i*(self.size+64) for i in range(depth)]
        self.attrs={0:self.rows,4:depth,8:self.pitch*8,12:10}
        self.record=pack('>9I',bm,w,h,depth,self.pitch,self.rows,self.size,GEN,1)
        self.bitmap=pack('>HHBBH8I',self.pitch,self.rows,0,depth,0,
                          *self.planes,*([0]*(8-depth)))


class Machine(Line):
    # Reuse the independent line DMA register decoder, not its single-PF harness.
    def __init__(self, code, pc, specs):
        self.pc=pc
        self.m=m=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        m.ctl_set_cpu_model(reg.UC_CPU_M68K_M68020)
        m.mem_map(0,0x400000)
        m.mem_map(CUSTOM,0x1000)
        m.mem_write(pc,code)
        m.mem_write(4,pack('>I',EXEC))
        m.mem_write(GFX+16,pack('>HHH',960,0,40))
        m.mem_write(EXEC+16,pack('>HHH',600,0,40))
        self.surfaces=[Surface(bm,base,*spec) for bm,base,spec in
                       zip((BM1,BM2),(0x10000,0x180000),specs)]
        self.ctx=pack('>3I',1,GEN,1)+b''.join(s.record for s in self.surfaces)
        m.mem_write(CTX,self.ctx)
        for i,s in enumerate(self.surfaces):
            m.mem_write(s.bm,s.bitmap)
            for j,p in enumerate(s.planes):
                m.mem_write(p-16,bytes([0xa5^i^j])*(s.size+32))
        self.owned=self.ready=False
        self.pending=self.rect_pending=None
        self.launches=self.waits=self.os_calls=self.sets=self.rects=0
        self.octants=set()
        self.fast=None
        self.rp=None
        for address in (OWN,WAIT,DISOWN,GFX-960,EXEC-534,INIT,SET,RECT,APEN,DRMD):
            m.mem_write(address,b'\x4e\x75')
            m.hook_add(UC_HOOK_CODE,self.os,begin=address,end=address)
        m.hook_add(UC_HOOK_MEM_WRITE,self.custom,begin=CUSTOM,end=CUSTOM+4095)
        self.n=0

    def os(self,m,addr,size,user):
        self.os_calls+=1
        g=lambda i:m.reg_read(D[i])
        if addr in (OWN,WAIT,DISOWN):
            if addr==WAIT:
                self.waits+=1
                if self.rect_pending:
                    s,points,pen=self.rect_pending
                    self.paint(s,points,pen)
                    self.rect_pending=None
            return super().os(m,addr,size,user)
        if addr==EXEC-534:
            assert m.reg_read(A[6])==EXEC
            p=m.reg_read(A[1])
            result=2 if p!=self.fast and any(
                start<=p<start+s.size for s in self.surfaces for start in s.planes) else 0
        else:
            assert m.reg_read(A[6])==GFX
            result=0
            if addr==GFX-960:
                s,=[s for s in self.surfaces if s.bm==m.reg_read(A[0])]
                assert s is self.target
                result=s.attrs[g(1)]
            elif addr==INIT:
                self.rp=m.reg_read(A[1])
                assert STACK-512<self.rp<STACK
                m.mem_write(self.rp,bytes(128))
                self.rpen=self.mode=None
            else:
                assert m.reg_read(A[1])==self.rp
                bm=unpack('>I',m.mem_read(self.rp+4,4))[0]
                assert bm==self.target.bm
                if addr==APEN:
                    self.rpen=g(0)
                elif addr==DRMD:
                    self.mode=g(0)
                elif addr==SET:
                    assert not self.rect_pending
                    s=self.target
                    assert s.w==s.pitch*8 and s.h==s.rows
                    self.rect_pending=(s,((x,y) for y in range(s.h) for x in range(s.w)),g(0))
                    self.sets+=1
                elif addr==RECT:
                    assert self.mode==0 and self.rpen is not None and not self.rect_pending
                    x,y,x2,y2=[g(i) for i in range(4)]
                    s=self.target
                    assert 0<=x<=x2<s.w and 0<=y<=y2<s.h
                    self.rect_pending=(s,((xx,yy) for yy in range(y,y2+1)
                                            for xx in range(x,x2+1)),self.rpen)
                    self.rects+=1
                else:
                    raise AssertionError(hex(addr))
        for r in D[:2]+A[:2]:
            m.reg_write(r,0xdeadbeef)
        m.reg_write(D[0],result)

    def paint(self,s,points,pen):
        points=list(points)
        for i,p in enumerate(s.planes):
            data=bytearray(self.m.mem_read(p,s.size))
            for x,y in points:
                off=y*s.pitch+x//8
                mask=128>>(x%8)
                data[off]=data[off]|mask if pen&(1<<i) else data[off]&~mask
            self.m.mem_write(p,bytes(data))

    def snap(self):
        return [[bytes(self.m.mem_read(p-16,s.size+32))
                 for p in s.planes] for s in self.surfaces]

    def word(self,off,value):
        self.m.mem_write(CTX+off,pack('>I',value))

    def call(self,op,pen=0,args=(),points=None,ok=True,quiet=False,ctx=CTX,argptr=ARGS,gfx=GFX):
        m=self.m
        before=self.snap()
        context=bytes(m.mem_read(CTX,84))
        selected=unpack('>I',context[8:12])[0]
        self.target=self.surfaces[selected-1 if selected in (1,2) else 0]
        s=self.target
        self.w,self.h,self.depth,self.pitch,self.size,self.planes=(
            s.w,s.h,s.depth,s.pitch,s.size,s.planes)
        before_os=self.os_calls
        before_dma=self.launches
        if args:
            m.mem_write(ARGS,pack('>'+'i'*len(args),*args))
        m.reg_write(reg.UC_M68K_REG_SR,0)
        for i,r in enumerate(D+A):
            m.reg_write(r,0x12340000+i)
        for r,v in zip([D[0],A[0],A[1],A[6],A[7]],(pen,ctx,argptr,gfx,STACK)):
            m.reg_write(r,v&0xffffffff)
        keep={r:m.reg_read(r) for r in D[2:]+A[:7]}
        m.mem_write(STACK,pack('>I',STOP))
        m.emu_start(self.pc+op,STOP,count=4000000)
        assert m.reg_read(reg.UC_M68K_REG_PC)==STOP and m.reg_read(A[7])==STACK+4
        assert all(m.reg_read(r)==v for r,v in keep.items())
        assert m.reg_read(D[0])==int(ok),(op,pen,args,selected,m.reg_read(D[0]))
        assert not self.owned and self.pending is None and self.rect_pending is None
        if quiet:
            assert self.os_calls==before_os
        if not ok:
            assert self.launches==before_dma
        if op==SELECT and ok:
            context=context[:8]+pack('>I',pen)+context[12:]
        assert bytes(m.mem_read(CTX,84))==context
        expected=[[bytearray(p) for p in group] for group in before]
        if ok and op!=SELECT:
            assert points is not None
            if op==CLEAR:
                pen=0
            for x,y in points:
                assert 0<=x<s.w and 0<=y<s.h
                at=16+y*s.pitch+x//8
                bit=128>>(x%8)
                for i,data in enumerate(expected[selected-1]):
                    data[at]=data[at]|bit if pen&(1<<i) else data[at]&~bit
        assert self.snap()==expected,(op,pen,args,selected)
        self.n+=1

    def valid(self,pf):
        self.call(SELECT,pf,quiet=True)
        s=self.surfaces[pf-1]
        pen=(1<<s.depth)-1
        points=[(1,1),(min(s.w-1,12),min(s.h-1,7))]
        self.call(LINE,pen,sum((tuple(p) for p in points),()),raster(*sum((tuple(p) for p in points),())))
        points=[(-3,2),(min(s.w-1,19),5)]
        self.call(LINE,0,sum((tuple(p) for p in points),()),
                  [(x,y) for x,y in raster(*sum((tuple(p) for p in points),())) if 0<=x<s.w and 0<=y<s.h])
        face=[(-2,1),(min(s.w,20),0),(min(s.w,24),min(s.h,12)),(1,min(s.h,14))]
        self.call(QUAD,pen,sum((tuple(p) for p in face),()),coverage(face,s.w,s.h))
        rect=(s.w-5,s.h-3,5,3)
        pix=[(x,y) for y in range(s.h-3,s.h) for x in range(s.w-5,s.w)]
        self.call(FILL,pen,rect,pix)
        self.call(CLEAR,0xffffffff,rect,pix)
        self.call(FILL,1<<s.depth,rect,ok=False,quiet=True)
        self.call(FILL,pen,(-1,0,5,2),ok=False,quiet=True)
        self.call(FILL,pen,(0,0,0,2),ok=False,quiet=True)
        self.call(FILL,pen,(0,0,0x7fffffff,2),ok=False,quiet=True)
        self.call(CLEAR,0,(s.w-1,0,2,1),ok=False,quiet=True)

    def reject_all(self,quiet=True):
        for op,args in [(LINE,(0,0,5,4)),(QUAD,(0,0,5,0,5,4,0,4)),
                        (FILL,(0,0,5,4)),(CLEAR,(0,0,5,4))]:
            self.call(op,0,args,ok=False,quiet=quiet)


def matrix(code):
    total=0
    for pc in (0x300000,0x300802):
        for d1 in range(1,5):
            for d2 in range(1,5):
                m=Machine(code,pc,((319,201,d1,4,3),(640,256,d2,8,2)))
                m.valid(1)
                m.valid(2)
                m.valid(1)    # return to first PF, preserve previously drawn pixels
                assert m.launches==2*d1+d2
                total+=m.n
        m=Machine(code,pc,((320,256,4,0,0),(641,513,4,6,2)))
        m.valid(1)
        m.valid(2)
        total+=m.n
        m=Machine(code,pc,((1,1,1,0,0),(17,1,2,2,0)))
        for pf,s in enumerate(m.surfaces,1):
            m.call(SELECT,pf,quiet=True)
            m.call(LINE,1,(0,0,0,0),[(0,0)])
            m.call(QUAD,1,(0,0,1,0,1,1,0,1),[(0,0)])
            m.call(CLEAR,0,(0,0,1,1),[(0,0)])
        total+=m.n
        m=Machine(code,pc,((32,16,4,0,0),(31,17,3,4,1)))
        for pf,s in enumerate(m.surfaces,1):
            m.call(SELECT,pf,quiet=True)
            pix=[(x,y) for y in range(s.h) for x in range(s.w)]
            m.call(FILL,(1<<s.depth)-1,(0,0,s.w,s.h),pix)
            m.call(CLEAR,0,(0,0,s.w,s.h),pix)
        assert m.sets==2 and m.rects==2
        # Every invalid context/record field restored before next case.
        for off,val in ((0,0),(0,4),(4,0),(8,0),(8,3),(12+28,1),
                        (48+28,1),(48+32,0),(48+32,2),(48,0),
                        (48+4,0),(48+8,32768),(48+12,5),
                        (48+16,2),(48+20,0),(48+24,1),(48+24,0xffffffff)):
            orig=bytes(m.m.mem_read(CTX+off,4))
            m.word(off,val)
            m.reject_all()
            if off in (0,4,12+28,48+28):
                m.call(SELECT,1,ok=False,quiet=True)
            m.m.mem_write(CTX+off,orig)
        for pf in (0,3,-1):
            m.call(SELECT,pf,ok=False,quiet=True)
        m.call(SELECT,1,quiet=True)
        # Exact alias and partial overlap (selected vs other, selected vs self).
        for bm,offset,ptr in ((BM1,8,m.surfaces[1].planes[0]),
                              (BM1,8,m.surfaces[1].planes[0]+2),
                              (BM1,12,m.surfaces[0].planes[0]+2),
                              (BM1,8,0),(BM1,8,0xfffffffe)):
            orig=bytes(m.m.mem_read(bm+offset,4))
            m.m.mem_write(bm+offset,pack('>I',ptr))
            m.reject_all()
            m.m.mem_write(bm+offset,orig)
        # Select remains independent of writable Safe state: PF1 may draw
        # while PF2 is unavailable; selecting PF2 does not grant permission.
        m.word(48+32,0)
        m.call(FILL,3,(0,0,1,1),[(0,0)])
        m.call(SELECT,2,quiet=True)
        m.reject_all()
        m.call(SELECT,1,quiet=True)
        m.call(CLEAR,0,(0,0,1,1),[(0,0)])
        m.word(48+32,1)
        m.fast=m.surfaces[0].planes[-1]
        m.reject_all(quiet=False)
        m.fast=m.surfaces[0].planes[-1]+m.surfaces[0].size-1
        m.reject_all(quiet=False)
        m.fast=None
        m.surfaces[0].attrs[12]=2
        m.reject_all(quiet=False)
        m.surfaces[0].attrs[12]=10
        m.call(LINE,0,(16384,0,0,0),ok=False,quiet=False)
        m.call(QUAD,0,(0,0,1,1,0,1,1,0),ok=False,quiet=False)
        for bad in (0,CTX+1):
            m.call(SELECT,1,ok=False,quiet=True,ctx=bad)
            m.call(FILL,0,(0,0,1,1),ok=False,quiet=True,ctx=bad)
        m.call(FILL,0,(0,0,1,1),ok=False,quiet=True,argptr=ARGS+1)
        m.call(FILL,0,(0,0,1,1),ok=False,quiet=True,gfx=GFX+1)
        total+=m.n
    print('M21 P2a CPU PASS',total,'calls; 16 depth pairs, two placements, independent pixels, guards, modeled DMA and refusals',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    args=parser.parse_args()
    matrix(assemble(args.vasm.resolve()))


if __name__=='__main__':
    main()
