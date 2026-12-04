#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I1b exclusive Open helper, actual MC68020, mocked Intuition LVO only."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
STACK,STOP,LIB=0x50000,0x20000,0x32000
LVO=LIB-612
SCREEN=0x38000
VALID=(320,256,8,0x21000,1)
TAGS=(0x80000023,320,0x80000024,256,0x80000025,8,
      0x8000002d,15,0x80000032,0x21000,0x8000003b,1,
      0x80000036,0,0x80000038,1,0x80000039,0,
      0x8000003e,0,0x8000003f,1,0,0)

class Machine:
    def __init__(self,code,base):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x60000)
        self.u.mem_write(base,code)
        self.u.mem_write(LVO,b'\x4e\x75')
        self.code,self.base=code,base
        self.u.hook_add(UC_HOOK_MEM_READ,self.read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
        self.u.hook_add(UC_HOOK_CODE,self.call,begin=LVO,end=LVO)
    def read(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in (
            (self.base,self.base+len(self.code)),(STACK-256,STACK+4),
            (LIB+16,LIB+22),(LVO,LVO+2))),('read',hex(address),size)
    def write(self,u,access,address,size,value,user):
        assert STACK-256<=address and address+size<=STACK,('write',hex(address),size)
    def call(self,u,address,size,user):
        self.calls+=1
        assert self.calls==1
        assert u.reg_read(A[6])==LIB
        assert u.reg_read(A[0])==0
        ptr=u.reg_read(A[1])
        assert ptr%2==0 and STACK-256<=ptr and ptr+96<=STACK
        assert unpack('>24I',bytes(u.mem_read(ptr,96)))==TAGS
        # The documented volatile registers may change. The helper must
        # preserve the complete private calling convention, including A3.
        u.reg_write(D[0],self.os_result)
        u.reg_write(D[1],0xdecade01)
        u.reg_write(A[0],0xdecade02)
        u.reg_write(A[1],0xdecade04)
    def invoke(self,args=VALID,lib=LIB,header=(612,34,40),os_result=SCREEN,expected=SCREEN,calls=1):
        u=self.u
        raw=pack('>HHH',*header)
        u.mem_write(LIB+16,raw)
        u.mem_write(STACK-272,b'\xa7'*16)
        u.mem_write(STACK+4,b'\xb6'*16)
        for i,r in enumerate(D+A):u.reg_write(r,0x12340000+4*i)
        for r,v in zip(D,args):u.reg_write(r,v&0xffffffff)
        u.reg_write(A[6],lib&0xffffffff)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.mem_write(STACK,pack('>I',STOP))
        self.calls=0
        self.os_result=os_result
        u.emu_start(self.base,STOP,count=10000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert u.reg_read(D[0])==expected
        assert self.calls==calls
        assert all(u.reg_read(r)==v for r,v in keep.items())
        assert bytes(u.mem_read(LIB+16,6))==raw
        assert bytes(u.mem_read(STACK-272,16))==b'\xa7'*16
        assert bytes(u.mem_read(STACK+4,16))==b'\xb6'*16
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        return 1

def qualify(code,base):
    m=Machine(code,base); n=0
    # Repeated successful and failed actual LVO calls, no implicit retry.
    for version in (39,40,47):
        for result in (SCREEN,SCREEN+0x200,0):
            for _ in range(3):
                n+=m.invoke(header=(612,34,version),os_result=result,expected=result)
    for field,values in enumerate(((0,319,321,640,-1),(0,255,257,512,-1),
                                    (0,4,7,9,256,-1),(0,0x21004,0x11000,0x29000,-1),
                                    (0,2,3,-1))):
        for v in values:
            args=list(VALID);args[field]=v
            n+=m.invoke(tuple(args),expected=0,calls=0)
    for ptr in (0,1,LIB+1,2,610,0xfffffff0):
        n+=m.invoke(lib=ptr,expected=0,calls=0)
    for header in ((611,34,40),(0,34,40),(612,33,40),(612,0,40),
                   (612,34,38),(612,34,0)):
        n+=m.invoke(header=header,expected=0,calls=0)
    # Repeat after refusal, verify no sticky private state.
    n+=m.invoke()
    print('I1B_EXCLUSIVE_OPEN_MC68020_PASS',hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    code=a.binary.read_bytes()
    n=sum(qualify(code,base) for base in (0x10000,0x18000))
    print('I1B_EXCLUSIVE_OPEN_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
