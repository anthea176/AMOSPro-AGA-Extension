#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact AP20 runtime/direct, modeled graphics.library bitmap text and CPU oracle.
No physical glyph rendering, real AMOS Compiler or runtime claims."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack,unpack
from test_m21_g3c1_cpu import Machine as Parent, db, oracle
from build_m21_g4a_in_memory import build

TEXT='aga text'
STR=0x7b000
FONT=0x7c000
LOC=FONT+64
SPACE=LOC+1040
KERN=SPACE+512

def glyph(i,j):
    return i%6<5 and (i+2*j)%3!=0

def expected(planes,pitch,depth,x,y,n,pen):
    return oracle(planes,pitch,depth,(x,y-6,n*6,8),
        lambda p,i,j:(pen>>p)&1 if glyph(i,j) else
        (planes[p][(y-6+j)*pitch+(x+i)//8]>>(7-(x+i)%8))&1)

class Machine(Parent):
    extra_entries=Parent.extra_entries+(TEXT,)
    def __init__(self,*args):
        self.texts=0;self.tpending=None;self.font=True;self.extent=None
        self.after_extent=None;self.proportional=False;self.textwaits=0
        self.blocked=None
        db.V.update({db.GFX-690:'extent',db.GFX-240:'move',db.GFX-60:'text'})
        super().__init__(*args)
        f=bytearray(64)
        f[20:28]=pack('>HBBHH',8,0,0,6,6)
        f[32:34]=b'\x00\xff';f[40:44]=pack('>I',LOC)
        self.m.mem_write(FONT,bytes(f))
        self.m.mem_write(LOC,pack('>HH',0,5)*257)
        self.m.mem_write(SPACE,pack('>h',6)*257)
        self.m.mem_write(KERN,pack('>h',0)*257)
    def string(self,s):
        self.m.mem_write(STR,pack('>H',len(s))+s)
        return STR
    def os(self,m,addr,*args):
        op=db.V[addr]
        a0,a1,a2,a6=[self.rg(db.A[i]) for i in (0,1,2,6)]
        d0,d1=[self.rg(db.D[i]) for i in (0,1)]
        out=0
        if op=='chip' and (STR<=a1<STR+1024 or a1==self.blocked):
            out=int(a1!=self.blocked)
        elif op=='initrp':
            assert a6==db.GFX and not self.tpending
            self.rp=a1
            m.mem_write(a1,bytes(128));m.mem_write(a1+24,b'\xff')
            self.put(a1+52,FONT if self.font else 0)
        elif op in ('extent','apen','drmd','move','text'):
            assert a6==db.GFX and a1==self.rp
            pitch,rows,depth,ptr=self.bitmap(self.get(a1+4))
            pf=self.c(104);bm=self.c(108 if pf==1 else 144)
            assert depth==self.c(572 if pf==1 else 576)
            assert tuple(ptr)==tuple(self.get(bm+8+4*p) for p in range(depth))
            assert (pitch,rows)==self.spec[bm][:2]
            assert self.get(a1)==0 and m.mem_read(a1+24,1)==b'\xff'
            if op=='extent':
                assert a0==STR+2 and 0<d0<=32767
                m.mem_write(a2,pack('>hh4h',*(self.extent or (d0*6,8,0,-6,d0*6-1,1))))
                if self.after_extent:self.after_extent()
                out=d0*6
            elif op=='apen':
                assert 0<=d0<1<<depth;self.pen=d0
            elif op=='drmd':
                assert d0==0
            elif op=='move':
                self.xy=d0,d1
            else:
                assert a0==STR+2 and self.events[-3:]==['apen','drmd','move'], (hex(a0),self.events[-12:])
                assert not self.tpending
                self.tpending=(bm,pitch,depth,ptr,*self.xy,d0,self.pen)
                self.texts+=1
        elif op=='wait' and self.tpending:
            bm,pitch,depth,ptr,x,y,n,pen=self.tpending
            outplanes=expected(self.page(bm),pitch,depth,x,y,n,pen)
            for p in range(depth):m.mem_write(ptr[p],outplanes[p])
            self.tpending=None;self.textwaits+=1;self.waits+=1
        else:return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)
    def deny(self,args,ctx=True):
        before=self.pages();state=bytes(self.m.mem_read(db.CTX,848))
        colors=self.colors[:];start=(self.waits,self.texts)
        self.invoke(TEXT,args,0)
        assert self.pages()==before and colors==self.colors and start==(self.waits,self.texts)
        if ctx:assert bytes(self.m.mem_read(db.CTX,848))==state

def route_gate(image):
    """Stop at actual mono or DPF destination, preserving all AP20 registers."""
    from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN
    from unicorn.m68k_const import UC_CPU_M68K_M68020,UC_M68K_REG_PC,UC_M68K_REG_SR
    from compiler_relocation import unpack_ap20
    from compiler_bridge_v2_probe import DISPATCH_V2
    from test_m21_g3a_banks_cpu import BASE,PUB,STUB,STATE,OWNER,AMOS,STACK
    _,p,_=unpack_ap20(image)
    for layout,live in product(('runtime','direct'),(False,True)):
        m=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        m.ctl_set_cpu_model(UC_CPU_M68K_M68020);m.mem_map(0,0x100000)
        m.mem_write(BASE,p[146]);m.mem_write(PUB,p[280])
        stub=pack('>HhHH',0x6100,BASE-STUB-2,0x324e,0x4e75) if layout=='runtime' else pack('>HIHH',0x4eb9,BASE,0x324e,0x4e75)
        m.mem_write(STUB,stub)
        put=lambda a,v:m.mem_write(a,pack('>I',v))
        put(AMOS+456,STATE);put(STATE+64926,OWNER if live else 0);put(OWNER+540,PUB+42)
        for i,r in enumerate(db.A+db.D):m.reg_write(r,0x12340000+i)
        m.reg_write(UC_M68K_REG_SR,0);m.reg_write(db.A[5],AMOS);m.reg_write(db.A[7],STACK)
        keep={r:m.reg_read(r) for r in db.D+db.A[:7]}
        dest=PUB+42118 if live else BASE+len(DISPATCH_V2)+0x324e
        m.emu_start(STUB,dest,count=1000)
        assert m.reg_read(UC_M68K_REG_PC)==dest
        assert all(m.reg_read(r)==v for r,v in keep.items())
        assert m.reg_read(db.A[7])==STACK-4
    print('M21_G4A_GATE_PASS 4 exact destinations')

def run(image):
    route_gate(image)
    good=bad=0
    for layout,d1,d2 in product(('runtime','direct'),range(1,5),range(1,5)):
        q=Machine(image,layout,d1,d2,81,69)
        s=q.string(b'AGA')
        q.deny((4,9,1,s));bad+=1
        q.invoke('aga double buffer')
        for pf,depth in ((1,d1),(2,d2)):
            q.invoke('aga playfield select',(pf,))
            bm=q.c(108 if pf==1 else 144)
            pitch,rows,physical=q.spec[bm]
            for p in range(physical):
                q.m.mem_write(q.get(bm+8+4*p),bytes((i*37+p*71+13)&255 for i in range(pitch*rows)))
            for proportional in (False,True):
                q.m.mem_write(FONT+44,pack('>II',SPACE,KERN) if proportional else bytes(8))
                for x,y,pen in ((1,6,0),(63,67,(1<<depth)-1)):
                    before=q.pages();colors=q.colors[:];start=(q.waits,q.texts,q.textwaits)
                    before[bm]=expected(before[bm],pitch,depth,x,y,3,pen)
                    q.invoke(TEXT,(x,y,pen,s))
                    assert q.pages()==before and q.colors==colors
                    assert (q.waits,q.texts,q.textwaits)==tuple(a+b for a,b in zip(start,(2,1,1)))
                    if pf==2:assert q.c(188)==1
                    good+=1
            for args in ((-1,8,0,s),(0,-1,0,s),(0,5,0,s),(64,8,0,s),(0,68,0,s),(0,8,-1,s),(0,8,1<<depth,s),(0,8,0,0),(0,8,0,s+1)):
                q.deny(args);bad+=1
            q.string(b'');q.deny((1,8,0,s));bad+=1
            q.string(b'x'*129);q.deny((1,8,0,s));bad+=1
            q.m.mem_write(STR,pack('>H',32768));q.deny((1,8,0,s));bad+=1
            q.string(b'AGA')
            q.blocked=s+4;q.deny((1,8,0,s));bad+=1;q.blocked=None
            q.font=False;q.deny((1,8,0,s));bad+=1;q.font=True
            q.m.mem_write(FONT+22,b'\x40');q.deny((1,8,0,s));bad+=1;q.m.mem_write(FONT+22,b'\0')
            q.m.mem_write(SPACE,pack('>h',-32768)*257);q.deny((1,8,0,s));bad+=1;q.m.mem_write(SPACE,pack('>h',6)*257)
            q.extent=(18,8,-2,-6,17,1);q.deny((1,8,0,s));bad+=1;q.extent=None
            gen=q.c(100);q.after_extent=lambda:q.ctx(100,gen+1)
            q.deny((1,8,0,s),ctx=False);bad+=1;q.ctx(100,gen);q.after_extent=None
            q.ctx(744,1);q.ctx(828,20);q.ctx(780,10)
            if pf==1:q.deny((1,25,0,s));bad+=1
            else:
                q.invoke(TEXT,(1,25,0,s));good+=1
            q.ctx(744,0);q.ctx(828,0);q.ctx(780,0)
        q.invoke('aga swap');q.invoke('aga playfield select',(2,));q.deny((1,8,0,s));bad+=1
        q.invoke('aga screen close')
    # Isolated PF1 publication after both initially dirty pages are clean.
    # Also prove >128 characters remain accepted when geometry permits.
    for layout in ('runtime','direct'):
        q=Machine(image,layout,2,4,1024,69)
        q.invoke('aga double buffer');q.invoke('aga playfield select',(1,))
        for _ in range(2):
            q.invoke('aga blit clear',(0,0,q.w,q.h));q.invoke('aga swap')
        q.invoke('aga swap');assert not q.runs
        q.m.mem_write(FONT+32,b'AZ') # fallback entry outside advertised range
        s=q.string(b'A!'*65);bm=q.c(108);pitch=q.spec[bm][0]
        before=q.pages();before[bm]=expected(before[bm],pitch,2,16,30,130,3)
        q.invoke(TEXT,(16,30,3,s));assert q.pages()==before
        q.invoke('aga swap');assert q.rects==[(16,24,784,8)],q.rects
        q.invoke('aga screen close');good+=1
    print('M21_G4A_CPU_PASS',good,'draws',bad,'refusals; 16 depth pairs, two layouts')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    run(build(a.vasm.resolve()))
