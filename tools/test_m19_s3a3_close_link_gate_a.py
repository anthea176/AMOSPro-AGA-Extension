#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact linked CORE Close/End hooks, geometry split and model OS regression."""
import argparse
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from compiler_relocation import unpack_ap20,RBSR
import m19_s3a3_close_source as close
import test_m19_s3a3_logical_link_gate_a as logic
import test_m19_s3a3_slot0_link_gate_a as old_tests

prior,checked,framed,leased=logic.prior,logic.checked,logic.framed,logic.leased
f,w,D,A=logic.f,logic.w,logic.D,logic.A
ROOT,R0,R1,JOURNAL=logic.ROOT,logic.R0,logic.R1,logic.JOURNAL
PAIR,SESSION=prior.PAIR,prior.SESSION
CORE=prior.CORE_BASE

def relay_core(m,image,info,base,sites,offsets):
    core=unpack_ap20(image)[1][142]
    for at,off in zip(sites,offsets):
        assert core[at:at+8]==RBSR+pack('>HH',143,off)+b'\x4e\x75'
        m.u.mem_write(base+at,pack('>Hh',0x6100,len(core)-at-2))
    m.u.ctl_remove_cache(base,base+len(core))

class Geometry(logic.Machine):
    def __init__(self,width,relay,*,image,info,**kw):
        super().__init__(width,relay,image=image,info=info,**kw)
        life,geo=unpack_ap20(image)[1][143:145]
        base=self.regions[1][0]
        adjacent=base+len(life)
        target=0x43000000 if relay else adjacent
        if relay:
            self.u.mem_map(target,0x10000)
            self.u.mem_write(adjacent,pack('>HI',0x4ef9,target))
        self.u.mem_write(target,geo)
        for at,off,disp in zip(info['geometry_sites'],info['geometry_offsets'],info['geometry_pc16']):
            assert life[at:at+8]==RBSR+pack('>HH',144,off)+b'\x4e\x75'
            assert disp==len(life)-at-2
            self.u.mem_write(base+at,pack('>Hh',0x6100,disp))
        self.regions[1]=(base,bytes(self.u.mem_read(base,len(life))))
        self.regions.append((target,geo))
        self.u.ctl_remove_cache(base,base+len(life))

class Machine(Geometry):
    def __init__(self,width,relay,*,image,info,**kw):
        super().__init__(width,relay,image=image,info=info,**kw)
        self.labels=info['session_labels']
        self.close_cache=CORE+self.labels['L_UNIT142_0666C']
        self.l(self.close_cache,w.BLANK);self.l(self.close_cache+4,w.WIN)
        self.l(CORE+self.labels['p2f_root'],ROOT)
        relay_core(self,image,info,CORE,info['cursor_sites'],info['cursor_offsets'])
        self.regions[0]=(CORE,bytes(self.u.mem_read(CORE,len(unpack_ap20(image)[1][142]))))
        self.closing=False
        self.freed_caches=[];self.released_upper=[];self.freed_upper=[]
        for at in (f.INT-60,prior.EX-690):
            self.u.mem_write(at,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=at,end=at)

    def call(self,u,address,size,user):
        a1,a2=u.reg_read(A[1]),u.reg_read(A[2])
        d0=u.reg_read(D[0])
        if address==prior.TYPE and getattr(self,'close_cache',0)<=a1<getattr(self,'close_cache',0)+8:
            if getattr(self,'close_cache',0):
                self.clobber(u,5);return
        if getattr(self,'closing',False):
            if address==f.GFX-414 and d0>=2:
                assert 2<=d0<=7 and self.other&(1<<d0)
                assert not self.depth and not self.disabled
                self.other &= ~(1<<d0)
                self.b(f.GFX+166,self.other|1)
                self.l(f.TABLE+4*d0,0);self.copper(d0,f.CI+176)
                self.released_upper.append(d0)
                self.clobber(u,0);return
            if address==prior.FREEDATA and a2 in self.upper:
                assert not self.depth and not self.disabled
                p=self.rl(a2)
                assert p in self.upper and self.upper[p][1]&2
                assert all(self.rl(f.TABLE+4*i)!=a2 for i in range(8))
                del self.upper[a2];del self.upper[p]
                self.freed_upper.append(a2)
                self.clobber(u,0);return
            if address==prior.EX-690:
                assert not self.depth and not self.disabled
                assert self.rl(a1)==0x53324643 and a1 not in self.freed_caches
                assert all(self.rl(r+off)!=a1 for r in (R0,R1,*[checked.slot(i) for i in range(2,8)]) for off in (172,180))
                if a1 in self.upper:del self.upper[a1]
                else:del self.extra[a1]
                self.freed_caches.append(a1)
                self.clobber(u,0);return
            if address==f.INT-60:
                assert u.reg_read(A[0])==w.WIN and not self.depth
                self.l(w.WIN+74,0);self.l(w.WIN+78,0)
                self.clobber(u,0);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'closing',False):
            if (ROOT<=address and address+size<=PAIR or
                R0<=address and address+size<=R0+228 or
                prior.GFX_RECEIPT<=address and address+size<=prior.GFX_RECEIPT+4):
                assert not self.disabled
                return
        return super().write(u,access,address,size,value,user)

    def core_call(self,name):
        u=self.u
        self.retiring=True;self.closing=True
        self.depth=0;self.locked=False;self.calls=[]
        u.mem_write(f.STACK-4112,prior.GUARD)
        u.mem_write(f.STACK+4,prior.GUARD)
        u.mem_write(f.STACK,pack('>I',f.STOP))
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        for reg,val in ((D[0],1),(A[2],w.STATE),(A[3],ROOT),(A[5],prior.AMOS)):
            u.reg_write(reg,val)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,f.STACK)
        try:
            u.emu_start(CORE+self.labels[name],f.STOP,count=2000000)
            assert u.reg_read(UC_M68K_REG_PC)==f.STOP
            assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
            assert all(u.reg_read(reg)==v for reg,v in keep.items())
            assert not self.depth and not self.locked and not self.disabled
            assert bytes(u.mem_read(f.STACK-4112,16))==bytes(u.mem_read(f.STACK+4,16))==prior.GUARD
            for addr,data in self.regions:assert bytes(u.mem_read(addr,len(data)))==data
            rc=u.reg_read(D[0])
            return rc if rc<0x80000000 else rc-0x100000000
        finally:self.closing=False

def qualify_close(image,info):
    n=0
    for width in prior.WIDTHS:
        for relay in (False,True):
            def fresh(layout=(),db=False,depth=2):
                m=Machine(width,relay,image=image,info=info,layout=layout,db=db,stage=True)
                assert m.checked(1)==1;m.adopted()
                p=m.cache(0,depth)
                q=m.cache(1,2) if depth==2 else 0
                m.commit_items(logic.item(10,p,100,100),
                               logic.item(11,q,120,100) if q else logic.item())
                return m
            for layout in ((),tuple((i,2) for i in range(2,8)),((2,4),(4,4),(6,4))):
                for db in (False,True):
                    for depth in (2,4):
                        m=fresh(layout,db,depth)
                        expected=set(m.upper)|{p for p in m.extra if p>=logic.CACHE}
                        expected_caches={p for p in expected if m.rl(p)==0x53324643}
                        assert m.core_call('s3x_preclose')==1
                        assert m.rl(ROOT)==0 and m.rl(PAIR)==10 and m.rl(JOURNAL)==width
                        assert m.records()==(bytes(228),bytes(228))
                        assert not m.upper and len(m.live)==6
                        assert set(m.freed_caches)==expected_caches
                        assert m.rl(SESSION+16)==0 and m.rl(w.WIN+74)==0
                        count=len(m.freed_caches)
                        assert m.core_call('s3x_preclose')==1
                        assert len(m.freed_caches)==count
                        m.l(w.STATE+36,0);m.core_call('s3x_close_failed')
                        assert m.rl(SESSION)==3 and m.rl(SESSION+8)==0
                        assert m.core_call('s3x_preclose')==1
                        m.close_owned()
                        assert m.core_call('s3x_postclose')==1
                        m.empty()
                        assert m.rl(SESSION)==0 and m.rl(prior.GFX_RECEIPT)==0
                        n+=4
            for addr,val in ((R0+32,0),(leased.DBLIST,1)):
                m=fresh();m.l(addr,val);saved=m.snapshot()
                assert m.core_call('s3x_preclose')==-211
                assert m.snapshot()==saved and not m.freed_caches and len(m.live)==7
                n+=1
    return n

def qualify_legacy_hooks(image,info):
    def patch(m,base):
        relay_core(m,image,info,base,[info['checked_site']],[info['checked_offset']])
        m.code_tail=m.read(base+m.labels['s3x_select'],len(unpack_ap20(image)[1][142])-m.labels['s3x_select'])
    l,c=old_tests.Lifetime,old_tests.Cursor
    class Lifetime(l):
        def __init__(self,image,info,base,relay):
            super().__init__(image,info,base,relay);patch(self,base)
    class Cursor(c):
        def __init__(self,image,info,base,relay):
            super().__init__(image,info,base,relay);patch(self,base)
    old_tests.Lifetime,old_tests.Cursor=Lifetime,Cursor
    try:
        for base,relay in ((0x100000,False),(0x180000,True)):
            old_tests.qualify_lifetime(image,info,base,relay)
    finally:old_tests.Lifetime,old_tests.Cursor=l,c

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('vasm','historical-alpha10','exact-alpha14','source-root','cache'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    image,info=close.link_close(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,a.cache)
    with prior.v14_addresses():
        n=qualify_close(image,info)
        print('M19_CLOSE_HOOK_TARGETED_PASS',n,flush=True)
        n2=logic.qualify(lambda width,relay,**kw:Geometry(width,relay,image=image,info=info,**kw))
        n3=checked.qualify(lambda width,relay,**kw:checked.Machine(width,relay,image=image,info=info,**kw))
        n4=framed.qualify(lambda width,relay,**kw:framed.Machine(width,relay,image=image,info=info,**kw))
        n5=leased.qualify(lambda width,relay,**kw:leased.Machine(width,relay,image=image,info=info,**kw))
        n6=prior.qualify(lambda width,relay,**kw:prior.Machine(width,relay,image=image,info=info,**kw))
    qualify_legacy_hooks(image,info)
    for base in (0x10000,0x18000):old_tests.qualify_planner(image,info,base)
    old_tests.qualify_backend(image,info)
    print('M19_CLOSE_LINK_PASS',n,'LOGICAL_REGRESSION',n2,'CHECKED',n3,'FRAME',n4,
          'LEASE',n5,'OWNER',n6,info['sha256'],info['unit142_free'],
          info['lifecycle_free'],info['geometry_free'],flush=True)

if __name__=='__main__':main()
