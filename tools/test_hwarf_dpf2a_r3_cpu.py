#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact R3 AP20 routes, fixed PF1, detached pages and modeled Blitter."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack
from build_hwarf_dpf2a_r3_in_memory import build
import test_hwarf_dpf1_cpu as dpf1

db = dpf1.db
STAGE2 = 0x5d000
DB = (db.ALT, STAGE2, db.ALT2)
db.V[db.GFX-30] = 'copy'

class Machine(dpf1.Machine):
    def __init__(self, image, layout, l1, l2, w, h):
        super().__init__(image, layout, l1, l2, w, h)
        stride, rows, depth = self.spec[db.ALT]
        size = stride * rows
        planes = [0x900000 + i*(size+64) for i in range(depth)]
        self.m.mem_write(STAGE2,pack('>HHBBH8I',stride,rows,0,depth,0,*planes,*([0]*(8-depth))))
        self.spec[STAGE2] = stride,rows,depth
        self.allocations = []
        self.pending_copy = None
        self.copies = 0
        self.alloc_attempts = 0

    def pages(self):
        return {bm:self.page(bm) for bm in (*db.BM,STAGE2)}

    def os(self,m,addr,*args):
        op = db.V[addr]
        a0,a1,a2,a6 = [self.rg(db.A[i]) for i in (0,1,2,6)]
        out = 0
        if op == 'alloc':
            assert a6 == db.GFX and not self.forbidden and a0 == 0
            n = self.alloc_attempts; self.alloc_attempts += 1
            assert n < 3
            if self.fault == f'alloc{n}':
                out = 0
            else:
                bm = DB[n]
                stride,rows,depth = self.spec[bm]
                assert self.rg(db.D[0]) <= stride*8
                assert [self.rg(x) for x in db.D[1:4]] == [rows,depth,3]
                if self.fault=='alias' and n==1:
                    out=db.ALT
                else:
                    self.allocations.append(bm); out=bm
                    if bm==db.ALT2: self.alloc2=True
                    for i in range(depth):
                        m.mem_write(self.get(bm+8+4*i),bytes(stride*rows))
        elif op == 'copy':
            assert a6==db.GFX and not self.forbidden and a2==0
            self.sealed(); assert not self.pending_copy and not self.ports and not self.buffers
            assert self.get(db.RAS1+4)==db.BMP1
            assert (a0,a1) in ((db.BMP1,STAGE2),(db.ALT,db.BMP1),(STAGE2,db.BMP1))
            assert [self.rg(x) for x in db.D[:4]]==[0]*4
            stride,rows,depth=self.spec[a0]
            assert [self.rg(x) for x in db.D[4:8]]==[self.w,self.h,0xc0,(1<<depth)-1]
            self.pending_copy=a0,a1
            out=depth-1 if self.fault=='shortcopy' and a1==db.BMP1 else depth
        elif op == 'wait' and self.pending_copy:
            self.sealed(); assert a6==db.GFX
            src,dst=self.pending_copy
            stride,rows,depth=self.spec[src]
            dstride,drows,ddepth=self.spec[dst]
            assert rows==drows and depth==ddepth
            full,tail=divmod(self.w,8)
            for i in range(depth):
                sp=self.get(src+8+4*i); dp=self.get(dst+8+4*i)
                for y in range(self.h):
                    if full: m.mem_write(dp+y*dstride,bytes(m.mem_read(sp+y*stride,full)))
                    if tail:
                        mask=(0xff<<(8-tail))&0xff
                        x=m.mem_read(sp+y*stride+full,1)[0]
                        z=m.mem_read(dp+y*dstride+full,1)[0]
                        m.mem_write(dp+y*dstride+full,bytes([(z&~mask)|(x&mask)]))
            self.pending_copy=None; self.copies+=1
            if self.fault=='witness' and dst==db.BMP1: self.write_copper('ptr')
        elif op=='free' and a0 in (db.ALT,STAGE2):
            assert a6==db.GFX and not self.forbidden and self.screen_alive
            assert self.get(db.RAS1+4)==db.BMP1 and not self.pending_copy
            self.sealed(); self.allocations.remove(a0)
        elif op=='free' and a0==db.ALT2 and self.screen_alive:
            # Clean-open rollback before any PF2 publication.
            assert not self.c(192) and not self.pending_copy
            self.allocations.remove(a0); self.alloc2=False
        elif op=='free' and a0==db.ALT2:
            self.allocations.remove(a0)
            return super().os(m,addr,*args)
        elif op=='freemem':
            assert self.rg(db.D[0])==624 and not self.allocations
            return super().os(m,addr,*args)
        elif op in ('swap','scroll','allocsb','freesb','newport','delport'):
            raise AssertionError(('R3 must not use CSB/DBI',op))
        else:
            return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)


class Open(dpf1.r3.Open):
    context_size=624


def main(vasm, builder=build, machine=Machine, label="R3"):
    image=builder(vasm); assert image==builder(vasm)
    for compiled in (False,True):
        for l1,l2 in product(range(1,5),repeat=2):
            q=Open(image,compiled,l1,l2)
            q.invoke('aga dual playfield open',(320,256,1<<l1,1<<l2,0x440),1)
            q.invoke('aga screen close'); q.check_closed()
    print(f'HWARF_DPF2A_{label}_CONTEXT_PASS 32 public Open/Close, exact 624-byte context')
    frames=0
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            w,h=((81,69),(320,256),(641,400))[(l1+l2)%3]
            q=machine(image,layout,l1,l2,w,h)
            q.invoke('aga double buffer'); assert q.c(108)==db.ALT and q.c(140)==1
            q.invoke('aga playfield select',(2,)); q.invoke('aga blit fill',(5,6,40,30,1))
            q.invoke('aga playfield select',(1,))
            for n in range(8):
                bm=(db.ALT,STAGE2)[n%2]; assert q.c(108)==bm
                # Seed every physical row with distinct data, then exercise real public Fill.
                stride,rows,depth=q.spec[bm]
                for i in range(l1):
                    q.m.mem_write(q.get(bm+8+4*i),bytes([(n*17+i*31+1)&255])*(stride*rows))
                q.invoke('aga blit fill',(1,2,3,2,n%(1<<l1)))
                expected=q.page(bm); front=q.page(db.BMP1)
                q.invoke('aga swap'); frames+=1
                actual=q.page(db.BMP1)
                stride,rows,depth=q.spec[bm]
                full,tail=divmod(w,8)
                for plane in range(depth):
                    for y in range(h):
                        at=y*stride
                        assert actual[plane][at:at+full]==expected[plane][at:at+full]
                        if tail:
                            mask=(0xff<<(8-tail))&0xff
                            assert actual[plane][at+full]==((expected[plane][at+full]&mask)|(front[plane][at+full]&~mask))
                assert q.get(db.RAS1+4)==db.BMP1 and q.c(184)==0
                assert not q.pending_copy and q.c(140)==1 and q.c(176)==0
            q.invoke('aga screen close')
            assert q.context_freed and not q.allocations and q.copies==9 and q.rebuilds==3,(q.context_freed,q.allocations,q.copies,q.rebuilds,q.events[-20:])
        for fault in ('alloc0','alloc1','alloc2','alias'):
            q=machine(image,layout,4,4,320,256); q.fault=fault
            # Diagnostic guards return signed negative detail at Open; check actual state.
            q.invoke('aga double buffer',expected={'alloc0':0,'alloc1':0,'alloc2':-130000,'alias':-1000000}[fault])
            assert q.c(180)==(2 if fault=='alias' else 0)
            if fault!='alias':
                assert not q.allocations and not q.pending_copy
            q.sealed()
        for fault in ('shortcopy','witness'):
            q=machine(image,layout,4,4,320,256); q.invoke('aga double buffer'); q.fault=fault
            q.invoke('aga swap',expected=0)
            assert q.c(180)==2 and not q.pending_copy and len(q.allocations)==3
            q.sealed(); q.invoke('aga screen close'); assert not q.context_freed
    print(f'HWARF_DPF2A_{label}_FIXED_FRONT_PASS',frames,'copies, 32 lifecycles, 8 allocation guards, 4 sticky faults')
    dpf1.main(vasm,builder=builder,machine=machine)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
