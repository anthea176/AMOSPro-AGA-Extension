#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Alpha.36 DPF public adapters: real 68020, mocked OS and palette owner.

Runs exact P2a and Line/Quad kernels through the AMOS reverse parameter ABI,
verifying stack, preservation, per-playfield dirty, and refusal. Palette
owner is a register spy here; this is NOT an OS/AMOS integration test.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from subprocess import run
from tempfile import TemporaryDirectory
from unicorn import UC_HOOK_CODE
from unicorn import m68k_const as reg
from test_m21_p2a_draw_target_cpu import Machine, ROOT, CTX
from test_primitive_line_cpu import D, A, GFX, STACK, STOP, ARGS
from test_m15_draw_r41 import raster
from test_primitive_quad_cpu import coverage

PUBLIC_CTX = 0x323000
PC = 0x300000
SELECT, LINE, QUAD, FILL, CLEAR, PAL_SET, PAL_GET, VBL = range(0,32,4)
WRAPPER = """
    bra.w M21A36_DRAW_SELECT
    bra.w M21A36_DRAW_LINE
    bra.w M21A36_DRAW_QUAD
    bra.w M21A36_DRAW_FILL
    bra.w M21A36_DRAW_CLEAR
    bra.w M21A36_DRAW_PALETTE_SET
    bra.w M21A36_DRAW_PALETTE_GET
    bra.w M21A36_DRAW_WAIT_VBL
    include "src/native/m21/M21_ALPHA36_DRAW_MC68020.s"
; Spy only: owner implementation is tested separately.
M21A36_PALETTE_SET:
    move.l d0,600(a0)
    move.l d1,604(a0)
    addq.l #1,608(a0)
    moveq #1,d0
    rts
M21A36_PALETTE_GET:
    move.l d0,600(a0)
    addq.l #1,608(a0)
    move.l #$00123456,d0
    rts
"""

def assemble(vasm):
    with TemporaryDirectory() as work:
        source=Path(work)/'test.s'
        source.write_text(WRAPPER,encoding='ascii')
        outputs=[]
        for i in range(2):
            out=Path(work)/str(i)
            run([str(vasm),'-Fbin','-m68020','-no-opt','-quiet','-DPRIM_P2=1',
                 '-o',str(out),str(source)],cwd=ROOT,check=True)
            outputs.append(out.read_bytes())
        assert outputs[0]==outputs[1]
        print('M21_ALPHA36_DRAW reproducible test image',len(outputs[0]),sha256(outputs[0]).hexdigest())
        return outputs[0]

class Public(Machine):
    def __init__(self, code, specs):
        super().__init__(code, PC, specs)
        self.m.mem_write(PUBLIC_CTX,bytes(640))
        self.m.mem_write(PUBLIC_CTX+96,self.ctx)
        self.put(0,3)
        self.put(180,1)
        self.vbls=0
        self.m.mem_write(GFX-270,b'\x4e\x75')
        self.m.hook_add(UC_HOOK_CODE,self.wait_vbl,begin=GFX-270,end=GFX-270)

    def put(self,off,value):
        self.m.mem_write(PUBLIC_CTX+off,pack('>I',value&0xffffffff))

    def get(self,off):
        return unpack('>I',self.m.mem_read(PUBLIC_CTX+off,4))[0]

    def wait_vbl(self,m,*_):
        assert m.reg_read(A[6])==GFX
        self.vbls+=1
        for r in D[:2]+A[:2]: m.reg_write(r,0xdeadcafe)

    def invoke(self, op, args, expected=1, points=(), quiet=False):
        m=self.m
        before=self.snap()
        context=bytes(m.mem_read(PUBLIC_CTX,640))
        os_calls=self.os_calls
        vbls=self.vbls
        selected=self.get(104)
        s=self.surfaces[selected-1 if selected in (1,2) else 0]
        self.target=s
        self.w,self.h,self.depth,self.pitch,self.size,self.planes=(
            s.w,s.h,s.depth,s.pitch,s.size,s.planes)
        before_spies=self.get(608)
        m.reg_write(reg.UC_M68K_REG_SR,0)
        for i,r in enumerate(D+A): m.reg_write(r,0x12340000+i)
        # Exact AMOS convention: last arg D3, remaining args reversed at A3.
        if args:
            m.reg_write(D[3],args[-1]&0xffffffff)
            if len(args)>1:
                m.mem_write(ARGS,pack('>'+'I'*(len(args)-1),*(x&0xffffffff for x in args[-2::-1])))
        for r,v in zip((A[0],A[3],A[6],A[7]),(PUBLIC_CTX,ARGS,GFX,STACK)):
            m.reg_write(r,v)
        keep={r:m.reg_read(r) for r in D+A[:7] if r not in (D[2],D[3],A[3])}
        if op==VBL:
            keep.update({r:m.reg_read(r) for r in (D[2],D[3])})
        m.mem_write(STACK,pack('>I',STOP))
        m.emu_start(PC+op,STOP,count=4000000)
        assert m.reg_read(reg.UC_M68K_REG_PC)==STOP and m.reg_read(A[7])==STACK+4
        assert all(m.reg_read(r)==v for r,v in keep.items())
        assert m.reg_read(A[3])==ARGS+4*max(0,len(args)-1)
        if op!=VBL:
            assert m.reg_read(D[2])==0
            assert m.reg_read(D[3])==expected&0xffffffff,(op,args,expected,hex(m.reg_read(D[3])))
        assert not self.owned and self.pending is None and self.rect_pending is None
        if quiet:
            assert self.os_calls==os_calls
        if op==VBL:
            assert self.vbls==vbls+expected

        exp=[[bytearray(p) for p in group] for group in before]
        ctx=bytearray(context)
        if expected==1 and op==SELECT:
            ctx[104:108]=pack('>I',args[0])
        if op in (LINE,QUAD,FILL,CLEAR) and expected:
            pen=0 if op==CLEAR else args[-1]
            for x,y in points:
                at=16+y*s.pitch+x//8
                bit=128>>(x%8)
                for i,data in enumerate(exp[selected-1]):
                    data[at]=data[at]|bit if pen&(1<<i) else data[at]&~bit
            if selected==2:
                ctx[188:192]=pack('>I',1)
        if op in (PAL_SET,PAL_GET) and self.get(608)!=before_spies:
            assert expected in (1,0x123456)
            ctx[600:604]=pack('>I',args[0])
            if op==PAL_SET:
                ctx[604:608]=pack('>I',args[1]<<16|args[2]<<8|args[3])
            ctx[608:612]=pack('>I',before_spies+1)
        assert self.snap()==exp,(op,args,selected)
        assert bytes(m.mem_read(PUBLIC_CTX,640))==ctx,(op,args)
        self.n+=1

def exercise(code):
    calls=0
    for d1 in range(1,5):
        for d2 in range(1,5):
            p=Public(code,((319,201,d1,4,3),(640,256,d2,8,2)))
            for pf,depth in ((1,d1),(2,d2)):
                p.put(188,0)
                pen=(1<<depth)-1
                face=[(1,2),(9,2),(10,9),(3,7)]
                p.invoke(SELECT,(pf,),quiet=True)
                p.invoke(LINE,(2,3,11,8,pen),points=raster(2,3,11,8))
                p.invoke(QUAD,tuple(x for pt in face for x in pt)+(pen,),
                         points=coverage(face,p.target.w if pf==2 else 319,256 if pf==2 else 201))
                rect=[(x,y) for x in range(3,8) for y in range(4,7)]
                p.invoke(FILL,(3,4,5,3,pen),points=rect)
                p.invoke(CLEAR,(3,4,5,3),points=rect)
                assert p.get(188)==int(pf==2)
                p.put(188,0)
                p.invoke(FILL,(3,4,5,3,pen+1),expected=0,quiet=True)
                assert p.get(188)==0
                safe=96+12+(pf-1)*36+32
                p.put(safe,0)
                for op,args in ((LINE,(2,3,11,8,pen)),(QUAD,(1,2,9,2,10,9,3,7,pen)),
                                (FILL,(3,4,5,3,pen)),(CLEAR,(3,4,5,3))):
                    p.invoke(op,args,expected=0,quiet=True)
                assert p.get(188)==0
                p.put(safe,1)
                p.invoke(PAL_SET,(pen,18,52,86),quiet=True)
                p.invoke(PAL_GET,(pen,),expected=0x123456,quiet=True)
                for val in (-1,256):
                    p.invoke(PAL_SET,(pen,val,2,3),expected=0,quiet=True)
                    p.invoke(PAL_SET,(pen,1,val,3),expected=0,quiet=True)
                    p.invoke(PAL_SET,(pen,1,2,val),expected=0,quiet=True)
                p.invoke(VBL,(),quiet=True)
            p.invoke(SELECT,(3,),expected=0,quiet=True)
            for db in (0,2):
                p.put(180,db)
                p.invoke(FILL,(0,0,1,1,1),expected=0,quiet=True)
                if db==2:
                    p.invoke(SELECT,(1,),expected=0,quiet=True)
                    p.invoke(PAL_GET,(1,),expected=-1,quiet=True)
                    p.invoke(PAL_SET,(1,2,3,4),expected=0,quiet=True)
            p.put(0,4)
            p.invoke(SELECT,(1,),expected=0,quiet=True)
            p.invoke(VBL,(),expected=0,quiet=True)
            p.invoke(PAL_GET,(1,),expected=-1,quiet=True)
            p.invoke(CLEAR,(1,2,3,4),expected=0,quiet=True)
            calls+=p.n
    print('M21_ALPHA36_DRAW_CPU_PASS',calls,'public adapter calls; mocked owner/OS, no AMOS runtime')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    args=parser.parse_args()
    exercise(assemble(args.vasm.resolve()))
