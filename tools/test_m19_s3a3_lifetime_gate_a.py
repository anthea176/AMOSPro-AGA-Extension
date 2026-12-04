#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Execute actual source-linked UNIT142 and Lifecycle I3b.1.

Exec, Intuition and graphics are modeled, not a native AMOS/DMA test.
Direct and relay placements exercise the existing AP20 dispatch ABI.
"""
import argparse
import json
from pathlib import Path
from struct import pack, unpack_from
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import *
from m19_s3a3_lifetime_source import link_candidate
from compiler_relocation import unpack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
EXEC,INTUI,GFX=0x20000,0x30000,0x40000
SCREEN,WINDOW,PORT=0x50000,0x51000,0x52000
AMOS,TASK,PARAM=0x60000,0x61000,0x65000
ANCHOR,ROOT=0x70000,0x70000+56
SIZE,TAG=1904,0x000d0770
SESSION=ROOT+1656
GFX_RECEIPT=ROOT+1840
STACK,STOP,FAR=0x780000,0x790000,0x42000000
NAME=b'AMOSPro.AGA.AGSP.S1.root.v1\0'
GUARD=b'\x9d'*16
ARGS=(320,256,256,0x21000)


class Machine:
    def __init__(self,image,info,base,relay):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x800000)
        tok,parts,_=unpack_ap20(image)
        core,life=parts[142],parts[143]
        self.base=base
        self.labels=info['session_labels']
        self.state=base+self.labels['L_UNIT142_001C2']
        self.cell=base+self.labels['p2f_root']
        self.u.mem_write(base,core)
        adjacent=base+len(core)
        self.life_start=FAR if relay else adjacent
        if relay:
            self.u.mem_map(FAR,0x10000)
            self.u.mem_write(adjacent,pack('>HI',0x4ef9,FAR))
        self.u.mem_write(self.life_start,life)
        sites=info['lifecycle_sites']+[info['session_site']]
        offsets=info['lifecycle_offsets'] if isinstance(info['lifecycle_offsets'],list) else list(info['lifecycle_offsets'])
        offsets=offsets+[info['session_offset']]
        for site,offset in zip(sites,offsets):
            assert core[site:site+8]==RBSR+pack('>HH',143,offset)+b'\x4e\x75'
            self.u.mem_write(base+site,pack('>Hh',0x6100,adjacent-(base+site+2)))
        self.code_tail=bytes(self.u.mem_read(base+self.labels['s3x_select'],
                         len(core)-self.labels['s3x_select']))
        self.life=life
        self.entry={'select':base+self.labels['s3x_select'],
                    'open':base+self.labels['ENTRY_LEGACY_SCREEN_OPEN_00000'],
                    'close':base+self.labels['ENTRY_LEGACY_CLOSE_TARGET_00004'],
                    'end':base+self.labels['ENTRY_LEGACY_CLOSE_CORE_00000']}
        rows=list(walk_tokens(tok))
        assert not any(x['name']=='aga sprite exclusive' for x in rows)
        # Existing public Open wrapper is also used, not just its inner entry.
        row=next(x for x in rows if x['name']=='aga screen open')
        stub=parts[row['function']]
        assert stub.startswith(RBSR) and unpack_from('>H',stub,2)[0]==142
        self.entry['public_open']=base+len(DISPATCH_V2)+unpack_from('>H',stub,4)[0]
        self.named=0
        self.allocated=False
        self.depth=0
        self.events=[]
        self.libs=set()
        self.screen_live=self.window_live=False
        self.fail_alloc=self.fail_lock=self.fail_screen=self.fail_window=False
        self.fail_intui=self.fail_gfx=self.bad_window=self.fail_close=False
        self.aga=True
        self.task=TASK
        self.w32(4,EXEC)
        self.w32(AMOS+456,self.state)
        self.u.mem_write(self.state,bytes(40))
        self.u.mem_write(EXEC+297,b'\x02')
        self.w16(EXEC+16,702);self.w16(EXEC+20,40)
        self.w16(INTUI+16,780);self.w16(INTUI+18,100);self.w16(INTUI+20,40)
        self.u.mem_write(GFX+236,b'\x0c')
        self.w16(GFX+16,900);self.w16(GFX+18,504);self.w16(GFX+20,40)
        self.w32(WINDOW+46,SCREEN);self.w32(WINDOW+86,PORT)
        for lib,offsets in ((EXEC,(132,138,294,372,378,414,534,552,570,576,594,600,606,684,690)),
                            (INTUI,(66,72,204,612)),(GFX,(228,270))):
            for off in offsets:
                addr=lib-off
                self.u.mem_write(addr,b'\x4e\x75')
                self.u.hook_add(UC_HOOK_CODE,self.os,begin=addr,end=addr)

    def w32(self,a,v): self.u.mem_write(a,pack('>I',v&0xffffffff))
    def w16(self,a,v): self.u.mem_write(a,pack('>H',v&0xffff))
    def get(self,a): return unpack_from('>I',self.u.mem_read(a,4))[0]
    def word(self,a): return unpack_from('>H',self.u.mem_read(a,2))[0]
    def read(self,a,n): return bytes(self.u.mem_read(a,n))
    def session(self): return unpack_from('>4I',self.read(SESSION,16))
    def state40(self): return self.read(self.state,40)
    def volatile(self,value):
        self.u.reg_write(D[0],value&0xffffffff)
        self.u.reg_write(D[1],0xdead1001)
        self.u.reg_write(A[0],0xdead2000)
        self.u.reg_write(A[1],0xdead3000)

    def os(self,u,address,size,user):
        d0,d1=u.reg_read(D[0]),u.reg_read(D[1])
        a0,a1=u.reg_read(A[0]),u.reg_read(A[1])
        rc=0
        if address==EXEC-132:
            assert self.depth==0
            self.depth=1
        elif address==EXEC-138:
            assert self.depth==1
            self.depth=0
        elif address==EXEC-294:
            assert a1==0
            rc=self.task
        elif address==EXEC-534:
            rc=int(self.allocated and ANCHOR<=a1<ANCHOR+SIZE)
        elif address==EXEC-594:
            assert self.depth==1 and self.read(a1,len(NAME))==NAME
            rc=self.named
        elif address==EXEC-684:
            assert self.depth==0 and d0==SIZE and d1==0x10001 and not self.allocated
            if not self.fail_alloc:
                self.u.mem_write(ANCHOR-16,GUARD+bytes(SIZE)+GUARD)
                self.allocated=True
                rc=ANCHOR
        elif address==EXEC-600:
            assert self.depth==1 and a1==ANCHOR and not self.named
            assert self.get(a1+52)==TAG and self.read(self.get(a1+10),len(NAME))==NAME
            self.named=a1
            self.u.mem_write(a1+8,b'\x0f')
            self.w16(a1+14,0);self.w16(a1+44,65535)
        elif address==EXEC-576:
            assert self.depth==1 and a0==self.named and not self.get(a0+40)
            if not self.fail_lock:
                self.w32(a0+40,self.task);self.w16(a0+14,1);self.w16(a0+44,0)
                rc=1
        elif address==EXEC-606:
            assert self.depth==1 and a1==self.named and self.get(a1+40)==self.task
            assert self.read(ROOT,16)==bytes(16) and self.get(ROOT+48)==0
            assert self.read(ROOT+52,SIZE-108)==bytes(SIZE-108)
            self.named=0
        elif address==EXEC-570:
            assert self.depth==1 and a0==ANCHOR and self.get(a0+40)==self.task
            assert not self.get(a0+72)
            self.w32(a0+40,0);self.w16(a0+14,0);self.w16(a0+44,65535)
        elif address==EXEC-690:
            assert self.depth==0 and a1==ANCHOR and not self.named and self.allocated
            self.allocated=False
        elif address==EXEC-552:
            assert self.depth==0 and d0==39
            if self.read(a1,18)==b'intuition.library\0':
                rc=0 if self.fail_intui else INTUI
            else:
                assert self.read(a1,17)==b'graphics.library\0'
                rc=0 if self.fail_gfx else GFX
            if rc:
                assert rc not in self.libs
                self.libs.add(rc)
            self.events.append(('open_lib',rc))
        elif address==EXEC-414:
            assert a1 in self.libs and self.depth==0 and not self.screen_live
            self.libs.remove(a1)
            self.events.append(('close_lib',a1))
        elif address==INTUI-612:
            assert self.depth==0 and not self.screen_live and a0==0
            assert self.libs=={INTUI,GFX}
            tags={}
            for i in range(12):
                tag,value=unpack_from('>II',self.read(a1+i*8,8))
                if not tag:
                    break
                assert tag not in tags
                tags[tag]=value
            else: raise AssertionError('missing TAG_DONE')
            assert tags[0x80000023]==320 and tags[0x80000024]==256 and tags[0x80000025]==8
            assert tags[0x80000032]==0x21000 and tags[0x8000003b]==1
            if self.get(self.cell):
                assert self.session()==(0,0,0,0)
                assert tags[0x80000039]==0 and tags[0x8000003e]==0 and tags[0x8000003f]==1
                self.events.append(('screen_exclusive',))
            else:
                assert tags[0x80000039]==1 and 0x8000003f not in tags
                self.events.append(('screen_classic',))
            if not self.fail_screen:
                self.screen_live=True
                rc=SCREEN
        elif address==INTUI-204:
            assert self.depth==0 and self.screen_live and not self.window_live
            assert self.word(a0+4)==320 and self.word(a0+6)==256
            assert self.get(a0+10)==0xc0408 and self.get(a0+14)==0x31900
            assert self.get(a0+30)==SCREEN and self.word(a0+46)==15
            self.events.append(('window_open',))
            if not self.fail_window:
                self.window_live=True
                self.w32(WINDOW+46,SCREEN+2 if self.bad_window else SCREEN)
                rc=WINDOW
        elif address==EXEC-372:
            assert self.depth==0 and a0==PORT
            self.events.append(('idcmp',))
        elif address==INTUI-72:
            assert self.depth==0 and self.window_live and a0==WINDOW and not self.bad_window
            self.window_live=False
            self.events.append(('window_close',))
        elif address==INTUI-66:
            assert self.depth==0 and self.screen_live and not self.window_live and a0==SCREEN
            self.events.append(('screen_close',))
            if not self.fail_close:
                self.screen_live=False
                rc=1
        elif address in (GFX-228,GFX-270):
            assert self.depth==0
            self.events.append(('gfx_wait',address))
        else:
            raise AssertionError(('unexpected vector',hex(address)))
        self.volatile(rc)

    def invoke(self,which,mode=1,args=ARGS):
        u=self.u
        u.reg_write(UC_M68K_REG_SR,0x2000)
        for i,r in enumerate(D+A):u.reg_write(r,0x55000000+i)
        u.reg_write(A[5],AMOS)
        u.reg_write(A[3],PARAM)
        u.reg_write(D[3],args[3] if which in ('open','public_open') else mode&0xffffffff)
        self.u.mem_write(PARAM,pack('>III',args[2],args[1],args[0]))
        self.w32(STACK,STOP)
        u.reg_write(UC_M68K_REG_A7,STACK)
        keep={r:u.reg_read(r) for r in D+A}
        u.emu_start(self.entry[which],STOP,count=1000000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP and u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert self.depth==0 and self.get(ROOT+16)==0
        if which in ('open','public_open','select'):
            assert u.reg_read(D[2])==0
            assert u.reg_read(A[3])==PARAM+(0 if which=='select' else 12)
            skip={D[2],D[3],A[3]}
        else:
            skip=set()
        assert all(u.reg_read(r)==v for r,v in keep.items() if r not in skip),which
        assert self.read(ANCHOR-16,16)==self.read(ANCHOR+SIZE,16)
        assert self.read(self.base+self.labels['s3x_select'],len(self.code_tail))==self.code_tail
        assert self.read(self.life_start,len(self.life))==self.life
        value=u.reg_read(D[3])
        return value if value<0x80000000 else value-0x100000000

    def empty(self):
        assert self.state40()==bytes(40) and not self.get(self.cell)
        assert not self.named and not self.allocated and not self.libs
        assert not self.screen_live and not self.window_live
    def requested(self):
        assert self.named==ANCHOR and self.get(self.cell)==ROOT
        assert self.session()==(1,0,0,0) and self.state40()==bytes(40)
        assert self.get(ROOT+4)==AMOS and self.get(ROOT+8)==self.state
        assert self.get(ROOT+48)==self.task
    def created(self):
        assert self.session()==(2,SCREEN,WINDOW,INTUI)
        assert self.get(GFX_RECEIPT)==GFX and self.get(ROOT+12)==SCREEN
        assert unpack_from('>10I',self.state40())==(SCREEN,INTUI,GFX,320,256,256,0x21000,8,0,WINDOW)


def qualify(image,info,base,relay):
    def fresh():return Machine(image,info,base,relay)
    m=fresh()
    assert m.invoke('select',0)==1;m.empty()
    for _ in range(12):
        assert m.invoke('select',1)==1;m.requested()
        assert m.invoke('select',1)==1;m.requested()
        assert m.invoke('select',0)==1;m.empty()
        assert m.invoke('select',1)==1;m.requested()
        m.invoke('end');m.empty()
        assert m.invoke('select',1)==1
        assert m.invoke('public_open')==1;m.created()
        assert m.invoke('select',0)==0;m.created()
        assert m.invoke('public_open')==0;m.created()
        m.invoke('close');m.empty()
        # Exclusive is one-shot. The next ordinary Open uses old tags.
        assert m.invoke('public_open')==1
        assert ('screen_classic',) in m.events
        assert not m.named and not m.get(m.cell)
        m.invoke('end');m.empty()
    for which in ('close','end'):
        m=fresh();assert m.invoke('select',1)==1
        assert m.invoke('open')==1;m.created()
        m.fail_close=True
        m.invoke(which)
        assert m.session()==(3,SCREEN,0,INTUI)
        assert m.get(m.state)==SCREEN and m.get(m.state+36)==0
        assert m.libs=={INTUI,GFX} and m.screen_live and not m.window_live
        m.fail_close=False
        m.invoke(which);m.empty()
        assert m.events.count(('window_close',))==1 and m.events.count(('screen_close',))==2
        m=fresh();assert m.invoke('select',1)==1
        m.fail_window=m.fail_close=True
        assert m.invoke('open')==-211
        assert m.session()==(3,SCREEN,0,INTUI)
        m.fail_close=False
        m.invoke(which);m.empty()
        assert not any(e[0]=='window_close' for e in m.events)
    for attr in ('fail_intui','fail_gfx','fail_screen','fail_window'):
        m=fresh();assert m.invoke('select',1)==1
        setattr(m,attr,True)
        assert m.invoke('open')==0;m.empty()
    for args in ((319,256,256,0x21000),(320,255,256,0x21000),
                 (320,256,16,0x21000),(320,256,256,0x11000)):
        m=fresh();assert m.invoke('select',1)==1
        assert m.invoke('open',args=args)==0;m.empty()
        assert m.events==[]
    m=fresh();m.fail_alloc=True
    assert m.invoke('select',1)==0;m.empty()
    m=fresh();assert m.invoke('select',1)==1
    m.task=TASK+4
    before=m.session()
    assert m.invoke('select',0)==0
    assert m.invoke('open')==0 and m.session()==before
    m.task=TASK;m.invoke('end');m.empty()
    m=fresh();assert m.invoke('select',1)==1
    m.fail_lock=True
    assert m.invoke('open')==0;m.requested()
    m.fail_lock=False;m.invoke('end');m.empty()
    m=fresh();assert m.invoke('select',1)==1
    m.bad_window=True
    assert m.invoke('open')==-211
    assert m.session()==(3,SCREEN,WINDOW,INTUI) and not m.get(m.state+36)
    before=list(m.events)
    m.invoke('close');m.invoke('end')
    assert m.events==before and m.named and m.libs=={INTUI,GFX}
    for offset in (ROOT+52,SESSION+16,SESSION+20,GFX_RECEIPT+4):
        m=fresh();assert m.invoke('select',1)==1
        m.w32(offset,1)
        before=m.session()
        assert m.invoke('open')==0 and m.session()==before
        m.invoke('end')
        assert m.named and m.session()==before and m.events==[]
        m.w32(offset,0);m.invoke('end');m.empty()
    print('I3B_LIFETIME_CPU_PASS',hex(base),'relay' if relay else 'direct',
          '12 one-shot cycles; failure, owner, dirty-tail and close-retry cases',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical-alpha10',required=True,type=Path)
    p.add_argument('--exact-alpha14',required=True,type=Path)
    p.add_argument('--source-root',required=True,type=Path)
    a=p.parse_args()
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root)
    image,info=link_candidate(*args)
    assert (image,info)==link_candidate(*args)
    for base,relay in ((0x100000,False),(0x180000,True)):
        qualify(image,info,base,relay)
    print('I3B_LINK_PASS',json.dumps(info,sort_keys=True),flush=True)


if __name__=='__main__':main()
