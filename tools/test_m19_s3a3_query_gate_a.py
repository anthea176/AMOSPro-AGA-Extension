#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual remapped public getter tokens and typed registry borrow."""
import argparse
from pathlib import Path
from struct import pack,unpack_from
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens
import m19_s3a3_query_source as source
import test_m19_s3a3_retired_close_gate_a as retired
import test_m19_s3a3_public_mode_gate_a as public

close,prior,logic=public.close,public.prior,public.logic
ROOT,R0,R1=logic.ROOT,logic.R0,logic.R1
f,w,D,A=logic.f,logic.w,logic.D,logic.A
CORE=prior.CORE_BASE
SPR=0x500000
NAME=b'AMOSPro.AGA.AGSP.S1.root.v1\0'
ANCHOR=ROOT-56

class Query(public.Low):
    def __init__(self,width,relay,*,image,info,**kw):
        super().__init__(width,relay,image=image,info=info,**kw)
        self.query_mode=False
        tok,parts,_=unpack_ap20(image)
        sg=info['sprite_group']
        self.u.mem_map(SPR,0x10000)
        self.u.mem_write(SPR,parts[sg])
        self.sprite_bytes=parts[sg]
        self.getters={}
        for row in walk_tokens(tok):
            if row['name'] not in source.NAMES:continue
            stub=parts[row['function']]
            assert stub[:2]==RBSR and unpack_from('>H',stub,2)[0]==sg
            self.getters[row['name']]=SPR+len(DISPATCH_V2)+unpack_from('>H',stub,4)[0]
        assert set(self.getters)==set(source.NAMES)
        self.state=CORE+self.labels['L_UNIT142_001C2']
        self.cell=CORE+self.labels['p2f_root']
        self.sem_calls=[]
        self.busy=False
        for offset in (294,594,576,570):
            addr=prior.EX-offset
            self.u.mem_write(addr,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)

    def start_queries(self):
        self.u.mem_write(self.state,bytes(self.u.mem_read(w.STATE,40)))
        self.l(prior.AMOS+456,self.state)
        self.l(ROOT+8,self.state)
        self.l(ROOT+16,0)
        self.l(ANCHOR+40,0)
        self.w(ANCHOR+14,0);self.w(ANCHOR+44,65535)
        self.b(ANCHOR+8,15)
        self.l(ANCHOR+10,ANCHOR+76)
        self.u.mem_write(ANCHOR+76,NAME)
        self.regions[0]=(CORE,bytes(self.u.mem_read(CORE,len(self.regions[0][1]))))

    def call(self,u,address,size,user):
        if getattr(self,'query_mode',False):
            a0,a1=u.reg_read(A[0]),u.reg_read(A[1])
            if address==prior.TYPE:
                if CORE<=a1<CORE+len(self.regions[0][1]) or SPR<=a1<SPR+len(self.sprite_bytes):
                    self.clobber(u,5);return
            if address==prior.EX-294:
                assert a1==0
                self.clobber(u,prior.TASK);return
            if address==prior.EX-594:
                assert self.depth==1 and bytes(u.mem_read(a1,len(NAME)))==NAME
                self.clobber(u,ANCHOR);return
            if address==prior.EX-576:
                assert a0==ANCHOR and self.depth==1 and self.rl(ANCHOR+40)==0
                if self.busy:
                    self.clobber(u,0);return
                self.l(ANCHOR+40,prior.TASK)
                self.w(ANCHOR+14,1);self.w(ANCHOR+44,0)
                self.sem_calls.append('enter')
                self.clobber(u,1);return
            if address==prior.EX-570:
                assert a0==ANCHOR and self.depth==1 and self.rl(ROOT+16)==0
                assert self.rl(ANCHOR+40)==prior.TASK
                self.l(ANCHOR+40,0)
                self.w(ANCHOR+14,0);self.w(ANCHOR+44,65535)
                self.sem_calls.append('leave')
                self.clobber(u,0);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'query_mode',False):
            if address==ROOT+16 and size==4:
                assert self.depth==1
                return
        return super().write(u,access,address,size,value,user)

    def getter(self,name,ident):
        u=self.u
        self.query_mode=True
        self.sem_calls=[];self.depth=0;self.locked=False
        self.l(f.STACK,f.STOP)
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,f.STACK)
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        u.reg_write(A[5],prior.AMOS);u.reg_write(D[3],ident&0xffffffff)
        keep={reg:u.reg_read(reg) for reg in D+A if reg not in (D[2],D[3])}
        try:
            u.emu_start(self.getters[name],f.STOP,count=1000000)
            assert u.reg_read(UC_M68K_REG_PC)==f.STOP
            assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
            assert all(u.reg_read(reg)==v for reg,v in keep.items())
            assert u.reg_read(D[2])==0 and not self.depth and not self.disabled
            assert not self.rl(ROOT+16) and not self.rl(ANCHOR+40)
            assert bytes(u.mem_read(SPR,len(self.sprite_bytes)))==self.sprite_bytes
            v=u.reg_read(D[3]);return v if v<0x80000000 else v-0x100000000
        finally:
            self.query_mode=False


def qualify(image,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for layout in ((),((2,2),(4,2),(6,2)),tuple((i,2) for i in range(2,8))):
                    m=Query(width,relay,image=image,info=info,layout=layout)
                    p=m.cache(0,2);q=m.cache(1,2)
                    assert m.low(0,10,cache=p,x=-2,y=80,channel=1)==1
                    assert m.low(0,11,cache=q,x=90,y=100,channel=0)==1
                    m.start_queries()
                    for ident,rec in ((10,R1),(11,R0),*((ch,ROOT+52+228*(ch-2)) for ch,_ in layout)):
                        expected=(m.rl(rec+188),m.rl(rec+192),m.rl(rec+104),m.rl(rec+20)//2)
                        for name,value in zip(source.NAMES,expected):
                            value=value if value<0x80000000 else value-0x100000000
                            before=m.snapshot()
                            assert m.getter(name,ident)==value,(width,relay,name,ident,value)
                            assert m.sem_calls==['enter','leave'] and m.snapshot()==before
                            n+=1
                    for ident in (0,64,65,-1):
                        for name in source.NAMES:
                            before=m.snapshot();assert m.getter(name,ident)==-32769
                            assert m.snapshot()==before;n+=1
                    m.busy=True
                    assert m.getter(source.NAMES[0],10)==-32769
                    m.busy=False
                    stamp=CORE+info['query_stamp_offset']
                    m.l(stamp,0)
                    assert m.getter(source.NAMES[0],10)==-32769
                    m.l(stamp,0x53335131)
                    m.l(R0+32,0)
                    assert m.getter(source.NAMES[0],10)==-32769
                    n+=3
    print('M19_TYPED_PUBLIC_QUERY_CPU_PASS',n,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('vasm','historical-alpha10','exact-alpha14','source-root','cache'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    image,meta,view,info=source.build(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,a.cache)
    assert bool(meta.get('raster_retry'))==bool(info.get('raster_retry'))
    late_attempts=3 if meta.get('raster_retry') else 1
    qualify(view,info)
    retired.qualify(view,info)
    public.qualify_mode(image,meta,view,info)
    public.qualify_low(view,info)
    with prior.v14_addresses():
        n=close.qualify_close(view,info)
        n2=logic.qualify(lambda width,relay,**kw:close.Geometry(width,relay,image=view,info=info,**kw),late_attempts=late_attempts)
        n3=close.checked.qualify(lambda width,relay,**kw:close.checked.Machine(width,relay,image=view,info=info,**kw),late_attempts=late_attempts)
        n4=close.framed.qualify(lambda width,relay,**kw:close.framed.Machine(width,relay,image=view,info=info,**kw),late_attempts=late_attempts)
        n5=close.leased.qualify(lambda width,relay,**kw:close.leased.Machine(width,relay,image=view,info=info,**kw))
        n6=prior.qualify(lambda width,relay,**kw:prior.Machine(width,relay,image=view,info=info,**kw))
    close.qualify_legacy_hooks(view,info)
    for base in (0x10000,0x18000):public.old_tests.qualify_planner(view,info,base)
    public.old_tests.qualify_backend(view,info,late_attempts=late_attempts)
    print('M19_TYPED_PUBLIC_QUERY_LINK_PASS',n,n2,n3,n4,n5,n6,meta['sha256'],flush=True)

if __name__=='__main__':main()
