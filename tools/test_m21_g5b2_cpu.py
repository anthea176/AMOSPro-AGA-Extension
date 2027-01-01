#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact AP20 dispatch/native body with modeled Exec/Gfx, pixel oracle."""
from itertools import product
from pathlib import Path
from struct import pack,unpack_from
from test_m21_g5a1_cpu import Machine as Parent,db
from test_m21_g5b1_cpu import NAMES
from m19_p0a_multi_bob_abk import parse_payload

SCRATCH=0xb40000
GUARDS={
 'aga screen pattern':0,'aga back fill':1,'aga iff load':1,'aga blit copy':6,
 'aga blit fill':5,'aga blit clear':4,'aga text':4,'aga image draw':5,
 'aga bank image draw':4,'aga image region':8,'aga f icon':5,'aga f blit':5,
 'aga c block draw':4,'aga c block restore':2,'aga bob batch':2,
 'aga cache blit':4,'aga bob blit':3,'aga blit line':5,'aga blit quad':9,
}
class Machine(Parent):
    extra_entries=tuple(dict.fromkeys(Parent.extra_entries+NAMES+tuple(GUARDS)))
    def __init__(self,*args):
        self.snaps=set()
        self.nextsnap=0x980000
        self.scratch=False
        self.fail_snap=False
        self.fail_copy=False
        super().__init__(*args)
        from test_hwarf_scroll50_cpu import context_size
        self.context_size=context_size(args[0])
        self.scratch_size=4096 if self.context_size in (4164,8324,8332) else 3840 if self.context_size==4100 else 2816
        # The inherited model's row scratch overlaps the extra cache group.
        _,sig=self.entries['aga cache blit']
        group,off=unpack_from('>HH',self.parts[263],2)
        assert (group,off)==(264,0)
        base=0xf40000;pc=base-0x6000+263*0x20
        self.m.mem_write(base,self.parts[group])
        stub=pack('>HhHH',0x6100,base-pc-2,0,0x4e75) if self.layout=='runtime' else pack('>HIHH',0x4eb9,base,0,0x4e75)
        self.m.mem_write(pc,stub);self.entries['aga cache blit']=(pc,sig)
    def os(self,m,addr,*args):
        op=db.V[addr]
        a0,a1,a2,a6=[self.rg(db.A[i]) for i in (0,1,2,6)]
        out=0
        if op=='rowalloc' and self.rg(db.D[0])==self.scratch_size:
            assert not self.scratch and self.rg(db.D[1])==0x10001
            self.scratch=True;out=SCRATCH
            m.mem_write(out,bytes(self.scratch_size)+b'GUARD')
        elif op=='freemem' and a1==SCRATCH:
            assert self.scratch and self.rg(db.D[0])==self.scratch_size
            assert bytes(m.mem_read(SCRATCH+self.scratch_size,5))==b'GUARD'
            self.scratch=False
        elif op=='alloc' and self.alloc_attempts==3:
            assert a6==db.GFX and a0==0
            w,h,d,flags=[self.rg(r) for r in db.D[:4]]
            assert 0<w<=self.w and 0<h<=self.h and flags==3
            if not self.fail_snap:
                stride=(w+15)//16*2
                out=self.nextsnap;size=stride*h
                planes=[out+64+i*(size+16) for i in range(d)]
                self.nextsnap=(planes[-1]+size+16+15)&~15
                assert self.nextsnap<0xa00000
                self.spec[out]=stride,h,d
                m.mem_write(out,pack('>HHBBH8I',stride,h,0,d,0,*planes,*([0]*(8-d))))
                for p in planes:m.mem_write(p,bytes(size))
                self.snaps.add(out)
        elif op=='free' and a0 in self.snaps:
            self.snaps.remove(a0);del self.spec[a0]
        elif op=='copy' and (a0 in self.snaps or a1 in self.snaps):
            assert (a0==self.c(108) and a1 in self.snaps) or (a1==self.c(108) and a0 in self.snaps)
            sx,sy,dx,dy,w,h,mode,mask=[self.rg(r) for r in db.D]
            ss,sh,sd=self.spec[a0];ds,dh,dd=self.spec[a1]
            assert sd==dd and mode==0xc0 and mask==(1<<sd)-1
            assert sx+w<=ss*8 and dx+w<=ds*8 and sy+h<=sh and dy+h<=dh
            for i in range(sd):
                src=self.get(a0+8+4*i);dst=self.get(a1+8+4*i)
                for y in range(h):
                    for x in range(w):
                        s=src+(sy+y)*ss+(sx+x)//8
                        t=dst+(dy+y)*ds+(dx+x)//8
                        bit=128>>((dx+x)&7)
                        v=m.mem_read(t,1)[0]
                        v=v|bit if m.mem_read(s,1)[0]&(128>>((sx+x)&7)) else v&~bit
                        m.mem_write(t,bytes([v]))
            out=sd-1 if self.fail_copy else sd
        else:return super().os(m,addr,*args)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)

def run(image):
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        q=Machine(image,layout,l1,l2,81,69)
        q.invoke('aga double buffer')
        q.invoke('aga bob draw',expected=0)
        q.invoke('aga bob bank',(28,))
        q.invoke('aga blit fill',(2,3,7,5,(1<<l1)-1))
        q.invoke('get aga bob',(1,2,3,17,10))
        img=parse_payload(q.payload()).image(1)
        q.invoke('aga blit fill',(0,20,60,20,1))
        before=q.pages();bm=q.c(108)
        q.invoke('aga bob',(1,3,21,1))
        expected=q.expected(dict(before),bm,img,3,21)
        q.invoke('aga bob draw')
        assert q.pages()==expected and len(q.snaps)==1 and not q.scratch
        q.invoke('aga bob draw',expected=0)
        for name,n in GUARDS.items():
            q.invoke(name,(0,)*n,expected=0)
        assert q.pages()==expected
        # Independently writable initial PF2; no PF1 damage.
        q.invoke('aga playfield select',(2,))
        q.invoke('aga blit fill',(0,0,10,10,1))
        assert q.page(bm)==expected[bm]
        for k,v in q.pages().items():
            if k!=bm: before[k]=v;expected[k]=v
        q.invoke('aga bob draw',expected=0)
        q.invoke('aga playfield select',(1,))
        q.invoke('aga bob bank',(28,))
        q.invoke('aga bob',(1,8,24,1))
        q.invoke('aga x bob',(1,),8)
        q.invoke('aga y bob',(1,),24)
        q.fail_snap=True;q.invoke('aga bob update',expected=0);q.fail_snap=False
        assert q.pages()==expected and len(q.snaps)==1
        q.invoke('aga bob update')
        wanted=q.expected(dict(before),bm,img,8,24)
        assert q.pages()==wanted and len(q.snaps)==1,(layout,l1,l2,len(q.snaps),[(hex(k),[(i,sum(x!=y for x,y in zip(a,b))) for i,(a,b) in enumerate(zip(q.pages()[k],wanted[k]))]) for k in wanted],q.events[-30:])
        q.invoke('aga bob clear')
        assert q.pages()==before and not q.snaps
        q.invoke('aga bob clear',expected=0)
        q.invoke('aga bob draw')
        q.invoke('aga bob off',(1,))
        q.invoke('aga bob update')
        assert q.pages()==before and not q.snaps and not q.scratch
        # Page-specific snapshot and alternation: second page starts CLEAN.
        q.invoke('aga bob bank',(28,))
        q.invoke('aga bob',(1,3,21,1));q.invoke('aga bob draw')
        p0=q.c(2908);assert p0
        q.invoke('aga swap');assert q.c(620)==1 and q.c(2908)==p0
        q.invoke('aga bob clear',expected=0)
        q.invoke('aga bob draw');assert q.c(2980) and len(q.snaps)==2
        q.invoke('aga swap');assert q.c(620)==0 and len(q.snaps)==2
        q.invoke('aga bob clear');assert not q.c(2908) and q.c(2980)
        q.invoke('aga swap');assert q.c(620)==1
        q.invoke('aga bob clear');assert not q.snaps
        # Both banks prepared before registrations. 64 ordered overlapping slots.
        q.invoke('aga bob bank',(29,))
        q.invoke('aga blit fill',(2,3,17,10,2))
        q.invoke('get aga bob',(1,2,3,17,10))
        n=q.find(29);raw=bytes(q.m.mem_read(n+24,q.get(n+4)-16))
        img2=parse_payload(raw).image(1)
        bg=q.pages();bm=q.c(108);oracle=dict(bg)
        for i in range(1,65):
            q.invoke('aga bob bank',(28 if i%2 else 29,))
            x=(i%11)-4;y=18+i%7
            q.invoke('aga bob',(i,x,y,1))
            oracle=q.expected(oracle,bm,img if i%2 else img2,x,y)
        q.invoke('aga bob draw')
        assert q.pages()==oracle,(layout,l1,l2,'64 slots')
        q.invoke('aga bob bank free',(28,))
        q.invoke('aga bob clear')
        assert q.pages()==bg and not q.snaps
        # Invalidated registered bank: no mutations until re-registration.
        q.invoke('aga bob bank',(29,))
        q.invoke('make aga bob mask',(1,0))
        q.invoke('aga bob draw',expected=0)
        assert q.pages()==bg
        for i in range(1,65):q.invoke('aga bob off',(i,))
        q.invoke('aga bob bank',(29,))
        n=q.find(29);raw=bytes(q.m.mem_read(n+24,q.get(n+4)-16))
        masked=parse_payload(raw).image(1)
        for xy in ((-32768,32767),(32767,-32768),(-7,4),(77,66)):
            q.invoke('aga bob',(1,*xy,1))
            q.invoke('aga bob draw')
            assert q.pages()==q.expected(dict(bg),bm,masked,*xy)
            q.invoke('aga bob clear',expected=int(-40<xy[0]<81 and -10<xy[1]<69))
            assert q.pages()==bg and not q.snaps
        # Fault after successful snapshot: quarantine blocks further writes/Swap.
        q.invoke('aga bob',(1,9,10,1));q.invoke('aga bob draw')
        q.fail_copy=True
        q.invoke('aga bob clear',expected=0);q.fail_copy=False
        assert q.c(3052)==1 and len(q.snaps)==1
        from test_m21_alpha36_public_db_cpu import Machine as Public
        Public.invoke(q,'aga swap',expected=0)
        for name,n in GUARDS.items():q.invoke(name,(0,)*n,expected=0)
        q.invoke('aga screen close')
        assert q.context_freed and not q.snaps
    print('M21_G5B2_CPU_PASS',8)
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]).read_bytes())
