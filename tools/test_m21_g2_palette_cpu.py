#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact G2A AP20 runtime/direct paths; modeled Exec/Gfx, no real raster claims."""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import pack, unpack
from unicorn import UC_HOOK_CODE
from build_hwarf_scroll50_in_memory import build
from compiler_relocation import unpack_ap20
from m19_g5_agapic_test_support import encode_image
from test_hwarf_scroll50_cpu import Machine as ScrollMachine, db, f

APPLY='aga bank palette apply'
FADE='aga bank palette fade'
APTR='aga palette bank apply'
FPTR='aga fade to bank'
BLACK='aga fade to black'
WHITE='aga fade to white'
BANK=10
NODE=0xe00000
START=NODE+24
SCRATCH=0xb50000

class Machine(ScrollMachine):
    extra_entries=ScrollMachine.extra_entries+(APPLY,FADE,APTR,FPTR,BLACK,WHITE)
    def __init__(self,image,layout,l1,l2,w=64,h=32):
        self.colors=[tuple((i*0x1020304+j*0x1010101)&0xffffffff for j in range(3)) for i in range(256)]
        self.loads=[]; self.reads=[]; self.scratch=0; self.fail_alloc=False
        self.mode=0x440
        db.V.update({db.GFX-882:'g2load',db.GFX-900:'g2get',db.GFX-792:'g2mode'})
        super().__init__(image,layout,l1,l2,w,h)
    def fixture(self,raw,label=b'AGAPAL  '):
        self.put(f.b.HEAD,NODE)
        self.m.mem_write(NODE,pack('>IIIHH8s',0,len(raw)+16,BANK,1,0,label)+raw)
        return bytes(self.m.mem_read(NODE,24+len(raw)))
    def lookup(self,m,addr,size,user):
        n=self.find(self.rg(db.D[0]))
        m.reg_write(db.A[0],n+24 if n else 0)
        m.reg_write(db.D[0],int(bool(n)))
        m.reg_write(db.D[1],0xdeadbeef)
        m.reg_write(db.A[1],0xbad100)
    def os(self,m,addr,*args):
        op=db.V[addr]
        a0,a1,a6=[self.rg(db.A[i]) for i in (0,1,6)]
        if op=='allocvec':
            assert a6==db.EXEC and not self.scratch and self.rg(db.D[1])==1
            n=self.rg(db.D[0]); assert 0<n<=680
            out=0
            if not self.fail_alloc:
                self.scratch=n;out=SCRATCH
                m.mem_write(out-8,b'Z'*8+bytes([0xa5])*n+b'Z'*8)
        elif op=='freevec' and a1==SCRATCH:
            assert self.scratch and a6==db.EXEC
            assert bytes(m.mem_read(a1-8,8))==bytes(m.mem_read(a1+self.scratch,8))==b'Z'*8
            self.scratch=0;out=0
        elif op=='g2load':
            assert a6==db.GFX and a0==db.SCREEN+44 and a1==SCRATCH and self.scratch
            count,first=unpack('>HH',m.mem_read(a1,4))
            assert 0<count<=16 and 0<=first<32 and first+count<=32
            assert self.get(a1+4+12*count)==0
            vals=[unpack('>III',m.mem_read(a1+4+12*i,12)) for i in range(count)]
            self.colors[first:first+count]=vals
            self.loads.append((first,tuple(vals)));out=0
        elif op=='g2get':
            assert a6==db.GFX and a0==self.c(512) and self.scratch
            first,count=[self.rg(db.D[i]) for i in (0,1)]
            assert 0<count<=16 and 0<=first<32 and first+count<=32
            assert SCRATCH<=a1 and a1+12*count<=SCRATCH+self.scratch
            m.mem_write(a1,b''.join(pack('>III',*rgb) for rgb in self.colors[first:first+count]))
            self.reads.append((first,count));out=0
        elif op=='g2mode':
            assert a6==db.GFX and a0==db.SCREEN+44
            out=self.mode
        else:return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)

def agapal(rgb,slot=1):
    slots=2
    raw=bytearray(16+776*slots)
    raw[:16]=pack('>4sHHHHI',b'AGAP',0x414c,1,slots,0,0)
    for i in range(slots):
        off=16+8*slots+768*i
        raw[16+8*i:24+8*i]=pack('>IHH',off,len(rgb) if i==slot else 0,0)
        if i==slot:raw[off:off+3*len(rgb)]=bytes(c for triplet in rgb for c in triplet)
    return bytes(raw)

def replica(rgb):
    return tuple(c*0x01010101 for c in rgb)

def expected_frames(before,target,vbl):
    if not vbl:return [tuple(replica(v) for v in target)]
    rows=[]
    for step in range(1,vbl+1):
        if step==vbl:rows.append(tuple(replica(v) for v in target));continue
        row=[]
        for src,dst in zip(before,target):
            acc=[]
            for x,y in zip(src,dst):
                x>>=24
                delta=(y-x)*256
                dd=(abs(delta)//vbl)*(-1 if delta<0 else 1)
                acc.append(((x*256+step*dd)>>8)*0x01010101)
            row.append(tuple(acc))
        rows.append(tuple(row))
    return rows

def check(q,name,args,first,target,vbl=0,expected=1,bank=None):
    before=q.colors[:]; pages=q.pages(); loads=len(q.loads); reads=len(q.reads)
    tofs=q.tofs; events=len(q.events);parity=q.c(620)
    q.invoke(name,args,expected)
    assert q.pages()==pages and q.c(620)==parity and not q.scratch
    if bank is not None:assert bytes(q.m.mem_read(NODE,len(bank)))==bank
    if not expected:
        assert q.colors==before and len(q.loads)==loads and len(q.reads)==reads and q.tofs==tofs
        return
    n=len(target)
    frames=expected_frames(before[first:first+n],target,vbl)
    assert q.loads[loads:]==[(first,row) for row in frames],(name,first,vbl,q.loads[loads:][:1],frames[:1])
    assert q.colors[:first]==before[:first] and q.colors[first+n:]==before[first+n:]
    assert q.reads[reads:]==([(first,n)] if vbl>1 else [])
    assert q.tofs-tofs==vbl
    assert q.events[events:].count('g2load')==(vbl or 1)
    if vbl:
        assert [x for x in q.events[events:] if x in ('tof','g2load')]==['tof','g2load']*vbl

def main(vasm,image_path=None, g2b=False):
    image=image_path.read_bytes() if image_path else build(vasm,palette_g2=True,palette_g2b=g2b)
    old=build(vasm)
    t,p,n=unpack_ap20(image); ot,op,on=unpack_ap20(old)
    assert t==ot and p[:-3]==op[:-3] and p[-2:]==op[-2:]==[b'',b'']
    assert n==on.replace(b'alpha.38SCROLL50R2',b'alpha.40G2B' if g2b else b'alpha.39G2A')
    checks=0
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            q=Machine(image,layout,l1,l2)
            for pf,logical in ((1,l1),(2,l2)):
                q.invoke('aga playfield select',(pf,))
                first=(pf-1)*16;cap=1<<logical
                target=[((i*37+3)&255,(i*71+17)&255,(255-i*19)&255) for i in range(cap)]
                bank=q.fixture(agapal(target))
                check(q,APPLY,(BANK,1),first,target,bank=bank)
                check(q,APTR,(START,1),first,target,bank=bank)
                for v in (1,2,25,50,255):
                    check(q,BLACK,(v,),first,[(0,0,0)]*cap,v)
                    check(q,FADE,(BANK,1,v),first,target,v,bank=bank)
                check(q,WHITE,(2,),first,[(255,255,255)]*cap,2)
                check(q,FPTR,(START,1,25),first,target,25,bank=bank)
                partial=target[:1];bank=q.fixture(agapal(partial))
                check(q,APPLY,(BANK,1),first,partial,bank=bank)
                check(q,FADE,(BANK,1,2),first,partial,2,bank=bank)
                for name,args in ((APPLY,(BANK,0)),(APPLY,(11,1)),(APPLY,(BANK,256)),(APTR,(START+2,1)),(BLACK,(0,)),(WHITE,(-1,)),(FADE,(BANK,1,256))):
                    check(q,name,args,first,[],expected=0,bank=bank)
                oversized=q.fixture(agapal(target+[(0,0,0)]))
                check(q,APPLY,(BANK,1),first,[],expected=0,bank=oversized)
                q.fail_alloc=True
                check(q,BLACK,(2,),first,[],expected=0)
                q.fail_alloc=False
                # AGAPIC v2 exact local source depth and real ModeID.
                raw=encode_image(8,2,logical,bytes([0])*16,None,version=2,mode_id=0x440)
                palette=[tuple(raw[64+i*3:67+i*3]) for i in range(cap)]
                bank=q.fixture(raw,b'AGAPIC  ')
                check(q,APPLY,(BANK,0),first,palette,bank=bank)
                check(q,FADE,(BANK,0,2),first,palette,2,bank=bank)
                check(q,APTR,(START,0),first,[],expected=0,bank=bank)
                q.mode=0x0
                check(q,APPLY,(BANK,0),first,[],expected=0,bank=bank)
                q.mode=0x440
                q.raw_bases=(8,0)
                check(q,BLACK,(1,),first,[],expected=0)
                q.raw_bases=(16,0)
                checks+=1
    print('M21_G2A_CPU_PASS',len(image),sha256(image).hexdigest(),checks,'PF profiles; exact RGB32 frames, ABI, guards, bank/pages unchanged')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--image',type=Path)
    p.add_argument('--g2b',action='store_true')
    a=p.parse_args()
    main(a.vasm.resolve(),a.image,a.g2b)
