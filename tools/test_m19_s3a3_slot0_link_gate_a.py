#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3c.2a exact linked v14 root/slot0 planner qualification.

Reconstruct the exact qualified I3c.1 first. Both named-root clients
must agree; the only new logical record is inside the same allocation.
The prior I1a exhaustive planning oracle is reused with real root
offsets and a modeled validated borrow. No new public command, no
physical acquisition, no actual AMOS Runtime/Compiler or DMA claim.
"""
import argparse
import json
from pathlib import Path
from struct import pack,pack_into
from unicorn.m68k_const import *
import test_m19_s3a3_lifetime_gate_a as lifetime
import test_m19_s3a3_cursor_link_gate_a as cursor
import test_m19_s3a3_backend_link_gate_a as backend_tests
import test_m19_s3a3_registry_link_gate_a as registry
import test_m19_s3a3_channel_plan_gate_a as planner
from m19_s3a3_lifetime_source import link_candidate
import m19_s3a3_slot0_source as v14
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2

OLD_LIFE=lifetime.Machine
OLD_CURSOR=cursor.Machine
h=planner.harness
OLD_PLANNER=h.Machine
D,A=h.D,h.A
CORE_BASE,FAR=0x100000,0x42000000
TASK=0x2e000
TAG=v14.TAG
NAME=v14.NAMED_BYTES


def patch_slots(m,image,info,base):
    _,parts,_=unpack_ap20(image)
    core=parts[142]
    adjacent=base+len(core)
    for site,offset,disp in zip(info['slot0_sites'],info['slot0_offsets'],info['slot0_pc16']):
        assert core[site:site+8]==RBSR+pack('>HH',143,offset)+b'\x4e\x75'
        assert disp==adjacent-(base+site+2)
        m.u.mem_write(base+site,pack('>Hh',0x6100,disp))
    m.code_tail=m.read(base+m.labels['s3x_select'],len(core)-m.labels['s3x_select'])
    m.u.ctl_remove_cache(base,base+len(core))


class Lifetime(OLD_LIFE):
    def __init__(self,image,info,base,relay):
        super().__init__(image,info,base,relay)
        patch_slots(self,image,info,base)


class Cursor(OLD_CURSOR):
    def __init__(self,image,info,base,relay):
        super().__init__(image,info,base,relay)
        patch_slots(self,image,info,base)


def qualify_lifetime(image,info,base,relay):
    lifetime.Machine=Lifetime
    cursor.Machine=Cursor
    lifetime.SIZE,lifetime.TAG=NAME,TAG
    try:
        lifetime.qualify(image,info,base,relay)
        cursor.qualify(image,info,base,relay)
        # Each LONG in the new slot must block pending selection/cancel,
        # and a live Close or End. Clearing here is a test fixture ONLY.
        n=0
        for offset in range(0,v14.REC_BYTES,4):
            addr=lifetime.ROOT+v14.SLOT0+offset
            m=Lifetime(image,info,base,relay)
            assert m.invoke('select',1)==1
            m.requested()
            m.w32(addr,0x80000001)
            assert m.invoke('select',0)==0
            assert m.invoke('open')==0
            m.invoke('end')
            assert m.named==lifetime.ANCHOR and m.get(addr)==0x80000001
            assert m.session()==(1,0,0,0) and m.events==[]
            m.w32(addr,0)
            m.invoke('end');m.empty()

            m=Cursor(image,info,base,relay)
            assert m.invoke('select',1)==1 and m.invoke('public_open')==1
            assert m.cursor(1)==1
            m.w32(addr,0x80000001)
            before=m.state40(),m.session(),list(m.events),m.get(m.cache)
            m.invoke('close');m.invoke('end')
            assert (m.state40(),m.session(),m.events,m.get(m.cache))==before
            assert m.get(addr)==0x80000001 and m.named==lifetime.ANCHOR
            assert m.cursor(0)==0 and m.cursor(1,True)==0
            m.w32(addr,0)
            m.invoke('close');m.clean()
            n+=2
        print('I3C2A_V14_LIFETIME_CPU_PASS',hex(base),'relay',relay,n,flush=True)
    finally:
        lifetime.Machine=OLD_LIFE
        cursor.Machine=OLD_CURSOR
        lifetime.SIZE,lifetime.TAG=1904,0x000d0770


class RoutedPlanner(OLD_PLANNER):
    def __init__(self,image,info,base):
        super().__init__(b'\x4e\x75',base)
        _,parts,_=unpack_ap20(image)
        core,life=parts[142],parts[143]
        adjacent=CORE_BASE+len(core)
        self.life_start=FAR if base==0x18000 else adjacent
        self.u.mem_map(CORE_BASE,0x20000)
        if self.life_start==FAR:
            self.u.mem_map(FAR,0x10000)
            self.u.mem_write(adjacent,pack('>HI',0x4ef9,FAR))
        self.u.mem_write(CORE_BASE,core)
        self.u.mem_write(self.life_start,life)
        site=info['slot0_sites'][1];off=info['slot0_offsets'][1]
        assert core[site:site+8]==RBSR+pack('>HH',143,off)+b'\x4e\x75'
        self.site=CORE_BASE+site
        disp=adjacent-(self.site+2)
        assert disp==info['slot0_pc16'][1]
        self.u.mem_write(self.site,pack('>Hh',0x6100,disp))
        self.palette=self.life_start+len(DISPATCH_V2)+off+4
        self.regions=[(CORE_BASE,adjacent),(self.life_start,self.life_start+len(life))]
        if self.life_start==FAR:self.regions.append((adjacent,adjacent+6))
        self.core_bytes=bytes(self.u.mem_read(CORE_BASE,len(core)))
        self.life_bytes=life
        self.tag=TAG
        self.task=TASK
        self.semaphore_owner=TASK
        self.nesting=1
        self.record_type_override=None

    def invoke(self,entry,args,raw,ptr=h.ROOT):
        assert len(raw)==planner.VIEW_BYTES
        # ONLY the harness input is translated. The production planner
        # traverses the actual named allocation directly (no shadow).
        root=bytearray(v14.ROOT_BYTES)
        root[:1648]=raw[:1648]
        root[v14.SLOT0:]=raw[1648:]
        mode=args[7] if entry==0 and len(args)==8 else 0
        if mode in (1,2):
            for at in (52+6*228,v14.SLOT0):
                if int.from_bytes(root[at+96:at+100],'big'):
                    pack_into('>I',root,at+32,v14.TYPE_COPPER)
        if self.record_type_override is not None:
            at,val=self.record_type_override
            pack_into('>I',root,at+32,val)
        pack_into('>I',root,16,self.task)
        anchor=bytearray(56)
        pack_into('>H',anchor,14,self.nesting)
        pack_into('>I',anchor,40,self.semaphore_owner)
        pack_into('>II',anchor,48,0x41475350,self.tag)
        blob=h.GUARD+anchor+root+h.GUARD
        u=self.u
        u.mem_write(h.ROOT-72,bytes(blob))
        for i,r in enumerate(D+A):u.reg_write(r,0x12340000+4*i)
        for r,v in zip(D,args):u.reg_write(r,v&0xffffffff)
        u.reg_write(A[0],ptr&0xffffffff)
        keep={r:u.reg_read(r) for r in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,h.STACK)
        u.mem_write(h.STACK,pack('>I',h.STOP))
        self.readable=[(h.STACK-256,h.STACK+4)]+self.regions
        if entry==0 and ptr==h.ROOT:
            self.readable.append((h.ROOT-56,h.ROOT+v14.ROOT_BYTES))
        u.emu_start(self.site if entry==0 else self.palette,h.STOP,count=150000)
        assert u.reg_read(UC_M68K_REG_PC)==h.STOP
        assert u.reg_read(UC_M68K_REG_A7)==h.STACK+4
        assert all(u.reg_read(r)==v for r,v in keep.items())
        assert bytes(u.mem_read(h.ROOT-72,len(blob)))==blob
        assert bytes(u.mem_read(CORE_BASE,len(self.core_bytes)))==self.core_bytes
        assert bytes(u.mem_read(self.life_start,len(self.life_bytes)))==self.life_bytes
        rc=u.reg_read(D[0])
        return rc if rc<0x80000000 else rc-0x100000000


def qualify_planner(image,info,base):
    # Reuse the full I1a independent oracle, including all upper layouts,
    # eight simple / four attached capacity, width/palette/foreign masks.
    h.Machine=lambda code,base:RoutedPlanner(image,info,base)
    try:
        planner.qualify(b'',base)
    finally:
        h.Machine=OLD_PLANNER
    m=RoutedPlanner(image,info,base)
    args=(2,0,0xfd,15,16,64,15,1)
    raw=planner.snapshot(planner.EMPTY)
    assert m.invoke(0,args,raw)==1
    for attr,val in (('tag',0x000d0770),('task',0),('semaphore_owner',TASK+4),('nesting',2)):
        old=getattr(m,attr)
        setattr(m,attr,val)
        assert m.invoke(0,args,raw)==-2
        setattr(m,attr,old)
    rec=planner.Record
    records=(None,)*6+(rec(1,1,2),rec(2,0,2))
    raw=planner.snapshot(records)
    args=(2,0,255,15,16,64,15,2)
    assert m.invoke(0,args,raw)==-1
    for at in (52+6*228,v14.SLOT0):
        m.record_type_override=(at,0)
        assert m.invoke(0,args,raw)==-2
    m.record_type_override=None
    records=(rec(3,2,2),)+(None,)*7
    m.record_type_override=(52,v14.TYPE_COPPER)
    assert m.invoke(0,(2,0,5,15,16,64,15,0),planner.snapshot(records))==-2
    print('I3C2A_V14_TYPED_PLANNER_PASS',hex(base),flush=True)


def qualify_registry(vasm,source_root):
    # Actual source-assembled root, SCAN and DRAIN in the same model
    # used for I3a. Historical test modules remain unmodified on disk.
    registry.transform=v14.transform
    registry.check_source=v14.check_source
    registry.NAMED_BYTES,registry.TAG,registry.TAIL_BYTES=NAME,TAG,v14.TAIL_BYTES
    registry.prior.SIZE=NAME
    registry.prior.S3=source_root/'src/native/m19_s3'
    raw=registry.bundle(vasm)
    for base in registry.prior.BASES:
        registry.qualify(raw,base)
        for tag,size in ((0x000d0770,1904),(TAG,1904)):
            m=registry.V13(raw,base)
            m.legacy(tag,size)
            before=m.snapshot()
            assert m.enter(0)==(0,3) and m.enter(1)==(0,3)
            assert m.scan()==(0,-1) and m.snapshot()==before
            if tag!=TAG:
                assert all(p<registry.ANCHOR+size for p in m.probes)
        m=registry.V13(raw,base)
        assert m.enter()==(registry.ROOT,0)
        records=next(x for x in registry.layouts() if registry.count(x)==7)
        m.fill(records,stage=True)
        m.w32(registry.prior.slot(1)+4,registry.ROOT+v14.SLOT0)
        before=m.snapshot()
        assert m.scan()==(0,-1) and m.drain(0)==(0,0) and m.snapshot()==before
        print('I3C2A_V14_SCHEMA_REFUSALS_PASS',hex(base),flush=True)


def qualify_backend(image,info,*,late_attempts=1):
    assert late_attempts in (1,3)
    # Re-run the exact I3c.1 test suites against the enlarged v14 image.
    t=backend_tests
    _,parts,_=unpack_ap20(image)
    life=parts[143]
    count=0
    for words in (1,2,4):
        width=16*words
        off=len(DISPATCH_V2)+info['backend_variants'][width]
        code=life[off:off+info['backend_sizes'][width]]
        for base in (0x10000,0x18000):
            for attach in (False,True):
                machines=[]
                def routed(code,base,words,attach):
                    m=t.Routed(image,info,code,base,words,attach)
                    machines.append(m)
                    return m
                t.natural.Natural=routed
                try:
                    count+=t.natural.qualify_linked(code,base,words,attach,late_attempts=late_attempts)
                    assert len(machines)==1
                    m=machines[0]
                    assert {0,1,2,3,5,6,7}.issubset(m.visits)
                    m.unchanged()
                finally:
                    t.natural.Natural=t.Original
                del machines,m
            for front in (0,1):
                count+=t.transitions(image,info,code,base,words,front)
    assert count==6690,count
    print('I3C2A_BACKEND_REGRESSION_PASS',count,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical-alpha10',required=True,type=Path)
    p.add_argument('--exact-alpha14',required=True,type=Path)
    p.add_argument('--source-root',required=True,type=Path)
    a=p.parse_args()
    # Targeted root/scan/drain checks first, before the expensive link.
    qualify_registry(a.vasm,a.source_root)
    planner.compare_classic()
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,v14,v14)
    image,info=link_candidate(*args)
    assert (image,info)==link_candidate(*args)
    assert info['stage']==v14.STAGE and info['record_slots']==8
    assert info['registry_version']==14 and not info['installable']
    for base,relay in ((0x100000,False),(0x180000,True)):
        qualify_lifetime(image,info,base,relay)
    for base in (0x10000,0x18000):
        qualify_planner(image,info,base)
    qualify_backend(image,info)
    print('I3C2A_SLOT0_LINK_PASS',json.dumps(info,sort_keys=True),flush=True)


if __name__=='__main__':main()
