#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact AP20 orientation, independent pixel oracle, Chip allocation failure."""
from itertools import product
from pathlib import Path
from test_m21_g5b3b1_cpu import Machine as Parent
from test_m21_g5b2_cpu import db
from test_m21_alpha36_public_db_cpu import CTX
from m19_p0a_multi_bob_abk import parse_payload,put_image,set_hotspot

CMD='aga bob flip'
class Machine(Parent):
    extra_entries=Parent.extra_entries+(CMD,)
    def __init__(self,*args):
        self.variants={};self.variant_allocs=0;self.fail_after=None
        super().__init__(*args)
    def os(self,m,addr,*args):
        op=db.V[addr];a1=self.rg(db.A[1]);a6=self.rg(db.A[6])
        if op=='rowalloc' and self.rg(db.D[1])==2:
            assert a6==db.EXEC
            n=self.rg(db.D[0]);assert 0<n<0x200000
            out=0
            if self.fail_after is None or self.fail_after>0:
                if self.fail_after is not None:self.fail_after-=1
                out=self.nextvec;self.nextvec+=(n+15)&~15
                assert self.nextvec<0xe00000
                self.vec[out]=(n,2);self.variants[out]=n
                self.variant_allocs+=1;m.mem_write(out,bytes(n))
        elif op=='freemem' and a1 in self.variants:
            assert a6==db.EXEC and self.rg(db.D[0])==self.variants[a1]
            self.variants.pop(a1);self.vec.pop(a1);out=0
        else:return super().os(m,addr,*args)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)
    def modes(self):return bytes(self.m.mem_read(CTX+4164,64))
    def oriented(self,before,bm,img,x,y,mode,selection,rects=()):
        ds,rows,d=self.spec[bm];result=[bytearray(a) for a in before[bm]]
        for j in range(img.height):
            for i in range(img.width):
                sx=img.width-1-i if mode&1 else i
                sy=img.height-1-j if mode&2 else j
                xx,yy=x+i,y+j
                if not(0<=xx<self.w and 0<=yy<self.h and img.visible(sx,sy)):continue
                if any(not(a<=xx<a+w and b<=yy<b+h) for a,b,w,h in rects):continue
                color=img.colour(sx,sy);at=yy*ds+xx//8;bit=128>>(xx&7)
                for p in range(d):
                    if selection&(1<<p):
                        result[p][at]=result[p][at]|bit if color&(1<<p) else result[p][at]&~bit
        before[bm]=tuple(bytes(a) for a in result)
        return before

def run(image):
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(1,2,4),(1,4)):
        q=Machine(image,layout,l1,l2,81,69)
        q.invoke(CMD,(1,1),0)
        q.invoke('aga double buffer');assert q.modes()==bytes(64)
        q.invoke(CMD,(1,1),0)
        q.invoke('aga bob bank',(28,))
        q.invoke('aga blit fill',(0,0,34,11,1))
        q.invoke('get aga bob',(1,0,0,33,10));q.invoke('get aga bob',(2,0,0,33,10))
        # Asymmetric opaque and masked fixtures including nonzero signed hotspot
        # deliberately ignored by DPF. Install only before SET.
        raw=q.payload()
        for i,width in ((1,17),(2,33)):
            d=l1 if i==1 else max(1,l1-1);h=7
            pixels=bytes(((x*3+y*5+(x==0))&((1<<d)-1)) for y in range(h) for x in range(width))
            vis=None if i==1 else bytes(int((x+2*y)%5!=0) for y in range(h) for x in range(width))
            raw=put_image(raw,i,width,h,d,pixels,visibility=vis)
            raw=set_hotspot(raw,i,3,-2)
        n=q.find(28);assert len(raw)<=q.get(n+4)-16
        q.m.mem_write(n+24,raw);q.put(n+4,len(raw)+16)
        q.invoke('aga bob bank',(28,))
        imgs={i:parse_payload(q.payload()).image(i) for i in (1,2)}
        q.invoke('aga blit fill',(0,13,81,52,(1<<l1)-1))
        q.invoke('aga bob',(1,3,17,1));q.invoke('aga bob',(2,12,19,2))
        rect=(5,16,40,18);q.invoke('aga limit bob',(0,*rect))
        bg=q.pages();bm=q.c(108)
        for mode in range(4):
            q.invoke(CMD,(1,mode));q.invoke(CMD,(2,mode^3))
            q.invoke('aga bob planes',(2,5))
            want=q.oriented(dict(bg),bm,imgs[1],3,17,mode,255,[rect])
            want=q.oriented(want,bm,imgs[2],12,19,mode^3,5,[rect])
            q.invoke('aga bob draw');assert q.pages()==want,(layout,l1,l2,mode)
            a=q.variant_allocs;before=dict(q.variants)
            q.invoke('aga bob update');assert q.pages()==want and q.variant_allocs==a and q.variants==before
            q.invoke('aga bob clear');assert q.pages()==bg and not q.snaps
        before=q.modes()
        for args in ((0,1),(65,1),(-1,1),(1,-1),(1,4),(3,1)):
            q.invoke(CMD,args,0)
        q.invoke('aga playfield select',(2,));q.invoke(CMD,(1,1),0)
        q.invoke('aga playfield select',(1,));q.ctx(3052,1);q.invoke(CMD,(1,0),0);q.ctx(3052,0)
        assert q.modes()==before and q.pages()==bg
        # Failure after first variant: all newly acquired cache bytes freed,
        # no page mutation. Then failure of snapshot after successful variants.
        q.invoke(CMD,(1,1));q.invoke(CMD,(2,2))
        q.fail_after=1;q.invoke('aga bob draw',expected=0);q.fail_after=None
        assert q.pages()==bg and not q.variants and not q.snaps and not q.scratch
        q.fail_snap=True;q.invoke('aga bob draw',expected=0);q.fail_snap=False
        assert q.pages()==bg and not q.variants and not q.snaps
        q.invoke('aga bob draw')
        old=q.c(2908);shown=q.pages()
        q.invoke(CMD,(1,3));assert q.pages()==shown and q.c(2908)==old
        q.fail_after=0;q.invoke('aga bob update',expected=0);q.fail_after=None
        assert q.pages()==shown and q.c(2908)==old
        q.invoke('aga bob update');q.invoke('aga bob clear');assert q.pages()==bg
        q.invoke('aga bob off',(1,));q.invoke(CMD,(1,0),0)
        q.invoke('aga bob',(1,3,17,1));assert q.modes()[0]==3
        q.invoke('aga bob bank free',(28,));assert not q.variants
        q.invoke(CMD,(1,0),0);assert q.modes()[0]==3
        q.invoke('aga bob bank',(28,));q.invoke('aga limit bob',(0,0,0,0,0))
        slots=[]
        for i in range(1,65):
            idx=1+i%2;x=i%11-4;y=16+i%7;mode=i%4
            q.invoke('aga bob',(i,x,y,idx));q.invoke(CMD,(i,mode));q.invoke('aga bob planes',(i,255))
            slots.append((idx,x,y,mode))
        for _ in range(2):
            bg=q.pages();bm=q.c(108);want=dict(bg)
            for idx,x,y,mode in slots:want=q.oriented(want,bm,imgs[idx],x,y,mode,255)
            q.invoke('aga bob draw');assert q.pages()==want and not q.scratch
            assert len(q.variants)==48
            q.invoke('aga swap')
        assert len(q.snaps)==2
        q.invoke('aga bob clear');q.invoke('aga swap');q.invoke('aga bob clear')
        assert not q.snaps
        q.invoke('aga screen close');assert q.context_freed and not q.variants and not q.snaps and not q.scratch
        cases+=1
    print('M21_G5B3B2_CPU_PASS',cases,'layouts/depth pairs; four modes, mask/planes, top-left, cache hit, rollback, 64 IDs, two pages and cleanup')
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]).read_bytes())
