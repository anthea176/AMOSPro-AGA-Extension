#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact G3B1 AP20 runtime/direct, planar pixel oracle, modeled Exec/Gfx."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack
from build_m21_g3b1_in_memory import build
from test_m21_g2b_palette_cpu import Machine as G2B, db

COPY='aga blit copy'
FILL='aga back fill'
PATTERN='aga screen pattern'

class Machine(G2B):
    extra_entries=G2B.extra_entries+(COPY,FILL,PATTERN)
    def __init__(self,*args):
        self.waits=0
        super().__init__(*args)
        self.m.mem_write(db.EXEC+16,pack('>HHH',900,0,40))
    def os(self,m,addr,*args):
        if db.V[addr]=='wait':self.waits+=1
        return super().os(m,addr,*args)

def oracle(planes,stride,depth,rect,source):
    x,y,w,h=rect
    out=list(planes)
    for p in range(depth):
        b=bytearray(planes[p])
        for j in range(h):
            for i in range(w):
                off=(y+j)*stride+(x+i)//8
                mask=128>>((x+i)%8)
                b[off]=(b[off]&~mask)|(mask if source(p,i,j) else 0)
        out[p]=bytes(b)
    return tuple(out)

def run_case(image,layout,l1,l2,w,h):
    q=Machine(image,layout,l1,l2,w,h)
    def denied(name,args=()):
        before=q.pages();colors=q.colors[:];ctx=bytes(q.m.mem_read(db.CTX,848))
        q.alloc_calls=0;waits=q.waits;tofs=q.tofs
        q.invoke(name,args,0)
        assert (q.waits,q.tofs)==(waits,tofs)
        assert q.pages()==before and q.colors==colors and bytes(q.m.mem_read(db.CTX,848))==ctx
        assert not q.g2b_heap
    denied(COPY,(0,0,1,1,3,3));denied(FILL,(0,));denied(PATTERN)
    q.invoke('aga double buffer')
    count=0
    for pf,depth in ((1,l1),(2,l2)):
        q.invoke('aga playfield select',(pf,));desc=108 if pf==1 else 144;bm=q.c(desc)
        stride,rows,physical=q.spec[bm]
        for plane in range(physical):
            q.m.mem_write(q.get(bm+8+4*plane),bytes(((i*37+plane*71+13)&255) for i in range(stride*rows)))
        n=1<<depth
        for sx,sy,dx,dy,cw,ch in ((1,1,7,3,19,8),(7,3,1,1,19,8),(1,3,7,1,19,8),(7,1,1,3,19,8),(1,2,7,2,19,8),(7,2,1,2,19,8),(0,0,w-1,h-1,1,1),(2,2,2,2,7,5),(0,0,1,0,w-1,1)):
            before=q.pages();colors=q.colors[:];start=q.waits;q.alloc_calls=0
            src=before[bm]
            def bit(p,i,j):return (src[p][(sy+j)*stride+(sx+i)//8]>>(7-(sx+i)%8))&1
            before[bm]=oracle(src,stride,depth,(dx,dy,cw,ch),bit)
            q.invoke(COPY,(sx,sy,dx,dy,cw,ch))
            assert q.pages()==before,(layout,l1,l2,pf,(sx,sy,dx,dy,cw,ch))
            assert not q.g2b_heap and colors==q.colors
            assert q.waits-start==int((sx,sy)!=(dx,dy)), (q.waits,start,sx,sy,dx,dy)
            assert q.alloc_calls==int((sx,sy)!=(dx,dy))
            count+=1
        for pen in (0,n-1):
            before=q.pages();colors=q.colors[:];start=q.waits
            before[bm]=oracle(before[bm],stride,depth,(0,0,w,h),lambda p,i,j:(pen>>p)&1)
            q.invoke(FILL,(pen,))
            assert q.pages()==before and q.colors==colors and q.waits-start==1
            count+=1
        before=q.pages();colors=q.colors[:];start=q.waits;q.alloc_calls=0
        before[bm]=oracle(before[bm],stride,depth,(0,0,w,h),lambda p,i,j:((j*n//h)>>p)&1)
        first=0 if pf==1 else 16
        colors[first:first+n]=[tuple(c*0x01010101 for c in (pen*255//(n-1),255-pen*255//(n-1),48)) for pen in range(n)]
        q.invoke(PATTERN)
        assert q.pages()==before and q.colors==colors and q.waits-start==1
        assert not q.g2b_heap and q.alloc_calls==1
        count+=1
        for args in ((-1,0,1,1,3,3),(0,0,1,1,0,3),(0,0,1,1,3,-1),(w-2,0,0,0,3,3),(0,0,w-2,0,3,3),(0,0,0,h-2,3,3),(0,0,0,0,0x7fffffff,1)):
            denied(COPY,args)
        for pen in (-1,n):denied(FILL,(pen,))
        for fault in (desc+28,desc+32):
            old=q.c(fault);q.ctx(fault,0)
            for name,args in ((COPY,(0,0,1,1,3,3)),(FILL,(0,)),(PATTERN,())):denied(name,args)
            q.ctx(fault,old)
        other=144 if pf==1 else 108
        old=q.c(desc);q.ctx(desc,q.c(other))
        for name,args in ((COPY,(0,0,1,1,3,3)),(FILL,(0,)),(PATTERN,())):denied(name,args)
        q.ctx(desc,old)
        if physical>1:
            slot=bm+12;old=q.get(slot);q.put(slot,q.get(bm+8))
            for name,args in ((COPY,(0,0,1,1,3,3)),(FILL,(0,)),(PATTERN,())):denied(name,args)
            q.put(slot,old)
        q.fail_at=1;denied(COPY,(0,0,1,1,3,3));denied(PATTERN);q.fail_at=0
        q.raw_bases=(8,0);denied(PATTERN);q.raw_bases=(16,0)
        mode=q.mode;q.mode=0xdead
        for name,args in ((COPY,(0,0,1,1,3,3)),(FILL,(0,)),(PATTERN,())):denied(name,args)
        q.mode=mode
        if pf==2:assert q.c(188)==1
    q.invoke('aga swap');q.invoke('aga playfield select',(2,))
    denied(COPY,(0,0,1,1,3,3));denied(FILL,(0,));denied(PATTERN)
    q.invoke('aga playfield select',(1,));q.invoke('aga swap');q.invoke('aga screen close')
    return count

def run(image):
    cases=0
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            w,h=((64,32),(81,69),(65,11))[(l1+l2)%3]
            cases+=run_case(image,layout,l1,l2,w,h)
    for layout in ('runtime','direct'):
        cases+=run_case(image,layout,4,2,641,400)
        q=Machine(image,layout,4,4,1,1)
        q.invoke('aga double buffer')
        for pf in (1,2):
            q.invoke('aga playfield select',(pf,));bm=q.c(108 if pf==1 else 144)
            stride,_,_=q.spec[bm]
            before=q.pages();before[bm]=oracle(before[bm],stride,4,(0,0,1,1),lambda p,i,j:1)
            q.invoke(FILL,(15,));assert q.pages()==before
            before[bm]=oracle(before[bm],stride,4,(0,0,1,1),lambda p,i,j:0)
            q.invoke(PATTERN);assert q.pages()==before
            first=0 if pf==1 else 16
            assert q.colors[first:first+16]==[tuple(c*0x01010101 for c in (pen*17,255-pen*17,48)) for pen in range(16)]
            q.invoke(COPY,(0,0,0,0,1,1));assert q.pages()==before
            cases+=3
        q.invoke('aga screen close')
    # Isolate each PF1 dirty transition: after a clean publication, Copy
    # alone must publish the changed rows; fill alone must publish all rows.
    for layout in ('runtime','direct'):
        q=Machine(image,layout,4,2,81,69)
        q.invoke('aga double buffer');q.invoke('aga playfield select',(1,))
        q.invoke(PATTERN);q.invoke('aga swap')
        q.invoke(COPY,(1,1,7,60,19,6));q.invoke('aga swap')
        q.invoke(FILL,(0,));q.invoke('aga swap');q.invoke('aga screen close')
        cases+=3
    print('M21_G3B1_CPU_PASS',cases,'successful operations, 16 logical depth pairs, both layouts, both PFs, overlap, RGB24 and refusals')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args();run(build(a.vasm.resolve()))
