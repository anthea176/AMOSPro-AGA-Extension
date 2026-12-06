#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private OS-mediated Copper handoff; real MC68020 code, mocked LVOs.

No AMOS load, real Intuition, Copper execution, DMA fence or public Gate A.
This verifies only fail-closed control flow and owned-memory writes.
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
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
STOP,STACK,CTX,SCREEN,VP=0x2a000,0x78000,0x50000,0x51000,0x5102c
EXEC,INTUI=0x3a000,0x3b000
OLD_UCL,NEW_UCL,OTHER_UCL=0x52000,0x53000,0x54000
OLD0,OLD1,NEW0,NEW1=0x60000,0x62000,0x64000,0x66000
VIEW,OLD_LOF,NEW_LOF=0x56000,0x57000,0x58000
MAGIC,EMAGIC=0x50324832,0x50324556
STAGED,ATTACHED,REQUESTED,OBSERVED,Q=1,2,3,4,7
LVOS={EXEC-132:'forbid',EXEC-138:'permit',INTUI-378:'make',INTUI-390:'rethink'}


def context(**kw):
    a=[MAGIC,STAGED,SCREEN,VP,OLD_UCL,NEW_UCL,OLD0,OLD1,
       NEW0,NEW1,1,VIEW,OLD_LOF,0,9]
    names=('magic','state','screen','vp','old_ucl','new_ucl','old0','old1',
           'new0','new1','held','view','old_lof','old_shf','epoch')
    for key,value in kw.items(): a[names.index(key)]=value
    return pack('>15I',*a)


def evidence(**kw):
    a=[EMAGIC,9,VIEW,VP,NEW_UCL,NEW_LOF,0,NEW0,NEW1,7]
    names=('magic','epoch','view','vp','ucl','lof','shf','new0','new1','flags')
    for key,value in kw.items(): a[names.index(key)]=value
    return pack('>10I',*a)


class Machine:
    def __init__(self,code,base):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x90000)
        self.base=base
        self.code=code
        self.u.mem_write(base,code)
        self.u.mem_write(4,pack('>I',EXEC))
        self.u.mem_write(INTUI+20,pack('>H',40))
        self.u.mem_write(VP+20,pack('>I',OLD_UCL))
        for name,ptr in (('old0',OLD0),('old1',OLD1),('new0',NEW0),('new1',NEW1)):
            self.u.mem_write(ptr,bytes([(ptr>>8)&255])*256)
        self.memory_before={x:bytes(self.u.mem_read(x,256)) for x in (OLD0,OLD1,NEW0,NEW1)}
        self.u.mem_write(STACK,pack('>I',STOP))
        for at in LVOS:
            self.u.mem_write(at,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=at,end=at)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
        self.offsets=unpack('>3I',code[-12:])
        assert self.offsets[0]==0 and 0<self.offsets[1]<self.offsets[2]<len(code)-12
        self.calls=[]; self.lock=False; self.fail=None
    def write(self,u,access,address,size,value,user):
        if not any(a<=address and address+size<=b for a,b in
                   ((STACK-256,STACK),(CTX,CTX+60),(VP+20,VP+24))):
            raise AssertionError(('illegal native write',hex(address),size,hex(value)))
    def call(self,u,address,size,user):
        op=LVOS[address]; self.calls.append(op)
        assert u.reg_read(A[6])==(EXEC if op in ('forbid','permit') else INTUI)
        if op=='forbid':
            assert not self.lock and self.calls==['forbid']
            self.lock=True
            if self.fail=='race':
                u.mem_write(VP+20,pack('>I',OTHER_UCL))
        elif op=='permit':
            assert self.lock and self.calls[-2]=='forbid'
            self.lock=False
        elif op=='make':
            assert not self.lock and self.calls==['forbid','permit','make']
            assert u.reg_read(A[0])==SCREEN
            assert self.u.mem_read(VP+20,4)==pack('>I',NEW_UCL)
        elif op=='rethink':
            assert not self.lock and self.calls==['forbid','permit','make','rethink']
        u.reg_write(D[0],13 if self.fail==op else 0)
        u.reg_write(D[1],0xbeadbead)
        u.reg_write(A[0],0x12345670)
        u.reg_write(A[1],0x12345674)
    def enter(self,which,ctxptr=CTX,evptr=0x5a000):
        u=self.u
        for i,r in enumerate(D+A):u.reg_write(r,0x12340000+4*i)
        u.reg_write(A[0],ctxptr)
        u.reg_write(A[1],evptr)
        u.reg_write(A[6],INTUI)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.mem_write(STACK,pack('>I',STOP))
        u.emu_start(self.base+self.offsets[which],STOP,count=20000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(r)==v for r,v in keep.items()),which
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        for x,data in self.memory_before.items():
            assert bytes(u.mem_read(x,256))==data,'stream modified at '+hex(x)
        assert not self.lock
        return u.reg_read(D[0])
    def ctx(self,index):
        return unpack('>15I',bytes(self.u.mem_read(CTX,60)))[index]
    def start(self,overrides=None,fail=None,version=40,expected=1,order=None):
        self.calls=[];self.lock=False;self.fail=fail
        self.u.mem_write(CTX,context(**(overrides or {})))
        self.u.mem_write(VP+20,pack('>I',OLD_UCL))
        self.u.mem_write(INTUI+20,pack('>H',version))
        result=self.enter(0)
        assert result==(expected&0xffffffff),(fail,result,expected)
        assert self.calls==(order if order is not None else ['forbid','permit','make','rethink']),self.calls
        assert self.ctx(10)==(overrides or {}).get('held',1),'held flag changed unexpectedly'
        return result
    def observe(self,ev=None,expected=1):
        self.u.mem_write(0x5a000,evidence(**(ev or {})))
        result=self.enter(1)
        assert result==(expected&0xffffffff),result
        assert self.ctx(10)==1
        return result
    def retire(self):
        state=self.ctx(1)
        assert self.enter(2)==0
        assert self.ctx(1)==state and self.ctx(10)==1


def qualify(code,base):
    m=Machine(code,base);count=0
    m.start();assert m.ctx(1)==REQUESTED
    m.observe();assert m.ctx(1)==OBSERVED
    m.retire();count+=1
    # OS success cannot be retried or mean safe DMA reclaim.
    assert m.enter(0)==0
    m.retire();count+=1
    for failure,order in (
        ('make',['forbid','permit','make']),
        ('rethink',['forbid','permit','make','rethink'])):
        m.start(fail=failure,expected=-211,order=order)
        assert m.ctx(1)==Q and m.ctx(10)==1
        assert m.enter(0)==(0xffffffff-210)
        assert m.enter(1)==(0xffffffff-210)
        m.retire(); count+=1
    m.start(fail='race',expected=0,order=['forbid','permit'])
    assert m.ctx(1)==STAGED and m.ctx(10)==1
    assert m.u.mem_read(VP+20,4)==pack('>I',OTHER_UCL)
    m.retire();count+=1
    for k,v in (('magic',1),('state',0),('held',0),('epoch',0),
                ('screen',0),('vp',VP+4),('new_ucl',0),('new_ucl',OLD_UCL),
                ('old0',0),('old1',0),('old1',OLD0),('old0',OLD0+1),
                ('new0',0),('new1',NEW0),('new0',OLD0),('new1',OLD1),
                ('new0',NEW0+1),('new1',NEW1+1)):
        m.start(overrides={k:v},expected=0,order=[])
        assert m.ctx(1)==(v if k=='state' else STAGED)
        count+=1
    m.start(version=38,expected=0,order=[]);count+=1
    m.start();count+=1
    for changed in ({'magic':0},{'epoch':0},{'view':VIEW+4},
                    {'vp':VP+4},{'ucl':OLD_UCL},{'lof':OLD_LOF},
                    {'new0':OLD0},{'new1':OLD1},{'shf':0x5c000},{'flags':3}):
        m.u.mem_write(CTX,context())
        m.u.mem_write(CTX+4,pack('>I',REQUESTED))
        m.u.mem_write(VP+20,pack('>I',NEW_UCL))
        m.observe(ev=changed,expected=-211)
        assert m.ctx(1)==Q
        m.retire();count+=1
    # Missing observation and no request are both rejected.
    m.u.mem_write(CTX,context())
    m.observe(expected=0);m.retire();count+=1
    print('M19_P2_HANDOFF_MC68020_MOCK_PASS',hex(base),count,len(code),sha256(code).hexdigest(),flush=True)
    return count


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    binary=a.binary.read_bytes()
    checks=sum(qualify(binary,base) for base in (0x10000,0x18000))
    print('M19_P2_HANDOFF_SOURCE_ONLY_PASS',checks,flush=True)
