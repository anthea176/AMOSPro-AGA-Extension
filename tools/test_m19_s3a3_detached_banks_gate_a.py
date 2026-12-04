#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3c.2b.1 targeted detached allocation CPU gate.

Exact source and v14 equates, pinned VASM, real MC68020 instructions;
Exec allocations are modeled. No AP20 integration or DMA claim.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from
from tempfile import TemporaryDirectory
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from unicorn.m68k_const import *
from build_m19_s2r_in_memory import assemble_bin
from m19_s3a3_slot0_source import tail_source, TAG, ROOT_BYTES, SLOT0

REPO=Path(__file__).resolve().parents[1]
SRC=REPO/'src/native/m19_s3'
D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
ROOT,AMOS,STATE,TASK,EXEC=0x50000,0x52000,0x54000,0x56000,0x60000
SESSION,PAIR,WITNESS,SWAP=ROOT+1656,ROOT+1676,ROOT+1732,ROOT+1796
GFX,JOURNAL=ROOT+1840,ROOT+1844
SCREEN,WINDOW,INTUI,GB=0x70000,0x71000,0x72000,0x73000
STACK,STOP=0x180000,0x190000
BANKS=(0x90000,0x94000,0x98000,0x9c000)
GUARD=b'\xa7'*16


def assemble(vasm):
    root=(SRC/'M19_S3A3_EXCLUSIVE_ROOT_MC68020.s').read_text(encoding='ascii')
    equates=tail_source(root).split('s3x_tail_zero:\n')[0]
    source=(SRC/'M19_S3A3_DETACHED_BANKS_MC68020.s').read_text(encoding='ascii')
    with TemporaryDirectory(prefix='m19_detached_banks_') as tmp:
        work=Path(tmp);m=work/'detached.s'
        m.write_text(equates+'\n'+source,encoding='ascii')
        raw=assemble_bin(vasm,work,m,'detached.bin')
        assert raw==assemble_bin(vasm,work,m,'detached-again.bin')
        return raw


class Machine:
    def __init__(self,code,base,width):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x200000)
        self.base,self.code,self.width=base,code,width
        self.size=8192 if width==64 else 4096
        self.u.mem_write(base,code)
        self.u.mem_write(ROOT-72,GUARD+bytes(56+ROOT_BYTES)+GUARD)
        self.w32(ROOT-8,0x41475350);self.w32(ROOT-4,TAG)
        self.w16(ROOT-42,1);self.w32(ROOT-16,TASK)
        for off,val in ((4,AMOS),(8,STATE),(12,SCREEN),(16,TASK),(48,TASK)):
            self.w32(ROOT+off,val)
        self.w32(AMOS+456,STATE)
        self.u.mem_write(STATE,pack('>10I',SCREEN,INTUI,GB,320,256,256,0x21000,8,0,WINDOW))
        self.u.mem_write(SESSION,pack('>5I',2,SCREEN,WINDOW,INTUI,1))
        self.w32(GFX,GB)
        self.w32(4,EXEC);self.w16(EXEC+20,40);self.w16(EXEC+16,702)
        self.live=set();self.allocs=[];self.frees=[];self.probes=[]
        self.fail_at=None;self.bad_at=None;self.bad_kind=None
        self.bad_probe=None
        for off in (198,210,534):
            address=EXEC-off
            self.u.mem_write(address,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.os,begin=address,end=address)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.watch_write)
        self.u.hook_add(UC_HOOK_MEM_READ,self.watch_read)

    def w32(self,a,v):self.u.mem_write(a,pack('>I',v&0xffffffff))
    def w16(self,a,v):self.u.mem_write(a,pack('>H',v))
    def read(self,a,n):return bytes(self.u.mem_read(a,n))
    def get(self,a):return unpack_from('>I',self.read(a,4))[0]
    def receipt(self):return self.read(PAIR,GFX-PAIR)+self.read(JOURNAL,4)
    def snapshot(self):return self.read(ROOT-56,ROOT_BYTES+56)

    def watch_write(self,u,access,a,n,v,user):
        assert any(lo<=a and a+n<=hi for lo,hi in (
            (STACK-256,STACK),(PAIR+36,PAIR+44),(SWAP+4,SWAP+24),
            (JOURNAL,JOURNAL+4))),('write',hex(a),n)

    def watch_read(self,u,access,a,n,v,user):
        assert any(lo<=a and a+n<=hi for lo,hi in (
            (STACK-256,STACK+4),(self.base,self.base+len(self.code)),
            (ROOT-56,ROOT+ROOT_BYTES),(AMOS+456,AMOS+460),(STATE,STATE+40),
            (4,8),(EXEC,EXEC+24))),('read',hex(a),n)

    def volatile(self,rc):
        self.u.reg_write(D[0],rc&0xffffffff)
        self.u.reg_write(D[1],0xdead1001)
        self.u.reg_write(A[0],0xdead2000)
        self.u.reg_write(A[1],0xdead3000)

    def os(self,u,address,size,user):
        assert u.reg_read(A[6])==EXEC
        d0,d1=u.reg_read(D[0]),u.reg_read(D[1])
        a1=u.reg_read(A[1])
        rc=0
        if address==EXEC-198:
            assert d0==self.size and d1==0x10002
            assert self.get(JOURNAL)==0x80000000|self.width
            assert not self.get(SWAP+4) and not self.get(PAIR+36) and not self.get(PAIR+40)
            i=len(self.allocs)%4
            assert all(self.get(SWAP+8+4*j)==BANKS[j] for j in range(i))
            self.allocs.append(i)
            if i!=self.fail_at:
                rc=BANKS[i]
                if i==self.bad_at and self.bad_kind in ('alias','root','wrap','align'):
                    rc={'alias':BANKS[0]+self.size//2,'root':ROOT,
                        'wrap':0xfffffff8,'align':rc+1}[self.bad_kind]
                else:
                    assert rc not in self.live
                    self.live.add(rc)
                    self.u.mem_write(rc-16,GUARD+bytes(self.size)+GUARD)
        elif address==EXEC-534:
            self.probes.append(a1)
            rc=2 if any(p<=a1<p+self.size for p in self.live) and a1!=self.bad_probe else 0
        elif address==EXEC-210:
            assert self.get(JOURNAL)==0x80000000|self.width
            assert d0==self.size and a1 in self.live
            assert not self.get(PAIR+36) and not self.get(PAIR+40) and not self.get(SWAP+4)
            assert self.read(a1-16,16)==self.read(a1+self.size,16)==GUARD
            assert self.get(SWAP+8+4*BANKS.index(a1))==a1
            self.live.remove(a1);self.frees.append(a1)
        else:raise AssertionError(hex(address))
        self.volatile(rc)

    def invoke(self,action=0,width=None,proof=1,ptr=ROOT,owner=AMOS):
        u=self.u
        u.reg_write(UC_M68K_REG_SR,0x2000)
        for i,reg in enumerate(D+A):u.reg_write(reg,0x55000000+4*i)
        for reg,value in ((D[0],action),(D[1],self.width if width is None else width),
                          (D[2],proof),(A[0],ptr),(A[5],owner)):
            u.reg_write(reg,value&0xffffffff)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        self.w32(STACK,STOP)
        self.u.mem_write(STACK-272,GUARD)
        self.u.mem_write(STACK+4,GUARD)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.emu_start(self.base,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP and u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(reg)==v for reg,v in keep.items())
        assert self.read(STACK-272,16)==self.read(STACK+4,16)==GUARD
        assert self.read(ROOT-72,16)==self.read(ROOT+ROOT_BYTES,16)==GUARD
        assert self.read(self.base,len(self.code))==self.code
        rc=u.reg_read(D[0])
        return rc if rc<0x80000000 else rc-0x100000000

    def empty(self):
        assert not self.live and self.receipt()==bytes(GFX-PAIR+4)
    def prepared(self):
        assert self.live==set(BANKS)
        assert self.get(JOURNAL)==self.width
        assert self.get(SWAP+4)==PAIR
        assert tuple(self.get(SWAP+8+4*i) for i in range(4))==BANKS
        assert (self.get(PAIR+36),self.get(PAIR+40))==BANKS[:2]
        for p in BANKS:assert self.read(p,self.size)==bytes(self.size)


def qualify(raw,base,width):
    def fresh():return Machine(raw,base,width)
    n=0
    m=fresh();before=m.snapshot()
    assert m.invoke(1)==1 and m.snapshot()==before;m.empty()
    for _ in range(12):
        assert m.invoke()==1;m.prepared()
        saved=m.snapshot();assert m.invoke()==0 and m.snapshot()==saved
        other=32 if width!=32 else 64
        assert m.invoke(1,other)==0 and m.snapshot()==saved
        assert m.invoke(1)==1;m.empty();assert m.snapshot()==before
        assert m.invoke(1)==1;m.empty()
        n+=5
    assert m.allocs==list(range(4))*12 and m.frees==list(BANKS)*12

    for at in range(4):
        m=fresh();m.fail_at=at;before=m.snapshot()
        assert m.invoke()==0;m.empty()
        assert m.snapshot()==before and m.frees==list(BANKS[:at])
        n+=1
        for endpoint in (BANKS[at],BANKS[at]+m.size-1):
            m=fresh();m.bad_probe=endpoint
            assert m.invoke()==-211
            assert m.get(JOURNAL)==0x80000000|width and not m.frees
            before=m.snapshot();calls=list(m.allocs)
            assert m.invoke()==-211 and m.invoke(1)==-211
            assert m.snapshot()==before and m.allocs==calls and not m.frees
            n+=3
        for kind in ('root','wrap','align')+ (('alias',) if at else ()):
            m=fresh();m.bad_at=at;m.bad_kind=kind
            assert m.invoke()==-211
            assert m.get(JOURNAL)==0x80000000|width and not m.frees
            before=m.snapshot();calls=list(m.allocs)
            assert m.invoke(1)==-211 and m.snapshot()==before and m.allocs==calls
            n+=2

    # Bad action/proof/width/schema, owner, borrow, session, low slot,
    # and pre-existing overlay state all refuse without side effects.
    for action,w,proof in ((2,width,1),(-1,width,1),(0,width,0),(0,17,1),(0,-1,1)):
        m=fresh();before=m.snapshot()
        assert m.invoke(action,w,proof)==0 and m.snapshot()==before and not m.allocs
        n+=1
    for addr,val in ((ROOT-4,0x000d0770),(ROOT+16,0),(ROOT+48,TASK+4),
                     (ROOT-16,TASK+4),(ROOT+4,AMOS+4),(SESSION,1),
                     (SESSION+16,0),(SESSION+16,3),(ROOT+12,0),(GFX,0),
                     (STATE+36,0),(ROOT,7),(ROOT+52+6*228,1),
                     (ROOT+SLOT0+224,1),(PAIR,4),(WITNESS,1),(SWAP,1)):
        m=fresh();m.w32(addr,val);before=m.snapshot()
        assert m.invoke()==0 and m.snapshot()==before and not m.allocs and not m.frees
        n+=1
    for addr in range(ROOT+SLOT0,ROOT+SLOT0+228,4):
        m=fresh();m.w32(addr,1);before=m.snapshot()
        assert m.invoke()==0 and m.snapshot()==before and not m.allocs
        n+=1
    # Abort cannot be used once another stage has populated any receipt.
    for addr in (PAIR,PAIR+4,PAIR+20,PAIR+32,PAIR+44,WITNESS,SWAP,
                 SWAP+24,SWAP+28,ROOT+1828,ROOT+1832,ROOT+1836):
        m=fresh();assert m.invoke()==1
        m.w32(addr,1);before=m.snapshot()
        assert m.invoke(1)==0 and m.snapshot()==before and not m.frees
        n+=1
    # No partial free on later span failure or alias.
    for which in range(4):
        m=fresh();assert m.invoke()==1
        m.bad_probe=BANKS[which]+m.size-1
        assert m.invoke(1)==-211 and m.get(JOURNAL)==0x80000000|width and not m.frees
        before=m.snapshot();assert m.invoke(1)==-211 and m.snapshot()==before
        n+=2
    print('I3C2B1_DETACHED_BANKS_CPU_PASS',width,hex(base),n,flush=True)
    return n


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    raw=assemble(a.vasm)
    count=sum(qualify(raw,base,width) for base in (0x10000,0x18000) for width in (16,32,64))
    print('I3C2B1_DETACHED_BANKS_PASS',count,len(raw),sha256(raw).hexdigest(),flush=True)
