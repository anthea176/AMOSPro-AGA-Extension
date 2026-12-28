#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact public AP20 capture/pointer routes, independent pixels/RLE oracle."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from amos_link_test_support import main_table
from amos_main_abi import main_index
from build_m21_g3a2_in_memory import build
from test_m21_g2b_palette_cpu import Machine as G2B, db, rgb8, empty_agapal
from test_hwarf_dpf2b_cpu import HEAD
from m19_g5_agapic_test_support import encode_image,decode_image,paint

CAP='aga image capture'; VC='aga bank image capture'; DRAW='aga image draw'
NODE=0xe00000; START=NODE+24

class Machine(G2B):
    extra_entries=G2B.extra_entries+(CAP,VC,DRAW)
    def __init__(self,*args):
        self.reserve_fail=False;self.reserve_wrap=False;self.reserves=0;self.erases=0;self.changes=0;self.waits=0
        super().__init__(*args)
        table,_=main_table(self.m)
        for name in ('Bnk.Reserve','Bnk.Eff'):
            addr=table[main_index(name)]
            self.m.mem_write(addr,b'\x4e\x75')
            self.m.hook_add(UC_HOOK_CODE,lambda m,a,s,u,n=name:self.service(n),begin=addr,end=addr)
    def os(self,m,addr,*args):
        if db.V[addr]=="wait":self.waits+=1
        return super().os(m,addr,*args)
    def service(self,name):
        m=self.m;d0,d1,d2=[self.rg(db.D[i]) for i in range(3)]
        if name=='Bnk.Reserve':
            assert not self.find(d0) and d1==1 and 32<=d2<=0x1000000
            assert bytes(m.mem_read(self.rg(db.A[0]),8))==b'AGAPIC  '
            self.reserves+=1;out=0
            if not self.reserve_fail:
                self.put(HEAD,NODE)
                m.mem_write(NODE,pack('>IIIHH8s',0,d2+16,d0,1,0,b'AGAPIC  ')+b'\xa5'*d2+b'GUARD')
                out=0xfffffff0 if self.reserve_wrap else START
            m.reg_write(db.D[0],out);m.reg_write(db.A[0],out)
        elif name=='Bnk.Eff':
            assert self.find(d0)==NODE;self.erases+=1;self.put(HEAD,0)
        elif name=='Bnk.Change':self.changes+=1
        else:return super().service(name)
    def raw(self):
        assert self.find(10)==NODE
        n=self.get(NODE+4)-16
        assert bytes(self.m.mem_read(START+n,5))==b'GUARD'
        return bytes(self.m.mem_read(START,n))
    def clearbank(self):self.put(HEAD,0)
    def capture(self,name,args,rc=1):
        before=self.pages();ctx=bytes(self.m.mem_read(db.CTX,848));colors=self.colors[:];tofs=self.tofs
        self.alloc_calls=0
        self.invoke(name,args,rc)
        assert not self.g2b_heap and self.pages()==before and self.colors==colors and self.tofs==tofs
        assert bytes(self.m.mem_read(db.CTX,848))==ctx

def pixels(planes,pitch,x,y,w,h,depth):
    return bytes(sum(((planes[p][(y+j)*pitch+(x+i)//8]>>(7-(x+i)%8))&1)<<p for p in range(depth)) for j in range(h) for i in range(w))

def run(image):
    cases=0
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            w,h=((64,32),(81,69),(641,400))[(l1+l2)%3]
            q=Machine(image,layout,l1,l2,w,h)
            q.capture(VC,(10,3,2,23,5,0,2),0)
            q.invoke('aga double buffer')
            for pf,depth in ((1,l1),(2,l2)):
                q.invoke('aga playfield select',(pf,));bm=q.c(108 if pf==1 else 144)
                pitch,rows,physical=q.spec[bm]
                for plane in range(physical):
                    q.m.mem_write(q.get(bm+8+4*plane),bytes(((i*37+plane*71+13)&255) for i in range(pitch*rows)))
                # Unaligned source, odd width, nonzero padding planes and mask.
                for name,version in ((CAP,1),(VC,1),(VC,2)):
                    for trans in (-1,0):
                        args=(10,3,2,23,5,trans)+((version,) if name==VC else ())
                        want=pixels(q.page(bm),pitch,3,2,23,5,depth);ch=q.changes;rd=len(q.reads);ev=q.waits
                        q.capture(name,args)
                        got=decode_image(q.raw());assert (got.version,got.width,got.height,got.depth,got.pixels)==(version,23,5,depth,want)
                        assert got.mask==(None if trans==-1 else bytes(i!=trans for i in want))
                        assert q.changes==ch+1 and q.waits==ev+1, (q.changes,ch,q.waits,ev)
                        if version==2:
                            first=0 if pf==1 else 16
                            assert q.reads[rd:]==[(first,1<<depth)] and got.palette==rgb8(q.colors[first:first+(1<<depth)]) and got.mode_id==q.c(60)
                        else:assert len(q.reads)==rd and got.palette is None
                        n=len(q.raw());before=q.pages();old=q.raw();r=q.reserves
                        q.capture(name,args,0);assert q.raw()==old and q.reserves==r
                        if version==1:
                            before[bm]=paint(before[bm],got,x=-2,y=10,mode=int(trans==0),width=q.w,height=q.h,stride=pitch)
                            q.invoke(DRAW,(START,n,-2,10,int(trans==0)))
                            assert q.pages()==before
                        else:
                            q.invoke(DRAW,(START,n,0,0,0),0);assert q.pages()==before
                            before[bm]=paint(before[bm],got,x=-2,y=10,mode=int(trans==0),width=q.w,height=q.h,stride=pitch)
                            q.invoke('aga bank image draw',(10,-2,10,int(trans==0)))
                            assert q.pages()==before
                        before=q.pages();q.invoke(DRAW,(START,n-1,0,0,0),0);assert q.pages()==before
                        q.clearbank();q.invoke(DRAW,(START,n,0,0,0),0);assert q.pages()==before
                        cases+=1
                for args in ((10,-1,2,23,5,0,2),(10,3,2,65536,5,0,2),(10,3,2,23,5,1<<depth,2),(10,3,2,23,5,0,3),(4,3,2,23,5,0,2)):
                    q.capture(VC,args,0);assert not q.find(10)
                # Safe generation, alias, and owner palette witness refusals.
                desc=108 if pf==1 else 144
                for off in (desc+28,desc+32):
                    old=q.c(off);q.ctx(off,0);q.capture(VC,(10,3,2,23,5,0,2),0);q.ctx(off,old)
                other=144 if pf==1 else 108
                old=q.c(desc);q.ctx(desc,q.c(other));q.capture(VC,(10,3,2,23,5,0,2),0);q.ctx(desc,old)
                q.raw_bases=(8,0);q.capture(VC,(10,3,2,23,5,0,2),0);q.raw_bases=(16,0)
                for fault in (1,2):
                    q.fail_at=fault;q.capture(VC,(10,3,2,23,5,0,2),0);assert not q.find(10);q.fail_at=0
                q.reserve_fail=True;q.capture(VC,(10,3,2,23,5,0,2),0);assert not q.find(10);q.reserve_fail=False
                q.reserve_wrap=True;er=q.erases;q.capture(VC,(10,3,2,23,5,0,2),0);assert not q.find(10) and q.erases==er+1;q.reserve_wrap=False
                q.fixture(empty_agapal(1));q.call('aga bank palette capture',(10,0))
                first=0 if pf==1 else 16
                assert bytes(q.m.mem_read(START+24,3*(1<<depth)))==rgb8(q.colors[first:first+(1<<depth)])
                q.clearbank()
            q.invoke('aga swap');q.invoke('aga playfield select',(2,))
            q.capture(VC,(10,3,2,23,5,0,2),0);assert not q.find(10)
            q.fixture(encode_image(3,3,1,bytes([1]*9)),b'AGAPIC  ');before=q.pages();dirty=q.c(188)
            q.invoke(DRAW,(START,q.get(NODE+4)-16,0,0,0),0);assert q.pages()==before and q.c(188)==dirty
            q.clearbank();q.invoke('aga screen close')
    print('M21_G3A2_CPU_PASS',cases,'roundtrip cases, both AP20 layouts, 16 logical depth pairs, PF1/PF2, local RGB24, masks, exact pixels and refusal/rollback')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args();run(build(a.vasm.resolve()))
