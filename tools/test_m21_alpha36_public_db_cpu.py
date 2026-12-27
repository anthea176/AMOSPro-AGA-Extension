#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Run candidate's exact relocated AP20 public DB, palette/graphics and Close.
Prepared owner installed in RAM (public Open separate suite); real dispatcher,
DB, P2a Fill, palette verifier, Close; OS and copper lists modeled only.
"""
import argparse
from pathlib import Path
from struct import pack,unpack,unpack_from
from hashlib import sha256
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
import test_m21_alpha36_db_cpu as db
from build_m21_alpha36_public_in_memory import build,ANCHOR_DELTA
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens

A,D=db.A,db.D
CTX,GFX,INTUI,EXEC=db.CTX,db.GFX,db.INTUI,db.EXEC
AMOS,ARGS,CM=0x74000,0x75000,0x5c000
db.V.update({GFX-708:'vc',EXEC-534:'chip',GFX-198:'initrp',
             GFX-342:'apen',GFX-354:'drmd',GFX-306:'rect',GFX-234:'setrast',
             INTUI-66:'closescreen',EXEC-414:'closelib',EXEC-210:'freemem'})

class Machine(db.Machine):
    extra_entries=()
    def __init__(self,image,layout,w,h,d1,d2,lace=False,fault=''):
        super().__init__(b'\x4e\x75',w,h,d1,d2,lace,fault)
        self.layout=layout
        tok,parts,_=unpack_ap20(image)
        rows={r['name']:r for r in walk_tokens(tok) if r['signature']}
        self.parts=parts
        self.entries={}
        names=('aga double buffer','aga swap','aga playfield select',
               'aga blit fill','aga blit clear','aga screen close','aga screen open')+self.extra_entries
        groups={}
        for name in names:
            r=rows[name]; idx=r['instruction'] if r['signature'][0]=='I' else r['function']
            assert parts[idx][:2]==RBSR
            g,off=unpack_from('>HH',parts[idx],2)
            if g not in groups:
                base=0xa00000+len(groups)*0x20000
                self.m.mem_write(base,parts[g]); groups[g]=base
            base=groups[g]
            pc=base-0x6000+idx*0x20
            if layout=='runtime':
                stub=pack('>HhHH',0x6100,base-pc-2,off,0x4e75)
            else: stub=pack('>HIHH',0x4eb9,base,off,0x4e75)
            self.m.mem_write(pc,stub)
            self.entries[name]=(pc,r['signature'])
        pub=groups[len(parts)-3]
        state=groups[146]+len(DISPATCH_V2)+0x1a0
        self.anchor=state+ANCHOR_DELTA
        assert self.get(self.anchor)==0
        self.put(AMOS+456,state); self.put(self.anchor,CTX)
        self.ctx(540,pub+len(DISPATCH_V2)+8) # start of route resolver
        self.ctx(544,INTUI); self.ctx(548,GFX); self.ctx(552,AMOS)
        self.ctx(556,0x76000); self.ctx(560,0x76004)
        self.put(AMOS+460,0x77000); self.put(AMOS+464,0x77000)
        self.ctx(512,CM); self.ctx(516,8); self.ctx(520,0)
        self.ctx(524,0x8000003a); self.ctx(528,16); self.ctx(532,0); self.ctx(536,3)
        self.put(db.SCREEN+44+4,CM)
        self.m.mem_write(CM+2,pack('>H',256))
        self.raw_bases=(16,0); self.full=True
        self.drawing=None; self.rp=None; self.pen=None
        self.draws=0; self.freed=[]; self.closed_libs=[]; self.context_freed=False
        self.screen_alive=True

    def os(self,m,addr,*_):
        op=db.V[addr]
        a0,a1,a6=[self.rg(A[i]) for i in (0,1,6)]
        if op=='vc':
            assert not self.forbidden and a6==GFX and a0==CM
            t=unpack('>8I',m.mem_read(a1,32))
            if t[0]==0x80000026:
                assert t[2]==0x80000027 and t[4]==0x80000039
                m.mem_write(a1,pack('>8I',0x8000002a,self.raw_bases[0],0x8000002b,
                                     self.raw_bases[1],0x80000038,int(self.full),0,0))
            else:
                assert t[0]==0x8000002a and t[2]==0x8000002b and self.sealed() is None
                self.raw_bases=t[1],t[3]; self.full=t[4]==0x80000038
            out=0
        elif op=='chip':
            assert a6==EXEC
            out=2 if 0x200000<=a1<0xa00000 else 0
        elif op=='initrp':
            assert a6==GFX and self.drawing is None
            self.rp=a1; m.mem_write(a1,bytes(128)); out=0
        elif op in ('apen','drmd','rect','setrast'):
            assert a6==GFX and self.rp==a1
            bm=self.get(a1+4)
            assert bm!=self.get(db.RAS1+4) and bm!=self.c(68)
            if self.c(104)==1:
                assert self.c(140)==1 and bm==self.c(108)
            else:
                assert self.c(176)==1 and bm==self.c(144)
            if op=='apen': self.pen=self.rg(D[0])
            elif op=='drmd': assert self.rg(D[0])==0
            elif op=='rect':
                self.drawing=bm,tuple(self.rg(r) for r in D[:4]),self.pen
            else:
                stride,rows,depth=self.spec[bm]
                self.drawing=bm,(0,0,stride*8-1,rows-1),self.rg(D[0])
            out=0
        elif op=='wait' and self.drawing:
            assert a6==GFX
            bm,(x1,y1,x2,y2),pen=self.drawing
            stride,rows,depth=self.spec[bm]
            assert x2<stride*8 and y2<rows
            for i in range(depth):
                plane=self.get(bm+8+4*i)
                data=bytearray(m.mem_read(plane,stride*rows))
                for y in range(y1,y2+1):
                    for x in range(x1,x2+1):
                        ix=y*stride+x//8; mask=128>>(x%8)
                        data[ix]=data[ix]|mask if pen&(1<<i) else data[ix]&~mask
                m.mem_write(plane,bytes(data))
            self.drawing=None; self.draws+=1; out=0
        elif op=='closescreen':
            assert a6==INTUI and a0==db.SCREEN and self.get(db.RAS1)==0
            self.sealed(); self.empty(); assert not self.ports and not self.buffers
            assert self.screen_alive
            self.screen_alive=False; out=1
        elif op=='free':
            assert a6==GFX and not self.screen_alive and a0 in (db.BMP2,db.ALT2)
            if a0==db.ALT2:
                assert self.alloc2 and self.c(0)==0
                self.alloc2=False
            self.freed.append(a0); out=0
        elif op=='closelib':
            assert a6==EXEC and len(self.freed)==2 and a1 in (INTUI,GFX)
            self.closed_libs.append(a1); out=0
        elif op=='freemem':
            assert a6==EXEC and a1==CTX and self.rg(D[0])>=564
            assert not self.screen_alive and len(self.closed_libs)==2
            assert self.get(self.anchor)==0
            self.context_freed=True; out=0
        else:
            return super().os(m,addr,*_)
        self.events.append(op)
        for r,v in ((D[0],out),(D[1],0xdeadbeef),(A[0],0xbad000),(A[1],0xbad100)):
            m.reg_write(r,v)

    def invoke(self,name,args=(),expected=1):
        m=self.m; pc,sig=self.entries[name]
        m.reg_write(UC_M68K_REG_SR,0)
        for i,r in enumerate(D+A): m.reg_write(r,0x98760000+i)
        for r,v in ((A[3],ARGS),(A[5],AMOS),(A[7],db.STACK)): m.reg_write(r,v)
        if args:
            m.reg_write(D[3],args[-1]&0xffffffff)
            for i,arg in enumerate(reversed(args[:-1])): self.put(ARGS+i*4,arg)
        keep={r:m.reg_read(r) for r in D+A[:7] if r not in (A[3],D[2],D[3])}
        if sig[0]=='I':keep.update({r:m.reg_read(r) for r in (D[2],D[3])})
        self.put(db.STACK,db.STOP)
        m.emu_start(pc,db.STOP,count=5000000)
        assert m.reg_read(UC_M68K_REG_PC)==db.STOP and self.rg(A[7])==db.STACK+4
        assert self.rg(A[3])==ARGS+4*max(0,len(args)-1)
        assert all(self.rg(r)==v for r,v in keep.items()),name
        if sig[0]!='I':
            assert self.rg(D[2])==0
            assert self.rg(D[3])==expected&0xffffffff,(name,self.rg(D[3]),self.events[-30:])
        assert not self.forbidden

def main(vasm):
    image=build(vasm)
    for layout in ('runtime','direct'):
        for d1,d2,lace,w,h in ((4,4,False,320,256),(1,3,True,641,400),(3,2,False,81,69)):
            m=Machine(image,layout,w,h,d1,d2,lace)
            m.invoke('aga double buffer'); assert m.c(140)==m.c(176)==1
            m.invoke('aga screen open',(w,h,16,0),0) # no singleton replacement
            m.invoke('aga blit fill',(1,2,3,2,(1<<d1)-1))
            m.invoke('aga swap'); assert m.c(184)==1
            m.invoke('aga playfield select',(2,))
            m.invoke('aga blit fill',(2,1,4,2,(1<<d2)-1)); assert m.c(188)==1
            m.invoke('aga swap')
            assert m.c(184)==0 and m.c(192)==1 and m.c(176)==0
            m.invoke('aga blit fill',(2,1,4,2,0),0)
            m.invoke('aga playfield select',(1,))
            m.invoke('aga blit clear',(1,2,3,2)); m.invoke('aga swap')
            assert m.draws==3 and m.refreshes==3 and m.rebuilds==1
            m.invoke('aga screen close')
            assert m.context_freed and m.freed==[db.BMP2,db.ALT2]
            assert m.get(AMOS+460)==0x76000 and m.get(AMOS+464)==0x76004
            assert m.raw_bases==(8,0) and not m.full
        m=Machine(image,layout,320,256,4,4,fault='make')
        m.invoke('aga double buffer')
        m.invoke('aga playfield select',(2,)); m.invoke('aga blit fill',(1,1,2,2,3))
        m.invoke('aga swap',expected=0)
        assert m.c(180)==2
        m.invoke('aga screen close')
        assert not m.context_freed and not m.freed and m.get(m.anchor)==CTX
    print('M21_ALPHA36_PUBLIC_DB_CPU_PASS',len(image),sha256(image).hexdigest(),
          '6 actual candidate AP20 lifecycles + 2 sticky holds; BSR and JSR modeled')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
