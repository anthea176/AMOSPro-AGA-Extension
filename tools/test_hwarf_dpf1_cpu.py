#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact candidate AP20 routes, independent AGAPIC pixel oracle, mocked OS."""
import argparse
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from build_hwarf_dpf1_in_memory import build
from compiler_relocation import unpack_ap20
from amos_link_test_support import main_table, relocate
from m19_g5_agapic_test_support import PublicMachine, encode_image, decode_image, paint
from test_m19_g5_agapic_public_cpu import Checks, draw
from itertools import product
from m18_image_region_v2_emit import GETADR_MARKER, IDX_GETADR
import test_m21_alpha36_r3_cpu as r3

db=r3.db
db.V[db.EXEC-534]='chip'

class Machine(r3.DB):
    extra_entries=('aga bank image draw','aga image region')
    getadr_count=2
    def __init__(self,image,layout,l1,l2,w,h):
        d=max(l1,l2)
        r3.r2.pub.Machine.__init__(self,image,layout,w,h,d,d)
        self.w,self.h=w,h
        self.ctx(48,w); self.ctx(52,h)
        stride=(w+15)//16*2
        for bm in (db.BMP2,db.ALT2):
            self.spec[bm]=(stride,h,d)
            self.m.mem_write(bm,pack('>HH',stride,h))
        self.ctx(160,stride); self.ctx(164,h); self.ctx(168,stride*h)
        self.ctx(572,l1); self.ctx(576,l2)
        self.write_copper()
        for bm in db.BM:
            for i in range(d):
                self.m.mem_write(self.get(bm+8+4*i),bytes([0xa5])*(stride*h))
        self.ctx(32,0x0); self.ctx(60,0x440)
        self.m.mem_write(db.EXEC+0x128,pack('>H',2))
        table,_=main_table(self.m)
        base=self.c(540)-42
        part=unpack_ap20(image)[1][-3]
        assert part.count(GETADR_MARKER)==self.getadr_count
        relocated=relocate(part,base,{},self.m)
        assert relocated.count(GETADR_MARKER)==0
        self.m.mem_write(base,relocated)
        self.ptr=0xe00000
        self.bank_lookups=0
        addr=table[IDX_GETADR]
        self.m.mem_write(addr,b'\x4e\x75')
        self.m.hook_add(UC_HOOK_CODE,self.lookup,begin=addr,end=addr)
    def lookup(self,m,addr,size,user):
        self.bank_lookups+=1
        m.reg_write(db.A[0],self.ptr if self.rg(db.D[0])==10 else 0)
        m.reg_write(db.D[0],1)
        m.reg_write(db.D[1],0xdeadbeef)
        m.reg_write(db.A[1],0xbad100)
    def bank(self,payload):
        self.m.mem_write(self.ptr-24,pack('>IIIHH8s',0,len(payload)+16,10,1,0,b'AGAPIC  ')+payload)
    def os(self,m,addr,*args):
        if db.V[addr]=='chip' and 0xd00000<=self.rg(db.A[1])<0xf00000:
            m.reg_write(db.D[0],4)
            m.reg_write(db.D[1],0xdeadbeef)
            m.reg_write(db.A[0],0xbad000); m.reg_write(db.A[1],0xbad100)
            return
        return super().os(m,addr,*args)
    def page(self,bm):
        stride,rows,depth=self.spec[bm]
        return tuple(bytes(self.m.mem_read(self.get(bm+8+4*i),stride*rows)) for i in range(depth))
    def pages(self):
        return {bm:self.page(bm) for bm in db.BM}

def main(vasm, builder=build, machine=Machine):
    image=builder(vasm)
    assert image==builder(vasm)
    checks=0
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            w,h=((81,69),(320,200),(641,400))[(l1+l2)%3]
            q=machine(image,layout,l1,l2,w,h)
            q.invoke('aga bank image draw',(10,0,0,0),0)
            q.invoke('aga double buffer')
            for pf,logical in ((2,l2),(1,l1)):
                q.invoke('aga playfield select',(pf,))
                for depth in (1,logical,logical+1):
                    for mode in (0,1):
                        for version in (1,2):
                            pixels=bytes((i*7+i//33)% (1<<depth) for i in range(33*11))
                            mask=bytes(i%3!=0 for i in range(len(pixels)))
                            raw=encode_image(33,11,depth,pixels,mask,version=version,mode_id=0x440)
                            q.bank(raw)
                            for name,args,x,y,sx,sy,w,h in (
                                ('aga bank image draw',(10,-3,4,mode),-3,4,0,0,33,11),
                                ('aga image region',(10,2,1,25,9,13,7,mode),13,7,2,1,25,9)):
                                before=q.pages()
                                bm=q.c(108 if pf==1 else 144)
                                stride,rows,_=q.spec[bm]
                                if depth<=logical:
                                    before[bm]=paint(before[bm],decode_image(raw),x=x,y=y,mode=mode,width=q.w,height=q.h,stride=stride,sx=sx,sy=sy,w=w,h=h)
                                q.invoke(name,args,int(depth<=logical))
                                assert q.pages()==before,(layout,pf,depth,mode,version,name)
                                assert bytes(q.m.mem_read(q.ptr,len(raw)))==raw
                                checks+=1
                before=q.pages()
                valid=encode_image(33,11,1,bytes(i%2 for i in range(363)))
                q.bank(valid[:-1]+b'\xff') # pad bits in last row, valid source depth
                q.invoke('aga bank image draw',(10,0,0,0),0)
                assert q.pages()==before
                q.bank(valid)
                q.invoke('aga image region',(10,32,1,2,9,13,7,0),0)
                q.invoke('aga bank image draw',(10,0,0,1),0) # no stored mask
                q.bank(encode_image(33,11,1,bytes(i%2 for i in range(363)),version=2,mode_id=0x8440))
                q.invoke('aga bank image draw',(10,0,0,0),0)
                assert q.pages()==before
                q.invoke('aga image region',(11,2,1,25,9,13,7,0),0)
                assert q.pages()==before
            q.invoke('aga swap')
            q.invoke('aga playfield select',(2,))
            before=q.pages(); calls=q.bank_lookups
            q.invoke('aga bank image draw',(10,0,0,0),0)
            q.invoke('aga image region',(10,0,0,4,4,0,0,0),0)
            assert q.pages()==before and q.bank_lookups==calls
            q.invoke('aga playfield select',(1,))
            q.bank(valid)
            before=q.pages()
            bm=q.c(108); stride,_,_=q.spec[bm]
            before[bm]=paint(before[bm],decode_image(valid),x=q.w-10,y=q.h-5,mode=0,width=q.w,height=q.h,stride=stride)
            q.invoke('aga bank image draw',(10,q.w-10,q.h-5,0))
            assert q.pages()==before
            q.invoke('aga swap')
            q.invoke('aga screen close')
            assert q.context_freed
    # Exercise exact unchanged mono-PF routes on the independent Musashi model.
    mono=Checks()
    for layout in ('runtime','direct'):
        for dst in range(1,9):
            m=PublicMachine(image,layout,depth=dst)
            try:
                raw=encode_image(33,11,1,bytes(i%2 for i in range(363)))
                m.bank(10,raw)
                draw(m,mono,10,x=-3,y=4,mode=0)
                draw(m,mono,10,x=13,y=7,mode=0,region=(2,1,25,9))
            finally:
                mono.close(m)
    print('HWARF_DPF1_MONO_PF_PASS',mono.counts)
    print('HWARF_DPF1_PIXEL_MATRIX_PASS' ,checks,'calls; Safe/PF2 rejection and close both layouts')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
