#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual native private helper; OS calls are controlled CPU mocks only."""
from itertools import product
from struct import pack,unpack
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from test_m21_g5c1b_cpu import Machine as Parent,D,A,STATE,OWNER,SCREEN,CELL,CODE,EXEC,AMOS,STACK,GFX,CM
from build_m21_g5c2a_in_memory import ENTRY
from test_m21_g5c1a_cpu import ROOT

VIEW=0x291000
TABLE=VIEW+0x100
CPR=VIEW+0x200
LIST=0x294000
CPR2=VIEW+0x400
LIST2=0x295000
OUT=0x2a0000
TAIL1=0x292100
TAIL2=0x292200
RI=0x292300
PF2_ORIG=0x131080
PF2_ALT=0x131180
RECEIPT=184
VP=SCREEN+44
TAGS=(0x80000026,0x80000027,0x80000028,0x80000029,0x80000032,0x80000034,0x80000039)
class Machine(Parent):
    def __init__(self,image,layout,l1,l2):
        super().__init__(image,layout,l1,l2)
        self.base=16;self.gets=0;self.second=None;self.no_chip=False;self.odd=None;self.full=0xffffffff;self.fulltag=0x80000038
        self.put16(GFX+18,512)
        self.put32(OWNER+36,320)
        self.put16(VP+24,320);self.put16(VP+26,256);self.put16(VP+32,0x4440)
        self.put32(VP,TAIL1);self.put32(TAIL1,TAIL2);self.put32(TAIL2,0)
        self.put32(VP+36,RI);self.put32(OWNER+16,RI)
        self.put32(RI,OWNER+64);self.put32(OWNER+64,0);self.put32(OWNER+72,0)
        self.put32(OWNER+8,PF2_ORIG);self.put32(OWNER+200,PF2_ALT)
        self.put32(OWNER+68,PF2_ORIG);self.put32(OWNER+188,1)
        self.uc.mem_write(CM+18,b'\x01')
        self.put32(GFX+34,VIEW);self.put32(GFX+208,TABLE)
        self.put16(GFX+444,1);self.put16(GFX+446,0)
        self.uc.mem_write(GFX+166,b'\x01');self.uc.mem_write(GFX+448,b'\x01');self.uc.mem_write(GFX+237,b'\x03')
        self.put32(TABLE,0x292000)
        self.put32(VIEW,VP);self.put32(VIEW+4,CPR)
        self.count=563 if (l1,l2)==(2,2) else 571
        self.put16(VIEW+16,0x5000);self.put16(GFX+158,0x5000)
        self.put32(CPR+4,LIST);self.put16(CPR+8,self.count)
        self.put32(GFX+50,LIST)
        self.mapping()
        self.writes=[]
        self.uc.hook_add(UC_HOOK_MEM_WRITE,self.on_write)
    def mapping(self):
        val=self.base | ((self.base if self.odd is None else self.odd)>>4)
        words=[0x01800000]*self.count
        words[529]=0x010c0000|val
        words[532]=0x01040264
        words[self.count-14]=0x01fc0003
        words[-1]=0xfffffffe
        self.uc.mem_write(LIST,pack('>%dI'%self.count,*words))
    def on_write(self,uc,access,addr,size,value,user):
        self.writes.append((addr,size))
    def on_code(self,uc,addr,size,user):
        if addr==EXEC-534 and self.no_chip and LIST<=uc.reg_read(A[1])<LIST+4*self.count:
            uc.reg_write(D[0],1);return
        if addr==GFX-708:
            a0=uc.reg_read(A[0]);a1=uc.reg_read(A[1])
            assert a0==CM
            items=unpack('>16I',self.read(a1,64))
            assert items[0:14:2]==TAGS and items[14:]==(0,0)
            assert all(v==0x6a5a5a5a for v in items[1:14:2])
            self.gets+=1
            if self.second and self.gets%2==0:self.second(self)
            self.uc.mem_write(a1,pack('>16I',0x8000002a,16,0x8000002b,0,
                0x8000002c,self.base,0x8000002d,self.base if self.odd is None else self.odd,0x80000031,255,
                0x80000033,4,self.fulltag,self.full,0,0))
            uc.reg_write(D[0],0);return
        if addr in (GFX-900,GFX-228,GFX-960,EXEC-684,EXEC-690):
            raise AssertionError("unexpected OS operation")
        return super().on_code(uc,addr,size,user)
    def observe(self,want):
        stub=CODE-0x100
        entry=CODE+ENTRY
        blob=pack('>HiH',0x61ff,entry-stub-2,0x4e75) if self.layout=='runtime' else pack('>HIH',0x4eb9,entry,0x4e75)
        self.uc.mem_write(stub,blob)
        self.uc.mem_write(OUT,b'\xa5'*RECEIPT)
        for i,r in enumerate(D+A):self.uc.reg_write(r,0x12340000+i)
        self.uc.reg_write(UC_M68K_REG_SR,0)
        for r,v in ((A[0],OUT),(A[5],AMOS),(A[7],STACK)):self.uc.reg_write(r,v)
        saved={r:self.uc.reg_read(r) for r in D[1:]+A}
        spans=((OWNER,8332),(STATE,64930),(SCREEN,0x900),(GFX,512),(VIEW,0x1400),(LIST,4096),(LIST2,4096),(ROOT-56,1712))
        before=[self.read(a,n) for a,n in spans]
        self.writes.clear()
        self.uc.emu_start(stub,stub+6,count=4000000)
        assert self.uc.reg_read(UC_M68K_REG_PC)==stub+6
        assert self.uc.reg_read(D[0])==want
        assert all(self.uc.reg_read(r)==v for r,v in saved.items())
        assert not self.forbidden and not self.sem_owner and not self.allocations
        if self.second is None:assert before==[self.read(a,n) for a,n in spans]
        assert all(STACK-8192<=a and a+n<=STACK or OUT<=a and a+n<=OUT+RECEIPT or (self.named and a==ROOT+16 and n==4) for a,n in self.writes),self.writes
        raw=self.read(OUT,RECEIPT)
        if not want:assert raw==b'\xa5'*RECEIPT;return
        return unpack('>46I',raw)

def run(image):
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        m=Machine(image,layout,l1,l2)
        for phase in ('initial','swap','scroll-stopped'):
            if phase=='swap':
                m.put32(OWNER+620,1);m.put32(OWNER+192,1)
                m.put32(OWNER+68,PF2_ALT);m.put32(OWNER+188,0)
            if phase=='scroll-stopped':m.put32(OWNER+748,40)
            r=m.observe(1)
            assert r[8:10]==(l1,l2) and r[17:21]==(16,16,255,4)
            assert r[34:37]==(0xfc if l2==4 else 0,0xfc,1),r
            assert r[40]==(40 if phase=='scroll-stopped' else 0)
            assert r[41]==(1 if phase=='initial' else 0)
            assert r[42:46]==(0 if phase=='initial' else 1,0xffffffff,PF2_ORIG if phase=='initial' else PF2_ALT,RI)
            assert r[23:27]==(1,0,1,3) and r[37]!=0
            print('G5C2A_MOCK_RECEIPT',layout,l1,l2,phase,r,flush=True)
            cases+=1
        m.base=32;m.mapping();r=m.observe(1)
        assert r[34:37]==(0,0xfc,0)
        for addr,val in ((OWNER+180,0),(OWNER+744,1),(OWNER+760,1),
                         (OWNER+3052,1),(OWNER+192,2),(OWNER+68,PF2_ORIG),(VP+36,0),(CELL,0x170000),
                         (VIEW,0),(VP,VP),(GFX+50,0),(LIST,0x00880000),
                         (LIST+4*529,0x010c0011)):
            old=m.get(addr);m.put32(addr,val);m.observe(0);m.put32(addr,old)
            cases+=1
        m.put32(VIEW+8,CPR2);m.put32(CPR2+4,LIST2);m.put16(CPR2+8,m.count)
        m.put32(GFX+54,LIST2);m.uc.mem_write(LIST2,m.read(LIST,4*m.count))
        m.observe(1);m.put32(LIST2+4*(m.count-14),0x01fc0004);m.observe(0)
        m.put32(VIEW+8,0)
        m.global_root()
        m.observe(1)
        m.clear_root()
        m.no_chip=True;m.observe(0);m.no_chip=False
        m.odd=16;m.observe(0);m.odd=None
        m.full=1;m.observe(1)
        for full in (0,2,0x80000000):
            m.full=full;m.observe(0)
        m.full=0xffffffff;m.fulltag=0x8000003a;m.observe(0);m.fulltag=0x80000038
        for off,val in ((620,0),(192,0),(68,PF2_ORIG),(16,0)):
            old=m.get(OWNER+off);m.gets=0
            m.second=lambda q,off=off,val=val:q.put32(OWNER+off,val)
            m.observe(0);m.second=None;m.put32(OWNER+off,old)
        cases+=15
        # Observed V40 asymmetric mapping, even high nibble/odd low.
        m.base=16;m.odd=32;m.mapping()
        r=m.observe(1)
        assert r[17:19]==(16,32)
        assert r[34:37]==(0x54 if l2==4 else 0,0xfc,1)
        m.put32(LIST+4*529,0x010c0021);m.observe(0)
        cases+=2
    print("G5C2A_CPU_PASS",cases,flush=True)
