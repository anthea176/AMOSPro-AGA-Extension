#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact AP20 routes and independent pixel oracle; modeled graphics.library."""
from itertools import product
from struct import pack,unpack_from
from pathlib import Path
import argparse
from test_m21_g3c1_cpu import Machine as Parent, db, oracle, NODE, START, BANK
from build_m21_g3c2_in_memory import build
ICON='aga f icon'; BLIT='aga f blit'; CAP='aga f icon capture'; CACHE='aga cache blit'
FICON=b'FICON8  '; FICHIP=b'FICHIP8 '; AGPC=b'AGPCACHE'
class Machine(Parent):
    extra_entries=Parent.extra_entries+(ICON,BLIT,CAP,CACHE)
    pending_icon=None
    def __init__(self,image,layout,*args):
        super().__init__(image,layout,*args)
        # Additional AP20 group would overlap the inherited scroll ROWBUF.
        # Move only the cache group and its actual Runtime/direct entry.
        _,sig=self.entries[CACHE];entry=263;group,off=unpack_from('>HH',self.parts[entry],2)
        assert (group,off)==(264,0)
        base=0xf40000;pc=base-0x6000+entry*0x20
        self.m.mem_write(base,self.parts[group])
        stub=pack('>HhHH',0x6100,base-pc-2,0,0x4e75) if layout=='runtime' else pack('>HIHH',0x4eb9,base,0,0x4e75)
        self.m.mem_write(pc,stub);self.entries[CACHE]=(pc,sig)
    def os(self,m,addr,*args):
        op=db.V[addr]
        if op in ('bobopaque','bobmask'):
            assert not self.pending_icon and self.rg(db.A[6])==db.GFX
            a0,a1,a2=[self.rg(db.A[i]) for i in range(3)]
            assert a1==self.rp and self.get(a1)==0
            src=self.bitmap(a0);dst=self.bitmap(self.get(a1+4))
            sx,sy,dx,dy,w,h,minterm=[self.rg(r) for r in db.D[:7]]
            assert minterm==(0xe0 if op=='bobmask' else 0xc0)
            pf=self.c(104);bm=self.c(108 if pf==1 else 144)
            depth=self.c(572 if pf==1 else 576)
            assert src[:3]==(2,16,depth) and dst[2]==depth
            assert tuple(dst[3])==tuple(self.get(bm+8+4*p) for p in range(depth))
            assert dst[:2]==self.spec[bm][:2]
            mask=src[3][0]-32
            assert mask in (START+12,START+300,START+72)
            assert tuple(src[3])==tuple(mask+32+32*p for p in range(depth))
            if op=='bobmask':assert a2==mask
            assert 0<w<=16 and 0<h<=16 and sx+w<=16 and sy+h<=16
            assert dx+w<=self.w and dy+h<=self.h
            self.pending_icon=(src,dst,sx,sy,dx,dy,w,h,mask if op=='bobmask' else 0)
            self.dmas+=1
        elif op=='wait' and self.pending_icon:
            src,dst,sx,sy,dx,dy,w,h,mask=self.pending_icon
            for sp,dp in zip(src[3],dst[3]):
                s=bytes(m.mem_read(sp,32));d=bytes(m.mem_read(dp,dst[0]*dst[1]))
                def bit(p,i,j):
                    x=sx+i;y=sy+j
                    if mask and not (m.mem_read(mask+y*2+x//8,1)[0]>>(7-x%8))&1:
                        x=dx+i;y=dy+j
                        return (d[y*dst[0]+x//8]>>(7-x%8))&1
                    return (s[y*2+x//8]>>(7-x%8))&1
                m.mem_write(dp,oracle((d,),dst[0],1,(dx,dy,w,h),bit)[0])
            self.pending_icon=None;self.waits+=1
        else:return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],0),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):m.reg_write(r,v)
    def checked(self,name,args,rc,waits,dmas):
        w,d=self.waits,self.dmas;colors=self.colors[:];tofs=self.tofs;changes=self.changes
        
        self.invoke(name,args,rc)
        assert not self.pending_icon and self.waits-w==waits and self.dmas-d==dmas,(name,args,self.waits-w,self.dmas-d)
        assert self.colors==colors and self.tofs==tofs and self.changes==changes
    def refuse(self,name,args):
        pages=self.pages();raw=self.payload();ctx=bytes(self.m.mem_read(db.CTX,848))
        self.checked(name,args,0,0,0)
        assert self.pages()==pages and self.payload()==raw and bytes(self.m.mem_read(db.CTX,848))==ctx

def slots(pen,mask):
    words=[[sum(((pen(x,y)>>p)&1)<<(15-x) for x in range(16)) for p in range(8)] for y in range(16)]
    masks=[sum(bool(mask(x,y))<<(15-x) for x in range(16)) for y in range(16)]
    return (b''.join(pack('>9H',m^65535,*w) for m,w in zip(masks,words)),
            pack('>16H',*masks)+b''.join(pack('>16H',*(w[p] for w in words)) for p in range(8)))
def bank(label,pen,mask):
    row,plane=slots(pen,mask)
    if label==FICON:return pack('>I4H',588,2,16,16,8)+bytes([255,255]+[0]*16)*16+row
    if label==FICHIP:return pack('>I4H',590,2,16,16,8)+bytes(288)+plane+b'\x01\x01'
    return pack('>4s6H6I',b'AGPC',1,3,16,16,8,2,0xffffffff,72,104,360,1,0)+bytes(32)+plane

def run(image):
    good=bad=0
    for layout,d1,d2 in product(('runtime','direct'),range(1,5),range(1,5)):
        q=Machine(image,layout,d1,d2,81,69);q.invoke('aga double buffer')
        for pf,depth in ((1,d1),(2,d2)):
            q.invoke('aga playfield select',(pf,));bm=q.c(108 if pf==1 else 144)
            pitch,rows,_=q.spec[bm]
            pen=lambda x,y:(x+3*y)&((1<<depth)-1)
            for name,label in ((ICON,FICON),(BLIT,FICHIP),(CACHE,AGPC)):
                mask=(lambda x,y:(x+2*y)%3!=0) if label==AGPC else (lambda x,y:pen(x,y)!=0)
                raw=bank(label,pen,mask);q.install(raw,label)
                for mode,(x,y) in product((0,1),((0,0),(3,5),(-7,4),(73,62),(80,68),(81,0),(0,-16))):
                    before=q.pages();sx=max(0,-x);sy=max(0,-y);dx=max(0,x);dy=max(0,y)
                    w=max(0,min(16-sx,q.w-dx));h=max(0,min(16-sy,q.h-dy))
                    hit=bool(w and h and (not mode or any(mask(sx+i,sy+j) for i in range(w) for j in range(h))))
                    if hit:
                        old=before[bm]
                        def bit(p,i,j):
                            if mode and not mask(sx+i,sy+j):return (old[p][(dy+j)*pitch+(dx+i)//8]>>(7-(dx+i)%8))&1
                            return (pen(sx+i,sy+j)>>p)&1
                        before[bm]=oracle(old,pitch,depth,(dx,dy,w,h),bit)
                    if pf==2:q.ctx(188,0)
                    args=(BANK,x,y,mode) if name==CACHE else (BANK,2,x,y,mode)
                    dma=int(hit and name!=ICON)
                    q.checked(name,args,1,int(hit)+dma,dma);good+=1
                    assert q.pages()==before and q.payload()==raw,(name,layout,depth,x,y,mode)
                    if pf==2:assert q.c(188)==int(hit)
                args=(BANK,0,0,1) if name==CACHE else (BANK,2,0,0,1)
                high=lambda x,y:1<<depth if x==15 and y==15 else 0
                q.install(bank(label,high,lambda x,y:False if label==AGPC else bool(high(x,y))),label)
                q.refuse(name,args);bad+=1
                q.install(raw,label);q.fast_bank=True
                if name!=ICON:q.refuse(name,args);bad+=1
                else:q.checked(name,args,1,1,0);good+=1
                q.fast_bank=False
                q.install(raw,b'FOREIGN!');q.refuse(name,args);bad+=1
                q.install(raw,label,flags=4);q.refuse(name,args);bad+=1
                q.install(raw[:-1],label);q.refuse(name,args);bad+=1
                q.install(raw,label)
                badargs=[(*args[:-1],2),(*args[:-3],32768,0,1)]
                if label!=AGPC:badargs.extend(((BANK,0,0,0,0),(BANK,3,0,0,0)))
                for a in badargs:q.refuse(name,a);bad+=1
                # High plane outside the clipped rectangle must still refuse.
                q.install(bank(label,high,lambda x,y:False if label==AGPC else bool(high(x,y))),label)
                q.refuse(name,(BANK,80,68,1) if label==AGPC else (BANK,2,80,68,1));bad+=1
                if label==FICHIP:
                    q.install(raw[:-1]+b'\x00',label);q.refuse(name,args);bad+=1
                if label==AGPC:
                    for val in (q.c(60),q.c(60)^1):
                        altered=raw[:16]+pack('>I',val)+raw[20:];q.install(altered,label)
                        if val==q.c(60):q.checked(name,args,1,2,1);good+=1
                        else:q.refuse(name,args);bad+=1
                # Empty masked coverage is a successful, completely inert call.
                empty=bank(label,lambda x,y:0,lambda x,y:False);q.install(empty,label)
                before=q.pages();ctx=bytes(q.m.mem_read(db.CTX,848))
                q.checked(name,args,1,0,0);good+=1
                assert q.pages()==before and q.payload()==empty and bytes(q.m.mem_read(db.CTX,848))==ctx
                q.install(raw,label,flags=0);q.checked(name,args,1,1+int(name!=ICON),int(name!=ICON));good+=1
                q.interleaved=True;q.refuse(name,args);bad+=1;q.interleaved=False
            q.install(bank(FICON,pen,lambda x,y:bool(pen(x,y))),FICON)
            for x,y in ((3,5),(q.w-16,q.h-16)):
                before=q.pages();old=q.payload()
                def actual(i,j):return sum(((before[bm][p][(y+j)*pitch+(x+i)//8]>>(7-(x+i)%8))&1)<<p for p in range(depth))
                expected=old[:300]+slots(actual,lambda i,j:bool(actual(i,j)))[0]
                q.checked(CAP,(BANK,2,x,y),1,1,0);good+=1
                assert q.payload()==expected and q.pages()==before
            q.refuse(CAP,(BANK,2,-1,0));bad+=1
        q.invoke(ICON,(BANK,2,0,0,0));assert q.c(188)==1
        q.erase();q.invoke('aga swap');q.invoke('aga playfield select',(2,))
        q.install(bank(FICON,lambda x,y:0,lambda x,y:False),FICON)
        q.refuse(ICON,(BANK,2,0,0,0));bad+=1
        q.erase();q.invoke('aga playfield select',(1,));q.invoke('aga screen close')
    print('M21_G3C2_CPU_PASS',good,'successes',bad,'refusals')
    return good,bad
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args();run(build(a.vasm.resolve()))
