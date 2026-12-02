#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Execute the standalone feasibility probe against a strict OS-call model.
Only MC68020 code, ownership, arguments, state transitions and cleanup are
tested. The synthesized merged Copper words are not a model of real DMA.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6,UC_M68K_REG_A7)
EX,GFX,INTUI=0x50000,0x52000,0x54000
SCREEN,VIEW,CPR,LOF,TAB,CM,WIN=0x60000,0x61000,0x62000,0x63000,0x64000,0x65000,0x66000
VP=SCREEN+44
DESCS,DATA,BLANK,UCL,CL=0x67000,0x68000,0x69000,0x69100,0x69200
STOP,STACK=0x40000,0x8f000
MASK=0xffffffff


class Model:
    def __init__(self,code,base,version,fault=None):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x90000)
        self.u.mem_write(base,code)
        self.base,self.size,self.fault=base,len(code),fault
        self.open=set();self.alloc=set();self.data=set();self.own=set()
        self.closed=True;self.window=False;self.hidden=False
        self.rebuild=0;self.rethink=0;self.frames=0;self.depth=0
        self.calls=[];self.ops=[];self.pending=None;self.cl=False
        self.ac=0;self.gets=0;self.seen_overlay=False;self.copper_freed=False
        self.w32(4,EX)
        self.w16(GFX+16,1100);self.w16(GFX+18,544);self.w16(GFX+20,version)
        self.w16(INTUI+16,900);self.w16(INTUI+20,version)
        self.w32(GFX+34,VIEW);self.w32(GFX+50,LOF);self.w32(GFX+54,0)
        self.w8(GFX+166,1);self.w32(GFX+208,TAB)
        self.w16(GFX+444,1);self.w8(GFX+448,1)
        self.w32(TAB,0x12345678)  # foreign OS pointer identity, never dereference
        self.w32(VIEW,VP);self.w32(VIEW+4,CPR)
        self.w32(CPR+4,LOF);self.w16(CPR+8,1);self.w32(LOF,0xfffffffe)
        self.w32(VP+4,CM);self.w16(VP+24,320);self.w16(VP+26,256)
        self.w16(VP+32,0x5000)
        self.vectors={}
        for lib,offsets in ((EX,(552,414,198,210,534,132,138)),
             (GFX,(792,708,192,270,390,1020,930,426,594,378,372,366,414,546,1032)),
             (INTUI,(612,606,270,378,390,60,72,66))):
            for off in offsets:
                self.vectors[lib-off]=(lib,off)
                self.u.mem_write(lib-off,b'\x4e\x75')
        self.u.hook_add(UC_HOOK_CODE,self.os)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.on_write)

    def w8(self,p,n):self.u.mem_write(p,bytes([n]))
    def w16(self,p,n):self.u.mem_write(p,pack('>H',n&65535))
    def w32(self,p,n):self.u.mem_write(p,pack('>I',n&MASK))
    def r16(self,p):return unpack('>H',self.u.mem_read(p,2))[0]
    def r32(self,p):return unpack('>I',self.u.mem_read(p,4))[0]
    def r8(self,p):return self.u.mem_read(p,1)[0]
    def d(self,n):return self.u.reg_read(D[n])
    def a(self,n):return self.u.reg_read(A[n])
    def ret(self,n):self.u.reg_write(D[0],n&MASK)
    def tags(self,p):
        out={}
        for i in range(32):
            tag=self.r32(p+i*8)
            if tag==0:return out
            assert tag not in out
            out[tag]=self.r32(p+i*8+4)
        raise AssertionError('unterminated tags')
    def on_write(self,u,access,p,n,v,user):
        # The real native code may change only its own code/data and stack,
        # or its owned Screen.ViewPort.UCopIns. OS writes are in the mock.
        assert (self.base<=p and p+n<=self.base+self.size or
                STACK-8192<=p and p+n<=STACK+4 or p==VP+20 and n==4),hex(p)
    def merge(self):
        if self.r32(VP+20):
            assert self.r32(VP+20)==UCL
            assert self.ops[0]==('wait',32,0) and self.ops[-1]==('wait',10000,255)
            assert len(self.ops)==6
            assert [x[1] for x in self.ops[1:5]]==[0x140,0x142,0x120,0x122]
            assert ((self.ops[3][2]<<16)|self.ops[4][2])==DATA+4
            words=[(r<<16)|v for op,r,v in self.ops[1:5]]
            if self.fault=='merge':words[3]^=2
            words+=[0xfffffffe]
            self.seen_overlay=True
        else:words=[0xfffffffe]
        self.u.mem_write(LOF,pack('>'+str(len(words))+'I',*words))
        self.w16(CPR+8,len(words))
    def os(self,u,pc,size,user):
        if pc not in self.vectors:return
        lib,off=self.vectors[pc];self.calls.append((lib,off))
        if self.depth:assert lib==EX and off in (132,138,534)
        if lib==EX:
            if off==552:
                name=bytes(self.u.mem_read(self.a(1),20)).split(b'\0')[0]
                which=GFX if name==b'graphics.library' else INTUI
                assert self.d(0)==39
                if self.fault==('gfx' if which==GFX else 'intuition'):self.ret(0);return
                self.open.add(which);self.ret(which)
            elif off==414:
                assert self.a(1) in self.open
                self.open.remove(self.a(1))
            elif off==198:
                n=self.d(0);assert n in (72,12)
                if self.fault==('blank' if n==72 else 'ucl'):self.ret(0);return
                p=BLANK if n==72 else UCL
                assert self.d(1)==(0x10002 if n==72 else 0x10001)
                assert p not in self.alloc
                self.alloc.add(p);self.u.mem_write(p,bytes(n));self.ret(p)
            elif off==210:
                p=self.a(1)
                assert p in self.alloc
                if p==BLANK:assert not self.window and self.d(0)==72
                else:assert self.r32(VP+20)==0 and not self.cl and self.d(0)==12
                self.alloc.remove(p)
            elif off==534:
                p=self.a(1)
                self.ret(2 if DATA<=p<DATA+8*128 or LOF<=p<LOF+8192 else 1)
            elif off==132:self.depth+=1
            elif off==138:
                assert self.depth==1
                self.depth-=1
            return
        assert lib in self.open
        if lib==INTUI:
            if off==612:
                t=self.tags(self.a(1))
                assert self.a(0)==0 and t[0x80000023]==320 and t[0x80000024]==256
                assert t[0x80000025]==8 and t[0x80000032]==0x21000 and t[0x8000003f]==1
                if self.fault=='screen':self.ret(0);return
                self.closed=False;self.ret(SCREEN)
            elif off==606:
                assert not self.closed and self.tags(self.a(1))[0x80000070]==SCREEN
                if self.fault=='window':self.ret(0);return
                self.window=True;self.ret(WIN)
            elif off==270:
                assert self.window and self.a(0)==WIN and self.a(1)==BLANK
                assert (self.d(0),self.d(1),self.d(2),self.d(3))==(16,16,0,0)
                self.hidden=True
            elif off==60:
                assert self.window and self.a(0)==WIN
                self.hidden=False
            elif off==72:
                assert self.window and self.a(0)==WIN and not self.hidden
                self.window=False
            elif off==66:
                assert self.a(0)==SCREEN and not self.window
                if self.fault=='close':self.ret(0);return
                self.closed=True
                if self.r32(VP+20):
                    assert UCL in self.alloc and self.cl
                    self.alloc.remove(UCL);self.cl=False;self.w32(VP+20,0)
                self.ret(1)
            elif off==378:
                assert self.a(0)==SCREEN
                self.rebuild+=1
                self.ret(1 if self.fault=='make'+str(self.rebuild) else 0)
            elif off==390:
                self.rethink+=1
                if self.fault=='rethink'+str(self.rethink):self.ret(1);return
                self.merge();self.ret(0)
            return
        if off==792:self.ret(0x21000)
        elif off==708:
            assert self.a(0)==CM
            t=self.tags(self.a(1));assert t[0x8000002c]==t[0x8000002d]==16 and 0x80000024 in t
            self.ret(1 if self.fault=='video' else 0)
        elif off==192:assert self.a(0)==VP and self.d(0)==32
        elif off==270:
            self.frames+=1
            if self.fault=='focus' and self.frames==8:self.w32(VIEW,0)
        elif off==390:
            assert (self.d(0),self.d(1),self.d(2))==(2,16,16)
            self.w16(self.a(0),2);self.w16(self.a(0)+2,16)
        elif off==1020:
            i=self.ac;self.ac+=1
            assert self.tags(self.a(1))[0x81000000]==16
            if self.fault=='data'+str(i):self.ret(0);return
            p=DESCS+16*i;q=DATA+128*i
            self.w32(p,q);self.w16(p+4,16);self.w16(p+10,65535);self.w16(p+12,1)
            self.u.mem_write(q+4,b'\xff\xff\x00\x00'*16)
            self.data.add(p);self.ret(p)
        elif off==930:
            ch=self.tags(self.a(1))[0x82000020];p=self.a(2);self.gets+=1
            assert 1<=ch<=7 and p==DESCS+ch*16 and ch not in self.own
            if self.fault=='get'+str(ch):self.ret(-1);return
            self.own.add(ch);self.w8(GFX+166,self.r8(GFX+166)|(1<<ch))
            self.w16(p+10,ch);self.ret(ch)
        elif off==426:
            p=self.a(1);ch=self.r16(p+10)
            assert ch in self.own and self.a(0)==VP
            x,y=self.d(0),self.d(1)
            assert 0<=x<=320 and y==96
            q=self.r32(p)
            self.w16(q,((y+44)<<8)|((x+64)//2));self.w16(q+2,(y+60)<<8)
            self.w32(TAB+ch*4,p)
        elif off==594:
            assert self.a(0)==UCL and self.d(0)==12
            if self.fault=='cinit':self.ret(0);return
            self.cl=True;self.w32(UCL+4,CL);self.w32(UCL+8,CL);self.ret(CL)
        elif off in (372,378):
            assert self.a(1)==UCL and self.cl and self.pending is None
            self.pending=('move',self.d(0)&0x1fe,self.d(1)&65535) if off==372 else ('wait',self.d(0),self.d(1))
        elif off==366:
            assert self.pending is not None
            self.ops.append(self.pending);self.pending=None;self.w16(CL+28,len(self.ops))
        elif off==414:
            ch=self.d(0);assert 1<=ch<=7 and ch in self.own
            self.own.remove(ch);self.w32(TAB+ch*4,0)
            self.w8(GFX+166,self.r8(GFX+166)&~(1<<ch))
        elif off==546:
            assert self.a(0)==CL and self.cl and self.r32(VP+20)==0
            self.cl=False;self.copper_freed=True
        elif off==1032:
            p=self.a(2)
            assert self.closed and not self.own and p in self.data
            self.data.remove(p)
    def run(self):
        self.w32(STACK,STOP)
        self.u.reg_write(A[7],STACK)
        self.u.emu_start(self.base,STOP,count=2000000)
        assert self.u.reg_read(UC_M68K_REG_PC)==STOP,'did not return'
        assert self.a(7)==STACK+4
        assert self.depth==0 and not self.open and not self.own and not self.window
        assert self.r8(GFX+166)==1 and self.r8(GFX+448)==1 and self.r32(TAB)==0x12345678
        if self.fault!='close':
            assert self.closed and not self.alloc and not self.data and not self.cl
        return self.d(0)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('raw',type=Path);args=p.parse_args()
    code=args.raw.read_bytes()
    faults={'gfx':10,'intuition':11,'screen':12,'window':13,'blank':13,'video':14,
            'ucl':18,'cinit':18,'merge':19,'focus':17,'close':92,
            'make1':14,'make2':19,'make3':21,'rethink1':14,'rethink2':19,'rethink3':21}
    faults.update({'data'+str(i):15 for i in range(8)})
    faults.update({'get'+str(i):16 for i in range(1,8)})
    cases=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            m=Model(code,base,version)
            assert m.run()==0 and m.seen_overlay and m.copper_freed
            cases+=1
            for fault,rc in faults.items():
                m=Model(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                cases+=1
    print('S3A3_PROBE_CPU_MODEL_PASS',cases,'cases',len(code),'bytes',sha256(code).hexdigest())
    print('REAL_DMA_AND_OS_RENDER_NOT_TESTED')

if __name__=='__main__':main()
