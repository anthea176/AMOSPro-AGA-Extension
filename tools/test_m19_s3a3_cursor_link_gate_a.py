#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3b.2 execute exact linked cursor and lifecycle, with modeled OS.

Exercise both direct and remote relay placements. Reuse I3b.1 test
fixtures and run the complete earlier unarmed session regression too.
No real Intuition, DMA, AMOS Runtime or Compiler claim.
"""
import argparse
import json
from pathlib import Path
from struct import pack, unpack_from
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
import test_m19_s3a3_lifetime_gate_a as prior
from m19_s3a3_lifetime_source import link_candidate
import m19_s3a3_cursor_source as cursor
from compiler_relocation import unpack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens

D,A=prior.D,prior.A
EXEC,INTUI,WINDOW=prior.EXEC,prior.INTUI,prior.WINDOW
ROOT,SESSION,CHIP=prior.ROOT,prior.SESSION,0x53000
RECEIPT=SESSION+16
GEOMETRY=0x10100000


class Machine(prior.Machine):
    def __init__(self,image,info,base,relay):
        super().__init__(image,info,base,relay)
        tok,parts,_=unpack_ap20(image)
        core=parts[142]
        adjacent=base+len(core)
        for site,offset,disp in zip(info['cursor_sites'],info['cursor_offsets'],info['cursor_pc16']):
            assert core[site:site+8]==RBSR+pack('>HH',143,offset)+b'\x4e\x75'
            assert disp==adjacent-(base+site+2)
            self.u.mem_write(base+site,pack('>Hh',0x6100,disp))
        self.code_tail=self.read(base+self.labels['s3x_select'],len(core)-self.labels['s3x_select'])
        self.cache=base+self.labels['L_UNIT142_0666C']
        self.entry['cursor_private']=base+self.labels['s3x_cursor_mode']
        row=next(x for x in walk_tokens(tok) if x['name']=='aga mouse cursor')
        stub=parts[row['function']]
        assert stub.startswith(RBSR) and unpack_from('>H',stub,2)[0]==142
        self.entry['cursor_public']=base+len(DISPATCH_V2)+unpack_from('>H',stub,4)[0]
        assert self.entry['cursor_public']==base+self.labels['ENTRY_UNIT142_0652C']
        self.chip_live=False
        self.fail_cursor_alloc=self.fail_set=self.fail_clear=False
        for address in (EXEC-198,EXEC-210,INTUI-270,INTUI-60):
            self.u.mem_write(address,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.os,begin=address,end=address)
        self.u.ctl_remove_cache(base,base+len(core))

    def os(self,u,address,size,user):
        d0,d1,d2,d3=(u.reg_read(r) for r in D[:4])
        a0,a1=u.reg_read(A[0]),u.reg_read(A[1])
        if address==EXEC-198:
            assert self.depth==0 and self.window_live and not self.chip_live
            assert d0==72 and d1==0x10002 and self.get(self.cache)==0
            self.events.append(('cursor_alloc',))
            if not self.fail_cursor_alloc:
                self.chip_live=True
                self.u.mem_write(CHIP-16,prior.GUARD+bytes(72)+prior.GUARD)
            self.volatile(CHIP if self.chip_live else 0)
        elif address==EXEC-210:
            assert self.depth==0 and self.chip_live and not self.window_live
            assert a1==CHIP and d0==72 and self.get(self.cache)==CHIP
            assert self.read(CHIP-16,16)==self.read(CHIP+72,16)==prior.GUARD
            self.chip_live=False
            self.events.append(('cursor_free',))
            self.volatile(0)
        elif address==INTUI-270:
            assert self.depth==0 and self.window_live and self.chip_live
            assert (a0,a1)==(WINDOW,CHIP) and (d0,d1,d2,d3)==(16,16,0,0)
            assert self.get(self.cache)==CHIP and self.get(self.cache+4)==WINDOW
            assert self.read(CHIP,72)==bytes(72)
            self.events.append(('cursor_set',))
            if not self.fail_set:
                self.w32(WINDOW+74,CHIP);self.w32(WINDOW+78,GEOMETRY)
            self.volatile(0)
        elif address==INTUI-60:
            assert self.depth==0 and self.window_live and a0==WINDOW
            self.events.append(('cursor_clear',))
            if not self.fail_clear:
                self.w32(WINDOW+74,0);self.w32(WINDOW+78,0)
            self.volatile(0)
        else:
            super().os(u,address,size,user)
            if address==INTUI-204 and self.window_live:
                self.w32(WINDOW+74,0);self.w32(WINDOW+78,0)
            if address==INTUI-72:
                assert not self.get(WINDOW+74) and not self.get(WINDOW+78)

    def cursor(self,mode,public=False):
        old=self.entry['select']
        self.entry['select']=self.entry['cursor_public' if public else 'cursor_private']
        try:
            return self.invoke('select',mode)
        finally:
            self.entry['select']=old

    def pointer(self,receipt,hidden,cached=True):
        assert self.get(RECEIPT)==receipt
        assert self.get(WINDOW+74)==(CHIP if hidden else 0)
        assert self.get(WINDOW+78)==(GEOMETRY if hidden else 0)
        assert self.get(self.cache)==(CHIP if cached else 0)
        assert self.get(self.cache+4)==(WINDOW if cached else 0)
        assert self.chip_live==cached

    def clean(self):
        self.empty()
        self.pointer(0,False,False)


def qualify(image,info,base,relay):
    def fresh():return Machine(image,info,base,relay)
    def opened():
        m=fresh()
        assert m.invoke('select',1)==1
        assert m.invoke('public_open')==1
        m.created();m.pointer(0,False,False)
        return m
    m=fresh()
    assert m.cursor(1)==0 and m.cursor(1,True)==0
    m.clean()
    # Ordinary cursor, no exclusive request, exact original cache/cleanup.
    for _ in range(12):
        assert m.invoke('public_open')==1
        assert m.cursor(0,True)==1;m.pointer(0,True)
        assert m.cursor(1,True)==1;m.pointer(0,False)
        m.invoke('close');m.clean()
    m=fresh()
    for _ in range(12):
        assert m.invoke('select',1)==1
        assert m.cursor(0,True)==0 and m.cursor(1)==0
        assert m.invoke('public_open')==1
        assert m.cursor(1)==1;m.pointer(1,True)
        before=list(m.events)
        assert m.cursor(1)==1 and m.cursor(0,True)==1
        assert m.cursor(1,True)==0
        assert m.events==before;m.pointer(1,True)
        assert m.cursor(0)==1;m.pointer(0,False)
        assert m.cursor(1)==1;m.pointer(1,True)
        m.invoke('end');m.clean()
    assert m.events.count(('cursor_alloc',))==12
    assert m.events.count(('cursor_free',))==12
    for which in ('close','end'):
        m=opened()
        assert m.cursor(0,True)==1;m.pointer(0,True)
        before=list(m.events)
        assert m.cursor(1)==1;m.pointer(2,True)
        assert m.cursor(0)==1;m.pointer(0,True)
        assert m.events==before
        assert m.cursor(1)==1;m.pointer(2,True)
        m.invoke(which);m.clean()

        m=opened();assert m.cursor(1)==1
        m.fail_close=True
        m.invoke(which)
        assert m.session()==(3,prior.SCREEN,0,INTUI)
        m.pointer(0,False,False)
        assert m.events.count(('cursor_free',))==1
        m.fail_close=False;m.invoke(which);m.clean()
        assert m.events.count(('cursor_free',))==1

        m=opened();assert m.cursor(1)==1
        m.fail_clear=True
        m.invoke(which)
        m.created();m.pointer(3,True)
        assert not any(e[0]=='window_close' for e in m.events)
        assert m.cursor(1,True)==0 and m.cursor(0,True)==0
        m.fail_clear=False;m.invoke(which);m.clean()
        assert m.events.count(('cursor_free',))==1

    m=opened();m.fail_cursor_alloc=True
    assert m.cursor(1)==0;m.pointer(0,False,False)
    m.fail_cursor_alloc=False;assert m.cursor(1)==1
    m.invoke('close');m.clean()
    m=opened();m.fail_set=True
    assert m.cursor(1)==-211;m.pointer(3,False)
    assert m.cursor(1,True)==0
    m.fail_set=False
    assert m.cursor(0)==1;m.pointer(0,False)
    m.invoke('close');m.clean()

    m=opened();assert m.cursor(1)==1
    before=list(m.events)
    for mode in (-1,2,3):
        assert m.cursor(mode)==0 and m.cursor(mode,True)==0
    m.task=prior.TASK+4
    assert m.cursor(0)==0 and m.cursor(1,True)==0
    m.task=prior.TASK
    m.fail_lock=True
    assert m.cursor(0)==0 and m.cursor(1,True)==0
    m.fail_lock=False
    m.w32(m.cell,0)               # lost-link fixture, never dereference it
    assert m.cursor(1,True)==0 and m.cursor(0)==0
    m.w32(m.cell,ROOT)
    m.w32(SESSION+20,1)           # dirty overlay receipt: no cursor restore
    assert m.cursor(0)==0 and m.cursor(1,True)==0
    m.invoke('close')
    assert m.events==before;m.pointer(1,True)
    m.w32(SESSION+20,0)
    m.invoke('close');m.clean()
    print('I3B2_CURSOR_LINK_CPU_PASS',hex(base),'relay' if relay else 'direct',
          '12 classic + 12 armed cycles; OOM, pending, owner, no-local-link and close-retry cases',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical-alpha10',required=True,type=Path)
    p.add_argument('--exact-alpha14',required=True,type=Path)
    p.add_argument('--source-root',required=True,type=Path)
    a=p.parse_args()
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,cursor)
    image,info=link_candidate(*args)
    assert (image,info)==link_candidate(*args)
    assert info['stage']=='I3b.2' and not info['installable']
    for base,relay in ((0x100000,False),(0x180000,True)):
        prior.qualify(image,info,base,relay)
        qualify(image,info,base,relay)
    print('I3B2_CURSOR_LINK_PASS',json.dumps(info,sort_keys=True),flush=True)


if __name__=='__main__':main()
