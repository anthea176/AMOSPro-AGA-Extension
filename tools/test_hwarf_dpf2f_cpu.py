#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2F exact public AP20, modeled Gfx DMA, independent PF1 pixel oracle."""
import argparse
from pathlib import Path
from itertools import product
from struct import pack
from build_hwarf_dpf2f_in_memory import build
import test_hwarf_dpf2b_cpu as b
from test_m21_alpha36_public_db_cpu import Machine as Public
from m19_g5_agapic_test_support import encode_image
from test_primitive_line_cpu import Line, CUSTOM
from unicorn import UC_HOOK_MEM_WRITE

db=b.db
STAGE2=b.r4.r3.STAGE2
ROWBUF=0xb00000
XBUF=0xb10000
db.V[db.EXEC-198]='rowalloc'
db.V[db.GFX-456]='ownline'
db.V[db.GFX-462]='disownline'

class Machine(b.Machine):
    extra_entries=b.Machine.extra_entries+("aga blit line","aga blit quad")
    def __init__(self,*args):
        super().__init__(*args)
        self.ptr=0xd00000
        self.row_alloc=False
        self.row_fail=False
        self.x_alloc=self.x_fail=False
        self.rects=[]
        self.runs=[]
        self.fail_run=0
        self.owned=self.ready=False;self.pending=None;self.launches=0;self.octants=set()
        self.m.hook_add(UC_HOOK_MEM_WRITE,lambda *a:Line.custom(self,*a),begin=CUSTOM,end=CUSTOM+4095)
    def os(self,m,addr,*args):
        op=db.V[addr]
        a0,a1,a2,a6=[self.rg(db.A[i]) for i in (0,1,2,6)]
        if op=='ownline':
            assert not self.owned and self.c(140)==1
            self.owned=True;self.ready=False
            bm=self.c(108);self.pitch,rows,depth=self.spec[bm]
            self.size=self.pitch*rows;self.planes=[self.get(bm+8+4*i) for i in range(depth)]
            out=0
        elif op=='disownline':
            assert self.owned and self.ready and self.pending is None
            self.owned=self.ready=False;out=0
        elif op=='wait' and self.owned:
            if self.pending is not None:
                Line.draw(self,self.pending);self.pending=None
            self.ready=True;out=0
        elif op=='rowalloc' and self.row_alloc:
            n=((self.h+15)//16)*16
            assert a6==db.EXEC and not self.x_alloc and self.rg(db.D[0])==n and self.rg(db.D[1])==1
            out=0 if self.x_fail else XBUF
            if out:
                m.mem_write(out-8,b'Z'*8+bytes([0xa5])*n+b'Z'*8)
                self.x_alloc=True
        elif op=='rowalloc':
            assert a6==db.EXEC and not self.row_alloc and self.rg(db.D[0])==self.h
            assert self.rg(db.D[1])==1
            out=0 if self.row_fail else ROWBUF
            if out:
                m.mem_write(out-8,b'Z'*8+bytes([0xa5])*self.h+b'Z'*8)
                self.row_alloc=True
        elif op=='freemem' and a1==XBUF:
            n=((self.h+15)//16)*16
            assert self.x_alloc and self.rg(db.D[0])==n
            assert bytes(m.mem_read(XBUF-8,8))==bytes(m.mem_read(XBUF+n,8))==b'Z'*8
            self.x_alloc=False;out=0
        elif op=='freemem' and a1==ROWBUF:
            assert self.row_alloc and self.rg(db.D[0])==self.h
            assert bytes(m.mem_read(ROWBUF-8,8))==bytes(m.mem_read(ROWBUF+self.h,8))==b'Z'*8
            self.row_alloc=False;out=0
        elif op=='freemem':
            assert self.rg(db.D[0])==744 and not self.x_alloc and not self.row_alloc and not self.vec and not self.allocations
            return Public.os(self,m,addr,*args)
        elif op=='copy':
            assert a6==db.GFX and not self.forbidden and a2==0
            self.sealed();assert not self.pending_copy and not self.ports and not self.buffers
            assert self.get(db.RAS1+4)==db.BMP1
            assert (a0,a1) in ((db.BMP1,STAGE2),(db.ALT,db.BMP1),(STAGE2,db.BMP1))
            sx,sy,dx,dy,w,h,mode,mask=[self.rg(r) for r in db.D]
            stride,rows,depth=self.spec[a0]
            assert sx==dx and sx%16==0 and 0<w<=self.w-sx and sy==dy and 0<h<=self.h-sy
            assert mode==0xc0 and mask==(1<<depth)-1
            if a1==db.BMP1:
                self.runs.append((sy,h));self.rects.append((sx,sy,w,h))
            else:assert (sx,sy,w,h)==(0,0,self.w,self.h)
            self.pending_copy=(a0,a1,sx,sy,w,h)
            out=depth-1 if self.fail_run and len(self.runs)==self.fail_run and a1==db.BMP1 else depth
        elif op=='wait' and self.pending_copy:
            self.sealed(); assert a6==db.GFX
            src,dst,x0,y0,w,h=self.pending_copy
            stride,rows,depth=self.spec[src]
            dstride,drows,ddepth=self.spec[dst]
            assert rows==drows and depth==ddepth
            full,tail=divmod(w,8)
            for i in range(depth):
                sp=self.get(src+8+4*i);dp=self.get(dst+8+4*i)
                for y in range(y0,y0+h):
                    if full:m.mem_write(dp+y*dstride+x0//8,bytes(m.mem_read(sp+y*stride+x0//8,full)))
                    if tail:
                        mask=(0xff<<(8-tail))&0xff
                        x=m.mem_read(sp+y*stride+x0//8+full,1)[0];z=m.mem_read(dp+y*dstride+x0//8+full,1)[0]
                        m.mem_write(dp+y*dstride+x0//8+full,bytes([(z&~mask)|(x&mask)]))
            self.pending_copy=None;self.copies+=1;out=0
            if self.fault=='witness' and dst==db.BMP1:self.write_copper('ptr')
        else:return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)
    def lookup(self,m,addr,size,user):
        # AGAPIC fixture follows DPF1 lookup (Bob cache uses node lookup).
        if self.rg(db.D[0])==10:
            return b.r4.r3.dpf1.Machine.lookup(self,m,addr,size,user)
        return super().lookup(m,addr,size,user)
    def invoke(self,name,args=(),expected=1):
        if name!='aga swap':return Public.invoke(self,name,args,expected)
        parity=self.c(620); front=self.page(db.BMP1); source=self.page(self.c(108))
        self.case=self.case or b.r4.CASES[self.completed_swaps%len(b.r4.CASES)]
        self.beams=[];self.runs=[];self.rects=[];start=len(self.events);tofs=self.tofs
        Public.invoke(self,name,args,expected)
        seen=self.events[start:]
        if expected==1:
            assert self.runs==sorted(set(self.runs)) and len(self.runs)<=4
            assert self.c(620)==parity^1 and len(self.beams)==2 and self.c(140)==1
            assert 'bottom' in seen and seen[len(seen)-1-seen[::-1].index('bottom'):].count('tof')==int(self.case[2])
            actual=self.page(db.BMP1)
            stride,rows,depth=self.spec[db.BMP1];full,tail=divmod(self.w,8)
            for p in range(depth):
                for y in range(self.h):
                    at=y*stride
                    assert actual[p][at:at+full]==source[p][at:at+full],(parity,self.runs,p,y)
                    if tail:
                        mask=(0xff<<(8-tail))&0xff
                        assert actual[p][at+full]==((source[p][at+full]&mask)|(front[p][at+full]&~mask))
        else:
            assert self.c(620)==parity and self.c(180)==2
            self.sealed()
        assert not self.pending_copy
        self.completed_swaps+=1;self.case=None

def main(vasm):
    image=build(vasm)
    class Open(b.r4.r3.Open):context_size=744
    for compiled in (False,True):
        for l1,l2 in product(range(1,5),repeat=2):
            q=Open(image,compiled,l1,l2)
            q.invoke('aga dual playfield open',(320,256,1<<l1,1<<l2,0x440),1)
            q.invoke('aga screen close');q.check_closed()
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            w,h=((81,69),(320,256),(641,400))[(l1+l2)%3]
            q=Machine(image,layout,l1,l2,w,h)
            q.invoke('aga double buffer');assert q.row_alloc and q.x_alloc
            q.invoke('aga playfield select',(2,));q.invoke('aga blit fill',(0,0,10,10,1))
            q.invoke('aga playfield select',(1,))
            for _ in range(2):
                q.invoke('aga blit clear',(0,0,w,h));q.invoke('aga swap')
            q.invoke('aga swap');assert q.runs==[]
            q.invoke('aga blit line',(0,3,15,7,1))
            q.invoke('aga blit quad',(2,20,20,21,18,24,2,23,1))
            q.invoke('aga swap');assert q.rects==[(0,3,16,5),(0,20,32,5)],q.rects
            q.invoke('aga swap');assert q.rects==[(0,3,16,5),(0,20,32,5)]
            for _ in range(2):
                q.invoke('aga blit clear',(0,0,w,30));q.invoke('aga swap')
            q.invoke('aga swap');assert q.runs==[]
            q.invoke('aga blit fill',(2,2,16,8,1))
            q.invoke('aga bob bank',(28,));q.invoke('get aga bob',(1,2,2,17,9))
            q.invoke('aga bob blit',(1,-3,h-4));q.invoke('aga swap')
            assert q.runs==[(2,8),(h-4,4)],q.runs
            # AGAPIC crop marks only destination rows, full image fallback.
            q.bank(encode_image(16,8,1,bytes([1])*128,bytes([1])*128,version=2,mode_id=0x440))
            q.invoke('aga image region',(10,0,0,16,8,3,40,0))
            q.invoke('aga swap');assert q.runs==[(2,8),(40,8),(h-4,4)],q.runs
            q.invoke('aga bank image draw',(10,0,0,0))
            q.invoke('aga swap');assert q.runs==[(0,h)]
            # Fragmentation fallback, followed by recovery after both clears.
            for _ in range(2):
                q.invoke('aga blit clear',(0,0,w,h));q.invoke('aga swap')
            for y in range(0,10,2):q.invoke('aga blit fill',(0,y,1,1,1))
            q.invoke('aga swap');assert q.runs==[(0,h)]
            # Word-aligned right edge, disjoint X within one group,
            # then repeated alternating edits with independent pixel oracle.
            for _ in range(2):
                q.invoke('aga blit clear',(0,0,w,h));q.invoke('aga swap')
            q.invoke('aga blit fill',(w-5,20,5,3,1));q.invoke('aga swap')
            assert q.rects==[((w-5)&~15,20,w-((w-5)&~15),3)],q.rects
            q.invoke('aga blit fill',(1,24,2,2,1));q.invoke('aga swap')
            assert all(x==0 and rw==w for x,y,rw,rh in q.rects),q.rects
            for i in range(10):
                x=(i*19)%(w-8);y=(i*13)%(h-8)
                q.invoke('aga blit fill',(x,y,8,7,1))
                q.invoke('aga blit clear',((x+3)%(w-5),y,5,4))
                q.invoke('aga swap')
            q.invoke('aga screen close');assert q.context_freed and not q.row_alloc and not q.x_alloc
            print('DPF2F_CPU_PASS',layout,l1,l2,w,h,flush=True)
        # Initial pages intentionally differ (page0 clear, page1 original).
        # Test alternating them before any explicit clear, with interlace.
        q=Machine(image,layout,1,3,641,400);q.lace=True;q.write_copper()
        q.invoke('aga double buffer')
        for _ in range(3):q.invoke('aga swap');assert q.runs==[(0,400)]
        for _ in range(2):q.invoke('aga blit clear',(0,0,641,400));q.invoke('aga swap')
        q.invoke('aga swap');assert not q.runs
        q.invoke('aga blit line',(-10,3,20,7,1));q.invoke('aga swap')
        assert q.runs==[(3,5)]
        q.invoke('aga blit fill',(0,2147483647,1,1,1),0)
        q.invoke('aga blit line',(0,-2147483648,1,-2147483648,1),0)
        q.invoke('aga swap')
        q.invoke('aga screen close');assert q.context_freed and not q.row_alloc and not q.x_alloc
        q=Machine(image,layout,4,4,320,256);q.row_fail=True
        q.invoke('aga double buffer');q.invoke('aga swap');assert q.runs==[(0,256)]
        q.invoke('aga screen close');assert q.context_freed
        q=Machine(image,layout,4,4,320,256);q.x_fail=True
        q.invoke('aga double buffer');assert q.row_alloc and not q.x_alloc
        for _ in range(2):q.invoke('aga blit clear',(0,0,320,256));q.invoke('aga swap')
        q.invoke('aga blit fill',(32,8,10,3,1));q.invoke('aga swap')
        assert q.rects==[(0,8,320,3)]
        q.invoke('aga screen close');assert q.context_freed
        for fail in ('short','witness'):
            q=Machine(image,layout,4,4,320,256);q.invoke('aga double buffer')
            for _ in range(2):q.invoke('aga blit clear',(0,0,320,256));q.invoke('aga swap')
            q.invoke('aga blit fill',(0,2,10,2,1));q.invoke('aga blit fill',(0,40,10,2,1))
            previous=bytes(q.m.mem_read(ROWBUF,256))
            xprevious=bytes(q.m.mem_read(XBUF,256))
            if fail=='short':q.fail_run=2
            else:q.fault='witness'
            q.invoke('aga swap',expected=0)
            assert bytes(q.m.mem_read(ROWBUF,256))==previous
            assert bytes(q.m.mem_read(XBUF,256))==xprevious
            q.invoke('aga screen close');assert not q.context_freed and q.row_alloc
    print('HWARF_DPF2F_PASS 32 Open/Close, 32 mixed-depth lifecycles, 2 interlace/initial/edge lifecycles, no-copy, partial, fragmentation, allocation fallback, sticky DMA/witness faults')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
