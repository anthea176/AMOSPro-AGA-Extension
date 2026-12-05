#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual public selector/Open source tail and lower command adapter.

The real candidate token table and remapped AP20 markers are audited.
The CPU model maps the same native bytes in the original group order
for reuse of the previously qualified direct/remote lifecycle harness.
No native Intuition, AMOS Runtime/Compiler, or physical DMA claim.
"""
import argparse
from pathlib import Path
from struct import pack,unpack_from
from unicorn.m68k_const import *
from compiler_relocation import unpack_ap20,RBSR,GETP
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens
import m19_s3a3_public_mode_source as public
import test_m19_s3a3_close_link_gate_a as close
import test_m19_s3a3_slot0_link_gate_a as old_tests
import test_m19_s3a3_lifetime_gate_a as lifetime
import test_m19_s3a3_cursor_link_gate_a as cursor

logic,prior=close.logic,close.prior
f,w,D,A=logic.f,logic.w,logic.D,logic.A
ROOT,R0,R1=logic.ROOT,logic.R0,logic.R1
REQUEST,WORK=logic.REQUEST,logic.WORK

def function_offset(image,name,group):
    tok,parts,_=unpack_ap20(image)
    row=next(r for r in walk_tokens(tok) if r['name']==name)
    entry=row['function'];stub=parts[entry]
    assert stub[:2]==RBSR and unpack_from('>H',stub,2)[0]==group
    assert parts[entry-1]==GETP
    return len(DISPATCH_V2)+unpack_from('>H',stub,4)[0]

def qualify_mode(image,meta,view,info):
    select=function_offset(image,public.TOKEN,meta['core_group'])
    opened=function_offset(image,'aga screen open',meta['core_group'])
    assert select==info['public_select_offset']+len(DISPATCH_V2)
    assert opened==info['public_open_offset']+len(DISPATCH_V2)
    original=(lifetime.SIZE,lifetime.TAG)
    lifetime.SIZE,lifetime.TAG=2132,0x000e0854
    try:
        n=0
        for base,relay in ((0x100000,False),(0x180000,True)):
            def fresh():
                m=old_tests.Cursor(view,info,base,relay)
                close.relay_core(m,view,info,base,[info['checked_site']],[info['checked_offset']])
                m.entry['select']=base+select
                m.entry['public_open']=base+opened
                m.code_tail=m.read(base+m.labels['s3x_select'],
                                  len(unpack_ap20(view)[1][142])-m.labels['s3x_select'])
                return m
            m=fresh()
            for value in (2,-1,255):
                assert m.invoke('select',value)==0;m.clean();n+=1
            for _ in range(8):
                assert m.invoke('select',1)==1;m.requested()
                assert m.invoke('select',1)==1;m.requested()
                assert m.invoke('public_open')==1;m.created();m.pointer(1,True)
                assert m.invoke('select',1)==1;m.pointer(1,True)
                assert m.cursor(1,True)==0
                assert m.invoke('select',0)==1;m.pointer(0,False)
                assert m.invoke('select',1)==1;m.pointer(1,True)
                m.invoke('close');m.clean()
                assert m.invoke('public_open')==1
                assert m.session()==(0,0,0,0)
                assert not m.named
                m.invoke('end');m.clean();n+=8
            for failure in ('fail_screen','fail_window','fail_intui','fail_gfx'):
                m=fresh();assert m.invoke('select',1)==1
                setattr(m,failure,True)
                assert m.invoke('public_open')==0;m.clean();n+=1
            m=fresh();assert m.invoke('select',1)==1
            m.fail_cursor_alloc=True
            assert m.invoke('public_open')==-211;m.created();m.pointer(0,False,False)
            m.fail_cursor_alloc=False
            m.invoke('close');m.clean();n+=1
        print('M19_PUBLIC_MODE_CPU_PASS',n,flush=True)
    finally:
        lifetime.SIZE,lifetime.TAG=original

class Low(close.Machine):
    def __init__(self,width,relay,*,image,info,**kw):
        super().__init__(width,relay,image=image,info=info,**kw)
        self.low_entry=self.regions[1][0]+len(DISPATCH_V2)+info['public_low_offset']
        self.low_mode=False

    def write(self,u,access,address,size,value,user):
        if getattr(self,'low_mode',False) and address in (R0+220,R0+224,R1+220,R1+224):
            if not self.depth:
                # A local Limit changes only desired geometry, never
                # the currently published DMA body.
                assert not self.disabled and size==4
                return
        return super().write(u,access,address,size,value,user)

    def call(self,u,address,size,user):
        if getattr(self,'low_mode',False) and address==prior.EX-690:
            p=u.reg_read(A[1])
            assert p in self.extra and not self.depth and not self.disabled
            assert self.rl(R0+172)!=p and self.rl(R1+172)!=p
            assert p not in self.freed_caches and self.rl(p)==0x53324643
            self.freed_caches.append(p);del self.extra[p]
            self.clobber(u,0);return
        return super().call(u,address,size,user)

    def low(self,op,ident,*,bank=29,cache=0,x=0,y=0,flip=0,lr=0,tb=0,channel=0,
            beams=(0,1),proof=1):
        v=(ident,bank,cache,x,y,flip,lr,tb,channel,WORK,0)
        self.u.mem_write(REQUEST,pack('>11I',*(k&0xffffffff for k in v)))
        before=bytes(self.u.mem_read(REQUEST,44))
        self.low_mode=True;self.logical_mode=True
        self.lease_mode=True;self.waits=0
        self.retiring=op in (1,3)
        old=self.frame_entry;self.frame_entry=self.low_entry
        try:
            rc=self.frame(op,proof=proof,ptr=REQUEST,beams=beams)
            assert bytes(self.u.mem_read(REQUEST,44))==before
            return rc
        finally:
            self.frame_entry=old;self.low_mode=False;self.logical_mode=False
            self.lease_mode=False;self.retiring=False

def qualify_low(image,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for layout in ((),((2,2),(4,2),(6,2)),tuple((i,2) for i in range(2,8))):
                    m=Low(width,relay,image=image,info=info,layout=layout)
                    upper=m.upper_snapshot()
                    p=m.cache(0,2);q=m.cache(1,2);t=m.cache(2,2)
                    assert m.low(0,10,cache=p,x=70,y=80,channel=1)==1
                    assert m.rl(R1+96)==10 and m.rl(R1+172)==p
                    assert m.low(0,11,cache=q,x=90,y=100,channel=0)==1
                    assert m.rl(R0+96)==11 and m.rl(R0+172)==q
                    assert m.low(5,11)==1 and m.low(5,64)==0
                    if layout:
                        assert m.low(5,2)==2 and m.low(3,29)==2
                    before=m.records(),m.bodies()
                    assert m.low(0,11,cache=q,x=30,y=40,channel=1)==0
                    assert (m.records(),m.bodies())==before
                    assert m.low(4,11,lr=0x80000064,tb=0x00000064)==1
                    assert m.rl(R0+220)==0x80000064
                    assert m.low(4,11,lr=0x00000064,tb=0x00000064)==0
                    assert m.low(2,11,flip=3)==1 and m.rl(R0+196)==3
                    assert m.low(0,11,cache=t,x=71,y=82,channel=0)==1
                    assert m.rl(R0+172)==t and m.rl(R0+196)==3
                    assert m.freed_caches==[q]
                    assert m.low(1,10)==1 and m.rl(R1+96)==0
                    assert m.freed_caches==[q,p]
                    assert m.low(1,10)==1
                    assert m.low(1,11)==1 and m.rl(close.PAIR)==10
                    assert m.freed_caches==[q,p,t] and m.rl(ROOT)==len(layout)
                    assert m.upper_snapshot()==upper
                    m.close_owned();assert m.service(2)==1;m.empty()
                    n+=14
                m=Low(width,relay,image=image,info=info,layout=())
                p=m.cache(0,4)
                assert m.low(0,10,cache=p,x=20,y=30,channel=0)==1
                assert m.rl(R0+16)==4
                assert m.low(3,29)==1 and m.rl(close.PAIR)==10
                assert m.freed_caches==[p]
                m.close_owned();assert m.service(2)==1;m.empty()
                n+=3
    print('M19_PUBLIC_LOW_ADAPTER_CPU_PASS',n,flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('vasm','historical-alpha10','exact-alpha14','source-root','cache'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    parent,pmeta,(image,meta,view,info)=public.build(a.vasm,a.historical_alpha10,
        a.exact_alpha14,a.source_root,a.cache)
    assert not meta['installable'] and not meta['public_sprite_dispatch']
    qualify_mode(image,meta,view,info)
    qualify_low(view,info)
    # Re-run the exact historical close and all other native regressions
    # on the appended-source view, whose old token routes remain intact.
    with prior.v14_addresses():
        n=close.qualify_close(view,info)
        n2=logic.qualify(lambda width,relay,**kw:close.Geometry(width,relay,image=view,info=info,**kw))
        n3=close.checked.qualify(lambda width,relay,**kw:close.checked.Machine(width,relay,image=view,info=info,**kw))
        n4=close.framed.qualify(lambda width,relay,**kw:close.framed.Machine(width,relay,image=view,info=info,**kw))
        n5=close.leased.qualify(lambda width,relay,**kw:close.leased.Machine(width,relay,image=view,info=info,**kw))
        n6=prior.qualify(lambda width,relay,**kw:prior.Machine(width,relay,image=view,info=info,**kw))
    close.qualify_legacy_hooks(view,info)
    for base in (0x10000,0x18000):old_tests.qualify_planner(view,info,base)
    old_tests.qualify_backend(view,info)
    print('M19_PUBLIC_MODE_LOW_LINK_PASS',n,n2,n3,n4,n5,n6,meta['sha256'],flush=True)

if __name__=='__main__':main()
