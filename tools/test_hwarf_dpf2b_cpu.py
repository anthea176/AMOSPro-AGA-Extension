#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact DPF2B AP20, two layouts; mocked AMOS/Exec/Gfx DMA effects."""
import argparse
from pathlib import Path
from struct import pack,unpack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC
from amos_link_test_support import main_table,relocate
from amos_main_abi import main_index
from ap20_v2_island_dispatch import DISPATCH_V2
from compiler_relocation import unpack_ap20
from m19_p0a_multi_bob_abk import parse_payload
from m18_image_region_v2_emit import GETADR_MARKER
from build_hwarf_dpf2b_in_memory import build
import test_hwarf_dpf2a_r4_cpu as r4

db=r4.db
from test_m21_alpha36_public_db_cpu import AMOS
HEAD=0x79000

class Machine(r4.Machine):
    extra_entries=r4.Machine.extra_entries+('aga bob bank','get aga bob','make aga bob mask','aga bob blit')
    def __init__(self,image,layout,l1,l2,w,h):
        part=unpack_ap20(image)[1][-3]
        self.getadr_count=part.count(GETADR_MARKER)
        self.vec={}
        self.nextvec=0xc00000
        self.chip_allocs=0
        self.paint_calls=0
        self.nextnode=0xe00000
        self.nodes=set()
        self.alloc_fail=False
        for off in (-684,-690,-624):db.V.pop(db.EXEC+off,None)
        for off in (-606,-636):db.V.pop(db.GFX+off,None)
        super().__init__(image,layout,l1,l2,w,h)
        self.put(AMOS+0x5ea,HEAD); self.put(HEAD,0)
        table,_=main_table(self.m)
        # Read the actual relocated group base from the public stub placement.
        pc=self.entries['aga bob bank'][0]
        if layout=='runtime':
            base=pc+2+unpack('>h',self.m.mem_read(pc+2,2))[0]
        else:
            base=self.get(pc+2)
        bob=unpack_ap20(image)[1][250]
        self.m.mem_write(base,relocate(bob,base,{},self.m))
        self.bob_base=base+len(DISPATCH_V2)
        for name in ('Lst.Cree','Lst.Del','Bnk.Change'):
            addr=table[main_index(name)]
            self.m.mem_write(addr,b'\x4e\x75')
            self.m.hook_add(UC_HOOK_CODE,lambda m,a,s,u,n=name:self.service(n),begin=addr,end=addr)
        for off,name in ((-684,'allocvec'),(-690,'freevec'),(-624,'copymem')):
            addr=db.EXEC+off
            db.V[addr]=name
            self.m.mem_write(addr,b'\x4e\x75')
            self.m.hook_add(UC_HOOK_CODE,self.os,begin=addr,end=addr)
        for off,name in ((-606,'bobopaque'),(-636,'bobmask')):
            addr=db.GFX+off; db.V[addr]=name
            self.m.mem_write(addr,b'\x4e\x75')
            self.m.hook_add(UC_HOOK_CODE,self.os,begin=addr,end=addr)
    def find(self,num):
        n=self.get(HEAD)
        while n:
            if self.get(n+8)==num:return n
            n=self.get(n)
        return 0
    def lookup(self,m,addr,size,user):
        node=self.find(self.rg(db.D[0]))
        if node:
            m.reg_write(db.A[0],node+24);m.reg_write(db.A[1],node+24)
            m.reg_write(db.D[0],1);m.reg_write(db.D[1],0xdeadbeef)
        else:
            m.reg_write(db.A[0],0);m.reg_write(db.A[1],0);m.reg_write(db.D[0],0)
    def service(self,name):
        m=self.m; a0,a1=self.rg(db.A[0]),self.rg(db.A[1])
        if name=='Lst.Cree':
            requested=self.rg(db.D[0]); n=self.nextnode
            self.nextnode+=(requested+8+15)&~15
            assert self.nextnode<0xef0000
            m.mem_write(n,bytes(requested+8))
            self.put(n,self.get(a0));self.put(n+4,requested);self.put(a0,n)
            self.nodes.add(n);m.reg_write(db.D[0],n);m.reg_write(db.A[1],n)
        elif name=='Lst.Del':
            assert a1 in self.nodes
            while self.get(a0)!=a1:
                a0=self.get(a0);assert a0
            self.put(a0,self.get(a1));self.nodes.remove(a1)
        elif name=='Bnk.Change':
            cb=self.get(AMOS+468)
            if cb:m.reg_write(UC_M68K_REG_PC,cb)
    def payload(self):
        n=self.find(28);assert n
        return bytes(self.m.mem_read(n+24,self.get(n+4)-16))
    def os(self,m,addr,*args):
        op=db.V[addr]; a0,a1,a6=(self.rg(db.A[i]) for i in (0,1,6))
        if op=='chip':
            # Real bitmap/plane memory, stack, bank nodes and cache allocations.
            out=1
            if 0x200000<=a1<0xa00000:out=2
            for p,(n,f) in self.vec.items():
                if p<=a1<p+n:out=2 if f&2 else 1
        elif op=='allocvec':
            assert a6==db.EXEC
            n,f=self.rg(db.D[0]),self.rg(db.D[1])
            if f&2 and self.alloc_fail:out=0
            else:
                out=self.nextvec;self.nextvec+=(n+15)&~15
                assert self.nextvec<0xe00000
                self.vec[out]=(n,f);m.mem_write(out,bytes(n));self.chip_allocs+=int(bool(f&2))
        elif op=='freevec':
            assert a6==db.EXEC and a1 in self.vec
            self.vec.pop(a1);out=0
        elif op=='copymem':
            assert a6==db.EXEC
            m.mem_write(a1,bytes(m.mem_read(a0,self.rg(db.D[0]))));out=0
        elif op=='initrp':
            self.rp=a1;m.mem_write(a1,bytes(128));m.mem_write(a1+24,b'\xff');out=0
        elif op in ('bobopaque','bobmask'):
            assert a6==db.GFX
            bm=self.get(a1+4);assert bm==self.c(108 if self.c(104)==1 else 144)
            assert bm not in (db.BMP1,db.BMP2)
            stride=unpack('>H',m.mem_read(a0,2))[0];depth=m.mem_read(a0+5,1)[0]
            ds,rows,dd=self.spec[bm];assert depth==dd
            sx,sy,dx,dy,w,h=[self.rg(r) for r in db.D[:6]]
            mask=self.rg(db.A[2]) if op=='bobmask' else 0
            selection=m.mem_read(a1+24,1)[0]
            for p in range(depth):
                if not selection&(1<<p):continue
                src=self.get(a0+8+4*p);dst=self.get(bm+8+4*p)
                assert any(v<=src<v+n and f&2 for v,(n,f) in self.vec.items())
                for y in range(h):
                    for x in range(w):
                        sbit=128>>((sx+x)&7);dbit=128>>((dx+x)&7)
                        si=(sy+y)*stride+(sx+x)//8
                        di=(dy+y)*ds+(dx+x)//8
                        if mask and not m.mem_read(mask+si,1)[0]&sbit:continue
                        val=m.mem_read(dst+di,1)[0]
                        val=val|dbit if m.mem_read(src+si,1)[0]&sbit else val&~dbit
                        m.mem_write(dst+di,bytes([val]))
            self.paint_calls+=1;out=0
        elif op=='wait' and not self.pending_copy and not self.drawing and (self.c(140) or self.c(176)):
            assert a6==db.GFX;out=0
        elif op=='freemem':
            assert self.rg(db.D[0])==632 and not self.allocations and not self.vec
            return r4.r3.dpf1.r3.r2.pub.Machine.os(self,m,addr,*args)
        else:return super().os(m,addr,*args)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)
    def expected(self,before,bm,img,x,y):
        ds,rows,depth=self.spec[bm]
        result=[bytearray(a) for a in before[bm]]
        for j in range(img.height):
            for i in range(img.width):
                xx,yy=x+i,y+j
                if not(0<=xx<self.w and 0<=yy<self.h and img.visible(i,j)):continue
                color=img.colour(i,j);at=yy*ds+xx//8;bit=128>>(xx&7)
                for p in range(depth):
                    result[p][at]=result[p][at]|bit if color&(1<<p) else result[p][at]&~bit
        before[bm]=tuple(bytes(a) for a in result)
        return before

def main(vasm):
    image=build(vasm)
    from itertools import product
    class Open(r4.r3.Open):
        context_size=632
    for compiled in (False,True):
        for l1,l2 in product(range(1,5),repeat=2):
            q=Open(image,compiled,l1,l2)
            q.invoke('aga dual playfield open',(320,256,1<<l1,1<<l2,0x440),1)
            q.invoke('aga screen close');q.check_closed()
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            w,h=((81,69),(320,256),(641,400))[(l1+l2)%3]
            q=Machine(image,layout,l1,l2,w,h)
            q.invoke('aga double buffer')
            q.invoke('aga bob bank',(28,))
            q.invoke('aga blit fill',(2,3,20,10,(1<<l1)-1))
            q.invoke('get aga bob',(1,2,3,34,10))
            img=parse_payload(q.payload()).image(1)
            assert (img.width,img.height,img.depth)==(33,8,l1)
            assert img.colour(0,0)==(1<<l1)-1
            q.invoke('make aga bob mask',(1,0))
            img=parse_payload(q.payload()).image(1)
            assert img.mask is not None
            bm=q.c(108)
            # Directly seeded pattern changes allow independent pixel oracle.
            for x,y in ((-3,4),(17,5),(w-6,h-5)):
                expected=q.expected(q.pages(),bm,img,x,y)
                q.invoke('aga bob blit',(1,x,y))
                assert q.pages()==expected,(layout,l1,l2,x,y)
            assert q.chip_allocs==1
            assert q.paint_calls==(3 if l1>=l2 else 0)
            # Recapture after cache is live: real Bnk.Change callback must
            # invalidate the cache; stage allocation failure must refuse.
            q.invoke('aga blit clear',(2,3,33,8))
            q.invoke('get aga bob',(1,2,3,34,10))
            img=parse_payload(q.payload()).image(1)
            assert img.mask is None
            before=q.pages();q.alloc_fail=True
            q.invoke('aga bob blit',(1,0,0),0)
            assert q.pages()==before
            q.alloc_fail=False
            expected=q.expected(before,bm,img,0,0)
            q.invoke('aga bob blit',(1,0,0))
            assert q.pages()==expected and q.chip_allocs==2
            q.invoke('aga playfield select',(2,))
            q.invoke('aga blit fill',(0,0,10,10,1))
            q.invoke('aga playfield select',(1,))
            q.invoke('aga swap')
            q.invoke('aga playfield select',(2,))
            before=q.pages();q.invoke('aga bob blit',(1,0,0),0)
            assert q.pages()==before
            q.invoke('aga playfield select',(1,))
            q.invoke('aga screen close')
            assert q.context_freed and not q.vec and not q.get(AMOS+468)
            print('DPF2B_CPU_PASS',layout,l1,l2,'DMA calls',q.paint_calls,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
