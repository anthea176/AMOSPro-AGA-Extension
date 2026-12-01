#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""MC68020 S3a.2 P1 private planner. No integration/OS/DMA claimed."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import pack,pack_into
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from m19_s3a2_channels import (
    CHANNELS,WIDTHS,ROOT_BYTES,RECORD_BYTES,RECORD_BASE,Record,
    members,palette_base,plan,layouts,owned,count,
)

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
ROOT,STACK,STOP=0x30000,0x50000,0x20000
MASK=0xffffffff
EMPTY=(None,)*7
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

    def choose(self,records,kind,layer,reserved,pairs,width,ident=64,proof=15):
        args=(kind,layer,reserved,pairs,width,ident,proof)
        expected=plan(records,count(records),*args)
        actual=self.invoke(0,args,snapshot(records))
        assert actual==expected,(self.base,records,args,actual,expected)
        return actual


def host_oracle():
    from m19_s3a1_channels import plan as parent_plan
    n = 0
    for foreign, pairs, kind, layer in product(range(256), range(16), (2,4), range(4)):
        for proof in (0, 15):
            expected = parent_plan(EMPTY[:6], 0, kind, layer, foreign, pairs & 7, 16, 64)
            if (expected == -1 and kind == 2 and layer == 0 and proof == 15
                    and foreign & 3 == 1 and pairs & 8):
                expected = 1
            assert plan(EMPTY,0,kind,layer,foreign,pairs,16,64,proof) == expected
            n += 1
    assert n == 65536
    print('S3A2_HOST_PARENT_AND_FALLBACK_PASS', n, flush=True)


def qualify(code, base):
    m = Machine(code, base)
    n = 0
    for i, layout in enumerate(layouts()):
        width = WIDTHS[i % 3]
        records = tuple(replace(r, width=width) if r else None for r in layout)
        own = owned(records)
        vacant = 0xfe & ~own
        for reserved, pairs, proof in (
            (own | 1, 15, 15),
            (own | 1 | (vacant & 0xa8), i % 16, 15),
            (own | 1 | (vacant & 0x54), 15 - (i % 16), i % 16),
        ):
            for kind, layer in product((2,4), range(4)):
                m.choose(records, kind, layer, reserved, pairs, width, proof=proof)
                n += 1

    # Every proof bit, low OS reservations, both pointer palette states.
    for proof, low, pal, kind, layer in product(range(16), range(4), (7,15), (2,4), range(4)):
        m.choose(EMPTY, kind, layer, 0xfc | low, pal, 16, proof=proof)
        n += 1
    assert n == 7024

    records = list(EMPTY)
    reserved = 1
    for ident, ch in enumerate(CHANNELS, 1):
        assert m.choose(tuple(records),2,0,reserved,15,32,ident) == ch
        records[CHANNELS.index(ch)] = Record(ident,ch,2,32)
        reserved |= 1 << ch
    assert m.choose(tuple(records),2,0,reserved,15,32) == -1
    assert m.choose(tuple(records),2,0,reserved,15,32,proof=14) == -2
    assert m.choose(tuple(records),2,0,reserved & ~1,15,32) == -2
    records[-1] = None
    reserved &= ~2
    assert m.choose(tuple(records),2,0,reserved,15,32) == 1
    assert m.choose(tuple(records),2,0,reserved,7,32) == -1
    assert m.choose(tuple(records),2,0,reserved,15,64) == -1
    assert m.choose(tuple(records),2,0,reserved,15,32,1) == -1
    assert m.choose(tuple(records),4,0,reserved,15,32) == -1
    records[0] = None
    reserved &= ~(1 << 2)
    assert m.choose(tuple(records),2,0,reserved,15,32) == 2

    attached = tuple(Record(ch,ch,4) if ch % 2 == 0 else None for ch in CHANNELS)
    assert m.choose(attached,2,0,0xfd,15,16) == 1
    assert m.choose(attached,4,0,0xfd,15,16) == -1

    bad = 0
    valid = (2,0,1,15,16,64,15)
    for field, values in enumerate(((-1,0,1,3,5),(4,-1),(256,-1),
                                    (16,-1),(0,15,17,128,-1),(0,65,-1),(16,-1))):
        for v in values:
            args = list(valid); args[field] = v
            assert m.invoke(0,args,snapshot(EMPTY)) == -2
            bad += 1
    for p in (0,ROOT+1,0xfffffff0):
        assert m.invoke(0,valid,snapshot(EMPTY),p) == -2
        bad += 1
    for c in (-1,1,8):
        assert m.invoke(0,valid,snapshot(EMPTY,c)) == -2
        bad += 1
    dirty = bytearray(snapshot(EMPTY))
    dirty[-1] = 1
    assert m.invoke(0,valid,bytes(dirty)) == -2
    bad += 1
    malformed = (
        EMPTY[:-1]+(Record(1,0,2),),
        EMPTY[:-1]+(Record(1,1,4),),
        EMPTY[:-1]+(Record(65,1,2),),
        EMPTY[:-1]+(Record(1,1,2,state=15),),
        (Record(1,2,2),)+EMPTY[1:-1]+(Record(1,1,2),),
        (Record(2,2,2,16),)+EMPTY[1:-1]+(Record(1,1,2,32),),
        (Record(2,2,4),Record(3,3,2))+EMPTY[2:],
    )
    for records in malformed:
        assert m.invoke(0,(2,0,255,15,16,64,15),snapshot(records)) == -2
        bad += 1
    assert m.invoke(0,valid,snapshot(EMPTY[:-1]+(Record(1,1,2),))) == -2
    bad += 1
    pal = 0
    for ch, kind in product((-1,0,1,2,3,4,5,6,7,8,255),(0,2,3,4,-1)):
        assert m.invoke(4,(ch,kind),snapshot(EMPTY),0) == palette_base(ch,kind)
        pal += 1
    print('S3A2_PRIVATE_CHANNEL_MC68020_PASS',hex(base),n,'REFUSALS',bad,
          'PALETTE',pal,'SATURATION_REUSE_MIXED_PASS',flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a = p.parse_args()
    host_oracle()
    code = a.binary.read_bytes()
    for base in (0x10000,0x18000):
        qualify(code,base)
    print('S3A2_PRIVATE_CHANNEL_PLAN_GATE_A_PASS',len(code),sha256(code).hexdigest(),flush=True)
