#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I1c actual MC68020 session transaction with mocked Intuition LVOs."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,pack_into,unpack
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from test_m19_s3a3_exclusive_open_gate_a import D,A,STACK,STOP,LIB,SCREEN,TAGS,VALID

REC,WINDOW=0x34000,0x39000
OPEN_SCREEN,OPEN_WINDOW,CLOSE_SCREEN=LIB-612,LIB-204,LIB-66
EMPTY=(0,0,0,0)
REQUEST=(1,0,0,0)
CREATED=(2,SCREEN,WINDOW,LIB)
PENDING=(3,SCREEN,0,LIB)
GUARD=b'\xa7'*16

class Machine:
    def __init__(self,code,base):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x60000)
        self.u.mem_write(base,code)
        self.code,self.base=code,base
        self.u.mem_write(LIB+16,pack('>HHH',612,34,40))
        for lvo in (OPEN_SCREEN,OPEN_WINDOW,CLOSE_SCREEN):
            self.u.mem_write(lvo,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=lvo,end=lvo)
        self.u.hook_add(UC_HOOK_MEM_READ,self.read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
    def read(self,u,access,address,size,value,user):
        spans=((self.base,self.base+len(self.code)),(STACK-512,STACK+4),
               (LIB+16,LIB+22),(REC,REC+16),(WINDOW+46,WINDOW+50))
        assert any(lo<=address and address+size<=hi for lo,hi in spans),('read',hex(address),size)
    def write(self,u,access,address,size,value,user):
        assert (STACK-512<=address and address+size<=STACK or
                REC<=address and address+size<=REC+16),('write',hex(address),size)
    def record(self):
        return unpack('>4I',bytes(self.u.mem_read(REC,16)))
    def call(self,u,address,size,user):
        self.calls.append(address)
        assert u.reg_read(A[6])==LIB
        if address==OPEN_SCREEN:
            assert self.record()==EMPTY
            assert u.reg_read(A[0])==0
            ptr=u.reg_read(A[1])
            assert STACK-512<=ptr and ptr+96<=STACK
            assert unpack('>24I',bytes(u.mem_read(ptr,96)))==TAGS
            result=self.screen
        elif address==OPEN_WINDOW:
            assert self.record()==PENDING
            ptr=u.reg_read(A[0])
            assert STACK-512<=ptr and ptr+48<=STACK
            expected=bytearray(48)
            for offset,fmt,value in ((4,'H',320),(6,'H',256),(10,'I',0xc0408),
                                     (14,'I',0x31900),(30,'I',SCREEN),(46,'H',15)):
                pack_into('>'+fmt,expected,offset,value)
            assert bytes(u.mem_read(ptr,48))==expected
            result=self.window
        else:
            assert self.record()==PENDING
            assert u.reg_read(A[0])==SCREEN
            result=self.close
        u.reg_write(D[0],result)
        u.reg_write(D[1],0xdecade01)
        u.reg_write(A[0],0xdecade02)
        u.reg_write(A[1],0xdecade04)
    def invoke(self,entry,record,args,expected,after,calls=(),screen=SCREEN,
               window=WINDOW,close=1,owner=SCREEN,ptr=REC,lib=LIB,version=40):
        u=self.u
        self.calls=[]
        self.screen,self.window,self.close=screen,window,close
        u.mem_write(REC-16,GUARD+pack('>4I',*record)+GUARD)
        u.mem_write(WINDOW+46,pack('>I',owner))
        u.mem_write(LIB+16,pack('>HHH',612,34,version))
        u.mem_write(STACK-528,GUARD)
        u.mem_write(STACK+4,GUARD)
        for i,r in enumerate(D+A):u.reg_write(r,0x12340000+4*i)
        for r,v in zip(D,args):u.reg_write(r,v&0xffffffff)
        u.reg_write(A[0],ptr&0xffffffff)
        u.reg_write(A[6],lib&0xffffffff)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.mem_write(STACK,pack('>I',STOP))
        u.emu_start(self.base+entry,STOP,count=10000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert u.reg_read(D[0])==expected&0xffffffff
        assert self.record()==after,(entry,record,args,self.record(),after)
        assert self.calls==list(calls),(self.calls,calls)
        assert all(u.reg_read(r)==v for r,v in keep.items())
        assert bytes(u.mem_read(REC-16,16))==GUARD
        assert bytes(u.mem_read(REC+16,16))==GUARD
        assert bytes(u.mem_read(STACK-528,16))==GUARD
        assert bytes(u.mem_read(STACK+4,16))==GUARD
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        return 1

def qualify(code,base):
    m=Machine(code,base);n=0
    for _ in range(12):
        n+=m.invoke(0,EMPTY,(1,),1,REQUEST)
        n+=m.invoke(0,REQUEST,(1,),1,REQUEST)
        n+=m.invoke(0,REQUEST,(0,),1,EMPTY)
        n+=m.invoke(0,EMPTY,(0,),1,EMPTY)
        n+=m.invoke(4,REQUEST,VALID,1,CREATED,(OPEN_SCREEN,OPEN_WINDOW))
        n+=m.invoke(4,CREATED,VALID,0,CREATED)
        n+=m.invoke(4,REQUEST,VALID,0,EMPTY,(OPEN_SCREEN,),screen=0)
        n+=m.invoke(4,REQUEST,VALID,0,EMPTY,(OPEN_SCREEN,OPEN_WINDOW,CLOSE_SCREEN),window=0)
        n+=m.invoke(4,REQUEST,VALID,-211,PENDING,(OPEN_SCREEN,OPEN_WINDOW,CLOSE_SCREEN),window=0,close=0)
        n+=m.invoke(8,PENDING,(),-211,PENDING,(CLOSE_SCREEN,),close=0)
        n+=m.invoke(8,PENDING,(),1,EMPTY,(CLOSE_SCREEN,))
        n+=m.invoke(8,EMPTY,(),0,EMPTY)
    for version in (39,40,47):
        n+=m.invoke(4,REQUEST,VALID,1,CREATED,(OPEN_SCREEN,OPEN_WINDOW),version=version)
    n+=m.invoke(4,REQUEST,VALID,0,EMPTY,version=38)
    mismatch=(3,SCREEN,WINDOW,LIB)
    n+=m.invoke(4,REQUEST,VALID,-211,mismatch,(OPEN_SCREEN,OPEN_WINDOW),owner=SCREEN+2)
    n+=m.invoke(8,mismatch,(),0,mismatch)
    n+=m.invoke(8,PENDING,(),0,PENDING,lib=LIB+2)
    n+=m.invoke(8,PENDING,(),0,PENDING,lib=0)
    for state in (CREATED,PENDING,(4,0,0,0),(1,SCREEN,0,0),(0,0,WINDOW,0),(0,0,0,LIB)):
        for request in (0,1,2,-1):
            n+=m.invoke(0,state,(request,),0,state)
        n+=m.invoke(4,state,VALID,0,state)
    for ptr in (0,REC+1,0xfffffff8):
        for entry,args in ((0,(1,)),(4,VALID),(8,())):
            n+=m.invoke(entry,REQUEST,args,0,REQUEST,ptr=ptr)
    for i,invalid in enumerate((319,255,4,0x11000)):
        args=list(VALID);args[i]=invalid
        n+=m.invoke(4,REQUEST,args,0,EMPTY)
    for request in (2,-1):
        n+=m.invoke(0,EMPTY,(request,),0,EMPTY)
    print('I1C_SESSION_MC68020_PASS',hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    code=a.binary.read_bytes()
    n=sum(qualify(code,base) for base in (0x10000,0x18000))
    print('I1C_SESSION_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
