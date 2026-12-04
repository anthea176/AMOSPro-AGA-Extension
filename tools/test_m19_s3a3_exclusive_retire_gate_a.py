#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I1e.3 runs actual I1e.2 then actual retirement on MC68020.
OS, fences and active lists are modeled, not hardware DMA evidence.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from test_m19_s3a3_exclusive_fusion_gate_a import (
    Machine as Fusion,D,A,STACK,STOP,EX,GFX,INT,R,SCR,VIEW,TABLE,CI,
    NEUT,DATA,VP,UCL,CL,INS,S0,S1,CPR,LOF,LVO)

EXTRA={GFX-414:'release',GFX-546:'freecop',EX-210:'freemem',GFX-1032:'freedata'}
FOREIGN=0x48000
class Machine(Fusion):
    def __init__(self,fusion,retire,base):
        super().__init__(fusion,base)
        self.fusion,self.fbase=fusion,base
        self.retire_code,self.rbase=retire,base+0x3000
        self.u.mem_write(self.rbase,retire)
        for address in EXTRA:
            self.u.mem_write(address,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=address,end=address)
        self.retiring=False
    def write(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in (
            (STACK-512,STACK),(R,R+4),(R+12,R+28),(R+32,R+56),(VP+20,VP+24))),('write',hex(address),size)
    def reset(self,*args,**kw):
        self.retiring=False
        self.code,self.base=self.fusion,self.fbase
        super().reset(*args,**kw)
        self.w(CI+88,0x120);self.w(CI+92,0x122)
        self.w(CI+90,(CI+176)>>16);self.w(CI+94,(CI+176)&65535)
        self.w(CI+98,(CI+176)>>16);self.w(CI+102,(CI+176)&65535)
        self.u.mem_write(FOREIGN,b'\0'*42)
        self.freed=set();self.release_count=0;self.events=[]
        self.shape=1
    def off_list(self):
        items=[0x0104000c,0x010c0011,0x01fc0000|self.rw(GFX+446),0xfffffffe]
        if self.fail=='stale': items.insert(3,0x01200004)
        if self.fail=='stale_ctl': items.insert(3,0x014a0000)
        if self.fail=='skip': items.insert(3,0x0101ffff)
        if self.fail=='jump': items.insert(3,0x00880000)
        if self.fail=='nofmode': items.pop(2)
        if self.fail=='noend': items.pop()
        self.u.mem_write(LOF,b''.join(pack('>I',i) for i in items))
        self.w(CPR+8,len(items))
        self.l(CPR+4,LOF);self.l(VIEW+4,CPR)
        self.l(GFX+50,LOF+4 if self.fail=='wronglof' else LOF)
        if self.fail=='lace': self.l(VIEW+8,CPR)
        if self.fail=='lostfocus': self.l(VIEW,FOREIGN)
    def call(self,u,address,size,user):
        if not self.retiring:
            return super().call(u,address,size,user)
        op=EXTRA.get(address,LVO.get(address))
        if op=='type' and self.closed and self.shape==2:
            a1=u.reg_read(A[1])
            if S0<=a1<S0+8192:
                assert u.reg_read(A[6])==EX
                u.reg_write(D[0],3);u.reg_write(D[1],0xdecade01)
                u.reg_write(A[0],0xdecade02);u.reg_write(A[1],0xdecade04)
                return
        if op in ('lock','unlock','type'):
            return super().call(u,address,size,user)
        assert not self.locked,op
        self.calls.append(op);self.events.append(op)
        d0=u.reg_read(D[0]);a0=u.reg_read(A[0]);a1=u.reg_read(A[1]);a2=u.reg_read(A[2])
        result=0
        if op=='make':
            assert u.reg_read(A[6])==INT and a0==SCR
            assert self.rl(VP+20)==0 and self.rl(R) in (0,7)
            result=int(self.fail=='make')
        elif op=='rethink':
            assert u.reg_read(A[6])==INT
            result=int(self.fail=='rethink')
            if not result: self.off_list()
        elif op=='tof':
            assert u.reg_read(A[6])==GFX
        elif op=='freecop':
            assert u.reg_read(A[6])==GFX and a0==CL
            assert self.events.count('tof')>=2
            assert 'cop' not in self.freed
            self.freed.add('cop')
        elif op=='freemem':
            assert u.reg_read(A[6])==EX
            if a1==UCL:
                assert d0==12 and 'ucl' not in self.freed
                self.freed.add('ucl')
            else:
                assert self.closed and self.rl(R)==10
                expected={S0:4096,S1:4096} if self.shape==1 else {S0:8192}
                assert expected[a1]==d0 and a1 not in self.freed
                self.freed.add(a1)
        elif op=='release':
            assert u.reg_read(A[6])==GFX and d0==1
            assert self.rl(R)==9 and self.rl(R+32)==0
            assert self.release_count==0
            self.release_count+=1
            if self.fail!='release_sticky':
                self.b(GFX+166,self.other|1)
                self.l(TABLE+4,0)
                self.w(CI+98,(CI+176)>>16);self.w(CI+102,(CI+176)&65535)
                if self.other==0:
                    width=self.rl(R+48) or 1
                    fm={1:0,2:4,4:12}[width]
                    self.w(GFX+444,width);self.w(GFX+446,fm);self.w(CI+30,fm)
                    self.off_list()
                if self.fail=='release_table': self.l(TABLE+4,NEUT)
        elif op=='freedata':
            assert u.reg_read(A[6])==GFX and a2==NEUT
            assert self.closed and self.rl(R)==10
            assert 'data' not in self.freed
            self.freed.add('data')
        else:
            raise AssertionError(op)
        u.reg_write(D[0],result&0xffffffff);u.reg_write(D[1],0xdecade01)
        u.reg_write(A[0],0xdecade02);u.reg_write(A[1],0xdecade04)
    def start(self,top=44,version=40,width=1,other=0,stage=4):
        if stage==0:
            self.reset(top,version,width,other);n=0
        elif stage==1:
            self.reset(top,version,width,other);n=self.invoke(1,1,1,('get',))
        else:
            n=self.prep(top,version,width,other)
            if stage==4:
                n+=self.invoke(3,1,4,('make','rethink','tof','tof'))
        self.retiring=True
        self.code,self.base=self.retire_code,self.rbase
        self.closed=False
        return n
    def close(self,os_ucl=False):
        self.closed=True
        self.l(VIEW,FOREIGN)
        self.l(VP+20,0)
        self.fail=None
        self.off_list()
        if os_ucl: self.freed.update(('ucl','cop'))
    def run_retire(self,expected,state,calls=(),fail=None,action=1,proof=None,shape=1,os_ucl=0):
        self.retiring=True;self.code,self.base=self.retire_code,self.rbase
        u=self.u;self.fail=fail;self.calls=[];self.locked=False;self.shape=shape
        u.mem_write(STACK-528,b'\xa7'*16);u.mem_write(STACK+4,b'\xa7'*16)
        u.mem_write(STACK,pack('>I',STOP))
        for i,r in enumerate(D+A):u.reg_write(r,0x12340000+4*i)
        for r,v in zip(D,(action,action if proof is None else proof,shape,os_ucl)):u.reg_write(r,v&0xffffffff)
        u.reg_write(A[0],R)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        other=self.other
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK)
        u.emu_start(self.base,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert u.reg_read(D[0])==expected&0xffffffff,(fail,action,hex(u.reg_read(D[0])))
        assert self.rl(R)==state,(fail,state,self.rl(R))
        assert self.calls==list(calls),(fail,self.calls,calls)
        assert not self.locked and all(u.reg_read(r)==v for r,v in keep.items())
        assert self.rb(GFX+166)&0xfc==other
        assert bytes(u.mem_read(STACK-528,16))==bytes(u.mem_read(STACK+4,16))==b'\xa7'*16
        assert bytes(u.mem_read(self.rbase,len(self.retire_code)))==self.retire_code
        assert bytes(u.mem_read(self.fbase,len(self.fusion)))==self.fusion
        if state==10:
            assert self.rl(R+32)==0 and self.rl(R+20)==NEUT
            assert self.rl(R+36)==S0
        if state==11:
            assert all(self.rl(R+i)==0 for i in (12,16,20,24,32,36,40,44,48,52))
        return 1

LIVE=('make','rethink','tof','tof','freecop','freemem','release','tof','tof')
DISPOSE=('freedata','freemem','freemem')
def qualify(fusion,retire,base):
    m=Machine(fusion,retire,base);n=0
    for v in (39,40,47):
        for top in (0,44,64):
            for width,other in ((1,0),(1,0xfc),(2,0),(4,0)):
                n+=m.start(top,v,width,other)
                n+=m.run_retire(1,10,LIVE)
                assert m.freed=={'cop','ucl'} and m.release_count==1
                n+=m.run_retire(1,10)
                m.close()
                n+=m.run_retire(1,11,DISPOSE,action=2)
                n+=m.run_retire(1,11,action=2)
                assert m.freed=={'cop','ucl','data',S0,S1}
    for stage in (0,1,2):
        n+=m.start(stage=stage)
        calls=LIVE if stage else LIVE[:-3]
        n+=m.run_retire(1,10,calls)
        assert m.release_count==int(stage!=0)
    for fail,calls in (('make',('make',)),('rethink',('make','rethink')),
        *((x,('make','rethink','tof','tof')) for x in
          ('stale','stale_ctl','skip','jump','nofmode','noend','wronglof','lace','lostfocus'))):
        n+=m.start()
        n+=m.run_retire(-211,7,calls,fail)
        assert m.freed==set() and m.release_count==0 and m.rl(VP+20)==0
        m.l(VIEW,VP);m.l(VIEW+8,0);m.fail=None
        n+=m.run_retire(1,10,LIVE)
    for addr,val in ((VP+20,UCL+2),(TABLE+4,NEUT+2),(CI+90,S0>>16),
                      (UCL+8,CL+2),(CL,CL+0x100)):
        n+=m.start()
        if addr==CI+90:
            m.w(CI+90,S0>>16);m.w(CI+94,S0&65535)
        else:m.l(addr,val)
        expected_state=4 if addr in (VP+20,TABLE+4,CI+90) else 7
        calls=() if expected_state==4 else ('make','rethink','tof','tof')
        n+=m.run_retire(-211,expected_state,calls)
        assert not m.freed and not m.release_count
    for fail in ('release_sticky','release_table'):
        n+=m.start()
        n+=m.run_retire(-211,9,LIVE,fail)
        n+=m.run_retire(-211,9,('tof','tof'))
        assert m.release_count==1 and m.freed=={'cop','ucl'}
        m.b(GFX+166,m.other|1);m.l(TABLE+4,0)
        m.w(CI+98,(CI+176)>>16);m.w(CI+102,(CI+176)&65535)
        n+=m.run_retire(1,10,('tof','tof'))
        assert m.release_count==1
    # Close fallback: OS consumed attached UCL, or detached UCL still ours.
    n+=m.start()
    m.close(os_ucl=True)
    n+=m.run_retire(-211,4,action=2,os_ucl=0)
    n+=m.run_retire(1,11,('tof','tof','release','tof','tof')+DISPOSE,action=2,os_ucl=1)
    n+=m.start()
    n+=m.run_retire(-211,7,('make',),'make')
    m.close()
    n+=m.run_retire(1,11,('tof','tof','freecop','freemem','release','tof','tof')+DISPOSE,action=2)
    n+=m.start()
    n+=m.run_retire(1,10,LIVE)
    n+=m.run_retire(-211,10,action=2) # old viewport still active
    m.close()
    m.l(FOREIGN,VP)
    n+=m.run_retire(-211,10,action=2)
    m.l(FOREIGN,0)
    n+=m.run_retire(-211,10,action=2,shape=2) # noncontiguous
    n+=m.run_retire(1,11,DISPOSE,action=2)
    # Adjacent halves: one exact 8192 allocation, not two FreeMem calls.
    n+=m.start()
    n+=m.run_retire(1,10,LIVE)
    m.close()
    m.l(R+40,S0+4096)
    # Extend mocked CHIP span for the adjacent second half.
    m.unmapped=set()
    n+=m.run_retire(1,11,('freedata','freemem'),action=2,shape=2)
    n+=m.start();m.l(R,5)
    n+=m.run_retire(-211,5)
    n+=m.run_retire(-211,5,action=2)
    n+=m.start()
    n+=m.run_retire(0,4,proof=0)
    n+=m.run_retire(0,4,action=3)
    print('I1E3_RETIRE_MC68020_PASS',hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fusion',type=Path,required=True)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args();fusion=a.fusion.read_bytes();retire=a.binary.read_bytes()
    n=sum(qualify(fusion,retire,b) for b in (0x10000,0x18000))
    print('I1E3_RETIRE_PRIVATE_PASS',n,len(retire),sha256(retire).hexdigest(),flush=True)
