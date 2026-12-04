#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I1e.2 private receipt on MC68020, OS calls mocked, no real DMA/focus."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
STACK,STOP,EX,GFX,INT=0x90000,0x20000,0x30000,0x32000,0x34000
R,SCR,VIEW,TABLE,CI,NEUT,DATA=0x40000,0x40100,0x40300,0x40400,0x40500,0x40600,0x40700
VP=SCR+44
UCL,CL,INS,S0,S1,CPR,LOF=0x40800,0x40900,0x40a00,0x42000,0x44000,0x46000,0x46100
LVO={EX-132:'lock',EX-138:'unlock',EX-534:'type',GFX-930:'get',
     GFX-426:'move',INT-378:'make',INT-390:'rethink',GFX-270:'tof'}

class Machine:
    def __init__(self,code,base):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0xa0000)
        self.u.mem_write(base,code)
        self.code,self.base=code,base
        for address in LVO:
            self.u.mem_write(address,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=address,end=address)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
    def w(self,a,v): self.u.mem_write(a,pack('>H',v&65535))
    def l(self,a,v): self.u.mem_write(a,pack('>I',v&0xffffffff))
    def b(self,a,v): self.u.mem_write(a,bytes([v]))
    def rl(self,a): return unpack('>I',self.u.mem_read(a,4))[0]
    def rw(self,a): return unpack('>H',self.u.mem_read(a,2))[0]
    def rb(self,a): return self.u.mem_read(a,1)[0]
    def write(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in (
            (STACK-512,STACK),(R,R+4),(R+44,R+56),(VP+20,VP+24))),('write',hex(address),size)
    def expected_moves(self):
        reset=(self.top+33)<<8
        return [(0x120,S0>>16),(0x122,S0&65535),(0x124,S1>>16),(0x126,S1&65535)]+[(r,reset) for r in (0x140,0x142,0x148,0x14a)]
    def list_image(self):
        moves=self.expected_moves()
        items=[0x0104000c,0x010c0011,0x01fc0000,
               ((self.top+32)<<24)|0x0041fffe]+[(r<<16)|v for r,v in moves]+[0xfffffffe]
        if self.fail=='badwait': items[3]^=0x01000000
        if self.fail=='badmove': items[5]^=2
        if self.fail=='skip': items.insert(3,0x0101ffff)
        if self.fail=='jump': items.insert(3,0x00880000)
        if self.fail=='compete': items.insert(-1,0x01440000)
        if self.fail=='duplicate': items.insert(-1,items[4])
        if self.fail=='fmode': items[2]|=4
        if self.fail=='palette': items[1]^=1
        if self.fail=='priority': items[0]^=1
        if self.fail=='missingmap': items.pop(1)
        if self.fail=='noend': items.pop()
        self.u.mem_write(LOF,b''.join(pack('>I',i) for i in items))
        self.w(CPR+8,len(items))
        self.l(CPR+4,LOF)
        self.l(VIEW+4,CPR)
        self.l(GFX+50,LOF+4 if self.fail=='wronglof' else LOF)
        if self.fail=='shf': self.l(VIEW+8,CPR)
        if self.fail=='focus': self.l(VIEW,VP+0x100)
        if self.fail=='count': self.w(CPR+8,8193)
    def call(self,u,address,size,user):
        op=LVO[address];d0=u.reg_read(D[0]);d1=u.reg_read(D[1])
        a0=u.reg_read(A[0]);a1=u.reg_read(A[1]);a2=u.reg_read(A[2])
        result=0
        if op=='lock':
            assert not self.locked
            self.locked=True
        elif op=='unlock':
            assert self.locked
            self.locked=False
        elif op=='type':
            assert u.reg_read(A[6])==EX
            if a1 in self.unmapped or not 0x10000<=a1<0x90000: result=0
            elif any(lo<=a1<hi for lo,hi in ((DATA,DATA+72),(CI,CI+192),(S0,S0+4096),(S1,S1+4096),(LOF,LOF+0x1000))): result=3
            else: result=5
        else:
            assert not self.locked,op
            self.calls.append(op)
            if op=='get':
                assert u.reg_read(A[6])==GFX and a2==NEUT
                assert bytes(u.mem_read(a1,16))==pack('>4I',0x82000020,1,0,0)
                assert self.rl(R)==5
                if self.fail=='getfail': result=-1
                elif self.fail=='getambiguous': result=0
                else:
                    self.b(GFX+166,self.other|3)
                    self.w(NEUT+10,1)
                    if self.rw(GFX+444)!=1: self.b(GFX+452,1)
                    self.w(GFX+444,1);self.w(GFX+446,0);self.w(CI+30,0)
                    result=1
                    if self.fail=='getpost': self.b(GFX+166,1)
                    if self.fail=='getdirty': result=-1
            elif op=='move':
                assert u.reg_read(A[6])==GFX and (a0,a1,d0,d1)==(VP,NEUT,20,96)
                assert self.rl(R)==6
                self.l(TABLE+4,NEUT)
                y=self.top+96
                self.l(DATA,((y<<8)|0x20)<<16|((y+16)<<8))
                self.w(CI+98,DATA>>16);self.w(CI+102,DATA&65535)
                if self.fail=='movebad': self.b(DATA+3,0x80)
                if self.fail=='moveforeign': self.l(TABLE+4,NEUT+16)
            elif op=='make':
                assert u.reg_read(A[6])==INT and a0==SCR
                assert self.rl(R)==3 and self.rl(VP+20)==UCL
                result=int(self.fail=='make')
            elif op=='rethink':
                assert u.reg_read(A[6])==INT
                result=int(self.fail=='rethink')
                if not result: self.list_image()
            elif op=='tof':
                assert u.reg_read(A[6])==GFX
        u.reg_write(D[0],result&0xffffffff)
        u.reg_write(D[1],0xdecade01)
        u.reg_write(A[0],0xdecade02)
        u.reg_write(A[1],0xdecade04)
    def reset(self,top=44,version=40,width=1,other=0):
        self.top,self.other=top,other
        self.u.mem_write(0x30000,b'\0'*0x100) # no LVO at positive base
        self.l(4,EX)
        for a,n in ((GFX,512),(INT,64),(R,56),(SCR,86),(VIEW,32),(TABLE,32),
                    (CI,192),(NEUT,16),(DATA,72),(UCL,12),(CL,40),(INS,72),(CPR,10)):
            self.u.mem_write(a,b'\0'*n)
        self.u.mem_write(R,pack('>14I',0,GFX,INT,SCR,VP,NEUT,DATA,other,UCL,S0,S1,0,0,0))
        self.w(GFX+16,1032);self.w(GFX+18,453);self.w(GFX+20,version)
        self.w(INT+16,612);self.w(INT+20,version)
        self.l(GFX+34,VIEW);self.l(GFX+38,CI);self.l(GFX+208,TABLE)
        self.b(GFX+166,other|1);self.b(GFX+448,1);self.b(GFX+237,3)
        fmode={1:0,2:4,4:12}[width]
        self.w(GFX+444,width);self.w(GFX+446,fmode)
        self.l(TABLE,0x58000)
        self.l(VIEW,VP);self.w(VP+24,320);self.w(VP+26,256);self.b(VP+34,12)
        self.w(CI+28,0x1fc);self.w(CI+30,fmode);self.w(CI+96,0x124);self.w(CI+100,0x126)
        self.l(NEUT,DATA);self.w(NEUT+4,16);self.w(NEUT+12,1)
        self.l(UCL+4,CL);self.l(UCL+8,CL);self.l(CL+12,INS);self.w(CL+28,10);self.w(CL+30,12)
        entries=[(1,32,64)]+[(0,r,v) for r,v in self.expected_moves()]+[(1,10000,255)]
        self.u.mem_write(INS,b''.join(pack('>HHH',*e) for e in entries))
        self.unmapped=set()
    def invoke(self,action,expected,state,calls=(),fail=None,proof=1,ptr=R):
        u=self.u;self.fail=fail;self.calls=[];self.locked=False
        u.mem_write(STACK-528,b'\xa7'*16);u.mem_write(STACK+4,b'\xa7'*16)
        u.mem_write(STACK,pack('>I',STOP))
        for i,r in enumerate(D+A):u.reg_write(r,0x12340000+4*i)
        u.reg_write(D[0],action);u.reg_write(D[1],proof&0xffffffff);u.reg_write(A[0],ptr)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK)
        u.emu_start(self.base,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert u.reg_read(D[0])==expected&0xffffffff,(action,fail,hex(u.reg_read(D[0])))
        assert self.rl(R)==state,(action,fail,self.rl(R))
        assert self.calls==list(calls),(action,fail,self.calls)
        assert not self.locked
        assert all(u.reg_read(r)==v for r,v in keep.items())
        assert bytes(u.mem_read(STACK-528,16))==bytes(u.mem_read(STACK+4,16))==b'\xa7'*16
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        return 1
    def prep(self,top=44,version=40,width=1,other=0):
        self.reset(top,version,width,other)
        n=self.invoke(1,1,1,('get',))
        assert self.rl(R+48)==width
        assert self.rl(R+52)=={1:0,2:4,4:12}[width]
        if width!=1:
            n+=self.invoke(2,0,1)
            self.b(GFX+452,0) # caller's cursor reapplication witness
        n+=self.invoke(2,1,2,('move',))
        assert self.rl(R+44)==top
        assert self.rl(VP+20)==0
        return n

def qualify(code,base):
    m=Machine(code,base);n=0
    for v in (39,40,47):
        for top in (0,32,44,60,64):
            for width,other in ((1,0),(1,0xfc),(2,0),(4,0)):
                n+=m.prep(top,v,width,other)
                n+=m.invoke(3,1,4,('make','rethink','tof','tof'))
                assert m.rl(VP+20)==UCL
                n+=m.invoke(4,1,4)
                n+=m.invoke(3,0,4)
    for fail,state,ret in (('getfail',0,0),('getambiguous',5,-211),('getpost',6,-211),('getdirty',5,-211)):
        m.reset();n+=m.invoke(1,ret,state,('get',),fail)
        assert m.rl(VP+20)==0
    for addr,val,size in ((GFX+166,3,1),(GFX+448,3,1),(GFX+452,2,1),
                          (GFX+20,38,2),(GFX+16,929,2),(GFX+18,452,2),
                          (INT+20,38,2),(VP+24,319,2),(VP+20,UCL,4),
                          (TABLE+4,NEUT,4),(DATA+4,1,4),(NEUT+12,2,2),
                          (VIEW+8,CPR,4),(GFX+446,4,2)):
        m.reset();{1:m.b,2:m.w,4:m.l}[size](addr,val)
        n+=m.invoke(1,0,0)
    m.reset(width=2,other=4);n+=m.invoke(1,0,0)
    for p in (0,2,-1):
        m.reset();n+=m.invoke(1,0,0,proof=p)
    for ptr in (0,R+1,0xfffffff0):
        m.reset();n+=m.invoke(1,0,0,ptr=ptr)
    for fail in ('movebad','moveforeign'):
        m.reset();n+=m.invoke(1,1,1,('get',))
        n+=m.invoke(2,-211,6,('move',),fail)
    for addr,val,size in ((INS+10,0x33,2),(CL+28,9,2),(UCL+8,CL+2,4),
                          (R+36,S1,4),(R+44,65,4),(VP+20,UCL+2,4)):
        n+=m.prep();{2:m.w,4:m.l}[size](addr,val)
        n+=m.invoke(3,0,2)
    for fail in ('make','rethink','badwait','badmove','skip','jump','compete','duplicate',
                 'fmode','palette','priority','missingmap','noend','wronglof','shf','focus','count'):
        n+=m.prep()
        calls=('make',) if fail=='make' else ('make','rethink') if fail=='rethink' else ('make','rethink','tof','tof')
        n+=m.invoke(3,-211,3,calls,fail)
        assert m.rl(VP+20)==UCL
        n+=m.invoke(3,0,3)
    n+=m.prep();n+=m.invoke(3,1,4,('make','rethink','tof','tof'))
    m.l(GFX+50,LOF+4);n+=m.invoke(4,-211,3)
    n+=m.prep();n+=m.invoke(3,1,4,('make','rethink','tof','tof'))
    m.unmapped={LOF};n+=m.invoke(4,-211,3)
    print('I1E2_FUSION_MC68020_PASS',hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--binary',type=Path,required=True)
    code=p.parse_args().binary.read_bytes()
    n=sum(qualify(code,b) for b in (0x10000,0x18000))
    print('I1E2_FUSION_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
