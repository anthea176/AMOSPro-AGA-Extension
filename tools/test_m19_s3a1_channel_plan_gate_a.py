#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""MC68020 S3a.1 P1 private planner. No integration/OS/DMA claimed."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import pack,pack_into
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from m19_s3a1_channels import (
    CHANNELS,WIDTHS,ROOT_BYTES,RECORD_BYTES,RECORD_BASE,Record,
    members,palette_base,plan,layouts,owned,count,
)

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
ROOT,STACK,STOP=0x30000,0x50000,0x20000
MASK=0xffffffff
EMPTY=(None,)*6
GUARD=b'\xa7'*16

def snapshot(records,n=None):
    raw=bytearray(ROOT_BYTES)
    pack_into('>I',raw,0,(count(records) if n is None else n)&MASK)
    for i,r in enumerate(records):
        if r is None:
            continue
        at=RECORD_BASE+i*RECORD_BYTES
        # Unrelated pointer deliberately outside mapped memory; must never
        # be dereferenced. Real registry validation belongs to P2, not here.
        pack_into('>I',raw,at,0xdead0020)
        for offset,value in ((12,r.width),(16,r.kind),(20,r.channel),
                             (24,r.state),(96,r.ident)):
            pack_into('>I',raw,at+offset,value&MASK)
    return bytes(raw)

class Machine:
    def __init__(self,code,base):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x60000)
        self.u.mem_write(base,code)
        self.code,self.base=code,base
        self.readable=[]
        self.u.hook_add(UC_HOOK_MEM_READ,self.on_read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.on_write)

    def on_read(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in self.readable),(
            'unexpected read',hex(address),size)

    def on_write(self,u,access,address,size,value,user):
        assert STACK-256<=address and address+size<=STACK,(
            'write outside private stack',hex(address),size)

    def invoke(self,entry,args,raw,ptr=ROOT):
        u=self.u
        before=GUARD+raw+GUARD
        u.mem_write(ROOT-16,before)
        for i,r in enumerate(D+A):
            u.reg_write(r,0x12340000+4*i)
        for r,v in zip(D,args):
            u.reg_write(r,v&MASK)
        u.reg_write(A[0],ptr&MASK)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.mem_write(STACK,pack('>I',STOP))
        self.readable=[(STACK-256,STACK+4),(self.base,self.base+len(self.code))]
        if entry==0 and ptr==ROOT:
            self.readable.append((ROOT,ROOT+ROOT_BYTES))
        u.emu_start(self.base+entry,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(r)==v for r,v in keep.items())
        assert bytes(u.mem_read(ROOT-16,len(before)))==before
        rc=u.reg_read(D[0])
        return rc if rc<0x80000000 else rc-0x100000000

    def choose(self,records,kind,layer,reserved,pairs,width,ident=64):
        args=(kind,layer,reserved,pairs,width,ident)
        expected=plan(records,count(records),*args)
        actual=self.invoke(0,args,snapshot(records))
        assert actual==expected,(self.base,records,args,actual,expected)
        return actual

def host_oracle():
    n=0
    for records in layouts():
        occ=owned(records)
        vacant=[ch for ch in CHANNELS if not occ&(1<<ch)]
        for foreign_bits in product((False,True),repeat=len(vacant)):
            foreign=sum(1<<ch for ch,yes in zip(vacant,foreign_bits) if yes)
            reserved=occ|foreign|3
            for pairs,kind,layer in product(range(8),(2,4),range(4)):
                rc=plan(records,count(records),kind,layer,reserved,pairs,16,64)
                admissible=[]
                for ch in CHANNELS:
                    if palette_base(ch,kind)<0:
                        continue
                    if layer and ch//2!=layer:
                        continue
                    if not pairs&(1<<(ch//2-1)):
                        continue
                    if all(not reserved&(1<<p) for p in members(ch,kind)):
                        admissible.append(ch)
                assert rc==(min(admissible) if admissible else -1)
                n+=1
    assert n==64000
    print('S3A1_HOST_ORACLE_PASS',n,flush=True)

def sequence(m,kind,targets):
    records=list(EMPTY)
    reserved=3
    for ident,ch in enumerate(targets,1):
        assert m.choose(tuple(records),kind,0,reserved,7,32,ident)==ch
        records[ch-2]=Record(ident,ch,kind,32)
        reserved|=sum(1<<p for p in members(ch,kind))
    assert m.choose(tuple(records),kind,0,reserved,7,32)==-1
    # Retire exactly one record in the HOST model, not an OS operation.
    ch=targets[1]
    records[ch-2]=None
    reserved&=~sum(1<<p for p in members(ch,kind))
    assert m.choose(tuple(records),kind,ch//2,reserved,7,32)==ch

def qualify(code,base):
    m=Machine(code,base)
    n=0
    for i,layout in enumerate(layouts()):
        width=WIDTHS[i%3]
        records=tuple(replace(r,width=width) if r else None for r in layout)
        own=owned(records)
        vacant=0xfc&~own
        # Cover each occupancy tiling at varying widths, then asymmetric
        # reservations/palette compatibility, including a full foreign pair.
        for reserved,pairs in ((own|(i%4),7),
                               (own|(vacant&0xa8)|3,i%8),
                               (own|(vacant&0x54),7-(i%8))):
            for kind,layer in product((2,4),range(4)):
                m.choose(records,kind,layer,reserved,pairs,width)
                n+=1
    # Exhaust every foreign reservation mask and palette subset with
    # no local ownership. The low two bits vary but never become usable.
    for foreign,pairs,kind,layer in product(range(64),range(8),(2,4),range(4)):
        reserved=(foreign<<2)|(foreign%4)
        m.choose(EMPTY,kind,layer,reserved,pairs,WIDTHS[(foreign+pairs)%3])
        n+=1
    # Fill/reuse independently and attached; specific fragmentation cases.
    sequence(m,2,(2,3,4,5,6,7))
    sequence(m,4,(2,4,6))
    split=tuple(Record(ch,ch,2) if ch%2==0 else None for ch in CHANNELS)
    assert m.choose(split,4,0,owned(split)|3,7,16)==-1
    assert m.choose(split,2,0,owned(split)|3,7,16)==3
    attached=(Record(7,2,4),None,None,None,None,None)
    assert m.choose(attached,2,0,15,7,16)==4
    assert m.choose(attached,2,0,15,7,32)==-1
    assert m.choose(attached,2,0,15,7,16,7)==-1

    refused=0
    valid=(2,0,3,7,16,64)
    for field,values in enumerate(((-1,0,1,3,5),(4,-1),(256,-1),
                                    (8,-1),(0,15,17,128,-1),(0,65,-1))):
        for v in values:
            args=list(valid);args[field]=v
            assert m.invoke(0,args,snapshot(EMPTY))==-2
            refused+=1
    for p in (0,ROOT+1,0xfffffff0):
        assert m.invoke(0,valid,snapshot(EMPTY),p)==-2
        refused+=1
    for badcount in (-1,1,7):
        assert m.invoke(0,valid,snapshot(EMPTY,badcount))==-2
        refused+=1
    dirty=bytearray(snapshot(EMPTY))
    dirty[RECORD_BASE+5*RECORD_BYTES+227]=1
    assert m.invoke(0,valid,bytes(dirty))==-2
    refused+=1
    malformed=(
        (Record(65,2,2),None,None,None,None,None),
        (Record(7,3,2),None,None,None,None,None),
        (Record(7,2,3),None,None,None,None,None),
        (Record(7,2,2,17),None,None,None,None,None),
        (Record(7,2,2,state=15),None,None,None,None,None),
        (None,Record(7,3,4),None,None,None,None),
        (Record(7,2,4),Record(8,3,2),None,None,None,None),
        (Record(7,2,2),None,Record(7,4,2),None,None,None),
        (Record(7,2,2,16),None,Record(8,4,2,32),None,None,None),
    )
    for records in malformed:
        assert m.invoke(0,(2,0,255,7,16,64),snapshot(records))==-2
        refused+=1
    assert m.invoke(0,valid,snapshot(attached))==-2  # missing OS ownership
    refused+=1
    # Palette ABI is independent of root and must not read it at all.
    pal=0
    for channel,kind in product((-1,0,1,2,3,4,5,6,7,8,255),(0,2,3,4,-1)):
        assert m.invoke(4,(channel,kind),snapshot(EMPTY),0)==palette_base(channel,kind)
        pal+=1
    print('S3A1_CHANNEL_MC68020_PASS',hex(base),n,'REFUSALS',refused,
          'PALETTE',pal,'FILL_REUSE_MIXED_PASS',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    host_oracle()
    code=a.binary.read_bytes()
    for base in (0x10000,0x18000):
        qualify(code,base)
    print('S3A1_PRIVATE_CHANNEL_PLAN_GATE_A_PASS',len(code),sha256(code).hexdigest(),flush=True)
