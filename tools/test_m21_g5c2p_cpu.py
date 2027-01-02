#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact AP20 Open/Close and odd-base rollback; OS behavior modeled, not DMA."""
from itertools import product
from struct import pack,unpack
import test_m21_alpha36_r3_cpu as r3
import test_m21_alpha36_public_cpu as public
import test_hwarf_scroll50_cpu as scroll
from test_m21_p1b_native_cpu import OS_VECTORS,D,A,GFX,CTX,STACK,STOP
from test_m21_alpha36_owner_cpu import CM

class Open(r3.Open):
    context_size=8340
    def __init__(self,*args):
        self.odd=16;self.even=16;self.fault='';self.odd_sets=[]
        super().__init__(*args)
    def os_call(self,uc,addr,size,user):
        op=OS_VECTORS.get(addr)
        if op=='vc':
            a1=self.reg(A[1]);t=unpack('>6I',uc.mem_read(a1,24))
            if t[0] in (0x80000028,0x8000002d):
                assert self.reg(A[0])==CM and self.reg(A[6])==GFX and self.screen_alive and not self.forbidden
                rc=0
                if t[0]==0x80000028:
                    assert t==(0x80000028,0x6a5a5a5a,0x80000029,0x6a5a5a5a,0,0)
                    if self.fault=='get-fail':rc=1
                    else:uc.mem_write(a1,pack('>6I',0x8000002c,self.even,0x8000002d,self.odd,0,0))
                else:
                    assert t[1] in (16,32) and t[2:4]==(0,0)
                    self.odd_sets.append(t[1])
                    if self.fault=='ignore-32' and t[1]==32:pass
                    elif self.fault=='restore-fail' and t[1]==16:rc=1
                    else:
                        self.odd=t[1]
                        if self.fault=='partial-32' and t[1]==32:rc=1
                    assert self.read(CTX+8332)==1
                self.events.append('odd-vc')
                self.set(D[0],rc);self.set(D[1],0xdeadbeef)
                self.set(A[0],0xbad000);self.set(A[1],0xbad100)
                return
        if op=='make' and self.fault=='lost-after-attach' and self.odd==32:
            self.odd=16
        return super().os_call(uc,addr,size,user)

class DB(scroll.Machine):
    def __init__(self,*args):
        super().__init__(*args)
        self.odd=32;self.even=16;self.odd_sets=[]
        self.ctx(8332,2);self.ctx(8336,16)
    def os(self,m,addr,*args):
        db=scroll.db
        if db.V[addr]=='vc':
            a1=self.rg(db.A[1]);t=unpack('>6I',m.mem_read(a1,24))
            if t[0] in (0x80000028,0x8000002d):
                assert not self.forbidden and self.rg(db.A[6])==db.GFX
                if t[0]==0x80000028:
                    assert t[2]==0x80000029
                    m.mem_write(a1,pack('>6I',0x8000002c,self.even,0x8000002d,self.odd,0,0))
                else:
                    assert t[1]==16 and t[2:4]==(0,0) and self.c(8332)==1
                    self.odd=t[1];self.odd_sets.append(t[1])
                self.events.append('odd-vc')
                for r,v in ((db.D[0],0),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):m.reg_write(r,v)
                return
        return super().os(m,addr,*args)

def run(image):
    cases=0
    for compiled,l1,l2 in product((False,True),range(1,5),range(1,5)):
        q=Open(image,compiled,l1,l2)
        q.invoke('aga dual playfield open',(320,256,1<<l1,1<<l2,0x440),1)
        active=l1 in (2,4) and l2 in (2,4)
        assert q.read(CTX+8332)==2*active and q.odd==(32 if active else 16)
        assert q.even==16 and q.odd_sets==([32] if active else [])
        for pf,depth in ((1,l1),(2,l2)):
            q.invoke('aga playfield select',(pf,),1)
            q.invoke('aga palette set',((1<<depth)-1,12,34,56),1)
            q.invoke('aga palette get',((1<<depth)-1,),0x0c2238)
        q.invoke('aga screen close');q.check_closed()
        assert q.odd==16 and q.odd_sets==([32,16] if active else [])
        cases+=1
    for compiled in (False,True):
        for fault in ('get-fail','ignore-32','partial-32'):
            q=Open(image,compiled,4,4);q.fault=fault
            q.invoke('aga dual playfield open',(320,256,16,16,0x440),1)
            assert q.read(CTX+8332)==0 and q.odd==16
            q.invoke('aga screen close');q.check_closed()
            cases+=1
        q=Open(image,compiled,4,4);q.even=32
        q.invoke('aga dual playfield open',(320,256,16,16,0x440),1)
        assert not q.odd_sets;q.invoke('aga screen close');q.check_closed();cases+=1
        q=Open(image,compiled,4,4)
        q.invoke('aga dual playfield open',(320,256,16,16,0x440),1)
        q.fault='restore-fail';q.invoke('aga screen close')
        assert q.alloc and q.screen_alive and q.bitmap_alive and q.read(CTX+8332)==1
        q.fault='';q.invoke('aga screen close');q.check_closed()
        assert q.odd==16;cases+=1
        q=Open(image,compiled,4,4)
        q.invoke('aga dual playfield open',(320,256,16,16,0x440),1)
        ptr=q.read(public.AMOS+460)
        q.set(A[5],public.AMOS);q.set(A[7],STACK);q.memput(STACK,STOP)
        q.uc.emu_start(ptr,q.oldend,count=2000000)
        assert q.reg(A[7])==STACK
        q.check_closed();assert q.odd==16;cases+=1
        q=Open(image,compiled,4,4);q.fault='lost-after-attach'
        q.invoke('aga dual playfield open',(320,256,16,16,0x440),0)
        q.check_closed();assert q.odd==16;cases+=1
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        q=DB(image,layout,l1,l2,320,256)
        q.invoke('aga double buffer')
        q.invoke('aga playfield select',(2,));q.invoke('aga blit fill',(0,0,32,8,1))
        q.invoke('aga swap');q.invoke('aga swap')
        assert q.odd==32 and not q.odd_sets
        q.invoke('aga screen close')
        assert q.context_freed and q.odd==16 and q.odd_sets==[16]
        cases+=1
    print('G5C2P_CPU_PASS',cases,flush=True)


def run_scroll_r2(image):
    """Execute the actual three AP20 scroll routes with active odd-bank owner."""
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        q=DB(image,layout,l1,l2,320,256)
        q.invoke('aga scroll position',expected=-1)
        q.invoke('aga double buffer')
        q.invoke('aga playfield select',(2,));q.invoke('aga blit fill',(0,0,32,8,1))
        q.invoke('aga swap');q.invoke('aga playfield select',(1,))
        raw,_=scroll.fixture(320,8,l1,320);q.install(raw)
        q.invoke('aga scroll start',(28,220,320))
        assert q.server and q.snapshot
        for i in range(8):
            q.tick(line=0);q.invoke('aga scroll position',expected=i)
        q.invoke('aga scroll stop');q.invoke('aga scroll position',expected=-1)
        assert not q.server and not q.snapshot and q.odd==32
        q.invoke('aga screen close')
        assert q.context_freed and q.odd==16 and q.odd_sets==[16]
        cases+=1
    print('G5C2PR2_SCROLL_CPU_PASS',cases,flush=True)
