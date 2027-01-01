#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF PF1 collision, independent visible pixel-set oracle, no page/Flip writes."""
from itertools import product
from pathlib import Path
from test_m21_g5b3b2_cpu import Machine as Parent
from test_m21_alpha36_public_db_cpu import CTX
from m19_p0a_multi_bob_abk import parse_payload,put_image,set_hotspot

CMD='aga bob col'
class Machine(Parent):
    extra_entries=Parent.extra_entries+(CMD,)
    def query(self,args,want):
        # Bank staging alone may change cache allocation; owner/pages must not change.
        state=lambda:(self.pages(),bytes(self.m.mem_read(CTX,8324)),
                      dict(self.variants),self.variant_allocs,set(self.snaps),
                      self.scratch,self.changes)
        before=state()
        self.invoke(CMD,args,expected=want)
        assert before==state(),('collision mutated state',args)
    def install(self,bank,fixtures):
        self.invoke('aga bob bank',(bank,))
        for i in range(1,len(fixtures)+1):
            self.invoke('get aga bob',(i,0,0,80,68))
        n=self.find(bank)
        raw=bytes(self.m.mem_read(n+24,self.get(n+4)-16))
        capacity=len(raw)
        for i,(w,h,d,vis) in enumerate(fixtures,1):
            raw=put_image(raw,i,w,h,d,bytes(w*h),visibility=vis)
            raw=set_hotspot(raw,i,3,-2)
        assert len(raw)<=capacity
        self.m.mem_write(n+24,raw);self.put(n+4,len(raw)+16)
        return parse_payload(raw)

def points(img,pos,flip,rects,pixels,w=81,h=69):
    x,y=pos
    out=set()
    for v in range(img.height):
        for u in range(img.width):
            xx,yy=x+u,y+v
            if not (0<=xx<w and 0<=yy<h):continue
            if any(not (a<=xx<a+c and b<=yy<b+d) for a,b,c,d in rects):continue
            sx=img.width-1-u if flip&1 else u
            sy=img.height-1-v if flip&2 else v
            if not pixels or img.visible(sx,sy):out.add((xx,yy))
    return out

def run(image):
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(1,2,4),(1,4)):
        q=Machine(image,layout,l1,l2,81,69)
        q.invoke(CMD,(1,2,0),-1)
        q.invoke('aga double buffer')
        vis=lambda w,h,f:bytes(int(f(x,y)) for y in range(h) for x in range(w))
        b28=q.install(28,[(17,7,l1,vis(17,7,lambda x,y:x==0 or (x==12 and y==3))),
                          (33,7,1,None)])
        b29=q.install(29,[(33,7,1,vis(33,7,lambda x,y:x==2 or (x==28 and y==6)))])
        for a,b in ((0,1),(1,65),(1,1),(1,2),(-1,2)):
            q.query((a,b,0),-1)
        q.invoke('aga bob bank',(28,));q.invoke('aga bob',(1,5,8,1))
        q.invoke('aga bob bank',(29,));q.invoke('aga bob',(2,5,8,1))
        # Selected bank must stay 29; no variants even on cold query/failed stage.
        q.alloc_fail=True;q.query((1,2,0),-1);q.alloc_fail=False
        q.query((1,2,0),1)
        q.invoke('aga bob',(3,5,8,1))
        assert bytes(q.m.mem_read(CTX+860+64,2))==b'\x00\x1d'
        q.invoke('aga bob off',(3,))
        for mode in (-1,2,65536):q.query((1,2,mode),-1)
        for f1,f2 in product(range(4),repeat=2):
            q.invoke('aga bob flip',(1,f1));q.invoke('aga bob flip',(2,f2))
            q.invoke('aga bob planes',(1,0));q.invoke('aga bob planes',(2,255))
            q.invoke('aga bob priority',((f1+f2)%4,))
            for p1,p2,clip in [
                ((5,8),(5,8),False),((5,8),(22,8),False),
                ((5,8),(21,14),False),((5,8),(10,9),True),
                ((-10,-3),(-4,-2),False),((79,66),(79,66),False),
                ((-32768,32767),(5,8),False)]:
                q.invoke('aga bob bank',(28,));q.invoke('aga bob',(1,*p1,1))
                q.invoke('aga bob bank',(29,));q.invoke('aga bob',(2,*p2,1))
                glob=(8,9,10,5);local=(11,9,4,4)
                q.invoke('aga limit bob',(0,*(glob if clip else (0,0,0,0))))
                q.invoke('aga limit bob',(2,*(local if clip else (0,0,0,0))))
                for mode in (0,1):
                    a=points(b28.image(1),p1,f1,[glob] if clip else [],mode)
                    b=points(b29.image(1),p2,f2,[glob,local] if clip else [],mode)
                    q.query((1,2,mode),int(bool(a&b)))
        for ident in (0,2):q.invoke('aga limit bob',(ident,0,0,0,0))
        # Same bank, pen zero opaque, both opaque, and no variant allocations.
        q.invoke('aga bob bank',(28,))
        q.invoke('aga bob',(1,8,10,2));q.invoke('aga bob',(2,9,10,2))
        q.query((1,2,1),1)
        q.invoke('aga playfield select',(2,));q.query((1,2,0),-1)
        q.invoke('aga playfield select',(1,))
        q.ctx(3052,1);q.query((1,2,0),-1);q.ctx(3052,0)
        q.invoke('aga bob draw')
        q.query((1,2,1),1)
        q.invoke('aga bob clear')
        q.invoke('aga bob',(1,-32768,-32768,2))
        q.invoke('aga bob off',(2,));q.query((1,2,0),-1)
        q.invoke('aga bob',(2,9,10,2));q.invoke('aga bob bank free',(28,))
        q.query((1,2,0),-1)
        q.invoke('aga screen close')
        assert q.context_freed and not q.variants and not q.snaps and not q.scratch
        cases+=1
    # Width boundary fixtures including 4097, original packed mask only.
    for width in (1,15,16,17,31,32,33,4097):
        q=Machine(image,'runtime',2,1,81,69)
        q.invoke('aga double buffer')
        raw=q.install(28,[(width,1,1,bytes([1]+[0]*(width-1))),
                          (1,1,1,None)])
        q.invoke('aga bob bank',(28,))
        q.invoke('aga bob',(1,1-width,5,1));q.invoke('aga bob',(2,0,5,2))
        q.query((1,2,0),1)
        q.query((1,2,1),int(width==1))
        q.invoke('aga bob flip',(1,1));q.query((1,2,1),1)
        q.invoke('aga screen close')
        assert q.context_freed and not q.variants
    print('M21_G5B3C1_CPU_PASS',cases,'layout/depth pairs; 16 flips, clipping, 8 widths, stale/refusal, READY, cache/page invariants')
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]).read_bytes())
