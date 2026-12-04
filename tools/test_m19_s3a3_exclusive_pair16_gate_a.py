#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I1e.1 actual private pair builder, MC68020 with graphics LVO mocks.
No DMA, fusion or real ROM validation. All allocations are caller-owned.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
STACK,STOP,GFX=0x70000,0x20000,0x32000
REQ,S0,S1,O0,O1,UCL,CL,INS=0x40000,0x40100,0x40200,0x41000,0x43000,0x45000,0x45100,0x45200
LVO={GFX-594:'init',GFX-378:'wait',GFX-372:'move',GFX-366:'bump'}

def header(y,x):
    return pack('>HH',(y<<8)|(x>>1),((y+16)<<8)|(x&1))

class Machine:
    def __init__(self,code,base):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x80000)
        self.u.mem_write(base,code)
        self.code,self.base=code,base
        for address in LVO:
            self.u.mem_write(address,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=address,end=address)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
    def write(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in (
            (STACK-256,STACK),(O0,O0+4096),(O1,O1+4096))),('write',hex(address),size)
    def call(self,u,address,size,user):
        op=LVO[address]
        self.calls.append(op)
        assert u.reg_read(A[6])==GFX
        d0,d1=[u.reg_read(r) for r in D[:2]]
        if op=='init':
            assert u.reg_read(A[0])==UCL and d0==12
            if self.fail=='null':
                result=0
            else:
                u.mem_write(UCL,pack('>III',0,CL,CL))
                u.mem_write(CL,b'\0'*40)
                u.mem_write(CL+12,pack('>II',INS,INS))
                u.mem_write(CL+30,pack('>H',12))
                result=CL
                if self.fail=='partial': result=0
                if self.fail=='foreign': result=CL+2
                if self.fail=='capacity': u.mem_write(CL+30,pack('>H',9))
        elif op in ('wait','move'):
            assert u.reg_read(A[1])==UCL
            assert self.pending is None
            self.pending=(op,d0,d1)
            assert self.pending==self.expected[len(self.instructions)]
            result=0xdead0000 # pre-V47 return is not a success indicator
        else:
            assert u.reg_read(A[1])==UCL and self.pending is not None
            op0,v0,v1=self.pending
            i=len(self.instructions)
            self.instructions.append(self.pending)
            self.pending=None
            if op0=='move': v0&=0x1ff
            if self.fail=='badreg' and i==3: v0^=2
            if self.fail=='badvalue' and i==5: v1^=1
            if self.fail=='badop' and i==6: op0='wait'
            if self.fail=='badend' and i==9: v1=254
            u.mem_write(INS+6*i,pack('>HHH',int(op0=='wait'),v0,v1&0xffff))
            count=i+1
            if self.fail=='count' and i==9: count=9
            u.mem_write(CL+28,pack('>H',count))
            u.mem_write(CL+16,pack('>I',INS+6*(i+1)))
            if self.fail=='chain' and i==9: u.mem_write(UCL+8,pack('>I',CL+0x100))
            result=0xdead0001
        u.reg_write(D[0],result)
        u.reg_write(D[1],0xdecade01)
        u.reg_write(A[0],0xdecade02)
        u.reg_write(A[1],0xdecade04)
    def invoke(self,top=44,dy0=96,dy1=99,proof=1,request=None,reqptr=REQ,
               header0=None,header1=None,version=40,neg=594,pos=34,
               ucl=(0,0,0),fail=None,expected=1,call_count=21):
        u=self.u
        body0=bytes((17*i+3)&255 for i in range(64))
        body1=bytes((29*i+7)&255 for i in range(64))
        raw0=(header0 if header0 is not None else header(top+dy0,0x40))+body0
        raw1=(header1 if header1 is not None else header(top+dy1,0x61))+body1
        req=tuple(request if request is not None else (top,S0,S1,O0,O1,UCL,GFX))
        u.mem_write(REQ,pack('>7I',*(v&0xffffffff for v in req)))
        u.mem_write(S0,raw0); u.mem_write(S1,raw1)
        for out in (O0,O1): u.mem_write(out-8,b'\xa7'*4112)
        u.mem_write(UCL-8,b'\xa7'*28)
        u.mem_write(UCL,pack('>III',*ucl))
        u.mem_write(GFX+16,pack('>HHH',neg,pos,version))
        u.mem_write(STACK-272,b'\xb6'*16);u.mem_write(STACK+4,b'\xb6'*16)
        u.mem_write(STACK,pack('>I',STOP))
        for i,r in enumerate(D+A): u.reg_write(r,0x12340000+4*i)
        u.reg_write(D[0],proof&0xffffffff)
        u.reg_write(A[0],reqptr&0xffffffff)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        self.calls=[];self.instructions=[];self.pending=None;self.fail=fail
        reset=(top+33)<<8
        self.expected=[('wait',32,64)]+[
            ('move',0xdff120,O0>>16),('move',0xdff122,O0&65535),
            ('move',0xdff124,O1>>16),('move',0xdff126,O1&65535)]+[
            ('move',r,reset) for r in (0xdff140,0xdff142,0xdff148,0xdff14a)]+[('wait',10000,255)]
        u.emu_start(self.base,STOP,count=30000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert u.reg_read(D[0])==expected&0xffffffff
        assert len(self.calls)==call_count,(fail,self.calls)
        assert all(u.reg_read(r)==v for r,v in keep.items())
        if call_count==21:
            assert self.calls==['init']+[x for op,*_ in self.expected for x in (op,'bump')]
            assert self.instructions==self.expected
        for addr,raw in ((S0,raw0),(S1,raw1)):
            assert bytes(u.mem_read(addr,68))==raw
        for addr,raw in ((O0,raw0),(O1,raw1)):
            want=raw+b'\0'*(4096-68) if expected==1 else b'\xa7'*4096
            assert bytes(u.mem_read(addr,4096))==want
            assert bytes(u.mem_read(addr-8,8))==bytes(u.mem_read(addr+4096,8))==b'\xa7'*8
        if not call_count or fail=='null':
            assert bytes(u.mem_read(UCL,12))==pack('>III',*ucl)
        assert bytes(u.mem_read(UCL-8,8))==bytes(u.mem_read(UCL+12,8))==b'\xa7'*8
        assert bytes(u.mem_read(REQ,28))==pack('>7I',*(v&0xffffffff for v in req))
        assert bytes(u.mem_read(STACK-272,16))==bytes(u.mem_read(STACK+4,16))==b'\xb6'*16
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        return 1

def qualify(code,base):
    m=Machine(code,base);n=0
    for v in (39,40,47):
        for top in (0,32,44,60,64):
            for dy in (96,100,239-top):
                n+=m.invoke(version=v,top=top,dy0=dy,dy1=96)
    for proof in (0,2,-1):
        n+=m.invoke(proof=proof,expected=0,call_count=0)
    for reqptr in (0,REQ+1,0xfffffff0):
        n+=m.invoke(reqptr=reqptr,expected=0,call_count=0)
    for field in range(1,6):
        for val in (0,1,0xfffffffe):
            q=[44,S0,S1,O0,O1,UCL,GFX];q[field]=val
            n+=m.invoke(request=q,expected=0,call_count=0)
    # Every pair of declared spans, including the input request.
    for i in range(1,6):
        for j in range(i):
            q=[44,S0,S1,O0,O1,UCL,GFX]
            q[i]=REQ if j==0 else q[j]
            n+=m.invoke(request=q,expected=0,call_count=0)
    for top in (65,-1,256):
        n+=m.invoke(request=(top,S0,S1,O0,O1,UCL,GFX),expected=0,call_count=0)
    for dy in (0,95):
        n+=m.invoke(dy0=dy,expected=0,call_count=0)
    # VSTART 240 would require VSTOP 256 (outside the initial 8-bit window).
    n+=m.invoke(header0=pack('>HH',0xf020,0x0000),expected=0,call_count=0)
    for bits in (2,4,32,64,128):
        p,c=unpack('>HH',header(140,0x40))
        n+=m.invoke(header0=pack('>HH',p,c|bits),expected=0,call_count=0)
        n+=m.invoke(header1=pack('>HH',p,c|bits),expected=0,call_count=0)
    p,c=unpack('>HH',header(140,0x40))
    n+=m.invoke(header1=pack('>HH',p|128,c),expected=0,call_count=0)
    n+=m.invoke(header0=pack('>HH',p,c+256),expected=0,call_count=0)
    for v,neg,pos in ((38,594,34),(40,593,34),(40,594,33)):
        n+=m.invoke(version=v,neg=neg,pos=pos,expected=0,call_count=0)
    for g in (0,1,592,0xfffffff0):
        n+=m.invoke(request=(44,S0,S1,O0,O1,UCL,g),expected=0,call_count=0)
    for ucl in ((1,0,0),(0,CL,0),(0,0,CL)):
        n+=m.invoke(ucl=ucl,expected=0,call_count=0)
    n+=m.invoke(fail='null',expected=0,call_count=1)
    for fail in ('partial','foreign','capacity'):
        n+=m.invoke(fail=fail,expected=-211,call_count=1)
    for fail in ('count','chain','badreg','badvalue','badop','badend'):
        n+=m.invoke(fail=fail,expected=-211,call_count=21)
    n+=m.invoke()
    print('I1E1_PAIR16_MC68020_PASS',hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    code=a.binary.read_bytes()
    n=sum(qualify(code,base) for base in (0x10000,0x18000))
    print('I1E1_PAIR16_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
