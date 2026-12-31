#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact runtime/direct Bobs, independent pixel oracle, priority/clip metadata."""
from itertools import product
from pathlib import Path
from test_m21_g5b2_cpu import Machine as Parent
from m19_p0a_multi_bob_abk import parse_payload
from test_m21_alpha36_public_db_cpu import CTX

class Machine(Parent):
    extra_entries=Parent.extra_entries+('aga bob priority','aga limit bob')
    def clip_expected(self,before,bm,img,x,y,rects):
        ds,rows,depth=self.spec[bm]
        result=[bytearray(a) for a in before[bm]]
        for j in range(img.height):
            for i in range(img.width):
                xx,yy=x+i,y+j
                if not(0<=xx<self.w and 0<=yy<self.h and img.visible(i,j)):continue
                if any(not (a<=xx<a+w and b<=yy<b+h) for a,b,w,h in rects):continue
                color=img.colour(i,j);at=yy*ds+xx//8;bit=128>>(xx&7)
                for p in range(depth):
                    result[p][at]=result[p][at]|bit if color&(1<<p) else result[p][at]&~bit
        before[bm]=tuple(bytes(a) for a in result)
        return before


def run(image):
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        q=Machine(image,layout,l1,l2,81,69)
        priority='aga bob priority';limit='aga limit bob'
        q.invoke(priority,(1,),0);q.invoke(limit,(0,0,0,1,1),0)
        q.invoke('aga double buffer');assert q.c(3056)==0
        q.invoke('aga bob bank',(28,))
        q.invoke('aga blit fill',(0,0,18,12,1));q.invoke('get aga bob',(1,0,0,17,11))
        q.invoke('aga blit fill',(0,0,18,12,2));q.invoke('get aga bob',(2,0,0,17,11))
        q.invoke('aga blit fill',(0,0,18,12,3));q.invoke('aga blit fill',(1,1,4,4,0));q.invoke('get aga bob',(3,0,0,17,11))
        q.invoke('make aga bob mask',(3,0))
        bank=parse_payload(q.payload());imgs={i:bank.image(i) for i in (1,2,3)}
        bg=q.pages();bm=q.c(108)
        glob=(7,16,19,17);local=(11,19,12,7)
        q.invoke(limit,(0,*glob));q.invoke(limit,(2,*local))
        # Settings may precede SET; no drawing or bank mutation.
        assert q.pages()==bg
        slots=[(1,1,6,20),(2,2,8,18),(3,3,7,20)]
        for ident,idx,x,y in slots:q.invoke('aga bob',(ident,x,y,idx))
        for mode in range(4):
            q.invoke(priority,(mode,));assert q.c(3056)==mode
            want=dict(bg)
            for ident,idx,x,y in sorted(slots,key=lambda e:(e[3],e[0]) if mode&1 else e[0],reverse=bool(mode&2)):
                want=q.clip_expected(want,bm,imgs[idx],x,y,[glob]+([local] if ident==2 else []))
            q.invoke('aga bob draw');assert q.pages()==want,(layout,l1,l2,mode)
            assert len(q.snaps)==1 and not q.scratch
            # Metadata change on READY must not alter pixels or old snapshot.
            q.invoke(limit,(0,0,0,0,0));assert q.pages()==want
            q.invoke('aga bob clear');assert q.pages()==bg and not q.snaps
            q.invoke(limit,(0,*glob))
        before=bytes(q.m.mem_read(CTX+3056,1044))
        for mode in (-1,4,65536):q.invoke(priority,(mode,),0)
        for args in ((65,0,0,1,1),(-1,0,0,1,1),(0,0,0,0,1),(0,0,0,-1,1),(0,2147483647,0,1,1),(0,0,2147483647,1,1)):
            q.invoke(limit,args,0)
        assert bytes(q.m.mem_read(CTX+3056,1044))==before
        q.invoke('aga playfield select',(2,));q.invoke(priority,(1,),0);q.invoke(limit,(0,0,0,0,0),0)
        q.invoke('aga playfield select',(1,));q.invoke(limit,(0,100,100,1,1))
        q.invoke('aga bob draw');assert q.pages()==bg and not q.snaps
        # All 64 slots, signed Y order, per-ID and global clipping, page snapshots.
        q.invoke(limit,(0,0,0,0,0));q.invoke(limit,(2,0,0,0,0));q.invoke(priority,(3,))
        slots=[]
        for ident in range(1,65):
            idx=1+ident%3;x=(ident%13)-6;y=(ident%9)+17
            q.invoke('aga bob',(ident,x,y,idx));slots.append((ident,idx,x,y))
        for _ in range(2):
            bg=q.pages();bm=q.c(108);want=dict(bg)
            for ident,idx,x,y in sorted(slots,key=lambda e:(e[3],e[0]),reverse=True):
                want=q.clip_expected(want,bm,imgs[idx],x,y,[])
            q.invoke('aga bob draw');assert q.pages()==want
            q.invoke('aga swap')
        assert len(q.snaps)==2
        q.invoke('aga bob clear');q.invoke('aga swap');q.invoke('aga bob clear');assert not q.snaps
        q.invoke('aga screen close');assert q.context_freed and not q.snaps and not q.scratch
    print('M21_G5B3A_CPU_PASS',8,'runtime/direct; four modes, pixel clipping, 64 slots, two pages, ABI and cleanup')

if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]).read_bytes())
