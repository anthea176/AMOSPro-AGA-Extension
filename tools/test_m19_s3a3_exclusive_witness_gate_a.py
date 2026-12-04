#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual I1e.2 + I1e.4 MC68020, mocked OS, no native DMA claims."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn.m68k_const import *
from test_m19_s3a3_exclusive_fusion_gate_a import (
    Machine as Fusion,D,A,STACK,STOP,EX,GFX,INT,R,SCR,VIEW,TABLE,CI,
    NEUT,DATA,VP,UCL,S0,S1,CPR,LOF)

W,STATE,WIN,CACHE,BLANK,RI,BM0,BM1,DB,SB0,SB1,TAIL=(
    0x49000,0x49100,0x49200,0x49300,0x49400,0x49500,
    0x49600,0x49700,0x49800,0x49900,0x49a00,0x49b00)
class Machine(Fusion):
    def __init__(self,fusion,guard,base):
        super().__init__(fusion,base)
        self.guard_code,self.gbase=guard,base+0x3000
        self.u.mem_write(self.gbase,guard)
        self.fusion_code,self.fbase=fusion,base
    def write(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in (
            (STACK-512,STACK),(R,R+4),(R+44,R+56),(VP+20,VP+24),
            (W,W+64))),('write',hex(address),size)
    def call(self,u,address,size,user):
        if address==EX-534 and BLANK<=u.reg_read(A[1])<BLANK+72:
            u.reg_write(D[0],3);u.reg_write(D[1],0xdecade01)
            u.reg_write(A[0],0xdecade02);u.reg_write(A[1],0xdecade04)
            return
        return super().call(u,address,size,user)
    def start(self,top=44,version=40,db=False,tail=False,other=0):
        self.code,self.base=self.fusion_code,self.fbase
        n=self.prep(top,version,1,other)
        n+=self.invoke(3,1,4,('make','rethink','tof','tof'))
        for a,k in ((W,64),(STATE,40),(WIN,82),(CACHE,8),(BLANK,72),
                    (RI,12),(BM0,40),(BM1,40),(DB,48),(SB0,8),(SB1,8),(TAIL,40)):
            self.u.mem_write(a,b'\0'*k)
        self.l(STATE,SCR);self.l(STATE+4,INT);self.l(STATE+8,GFX)
        self.l(STATE+36,WIN);self.l(SCR+4,WIN)
        self.l(WIN+24,0x2000);self.l(WIN+46,SCR)
        self.l(WIN+74,BLANK);self.l(WIN+78,0x10100000)
        self.l(CACHE,BLANK);self.l(CACHE+4,WIN)
        self.l(VP+36,RI);self.l(RI+4,BM0)
        self.w(BM0,40);self.w(BM0+2,256);self.b(BM0+5,8)
        self.w(BM1,40);self.w(BM1+2,256);self.b(BM1+5,8)
        if tail:
            self.l(VP,TAIL);self.w(TAIL+32,0x2000)
        if db:
            self.l(STATE+32,DB)
            self.l(DB,SB0);self.l(DB+4,SB1)
            self.l(DB+12,0x4b000);self.l(DB+16,0x4b100)
            self.l(SB0,BM0);self.l(SB0+4,0x4c000)
            self.l(SB1,BM1);self.l(SB1+4,0x4c100)
        self.code,self.base=self.guard_code,self.gbase
        return n
    def execute(self,entry,args,ptrs,expected):
        u=self.u;self.calls=[];self.locked=False
        u.mem_write(STACK-528,b'\xa7'*16);u.mem_write(STACK+4,b'\xa7'*16)
        u.mem_write(STACK,pack('>I',STOP))
        for i,r in enumerate(D+A):u.reg_write(r,0x12340000+4*i)
        for r,v in zip(D,args):u.reg_write(r,v&0xffffffff)
        for r,v in zip(A,ptrs):u.reg_write(r,v)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK)
        u.emu_start(entry,STOP,count=150000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert u.reg_read(D[0])==expected&0xffffffff,(args,expected,hex(u.reg_read(D[0])))
        assert not self.locked and self.calls==[]
        assert all(u.reg_read(r)==v for r,v in keep.items())
        assert bytes(u.mem_read(STACK-528,16))==bytes(u.mem_read(STACK+4,16))==b'\xa7'*16
        assert bytes(u.mem_read(self.gbase,len(self.guard_code)))==self.guard_code
        return 1
    def check(self,action,expected,state=4,proof=1,ptrs=(R,W,STATE,CACHE)):
        before=bytes(self.u.mem_read(W,64))
        n=self.execute(self.gbase,(action,proof),ptrs,expected)
        assert self.rl(R)==state,(action,expected,self.rl(R))
        if expected!=1 or action==1:
            assert bytes(self.u.mem_read(W,64))==before
        return n
    def swap(self,index,relocate=False):
        self.l(DB+8,index)
        self.l(RI+4,BM1 if index else BM0)
        if relocate:
            self.u.mem_write(LOF+0x100,bytes(self.u.mem_read(LOF,self.rw(CPR+8)*4)))
            self.u.mem_write(CPR+0x20,bytes(self.u.mem_read(CPR,10)))
            self.l(CPR+0x24,LOF+0x100)
            self.l(VIEW+4,CPR+0x20);self.l(GFX+50,LOF+0x100)
    def raster(self,top,h0,h1,beam,pre,expected):
        return self.execute(self.gbase+4,(top,h0,h1,beam,pre),(),expected)

def hdr(y,x=64):
    return (((y&255)<<8)|(x>>1))<<16|(((y+16)&255)<<8)|(x&1)

def qualify(fusion,guard,base):
    m=Machine(fusion,guard,base);n=0
    for v in (39,40,47):
        for top in (0,32,44,60,64):
            for db in (False,True):
                for tail in (False,True):
                    n+=m.start(top,v,db,tail,0xfc)
                    n+=m.check(0,1)
                    n+=m.check(1,1)
                    n+=m.check(0,0)
                    if db:
                        for index in (1,0):
                            m.swap(index,relocate=(index==1))
                            for pending in (3,1,2):
                                m.l(DB+20,pending)
                                n+=m.check(2,0)
                            m.l(DB+20,0)
                            n+=m.check(2,1)
                            n+=m.check(1,1)
    for addr,val,size in (
        (WIN+24,0,4),(WIN+24,0x6000,4),(WIN+24,0xa000,4),
        (WIN+46,SCR+2,4),(SCR+4,WIN+2,4),(WIN,WIN+2,4),
        (WIN+36,1,4),(WIN+44,1,2),(WIN+74,BLANK+2,4),
        (WIN+78,0,4),(CACHE+4,WIN+2,4),(STATE+36,WIN+2,4),
        (STATE+8,GFX+2,4),(VIEW,TAIL,4),(VP+20,0,4),
        (VP+28,1,4),(VIEW+12,1,4),(RI+8,1,4),(RI,TAIL,4),
        (BM0+5,7,1),(TAIL+32,0,2),(TAIL,TAIL,4),
        (GFX+50,LOF+4,4),(LOF+16,0x01200005,4)):
        n+=m.start(tail=True)
        n+=m.check(0,1)
        {1:m.b,2:m.w,4:m.l}[size](addr,val)
        n+=m.check(1,-211,3)
        n+=m.check(0,-211,3)
    for addr,val in ((DB+20,4),(DB+8,2),(DB+4,SB0),(DB+16,0x4b000),
                     (SB1,BM0),(SB1+4,0x4c000),(RI+4,BM1)):
        n+=m.start(db=True);n+=m.check(0,1);m.l(addr,val)
        n+=m.check(1,-211,3)
    n+=m.start(db=True);n+=m.check(0,1)
    m.swap(1);m.l(DB+20,3);n+=m.check(1,0)
    m.l(DB+20,0);n+=m.check(1,-211,3) # explicit post-Swap path is required
    n+=m.start(db=True);n+=m.check(0,1)
    n+=m.check(2,-211,3) # no successful change
    n+=m.start(db=True);n+=m.check(0,1)
    m.swap(1);m.l(LOF+16,0x01200005);n+=m.check(2,-211,3)
    n+=m.start();n+=m.check(1,0)
    n+=m.check(0,0,proof=0);n+=m.check(3,0)
    n+=m.check(0,0,ptrs=(R,R,STATE,CACHE))
    n+=m.check(0,1)
    # 16px-only geometry and P4c pre/post sample bounds at every top.
    for top in range(65):
        h0,h1=hdr(top+96),hdr(239,65)
        for beam in (0,top+16,top+17,top+31,top+32,311,0xffffffff):
            n+=m.raster(top,h0,h1,beam,-1,int(beam<=top+16))
            n+=m.raster(top,h0,h1,beam,top+16,1 if top+16<=beam<top+32 else -211)
        for h in (hdr(top+95),hdr(240),h0|0x80,h0|0x800000,h0|2,h0^0x100):
            n+=m.raster(top,h,h1,0,-1,0)
            n+=m.raster(top,h0,h,0,-1,0)
        n+=m.raster(top,h0,h1,top+15,top+17,-211)
    for top in (65,0xffffffff):
        n+=m.raster(top,hdr(140),hdr(145),0,-1,0)
    print('I1E4_WITNESS_MC68020_PASS',hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fusion',type=Path,required=True)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    fusion,guard=a.fusion.read_bytes(),a.binary.read_bytes()
    n=sum(qualify(fusion,guard,b) for b in (0x10000,0x18000))
    print('I1E4_WITNESS_PRIVATE_PASS',n,len(guard),sha256(guard).hexdigest(),flush=True)
