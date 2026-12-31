#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact AP20 masked planes; OS calls modeled, pixels checked independently."""
from itertools import product
from pathlib import Path
from test_m21_g5b3a_cpu import Machine as Parent
from test_m21_alpha36_public_db_cpu import CTX
from m19_p0a_multi_bob_abk import parse_payload,put_image

CMD='aga bob planes'
MASKS=(0,1,5,85,170,255)
class Machine(Parent):
    extra_entries=Parent.extra_entries+(CMD,)
    def want(self,before,bm,img,x,y,selection,rects=()):
        ds,rows,d=self.spec[bm]
        result=[bytearray(a) for a in before[bm]]
        for j in range(img.height):
            for i in range(img.width):
                xx,yy=x+i,y+j
                if not(0<=xx<self.w and 0<=yy<self.h and img.visible(i,j)):continue
                if any(not(a<=xx<a+w and b<=yy<b+h) for a,b,w,h in rects):continue
                color=img.colour(i,j);at=yy*ds+xx//8;bit=128>>(xx&7)
                for p in range(d):
                    if selection&(1<<p):
                        result[p][at]=result[p][at]|bit if color&(1<<p) else result[p][at]&~bit
        before[bm]=tuple(bytes(a) for a in result)
        return before
    def settings(self):return bytes(self.m.mem_read(CTX+4100,64))

def run(image):
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(1,2,3,4),(1,2,3,4)):
        q=Machine(image,layout,l1,l2,81,69)
        q.invoke(CMD,(1,0),0)
        q.invoke('aga double buffer');assert q.settings()==bytes(64)
        q.invoke(CMD,(1,0),0)
        q.invoke('aga bob bank',(28,))
        q.invoke('aga blit fill',(0,0,17,9,(1<<l1)-1))
        q.invoke('aga blit fill',(3,2,5,3,0))
        q.invoke('get aga bob',(1,0,0,16,8))
        q.invoke('get aga bob',(2,0,0,16,8))
        q.invoke('make aga bob mask',(2,0))
        # Lower source depth even if PF1 depth is the physical maximum.
        # This is a validated AGBO fixture replacement BEFORE registrations.
        bank=parse_payload(q.payload());img=bank.image(2)
        if l1>1:
            raw=put_image(q.payload(),2,img.width,img.height,l1-1,
                bytes(img.colour(x,y)&((1<<(l1-1))-1) for y in range(img.height) for x in range(img.width)),
                visibility=bytes(img.visible(x,y) for y in range(img.height) for x in range(img.width)))
            n=q.find(28);assert len(raw)<=q.get(n+4)-16
            q.m.mem_write(n+24,raw);q.put(n+4,len(raw)+16)
            q.invoke('aga bob bank',(28,))
        bank=parse_payload(q.payload());imgs={i:bank.image(i) for i in (1,2)}
        q.invoke('aga blit fill',(0,14,81,54,(1<<l1)-1))
        q.invoke('aga blit fill',(0,20,81,8,1))
        q.invoke('aga bob',(1,3,19,1));q.invoke('aga bob',(2,8,18,2))
        rect=(5,17,14,13);q.invoke('aga limit bob',(0,*rect))
        bg=q.pages();bm=q.c(108)
        for mask in MASKS:
            q.invoke(CMD,(1,mask));q.invoke(CMD,(2,mask^255))
            assert q.settings()[:2]==bytes((mask^255,mask))
            want=q.want(dict(bg),bm,imgs[1],3,19,mask,[rect])
            want=q.want(want,bm,imgs[2],8,18,mask^255,[rect])
            q.invoke('aga bob draw');assert q.pages()==want,(layout,l1,l2,mask)
            old=q.c(2908);assert old
            q.invoke(CMD,(1,mask^255));assert q.pages()==want and q.c(2908)==old
            q.invoke('aga bob update')
            want=q.want(dict(bg),bm,imgs[1],3,19,mask^255,[rect])
            want=q.want(want,bm,imgs[2],8,18,mask^255,[rect])
            assert q.pages()==want
            q.invoke('aga bob clear');assert q.pages()==bg and not q.snaps and not q.scratch
        before=q.settings()
        for args in ((0,1),(65,1),(-1,1),(1,-1),(1,256),(3,1)):
            q.invoke(CMD,args,0)
        q.invoke('aga playfield select',(2,));q.invoke(CMD,(1,0),0)
        q.invoke('aga playfield select',(1,));q.ctx(3052,1);q.invoke(CMD,(1,0),0);q.ctx(3052,0)
        assert q.settings()==before and q.pages()==bg
        q.invoke(CMD,(1,5));q.invoke('aga bob off',(1,));q.invoke(CMD,(1,1),0)
        q.invoke('aga bob',(1,3,19,1));assert q.settings()[0]==250
        q.invoke('aga bob bank free',(28,));q.invoke(CMD,(1,1),0);assert q.settings()[0]==250
        q.invoke('aga bob bank',(28,));q.invoke('aga bob',(1,3,19,1));assert q.settings()[0]==250
        # Bank change invalidates the slot; attribute stored but cannot be changed.
        q.invoke('make aga bob mask',(1,0));q.invoke(CMD,(1,1),0);assert q.settings()[0]==250
        q.invoke('aga bob bank',(28,));q.invoke('aga limit bob',(0,0,0,0,0))
        imgs={i:parse_payload(q.payload()).image(i) for i in (1,2)}
        slots=[]
        for i in range(1,65):
            idx=1+i%2;x=(i%11)-4;y=16+i%7;selection=MASKS[i%len(MASKS)]
            q.invoke('aga bob',(i,x,y,idx));q.invoke(CMD,(i,selection));slots.append((idx,x,y,selection))
        for _ in range(2):
            bg=q.pages();bm=q.c(108);want=dict(bg)
            for idx,x,y,selection in slots:want=q.want(want,bm,imgs[idx],x,y,selection)
            q.invoke('aga bob draw');assert q.pages()==want and not q.scratch
            q.invoke('aga swap')
        assert len(q.snaps)==2
        q.invoke('aga bob clear');q.invoke('aga swap');q.invoke('aga bob clear');assert not q.snaps
        q.invoke('aga screen close');assert q.context_freed and not q.snaps and not q.scratch
        cases+=1
    print('M21_G5B3B1_CPU_PASS',cases,'layouts/depth pairs; masks, clipping, READY, epochs, 64 slots, both pages, ABI and cleanup')
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]).read_bytes())
