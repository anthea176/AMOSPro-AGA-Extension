#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""R3 exact AP20 relocated Open, padding, logical palette/pen and DB tests.
OS/copper models only; no AMOS Runtime, Compiler or real DMA claim."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack
from hashlib import sha256
import test_m21_alpha36_public_cpu as op
import test_m21_alpha36_r2_cpu as r2
from build_m21_alpha36_public_in_memory import build, ALPHA36_SHA, ALPHA36_R2_SHA
from compiler_relocation import unpack_ap20

b=op.b
db=r2.db
b.OS_VECTORS[op.EXEC-534]='chip'

class Open(op.Machine):
    context_size=584
    def __init__(self,image,compiled,l1,l2):
        super().__init__(image,compiled)
        d=max(l1,l2)
        self.config=b.Config(mode=0,w1=320,h1=256,d1=d,w2=320,h2=256,d2=d)
        self.planes={}
        for bm,base in ((b.BMP1,0xc00000),(b.BMP2,0xd00000)):
            self.uc.mem_write(bm,pack('>HHBBH',40,256,0,d,0))
            self.planes[bm]=[base+i*0x4000 for i in range(d)]
            for i,adr in enumerate(self.planes[bm]):
                self.memput(bm+8+4*i,adr)
                self.uc.mem_write(adr,b'\xa5'*10240)
    def os_call(self,uc,address,size,user):
        typ=b.OS_VECTORS.get(address)
        if typ=='chip':
            assert self.reg(b.A[6])==op.EXEC
            self.set(b.D[0],2); self.set(b.D[1],0xdeadbeef)
            self.set(b.A[0],0xbad000); self.set(b.A[1],0xbad100)
            return
        if typ=='wait' and self.screen_alive:
            assert self.reg(b.A[6])==b.GFX and not self.forbidden
            self.events.append(typ)
            self.set(b.D[0],0); self.set(b.D[1],0xdeadbeef)
            self.set(b.A[0],0xbad000); self.set(b.A[1],0xbad100)
            return
        return super().os_call(uc,address,size,user)

class DB(r2.Machine):
    extra_entries=('aga blit line','aga blit quad')
    def __init__(self,image,layout,l1,l2):
        d=max(l1,l2)
        super().__init__(image,layout,d,d)
        self.ctx(572,l1); self.ctx(576,l2)
        for bm,logical in ((db.ALT,l1),(db.ALT2,l2)):
            stride,rows,depth=self.spec[bm]
            for i in range(logical,depth):
                self.m.mem_write(self.get(bm+8+i*4),b'\xff'*(stride*rows))
    def padding(self,l1,l2):
        for bm,logical in ((db.BMP1,l1),(db.ALT,l1),(db.BMP2,l2),(db.ALT2,l2)):
            stride,rows,depth=self.spec[bm]
            for i in range(logical,depth):
                assert bytes(self.m.mem_read(self.get(bm+8+i*4),stride*rows))==bytes(stride*rows),(bm,i)

def main(vasm):
    normal=build(vasm); old=build(vasm,True); image=build(vasm,padded=True)
    assert sha256(normal).hexdigest()==ALPHA36_SHA and sha256(old).hexdigest()==ALPHA36_R2_SHA
    assert image==build(vasm,padded=True)
    t,p,n=unpack_ap20(image); ot,oldp,on=unpack_ap20(old)
    assert t==ot and p[:-3]==oldp[:-3] and p[-2:]==oldp[-2:]==[b'',b''] and n!=on
    for compiled,layout in ((False,'runtime'),(True,'direct')):
        for l1,l2 in product(range(1,5),repeat=2):
            d=max(l1,l2)
            m=Open(image,compiled,l1,l2)
            m.invoke('aga dual playfield open',(320,256,1<<l1,1<<l2,0x440),1)
            assert [m.read(b.CTX+i) for i in (44,56,572,576)]==[d,d,l1,l2]
            for pf,bm,l in ((1,b.BMP1,l1),(2,b.BMP2,l2)):
                for i,adr in enumerate(m.planes[bm]):
                    assert bytes(m.uc.mem_read(adr,10240))==(b'\xa5' if i<l else b'\0')*10240
                m.invoke('aga playfield select',(pf,),1)
                m.invoke('aga palette set',((1<<l)-1,12,34,56),1)
                m.invoke('aga palette get',((1<<l)-1,),0x0c2238)
                m.invoke('aga palette set',(1<<l,12,34,56),0)
                m.invoke('aga palette get',(1<<l,),-1)
            m.invoke('aga screen close'); m.check_closed()
            q=DB(image,layout,l1,l2)
            q.invoke('aga double buffer'); q.padding(l1,l2)
            for pf,l in ((1,l1),(2,l2)):
                q.invoke('aga playfield select',(pf,))
                before=len(q.events)
                for name,args in (('aga blit fill',(0,0,3,2)),('aga blit line',(0,0,3,2)),('aga blit quad',(0,0,3,0,3,2,0,2))):
                    q.invoke(name,(*args,1<<l),0)
                    q.invoke(name,(*args,-1),0)
                assert len(q.events)==before
                q.invoke('aga blit fill',(1,2,3,2,(1<<l)-1))
                q.padding(l1,l2)
            q.invoke('aga swap'); q.padding(l1,l2)
            q.invoke('aga playfield select',(1,))
            q.invoke('aga blit clear',(1,2,3,2)); q.invoke('aga swap')
            q.padding(l1,l2)
            q.invoke('aga screen close'); assert q.context_freed
    print('M21_ALPHA36_R3_CPU_PASS 32 public Open/palette + 32 DB/padding lifecycles; both AP20 layouts')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
