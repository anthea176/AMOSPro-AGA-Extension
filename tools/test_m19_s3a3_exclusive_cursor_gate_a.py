#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual I1d + exact legacy cursor source, mocked Intuition/Exec LVOs."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from test_m19_s3a3_exclusive_open_gate_a import D,A,STACK,STOP,LIB,SCREEN
from test_m19_s3a3_exclusive_session_gate_a import REC,WINDOW,CREATED

EXEC,AMOS,STATE,SAVED,CHIP=0x29000,0x35000,0x36000,0x37000,0x42000
ALLOC,SET,CLEAR=EXEC-198,LIB-270,LIB-60
GUARD=b'\xa7'*16
GEOMETRY=0x10100000

class Machine:
    def __init__(self,code,base):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x60000)
        self.code,self.base=code,base
        entry,cache=unpack('>II',code[-8:])
        assert 0<entry<cache==len(code)-16
        self.entry,self.cache=base+entry,base+cache
        self.u.mem_write(base,code)
        self.put(4,EXEC)
        for addr in (ALLOC,SET,CLEAR):
            self.u.mem_write(addr,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)
        self.u.hook_add(UC_HOOK_MEM_READ,self.read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
    def put(self,addr,value):
        self.u.mem_write(addr,pack('>I',value&0xffffffff))
    def get(self,addr):
        return unpack('>I',bytes(self.u.mem_read(addr,4)))[0]
    def read(self,u,access,address,size,value,user):
        spans=((self.base,self.base+len(self.code)),(STACK-512,STACK+4),
               (4,8),(REC,REC+16),(SAVED,SAVED+4),(AMOS+456,AMOS+460),
               (STATE,STATE+40),(WINDOW+46,WINDOW+50),(WINDOW+74,WINDOW+82))
        assert any(lo<=address and address+size<=hi for lo,hi in spans),('read',hex(address),size)
    def write(self,u,access,address,size,value,user):
        spans=((STACK-512,STACK),(SAVED,SAVED+4),(self.cache,self.cache+8))
        assert any(lo<=address and address+size<=hi for lo,hi in spans),('write',hex(address),size)
    def call(self,u,address,size,user):
        self.calls.append(address)
        if address==ALLOC:
            assert u.reg_read(A[6])==EXEC
            assert u.reg_read(D[0])==72 and u.reg_read(D[1])==0x10002
            assert self.get(self.cache)==0
            result=0 if self.oom else CHIP
            if result:u.mem_write(CHIP,bytes(72))
        elif address==SET:
            assert u.reg_read(A[6])==LIB and u.reg_read(A[0])==WINDOW
            assert u.reg_read(A[1])==CHIP and self.get(self.cache)==CHIP
            assert tuple(u.reg_read(x) for x in D[:4])==(16,16,0,0)
            assert bytes(u.mem_read(CHIP,72))==bytes(72)
            if not self.no_set:
                self.put(WINDOW+74,CHIP)
                self.put(WINDOW+78,GEOMETRY)
            result=0xaaaa
        else:
            assert address==CLEAR and u.reg_read(A[6])==LIB
            assert u.reg_read(A[0])==WINDOW
            if not self.no_clear:
                self.put(WINDOW+74,0)
                self.put(WINDOW+78,0)
            result=0xbbbb
        u.reg_write(D[0],result)
        u.reg_write(D[1],0xdecade01)
        u.reg_write(A[0],0xdecade02)
        u.reg_write(A[1],0xdecade04)
    def invoke(self,mode,saved=0,cached=False,hidden=False,expected=1,after=1,
               calls=(),end_hidden=True,proof=1,oom=False,no_set=False,no_clear=False,
               session=CREATED,owner=WINDOW,win_screen=SCREEN,winptr=None,geometry=None,
               state_screen=SCREEN,state_window=WINDOW,state_lib=LIB,ptr=REC):
        u=self.u;self.calls=[];self.oom=oom;self.no_set=no_set;self.no_clear=no_clear
        u.mem_write(REC,pack('>4I',*session))
        u.mem_write(SAVED-16,GUARD+pack('>I',saved)+GUARD)
        self.put(AMOS+456,STATE)
        u.mem_write(STATE,bytes(40))
        self.put(STATE,state_screen);self.put(STATE+4,state_lib);self.put(STATE+36,state_window)
        self.put(WINDOW+46,win_screen)
        self.put(WINDOW+74,(CHIP if hidden else 0) if winptr is None else winptr)
        self.put(WINDOW+78,(GEOMETRY if hidden else 0) if geometry is None else geometry)
        u.mem_write(self.cache,pack('>II',CHIP if cached else 0,owner if cached else 0))
        u.mem_write(CHIP,bytes(72))
        u.mem_write(STACK-528,GUARD);u.mem_write(STACK+4,GUARD)
        for i,r in enumerate(D+A):u.reg_write(r,0x12340000+4*i)
        u.reg_write(D[0],mode&0xffffffff);u.reg_write(D[1],proof&0xffffffff)
        for r,v in zip(A,(ptr,self.cache,self.entry,0x44000,SAVED,AMOS,0x45000)):u.reg_write(r,v)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.mem_write(STACK,pack('>I',STOP))
        u.emu_start(self.base,STOP,count=10000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert u.reg_read(D[0])==expected&0xffffffff,(mode,saved,hex(u.reg_read(D[0])),expected)
        assert self.get(SAVED)==after,(mode,saved,self.get(SAVED),after)
        assert self.calls==list(calls),(self.calls,calls)
        assert all(u.reg_read(r)==v for r,v in keep.items())
        if end_hidden is not None:
            assert self.get(WINDOW+74)==(CHIP if end_hidden else 0)
            assert self.get(WINDOW+78)==(GEOMETRY if end_hidden else 0)
        cache_expected=cached or (ALLOC in calls and not oom)
        assert self.get(self.cache)==(CHIP if cache_expected else 0)
        assert self.get(self.cache+4)==((owner if cached else WINDOW) if cache_expected else 0)
        assert bytes(u.mem_read(REC,16))==pack('>4I',*session)
        assert bytes(u.mem_read(SAVED-16,16))==GUARD
        assert bytes(u.mem_read(SAVED+4,16))==GUARD
        assert bytes(u.mem_read(STACK-528,16))==GUARD
        assert bytes(u.mem_read(STACK+4,16))==GUARD
        prefix=self.cache-self.base
        assert bytes(u.mem_read(self.base,prefix))==self.code[:prefix]
        assert bytes(u.mem_read(self.cache+8,8))==self.code[-8:]
        return 1

def qualify(code,base):
    m=Machine(code,base);n=0
    for _ in range(12):
        n+=m.invoke(1,calls=(ALLOC,SET))
        n+=m.invoke(1,cached=True,calls=(SET,))
        n+=m.invoke(1,hidden=True,cached=True,after=2)
        n+=m.invoke(1,saved=1,cached=True,hidden=True)
        n+=m.invoke(1,saved=2,cached=True,hidden=True,after=2)
        n+=m.invoke(0,saved=1,cached=True,hidden=True,after=0,calls=(CLEAR,),end_hidden=False)
        n+=m.invoke(0,saved=2,cached=True,hidden=True,after=0)
        n+=m.invoke(1,oom=True,calls=(ALLOC,),expected=0,after=0,end_hidden=False)
        n+=m.invoke(1,no_set=True,calls=(ALLOC,SET),expected=-211,after=3,end_hidden=False)
        n+=m.invoke(0,saved=3,cached=True,after=0,end_hidden=False)
        n+=m.invoke(0,saved=1,cached=True,hidden=True,no_clear=True,expected=-211,after=3,calls=(CLEAR,))
        n+=m.invoke(0,saved=3,cached=True,hidden=True,calls=(CLEAR,),after=0,end_hidden=False)
        n+=m.invoke(0,saved=2,cached=True,calls=(SET,),after=0)
        n+=m.invoke(1,saved=2,cached=True,expected=-211,after=4,end_hidden=False)
        n+=m.invoke(1,saved=3,cached=True,expected=-211,after=3,end_hidden=False)
        n+=m.invoke(0,saved=0,end_hidden=False,after=0)
    for mode in (-1,2,4):
        n+=m.invoke(mode,expected=0,after=0,end_hidden=False)
    for proof in (0,2,-1):
        n+=m.invoke(1,proof=proof,expected=0,after=0,end_hidden=False)
    for session in ((0,0,0,0),(1,0,0,0),(3,SCREEN,WINDOW,LIB),(2,0,WINDOW,LIB),
                    (2,SCREEN,WINDOW,0),(2,SCREEN,WINDOW+2,LIB)):
        n+=m.invoke(1,session=session,expected=0,after=0,end_hidden=False)
    for kwargs in (dict(state_screen=0),dict(state_window=0),dict(state_lib=0),
                   dict(win_screen=SCREEN+2),dict(ptr=0),dict(ptr=REC+1),dict(ptr=0xfffffff8)):
        n+=m.invoke(1,expected=0,after=0,end_hidden=False,**kwargs)
    n+=m.invoke(1,cached=True,owner=WINDOW+2,expected=0,after=0,end_hidden=False)
    n+=m.invoke(1,winptr=CHIP+2,geometry=GEOMETRY,expected=0,after=0,end_hidden=None)
    n+=m.invoke(1,saved=1,cached=True,winptr=CHIP+2,geometry=GEOMETRY,expected=-211,after=3,end_hidden=None)
    n+=m.invoke(0,saved=4,cached=True,winptr=CHIP+2,geometry=GEOMETRY,expected=-211,after=4,end_hidden=None)
    n+=m.invoke(1,cached=True,hidden=True,geometry=0x100f0000,expected=0,after=0,end_hidden=None)
    print('I1D_CURSOR_MC68020_PASS',hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    code=a.binary.read_bytes()
    n=sum(qualify(code,base) for base in (0x10000,0x18000))
    print('I1D_CURSOR_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
