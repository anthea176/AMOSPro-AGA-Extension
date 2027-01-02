#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact candidate against modeled Exec servers and detached DPF DMA.
No real raster timing claim. Real runtime/direct AP20 and IRQ entry executed.
"""
from pathlib import Path
from struct import pack
import argparse
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from build_hwarf_scroll50_in_memory import build
from compiler_relocation import unpack_ap20
from m19_p0a_multi_bob_abk import BobImage,_build
from test_hwarf_dpf_scroll_vbl_cpu import bits
import test_hwarf_dpf2f_cpu as f
db=f.db
db.V[db.EXEC-168]='addint'
db.V[db.EXEC-174]='remint'
def context_size(image):
    if any(x in unpack_ap20(image)[2] for x in (b"alpha.63G5C2P",b"alpha.64G5C2PR2")): return 8340
    if any(t in unpack_ap20(image)[2] for t in (b"alpha.59G5B3C2",b"alpha.60G5B4",b"alpha.61G5C1A",b"alpha.62G5C1B")): return 8332
    if any(x in unpack_ap20(image)[2] for x in (b"alpha.57G5B3B2", b"alpha.58G5B3C1")): return 8324
    if b"alpha.56G5B3B1" in unpack_ap20(image)[2]: return 4164
    if b"alpha.55G5B3A" in unpack_ap20(image)[2]: return 4100
    if b"alpha.54G5B2" in unpack_ap20(image)[2]: return 3056
    if b"alpha.53G5B1" in unpack_ap20(image)[2]: return 2908
    return 860 if any(v in unpack_ap20(image)[2] for v in (b"alpha.49G4B1",b"alpha.50G4B2",b"alpha.51G5A1",b"alpha.52G5A2")) else 848

SC=744
BUF=0xb20000
class Machine(f.Machine):
    extra_entries=f.Machine.extra_entries+('aga scroll start','aga scroll position','aga scroll stop')
    def __init__(self,*args):
        self.context_size=context_size(args[0])
        self.server=0;self.snapshot=0;self.alloc_fail_scroll=False
        super().__init__(*args)
    def os(self,m,addr,*args):
        op=db.V[addr];a1=self.rg(db.A[1]);out=0
        if op=='rowalloc' and self.row_alloc and self.x_alloc:
            assert not self.snapshot and self.rg(db.D[1])==0x10001
            n=self.rg(db.D[0]);assert 0<n<0xe0000
            if not self.alloc_fail_scroll:
                self.snapshot=n;out=BUF;m.mem_write(BUF,bytes(n));m.mem_write(BUF+n,b'GUARD')
        elif op=='freemem' and a1==BUF:
            assert self.snapshot==self.rg(db.D[0]) and not self.server
            assert bytes(m.mem_read(BUF+self.snapshot,5))==b'GUARD'
            self.snapshot=0
        elif op=='addint':
            assert not self.server and self.snapshot and a1==db.CTX+804 and self.rg(db.D[0])==5
            assert self.get(a1+14)==db.CTX+SC
            assert bytes(m.mem_read(a1+8,2))==b"\x02\x6e"
            self.server=a1
        elif op=='remint':
            assert self.server==a1 and self.rg(db.D[0])==5 and self.c(SC)==0
            self.server=0
        elif op=='freemem' and a1==db.CTX:
            assert not self.server and not self.snapshot and self.rg(db.D[0])==self.context_size and not self.x_alloc and not self.row_alloc
            return f.Public.os(self,m,addr,*args)
        else:return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):m.reg_write(r,v)
    def install(self,raw):
        n=0xe00000
        self.put(f.b.HEAD,n)
        self.m.mem_write(n,pack('>IIIHH8s',0,len(raw)+16,28,1,0,b'AGABOBS ')+raw)
    def tick(self,line=0):
        assert self.server
        m=self.m;m.mem_write(0xdff004,pack('>I',line<<8))
        m.reg_write(UC_M68K_REG_SR,0)
        m.reg_write(db.A[1],db.CTX+SC);m.reg_write(db.A[7],db.STACK)
        self.put(db.STACK,db.STOP)
        m.emu_start(self.get(self.server+18),db.STOP,count=100000)
        assert m.reg_read(UC_M68K_REG_PC)==db.STOP
        assert self.rg(db.D[0])==0
    def active_swap(self):
        self.case=(300,12,False);self.beams=[];self.rects=[];self.runs=[]
        f.Public.invoke(self,'aga swap')
        assert all(y+h<=self.c(828) or y>=self.c(828)+self.c(SC+36) for _,y,_,h in self.rects)
        self.case=None

def fixture(w,h,logical,period):
    rows=[[[((x*13+y*7+p*3)^(x//3))&1 for x in range(period)] for y in range(h)] for p in range(logical)]
    count=(period+w-1)//w
    imgs=[]
    for j in range(count):
        raw=b''.join(bits([row[(j*w+x)%period] for x in range(w)]) for plane in rows for row in plane)
        imgs.append(BobImage(j+1,w,h,logical,w//8,raw))
    return _build(tuple(imgs),1),rows

def main(vasm, image_path=None):
    image=image_path.read_bytes() if image_path else build(vasm);cases=0
    from itertools import product
    class Open(f.b.r4.r3.Open):pass
    Open.context_size=context_size(image)
    for compiled in (False,True):
        for l1,l2 in product(range(1,5),repeat=2):
            q=Open(image,compiled,l1,l2)
            q.invoke('aga dual playfield open',(320,256,1<<l1,1<<l2,0x440),1)
            q.invoke('aga screen close');q.check_closed()
    for layout in ('runtime','direct'):
        for w,h,l1,l2,period,bh,y in ((320,256,4,4,2815,8,228),(320,256,4,4,321,8,228),(160,240,2,4,17,5,186),(48,180,1,1,5,3,155)):
            q=Machine(image,layout,l1,l2,w,h)
            q.invoke('aga scroll position',expected=-1)
            q.invoke('aga double buffer')
            q.invoke('aga playfield select',(2,));q.invoke('aga blit fill',(0,0,16,5,1));q.invoke('aga swap')
            q.invoke('aga playfield select',(1,))
            raw,rows=fixture(w,bh,l1,period);q.install(raw)
            q.invoke('aga scroll start',(28,0,period),0)
            q.invoke('aga scroll start',(28,y,period+100000),0)
            q.alloc_fail_scroll=True
            q.invoke('aga scroll start',(28,y,period),0)
            q.alloc_fail_scroll=False
            q.invoke('aga scroll start',(28,y,period))
            q.invoke('aga scroll start',(28,y,period),0)
            assert q.server and q.snapshot
            # Erase source bank immediately: IRQ may only read owned snapshot.
            q.m.mem_write(0xe00000+24,bytes(len(raw)))
            pitch,_,physical=q.spec[db.BMP1]
            offsets=list(range(min(period+2,35)))
            if period>35:offsets += [period-2,period-1,period,period+1]
            for i in offsets:
                q.ctx(SC+4,i%period)
                before=q.page(db.BMP1)
                deadline=q.c(836)>>8
                assert deadline==y-64-(w//8*bh*physical)//16
                q.tick(line=deadline);assert q.page(db.BMP1)==before
                # Deadline-1 deliberately includes late line 32+ for V9.
                q.tick(line=deadline-1 if i%2 else 0);after=q.page(db.BMP1)
                for p in range(physical):
                    expect=bytearray(before[p])
                    for r in range(bh):
                        s=(y+r)*pitch
                        expect[s:s+w//8]=bits([rows[p][r][(i+x)%period] if p<l1 else 0 for x in range(w)])
                    assert after[p]==expect,(layout,w,i,p)
                q.invoke('aga scroll position',expected=i%period)
                cases+=1
                if i==0:
                    # Deliberately dirty the IRQ band and >4 disjoint runs.
                    for ry in (1,3,5,7,9,11,y):
                        q.invoke('aga blit fill',(0,ry,16,1,1))
                    q.active_swap()
                    after_swap=q.page(db.BMP1)
                    assert all(p[y*pitch:(y+bh)*pitch]==a[y*pitch:(y+bh)*pitch] for p,a in zip(after_swap,after))
            q.ctx(SC+4,0)
            for field in range(50):
                q.tick(line=0 if field%2 else min(40,(q.c(836)>>8)-1))
                if field%2==1:
                    q.invoke('aga blit fill',(0,1,16,5,1))
                    q.active_swap()
                q.invoke('aga scroll position',expected=field%period)
            if layout=='runtime':
                q.invoke('aga scroll stop');q.invoke('aga scroll stop')
                q.invoke('aga scroll position',expected=-1)
                assert not q.server and not q.snapshot
                q.invoke('aga blit fill',(0,y,w,bh,1))
                q.invoke('aga swap')
                assert any(ry<=y<ry+rh for _,ry,_,rh in q.rects)
            q.invoke('aga screen close')
            assert q.context_freed and not q.server and not q.snapshot
    print('HWARF_SCROLL50_CPU_PASS',cases,'IRQ pixel frames, 32 Open/Close and eight AP20 lifecycles, deadline boundary, 400 independent fields with 200 swaps, stop/close, allocation failure, band exclusion')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);p.add_argument('--image',type=Path);a=p.parse_args();main(a.vasm.resolve(),a.image)
