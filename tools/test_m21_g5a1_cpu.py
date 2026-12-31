#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact G5A1 AP20 runtime/direct, transactional AGBO and pixel oracle."""
import argparse
from itertools import product
from pathlib import Path
from test_hwarf_scroll50_cpu import Machine as Parent,db
from test_hwarf_dpf2b_cpu import HEAD,AMOS
from m19_p0a_multi_bob_abk import parse_payload

NO='no aga bob mask'

class Machine(Parent):
    extra_entries=Parent.extra_entries+(NO,)
    def __init__(self,*args):
        self.changes=0
        self.fail_fast=False
        super().__init__(*args)
    def service(self,name):
        if name=='Bnk.Change':self.changes+=1
        return super().service(name)
    def os(self,m,addr,*args):
        if db.V[addr]=='allocvec' and self.fail_fast and not self.rg(db.D[1])&2:
            for r,v in ((db.D[0],0),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
                m.reg_write(r,v)
            return
        return super().os(m,addr,*args)
    def unchanged(self,id):
        snap=(self.payload(),self.pages(),self.changes,self.find(28),dict(self.vec),self.chip_allocs)
        self.invoke(NO,(id,))
        assert snap==(self.payload(),self.pages(),self.changes,self.find(28),dict(self.vec),self.chip_allocs)

def run(image):
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),range(1,5),range(1,5)):
        q=Machine(image,layout,l1,l2,81,69)
        q.invoke(NO,(1,)) # no selected bank, no DB
        assert not q.nodes and not q.vec and not q.changes
        q.invoke('aga double buffer')
        q.invoke('aga bob bank',(28,))
        q.invoke('aga blit fill',(2,3,7,5,(1<<l1)-1))
        q.invoke('get aga bob',(1,2,3,34,10))
        q.invoke('get aga bob',(2,2,3,18,8))
        q.invoke('make aga bob mask',(1,0))
        q.invoke('make aga bob mask',(2,0))
        bank=parse_payload(q.payload());masked=bank.image(1)
        assert masked.mask is not None and bank.image(2).mask is not None
        assert any(not masked.visible(x,y) and masked.colour(x,y)==0 for y in range(masked.height) for x in range(masked.width))
        bm=q.c(108)
        q.invoke('aga blit fill',(0,20,60,20,(1<<l1)-1))
        expected=q.expected(q.pages(),bm,masked,3,21)
        q.invoke('aga bob blit',(1,3,21))
        assert q.pages()==expected and q.chip_allocs==1
        for id in (0,-1,4097,3):q.unchanged(id)
        q.fail_fast=True;q.unchanged(1);q.fail_fast=False
        pages=q.pages();generation=bank.generation;changes=q.changes
        q.invoke(NO,(1,))
        opaque=parse_payload(q.payload())
        assert opaque.generation==generation+1 and opaque.image(2)==bank.image(2)
        assert opaque.image(1).mask is None and opaque.image(1).planes==masked.planes
        assert len(opaque.raw)==len(bank.raw)-masked.plane_bytes
        assert q.pages()==pages and q.changes==changes+1
        q.unchanged(1)
        q.alloc_fail=True
        q.invoke('aga bob blit',(1,3,21),0)
        assert q.pages()==pages
        q.alloc_fail=False
        expected=q.expected(q.pages(),bm,opaque.image(1),3,21)
        q.invoke('aga bob blit',(1,3,21))
        assert q.pages()==expected and expected!=pages and q.chip_allocs==2
        q.invoke('aga playfield select',(2,));q.invoke('aga blit fill',(0,0,10,10,1));q.invoke('aga swap');assert q.c(192)==1
        pages=q.pages();changes=q.changes
        q.invoke(NO,(2,)) # bank metadata permitted after PF2 publication
        assert parse_payload(q.payload()).image(2).mask is None and q.changes==changes+1
        assert q.pages()==pages
        q.invoke('aga bob blit',(1,0,0),0);assert q.pages()==pages
        q.invoke('aga playfield select',(1,));q.invoke('aga screen close')
        assert q.context_freed and not q.vec and not q.get(AMOS+468)
        cases+=1
    print('M21_G5A1_CPU_PASS',cases,'layouts/depth pairs; ABI, rollback, mask/no-op, live cache invalidation, pixel oracle, PF2 seal, close',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True)
    run(p.parse_args().image.read_bytes())
