#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual MC68020 private capsule, graphics.library calls modeled only."""
from itertools import product
from struct import pack,unpack_from
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from test_m19_s2d_ext_prepare_cpu import CODE,STOP,EXEC,GFX,STACK,REGS,make
from m19_s1_agsp_bank import parse_payload
from test_m19_s2d_ext_hidden_show_cpu import REC,VIEW,VP,CM,CI,TAB,B0,F0,P0,P2,NEUTRAL
from test_m19_s2d_ext_frame_cpu import LOF,SHF
SNAP,OWNER,STATE,AMOS=0x160000,0x170000,0x180000,0x190000
RGB=bytes(range(21,30))
class Machine:
    def __init__(self,code,ch,pf1,pf2,layout,version=40,height=17):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x200000);self.u.mem_write(CODE,code)
        self.ch=ch;self.layout=layout;self.height=height;self.fault=None;self.events=[];self.held=False;self.live={B0,F0};self.waits=0;self.rgb=RGB;self.alloc_calls=0;self.preparing=False
        self.put(4,EXEC);self.u.mem_write(GFX+16,pack('>HHH',1100,454,version))
        for off,ptr in ((34,VIEW),(38,CI),(50,LOF),(54,SHF),(208,TAB)):self.put(GFX+off,ptr)
        self.u.mem_write(GFX+444,pack('>HH',1,0));self.u.mem_write(GFX+448,b'\x01');self.u.mem_write(GFX+237,b'\x03');self.sync()
        self.put(VIEW,VP);self.put(VIEW+4,0x108000);self.put(VIEW+8,0x109000)
        self.put(VP+4,CM);self.u.mem_write(VP+24,pack('>HH',320,256));self.u.mem_write(VP+32,pack('>H',0x4440))
        for off,val in ((552,AMOS),(96,1),(100,12),(180,1),(8332,2),(8336,16),(60,0x440),(36,320),(40,256),(12,VP),(512,CM),(572,pf1),(576,pf2)):self.put(OWNER+off,val)
        self.put(AMOS+456,STATE);self.put(STATE+64926,OWNER)
        for off,val in ((0,OWNER),(4,STATE),(8,12),(16,VP),(20,CM),(24,GFX),(28,0x440),(32,pf1),(36,pf2),(40,1),(68,16),(72,32),(84,1),(108,TAB),(116,VIEW),(120,0x108000),(124,0x109000),(128,LOF),(132,SHF),(140,0xa8)):self.put(SNAP+off,val)
        self.u.mem_write(REC,pack('>24I',GFX,B0,0,16,2,ch,0,16,0,VP,VIEW,CI,TAB,F0,0,height,CM,0,0,0,0,0,LOF,SHF)+pack('>2I',17,ch//2)+RGB+b'\0'*3)
        for p,data,h in ((B0,P0,1),(F0,P2,height)):
            self.u.mem_write(p,pack('>IHHHH',data,h,0,0,0xffff));self.u.mem_write(data,bytes((h+2)*4))
        for i in range(8):
            self.u.mem_write(CI+88+8*i,pack('>HHHH',0x120+4*i,NEUTRAL>>16,0x122+4*i,NEUTRAL&65535))
        self.put(TAB,0x150000);self.copper(0,0x154000)
        for a in (EXEC-534,GFX-708,GFX-900,GFX-930,GFX-426,GFX-1026,GFX-414,GFX-270,GFX-1032,GFX-390,GFX-1020):self.u.mem_write(a,b'\x4e\x75')
        self.u.hook_add(UC_HOOK_CODE,self.os);self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
    def read(self,a,n):return bytes(self.u.mem_read(a,n))
    def get(self,a):return unpack_from('>I',self.read(a,4))[0]
    def word(self,a):return unpack_from('>H',self.read(a,2))[0]
    def put(self,a,v):self.u.mem_write(a,pack('>I',v))
    def sync(self):self.u.mem_write(GFX+166,bytes([1|((1<<self.ch) if self.held else 0)]))
    def copper(self,c,p):self.u.mem_write(CI+90+8*c,pack('>H',p>>16));self.u.mem_write(CI+94+8*c,pack('>H',p&65535))
    def peer(self,c):return self.read(CI+88+8*c,8),self.get(TAB+4*c)
    def state(self):return self.get(REC+24)
    def volatile(self,v=0):
        for r,d in ((UC_M68K_REG_D0,v),(UC_M68K_REG_D1,0xdead0001),(UC_M68K_REG_A0,0xdead0002),(UC_M68K_REG_A1,0xdead0003)):self.u.reg_write(r,d)
    def write(self,u,access,a,n,value,user):
        assert STACK-8192<=a and a+n<=STACK+4 or REC<=a and a+n<=REC+96,('write',hex(a),n)
    def move(self,p,x,y):
        assert self.word(p+10)==self.ch
        self.u.mem_write(p+6,pack('>HH',x,y));self.put(TAB+4*self.ch,p);self.copper(self.ch,NEUTRAL if y>256 else self.get(p))
    def os(self,u,a,size,user):
        r=u.reg_read
        if a==EXEC-534:
            p=r(UC_M68K_REG_A1);chip=CI<=p<CI+192 or P0<=p<P0+12 or P2<=p<P2+(self.height+2)*4
            self.volatile(3 if chip else 1 if 0x80000<=p<0x200000 else 0);return
        if a==GFX-708:
            t=r(UC_M68K_REG_A1);assert r(UC_M68K_REG_A0)==CM
            assert self.get(t)==0x80000028 and self.get(t+8)==0x80000029
            self.u.mem_write(t,pack('>6I',0x8000002c,16,0x8000002d,16 if self.fault=='base' else 32,0,0));self.volatile();return
        if a==GFX-900:
            assert r(UC_M68K_REG_D0)==33+2*(self.ch&~1) and r(UC_M68K_REG_D1)==3
            t=r(UC_M68K_REG_A1);self.u.mem_write(t,b''.join(pack('>I',v<<24) for v in (bytes(9) if self.fault=='rgb' else self.rgb)));self.volatile();return
        if a==GFX-390:
            bm=r(UC_M68K_REG_A0);depth,w,h=(r(q) for q in (UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2))
            assert (depth,w)==(2,16) and h in (1,self.height)
            self.u.mem_write(bm,pack('>HHBBH',2,h,0,2,0));self.volatile();return
        if a==GFX-1020:
            assert self.preparing
            bm,t=r(UC_M68K_REG_A2),r(UC_M68K_REG_A1);h=self.word(bm+2)
            assert self.get(t)==0x81000000 and self.get(t+4)==16 and self.get(t+8)==0
            self.alloc_calls+=1
            if self.fault==('alloc1' if self.alloc_calls==1 else 'alloc2'):self.volatile();return
            p=F0 if self.alloc_calls==1 else B0;assert h==(self.height if p==F0 else 1)
            self.live.add(p);self.volatile(p);return
        if a==GFX-930:
            assert self.state()==4 and r(UC_M68K_REG_A2)==B0 and not self.held
            t=r(UC_M68K_REG_A1);assert self.get(t)==0x82000020 and self.get(t+4)==self.ch
            self.events.append('Get')
            if self.fault=='get':self.volatile(0xffffffff);return
            self.held=True;self.sync();self.u.mem_write(B0+10,pack('>H',self.ch));self.volatile(self.ch);return
        if a==GFX-426:
            p=r(UC_M68K_REG_A1);assert self.held and p in self.live and r(UC_M68K_REG_A0)==VP
            self.events.append('Move');self.move(p,r(UC_M68K_REG_D0),r(UC_M68K_REG_D1));self.volatile();return
        if a==GFX-1026:
            assert r(UC_M68K_REG_A1)==B0 and r(UC_M68K_REG_A2)==F0 and self.held
            self.events.append('Change')
            if self.fault=='change':self.volatile();return
            self.u.mem_write(F0+10,pack('>H',self.ch));self.move(F0,0,257);self.volatile(1);return
        if a==GFX-414:
            assert self.held and r(UC_M68K_REG_D0)==self.ch and self.state()==4
            self.held=False;self.sync();self.put(TAB+4*self.ch,0);self.copper(self.ch,NEUTRAL);self.events.append('FreeSprite');self.volatile();return
        if a==GFX-270:
            assert not self.held;self.waits+=1;self.events.append('Wait')
            if self.fault=='wait':self.put(GFX+50,LOF+4)
            self.volatile();return
        if a==GFX-1032:
            p=r(UC_M68K_REG_A2);assert p in self.live and not self.held and (self.state()==32 or self.preparing and self.state()==0)
            if 'Get' in self.events:assert self.waits>=2
            self.live.remove(p);self.events.append('FreeData');self.volatile();return
    def prepare(self):
        payload=make(16,self.height,3);im=parse_payload(payload).image(17)
        self.rgb=im.palette[3:12];self.u.mem_write(REC+104,self.rgb)
        self.live.clear();self.put(REC+4,0);self.put(REC+52,0)
        src=0x1b0000;self.u.mem_write(src,payload);self.preparing=True
        u=self.u;u.reg_write(UC_M68K_REG_SR,0x2000)
        for r,v in ((UC_M68K_REG_A0,REC),(UC_M68K_REG_A1,src),(UC_M68K_REG_A6,GFX),(UC_M68K_REG_D0,len(payload)),(UC_M68K_REG_D1,17),(UC_M68K_REG_A7,STACK)):u.reg_write(r,v)
        self.put(STACK,STOP);u.emu_start(CODE+8,STOP,count=1000000);self.preparing=False
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        return u.reg_read(UC_M68K_REG_D0),u.reg_read(UC_M68K_REG_D1)
    def plan(self,layer,ident=17):
        u=self.u;u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A0,SNAP);u.reg_write(UC_M68K_REG_D0,layer);u.reg_write(UC_M68K_REG_D1,ident)
        u.reg_write(UC_M68K_REG_A7,STACK);self.put(STACK,STOP)
        u.emu_start(CODE+4,STOP,count=10000)
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        return u.reg_read(UC_M68K_REG_D0)
    def call(self,op,x=0,y=0):
        u=self.u;u.reg_write(UC_M68K_REG_SR,0x2000)
        for i,r in enumerate(REGS):u.reg_write(r,0x55000000+i)
        for r,v in ((UC_M68K_REG_A0,REC),(UC_M68K_REG_A1,SNAP),(UC_M68K_REG_A5,AMOS),(UC_M68K_REG_A6,GFX),(UC_M68K_REG_D0,op),(UC_M68K_REG_D1,x&0xffffffff),(UC_M68K_REG_D2,y&0xffffffff),(UC_M68K_REG_A7,STACK)):u.reg_write(r,v)
        saved={r:u.reg_read(r) for r in REGS};self.put(STACK,STOP)
        peer={c:self.peer(c) for c in range(8) if c!=self.ch}
        # Two placement forms enter the exact same position-independent capsule.
        stub=CODE-16
        self.u.mem_write(stub,pack('>HiH',0x61ff,CODE-stub-2,0x4e75) if self.layout=='runtime' else pack('>HIH',0x4eb9,CODE,0x4e75))
        self.put(STACK-4,0);u.emu_start(stub,STOP,count=500000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP and u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(r)==v for r,v in saved.items())
        assert all(self.peer(c)==v for c,v in peer.items())
        return u.reg_read(UC_M68K_REG_D0),u.reg_read(UC_M68K_REG_D1)

def run(code):
    cases=0
    for p1,p2,layout,ch in product((2,4),(2,4),('runtime','direct'),(3,5,7)):
        m=Machine(code,ch,p1,p2,layout)
        assert m.prepare()==(1,0) and m.live=={B0,F0}
        assert m.plan(ch//2)==ch and m.plan(0)==3 and m.plan(4)==0 and m.plan(1,0)==0
        m.put(SNAP+140,1<<ch);assert m.plan(0)==ch
        m.put(SNAP+140,0xa8)
        assert m.call(0)==(1,0) and m.state()==5,(ch,m.state(),m.events)
        assert m.call(1,5,6)==(1,0) and m.state()==31,(ch,m.state(),m.events)
        assert m.call(2,304,239)==(1,0) and m.word(F0+6)==304 and m.word(F0+8)==239
        assert m.call(2,-1,0)==(0,1)
        assert m.call(3)==(1,0) and m.state()==32 and not m.live
        events=m.events.copy();assert m.call(3)==(1,0) and events==m.events
        assert m.events.count('Get')==1 and m.events.count('FreeSprite')==1 and m.events.count('FreeData')==2
        cases+=1
        for fail in ('alloc1','alloc2'):
            m=Machine(code,ch,p1,p2,layout);m.fault=fail
            assert m.prepare()==(0,1) and not m.live and not m.get(REC+4) and not m.get(REC+52)
            assert 'Get' not in m.events
            cases+=1
        for fault in ('base','rgb','get','change','wait'):
            m=Machine(code,ch,p1,p2,layout);m.fault=fault
            if fault in ('base','rgb'):
                assert m.call(0)==(0,1) and not m.events and m.state()==0
            elif fault=='get':
                assert m.call(0)==(0,2) and m.state()==4 and not m.held
                assert m.call(3)==(1,0) and not m.live and 'FreeSprite' not in m.events
            else:
                assert m.call(0)==(1,0)
                if fault=='change':assert m.call(1,0,0)==(0,2) and m.state()==15
                else:
                    assert m.call(1,0,0)==(1,0)
                    assert m.call(3)==(0,2) and not m.held and m.live
                    m.fault=None;m.put(GFX+50,LOF)
                assert m.call(3)==(1,0) and not m.live
                assert m.events.count('FreeSprite')==1
            cases+=1
    print('G5C2B1_CPU_CASES_PASS',cases,flush=True)
