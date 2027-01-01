#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact AP20 auto preparation; independent pixels, calls and fault transitions."""
from itertools import product
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC
from test_m21_g5b3c1_cpu import Machine as Parent
from test_m21_alpha36_public_db_cpu import Machine as Public, CTX
from test_m21_g5b2_cpu import db
from test_hwarf_dpf2a_r4_cpu import CASES

AUTO='aga bob auto update'
class Machine(Parent):
    extra_entries=Parent.extra_entries+(AUTO,)
    def __init__(self,*args):
        super().__init__(*args)
        self.updates=0;self.publications=0;self.inject=None
        from ap20_v2_island_dispatch import DISPATCH_V2
        base=self.c(540)-len(DISPATCH_V2)-8
        self.m.hook_add(UC_HOOK_CODE,self.update_seen,begin=base+46588,end=base+46588)
        self.m.hook_add(UC_HOOK_CODE,self.publish_seen,begin=base+46466,end=base+46466)
    def update_seen(self,*_):
        self.updates+=1
    def publish_seen(self,m,*_):
        self.publications+=1
        if self.inject is not None:
            # Synthetic return at historical Swap boundary: proved refusal
            # (unchanged parity) or late failure after parity advance.
            if self.inject=='late':
                self.ctx(620,self.c(620)^1)
            sp=self.rg(db.A[7]);pc=self.get(sp)
            m.reg_write(db.A[7],sp+4)
            m.reg_write(db.D[2],0);m.reg_write(db.D[3],0)
            m.reg_write(UC_M68K_REG_PC,pc)
    def swap(self,want=1):
        # The inherited oracle snapshots the source BEFORE Swap: auto changes
        # it inside Swap, so compare against independent expected front instead.
        self.case=CASES[self.completed_swaps%len(CASES)]
        self.beams=[];self.runs=[];self.rects=[]
        Public.invoke(self,'aga swap',expected=want)
        self.completed_swaps+=1;self.case=None
        assert not self.pending_copy
    def mode(self,m,want=1):
        self.invoke(AUTO,(m,),want)
    def fresh(self):return self.c(8328)

def run(image):
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(1,2,4),(1,4)):
        q=Machine(image,layout,l1,l2,96,80)
        q.mode(1,0);q.invoke('aga double buffer')
        assert q.c(8324)==q.fresh()==0
        for bad in (-1,2,65536):q.mode(bad,0)
        q.ctx(3052,1);q.mode(1,0);q.ctx(3052,0)
        q.invoke('aga playfield select',(2,));q.mode(1,0)
        q.invoke('aga blit fill',(0,0,16,5,1))
        q.invoke('aga playfield select',(1,))
        q.mode(1)
        q.invoke('aga playfield select',(2,))
        pages=q.pages();q.swap(0);assert q.pages()==pages and q.publications==0
        q.invoke('aga playfield select',(1,))
        q.swap();assert q.updates==0 and not q.snaps and q.c(192)==1
        # Capture asymmetric fixture before registering slots.
        raw=q.install(28,[(17,7,1,bytes([1]*119))])
        img=raw.image(1)
        # install() produced zero pixels; replace with opaque ones through
        # existing fixture encoder (no bank notification after SET).
        from m19_p0a_multi_bob_abk import put_image,parse_payload
        n=q.find(28);b=q.payload()
        b=put_image(b,1,17,7,1,bytes([1]*119),
                    visibility=bytes(int((i%17)<8) for i in range(119)))
        assert len(b)<=q.get(n+4)-16
        q.m.mem_write(n+24,b);q.put(n+4,len(b)+16)
        img=parse_payload(b).image(1)
        q.invoke('aga bob bank',(28,))
        # Independent backgrounds for both detached pages.
        q.invoke('aga blit fill',(0,0,96,80,0))
        q.swap()
        q.invoke('aga blit fill',(0,0,96,80,(1<<l1)-1))
        q.swap()
        bg=q.pages()
        # Eight positions across four tours per page, including Flip, planes,
        # explicit preparation followed by metadata change, and no stale READY.
        for i in range(8):
            x=3+i*6;y=25;mode=i%4
            q.invoke('aga bob',(1,x,y,1));q.invoke('aga bob flip',(1,mode))
            q.invoke('aga bob planes',(1,1))
            bm=q.c(108);parity=q.c(620)
            want=q.oriented(dict(bg),bm,img,x,y,mode,1)[bm]
            if i==0:
                q.fail_snap=True;old=q.pages();p=q.publications
                q.swap(0);q.fail_snap=False
                assert q.pages()==old and q.publications==p and q.fresh()==0
            if i==2:
                q.invoke('aga bob update');assert q.fresh()==1<<parity
                q.mode(0,0)
                q.invoke('aga bob',(1,x+20,y,1))
                u=q.updates;q.swap();assert q.updates==u
            elif i==3:
                # A safe rejected publication must not recompose on retry.
                q.inject='safe';q.swap(0);q.inject=None
                assert q.fresh()==1<<parity and q.c(620)==parity
                u=q.updates;s=set(q.snaps);q.swap()
                assert q.updates==u and set(q.snaps)==s
            else:
                u=q.updates;q.swap();assert q.updates==u+1
            assert q.page(db.BMP1)==want,(layout,l1,l2,i)
            assert q.c(620)==parity^1 and q.fresh()==0
        q.invoke('aga bob off',(1,))
        for _ in range(2):
            bm=q.c(108);q.swap();assert q.page(db.BMP1)==bg[bm]
        assert not q.snaps and not q.scratch
        u=q.updates;q.swap();assert q.updates==u
        q.mode(0);q.invoke('aga bob',(1,10,10,1))
        u=q.updates;bm=q.c(108);q.swap();assert q.updates==u and q.page(db.BMP1)==bg[bm]
        q.mode(1);q.invoke('aga bob draw')
        assert q.fresh()==1<<q.c(620)
        q.invoke('aga bob clear');assert not q.fresh()
        q.invoke('aga blit fill',(0,0,4,4,1))
        q.swap()
        # Failed explicit Update removes freshness, poison blocks publication.
        q.invoke('aga bob draw')
        q.fail_snap=True;q.invoke('aga bob update',expected=0);q.fail_snap=False
        assert not q.fresh()
        q.invoke('aga bob update');q.fail_copy=True
        q.invoke('aga bob clear',expected=0);q.fail_copy=False
        assert q.c(3052)==1 and not q.fresh()
        p=q.publications;q.swap(0);assert q.publications==p
        q.invoke('aga screen close')
        assert q.context_freed and not q.snaps and not q.variants and not q.scratch
        cases+=1
    # Late return 0 after PF1 parity advance: consume old bit nevertheless.
    q=Machine(image,'runtime',2,1,96,80);q.invoke('aga double buffer')
    q.install(28,[(8,4,1,None)]);q.invoke('aga bob bank',(28,))
    q.invoke('aga bob',(1,2,3,1));q.mode(1)
    q.inject='late';q.swap(0);q.inject=None
    assert q.c(620)==1 and q.fresh()==0
    print('M21_G5B3C2_CPU_PASS',cases,'layout/depth pairs; fresh/stale, pixels, all-off, synthetic safe retry and late refusal, poison, cleanup')
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]).read_bytes())
