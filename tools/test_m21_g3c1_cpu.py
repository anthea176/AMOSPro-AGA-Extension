#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact relocated CBlock routes, CPU planes and modeled asynchronous Gfx.
This is Gate A only: no physical Blitter or AMOS Compiler execution.
"""
import argparse
from itertools import product
from pathlib import Path
from struct import pack,unpack
from unicorn import UC_HOOK_CODE
from amos_link_test_support import main_table
from amos_main_abi import main_index
from build_m21_g3c1_in_memory import build
from test_m21_g3b1_cpu import Machine as G3B1, oracle, db
from test_hwarf_dpf2b_cpu import HEAD

CAP='aga c block capture'; DRAW='aga c block draw'; RESTORE='aga c block restore'
NODE=0xe00000; START=NODE+24; BANK=10
GUARD=b'CBLOCK-GUARD!'
NAME=b'AGACBLK '

class Machine(G3B1):
    extra_entries=G3B1.extra_entries+(CAP,DRAW,RESTORE)
    def __init__(self,*args):
        self.reserves=self.erases=self.changes=self.dmas=0
        self.reserve_fail=False;self.after_reserve=None;self.fast_bank=False
        self.pending_cblock=None;self.interleaved=False
        super().__init__(*args)
        table,_=main_table(self.m)
        for name in ('Bnk.Reserve','Bnk.Eff'):
            addr=table[main_index(name)]
            self.m.mem_write(addr,b'\x4e\x75')
            self.m.hook_add(UC_HOOK_CODE,lambda m,a,s,u,n=name:self.service(n),begin=addr,end=addr)
    def service(self,name):
        m=self.m;d0,d1,d2=[self.rg(db.D[i]) for i in range(3)]
        if name=='Bnk.Reserve':
            assert not self.find(d0) and d1==3 and 40<d2<=1048576
            assert bytes(m.mem_read(self.rg(db.A[0]),8))==NAME
            self.reserves+=1;out=0
            if not self.reserve_fail:
                self.put(HEAD,NODE)
                m.mem_write(NODE,pack('>IIIHH8s',0,d2+16,d0,3,0,NAME)+b'\xa5'*d2+GUARD)
                out=START
                if self.after_reserve:self.after_reserve()
            m.reg_write(db.D[0],out);m.reg_write(db.A[0],out)
        elif name=='Bnk.Eff':
            assert self.find(d0)==NODE;self.erases+=1;self.put(HEAD,0)
        elif name=='Bnk.Change':
            assert not self.pending_cblock;self.changes+=1
        else:return super().service(name)
    def payload(self):
        assert self.find(BANK)==NODE
        size=self.get(NODE+4)-16
        assert bytes(self.m.mem_read(START+size,len(GUARD)))==GUARD
        return bytes(self.m.mem_read(START,size))
    def erase(self):
        self.put(HEAD,0)
    def install(self,raw,label=NAME,flags=3):
        self.put(HEAD,NODE)
        self.m.mem_write(NODE,pack('>IIIHH8s',0,len(raw)+16,BANK,flags,0,label)+raw+GUARD)
    def bitmap(self,p):
        assert p not in db.BM and p not in self.spec and p>=db.STACK-2048 and p<db.STACK
        pitch,rows,flags,depth,pad,*ptr=unpack('>HHBBH8I',self.m.mem_read(p,40))
        assert not flags and not pad and 1<=depth<=4 and not any(ptr[depth:])
        return pitch,rows,depth,ptr[:depth]
    def os(self,m,addr,*args):
        op=db.V[addr];a0,a1,a6=[self.rg(db.A[i]) for i in (0,1,6)]
        if op=='attr' and self.interleaved and self.rg(db.D[1])==12:
            out=14
        elif op=='chip' and NODE<=a1<0xf10000:
            assert a6==db.EXEC
            n=self.get(NODE+4)+8 if self.find(BANK) else 0
            out=2 if not self.fast_bank and a1<NODE+n else 1
        elif op=='bobopaque':
            assert a6==db.GFX and not self.pending_cblock
            assert a1==self.rp and self.get(a1)==0
            src=self.bitmap(a0);dst=self.bitmap(self.get(a1+4))
            sx,sy,dx,dy,w,h,minterm=[self.rg(r) for r in db.D[:7]]
            assert minterm==0xc0 and w and h and not (sx|dx|w)&7
            pf=self.c(104);bm=self.c(108 if pf==1 else 144)
            depth=self.c(572 if pf==1 else 576)
            assert src[2]==dst[2]==depth
            screen=tuple(self.get(bm+8+4*p) for p in range(depth))
            pitch,rows,_=self.spec[bm]
            rb=(w+15)//16*2
            block=tuple(START+40+i*rb*h for i in range(depth))
            assert ((tuple(src[3]),tuple(dst[3])) in ((screen,block),(block,screen)))
            for bmdata,is_screen in ((src,tuple(src[3])==screen),(dst,tuple(dst[3])==screen)):
                assert bmdata[:2]==((pitch,rows) if is_screen else (rb,h))
            assert sx+w<=src[0]*8 and dx+w<=dst[0]*8 and sy+h<=src[1] and dy+h<=dst[1]
            self.pending_cblock=(src,dst,sx,sy,dx,dy,w,h)
            self.dmas+=1;out=0
        elif op=='wait' and self.pending_cblock:
            assert a6==db.GFX
            src,dst,sx,sy,dx,dy,w,h=self.pending_cblock
            # Independent per-pixel oracle at the modeled DMA completion.
            for sp,dp in zip(src[3],dst[3]):
                s=bytes(m.mem_read(sp,src[0]*src[1]))
                d=bytes(m.mem_read(dp,dst[0]*dst[1]))
                result=oracle((d,),dst[0],1,(dx,dy,w,h),lambda p,i,j:(s[(sy+j)*src[0]+(sx+i)//8]>>(7-(sx+i)%8))&1)
                m.mem_write(dp,result[0])
            self.pending_cblock=None;self.waits+=1;out=0
        else:return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)
    def call_checked(self,name,args,rc=1):
        waits=self.waits;dmas=self.dmas;tofs=self.tofs;colors=self.colors[:]
        self.invoke(name,args,rc)
        assert not self.pending_cblock and not self.g2b_heap and colors==self.colors and tofs==self.tofs
        expected=int(rc and args[-1]==2)
        assert self.dmas-dmas==expected and self.waits-waits==rc+expected,(name,args,rc,self.waits-waits,self.dmas-dmas)
    def deny(self,name,args,ctx=True):
        before=self.pages();old=self.payload() if self.find(BANK) else None
        state=bytes(self.m.mem_read(db.CTX,848))
        self.call_checked(name,args,0)
        assert before==self.pages() and (self.payload() if self.find(BANK) else None)==old
        if ctx:assert bytes(self.m.mem_read(db.CTX,848))==state

def extract(planes,pitch,x,y,w,h,depth,padding=None):
    rb=(w+15)//16*2
    rows=[]
    for p in range(depth):
        b=bytearray(bytes(rb*h) if padding is None else padding[p])
        for j in range(h):
            b[j*rb:j*rb+w//8]=planes[p][(y+j)*pitch+x//8:(y+j)*pitch+(x+w)//8]
        rows.append(bytes(b))
    return rows

def header(x,y,w,h,d):
    rb=(w+15)//16*2
    return pack('>8sHHHH6I',b'AGACBLK1',40,1,d,0,x,y,w,h,rb,rb*h)

def run(image):
    good=bad=0
    for layout in ('runtime','direct'):
        for d1,d2 in product(range(1,5),repeat=2):
            q=Machine(image,layout,d1,d2,81,69)
            q.deny(CAP,(BANK,0,0,8,2,0));bad+=1
            q.invoke('aga double buffer')
            for pf,depth in ((1,d1),(2,d2)):
                q.invoke('aga playfield select',(pf,))
                desc=108 if pf==1 else 144;bm=q.c(desc)
                pitch,rows,physical=q.spec[bm]
                for p in range(physical):
                    q.m.mem_write(q.get(bm+8+4*p),bytes((i*37+p*71+13)&255 for i in range(pitch*rows)))
                for method,w,x,dx in ((0,8,8,72),(0,24,0,56),(1,16,16,64),(2,8,72,8),(2,24,8,56),(2,16,64,8)):
                    h=3;y=q.h-h;dy=2
                    before=q.pages();state=bytes(q.m.mem_read(db.CTX,848));src=before[bm];ch=q.changes
                    q.call_checked(CAP,(BANK,x,y,w,h,method));good+=1
                    blk=extract(src,pitch,x,y,w,h,depth)
                    assert q.payload()==header(x,y,w,h,depth)+b''.join(blk)
                    assert before==q.pages() and state==bytes(q.m.mem_read(db.CTX,848)) and q.changes==ch+1
                    # Recapture and preserve padding (sentinel, never recleared).
                    rb=(w+15)//16*2
                    for p in range(depth):
                        if w&15:
                            for j in range(h):q.m.mem_write(START+40+p*rb*h+j*rb+w//8,b'\xd3')
                    old=q.payload();pad=[old[40+p*rb*h:40+(p+1)*rb*h] for p in range(depth)]
                    q.call_checked(CAP,(BANK,dx,dy,w,h,method));good+=1
                    blk=extract(src,pitch,dx,dy,w,h,depth,pad)
                    raw=header(dx,dy,w,h,depth)+b''.join(blk)
                    assert q.payload()==raw and before==q.pages()
                    for name,args,tx,ty in ((DRAW,(BANK,x,y,method),x,y),(RESTORE,(BANK,method),dx,dy)):
                        before=q.pages()
                        before[bm]=oracle(before[bm],pitch,depth,(tx,ty,w,h),lambda p,i,j:(blk[p][j*rb+i//8]>>(7-i%8))&1)
                        q.call_checked(name,args);good+=1
                        assert q.pages()==before and q.payload()==raw
                        if pf==2:assert q.c(188)==1
                    q.deny(CAP,(BANK,x,y,w,h+1,method));bad+=1
                    q.deny(DRAW,(BANK,1,0,method));bad+=1
                    q.erase()
                for args in ((BANK,1,0,8,2,0),(BANK,8,0,8,2,1),(BANK,0,0,0,1,0),(BANK,-8,0,8,2,0),(BANK,0,68,8,2,0),(BANK,0,0,0x7fffffff,1,0),(BANK,0,0,8,2,3),(4,0,0,8,2,0)):
                    q.deny(CAP,args);bad+=1
                for off in (desc+28,desc+32):
                    old=q.c(off);q.ctx(off,0);q.deny(CAP,(BANK,0,0,8,2,0));bad+=1;q.ctx(off,old)
                flags=q.m.mem_read(bm+4,1);q.m.mem_write(bm+4,b'\x04')
                q.deny(CAP,(BANK,0,0,8,2,2));bad+=1;q.m.mem_write(bm+4,bytes(flags))
                q.interleaved=True;q.deny(CAP,(BANK,0,0,8,2,2));bad+=1;q.interleaved=False
                q.reserve_fail=True;q.deny(CAP,(BANK,0,0,8,2,0));q.reserve_fail=False;bad+=1
                old=q.c(100);q.after_reserve=lambda:q.ctx(100,old+1)
                er=q.erases;q.deny(CAP,(BANK,0,0,8,2,0),ctx=False);bad+=1
                assert q.erases==er+1;q.after_reserve=None;q.ctx(100,old)
                q.fast_bank=True;er=q.erases
                q.deny(CAP,(BANK,0,0,8,2,0));bad+=1
                assert q.erases==er+1;q.fast_bank=False
                # Malformed existing bank, no payload mutation/replacement.
                valid=header(0,0,8,2,depth)+bytes(4*depth)
                for off,value in ((0,b'X'),(12,b'\xff'),(14,b'\xff'),(32,b'\xff'),(36,b'\xff')):
                    raw=valid[:off]+value+valid[off+1:];q.install(raw)
                    for name,args in ((CAP,(BANK,0,0,8,2,0)),(DRAW,(BANK,0,0,0)),(RESTORE,(BANK,0))):
                        q.deny(name,args);bad+=1
                q.install(valid,label=b'FOREIGN!')
                q.deny(CAP,(BANK,0,0,8,2,0));bad+=1;q.erase()
            # Actual bank interval overlaps a plane of the OTHER PF.
            if d1==d2==4:
                q.invoke('aga playfield select',(1,))
                q.install(header(0,0,80,69,4)+bytes(10*69*4))
                other=q.c(144);slot=other+8;ptr=q.get(slot)
                q.put(slot,START+40)
                q.deny(DRAW,(BANK,0,0,0));bad+=1
                q.put(slot,ptr);q.erase()
            # Same-depth cross-PF restore is explicit; incompatible depth refuses.
            q.invoke('aga playfield select',(1,))
            q.call_checked(CAP,(BANK,8,5,16,3,0));good+=1
            raw=q.payload()
            q.invoke('aga playfield select',(2,));bm=q.c(144);before=q.pages()
            if d1==d2:
                blk=[raw[40+p*6:40+(p+1)*6] for p in range(d2)]
                before[bm]=oracle(before[bm],q.spec[bm][0],d2,(8,5,16,3),lambda p,i,j:(blk[p][j*2+i//8]>>(7-i%8))&1)
                q.call_checked(RESTORE,(BANK,0));good+=1
            else:q.deny(RESTORE,(BANK,0));bad+=1
            assert q.pages()==before and q.payload()==raw
            q.erase();q.invoke('aga swap')
            q.deny(CAP,(BANK,0,0,8,2,0));bad+=1
            q.invoke('aga playfield select',(1,));q.invoke('aga screen close')
    # Geometry greater than the historical 4096 ceiling, at a real row edge.
    for layout in ('runtime','direct'):
        q=Machine(image,layout,4,2,4120,4)
        q.invoke('aga double buffer')
        q.invoke('aga playfield select',(1,));bm=q.c(108)
        pitch,rows,physical=q.spec[bm]
        for p in range(physical):
            q.m.mem_write(q.get(bm+8+4*p),bytes((i*37+p*71+13)&255 for i in range(pitch*rows)))
        for method,x,w in ((0,8,4112),(1,16,4096),(2,8,4112)):
            before=q.pages();blk=extract(before[bm],pitch,x,1,w,3,4)
            q.call_checked(CAP,(BANK,x,1,w,3,method));good+=1
            assert q.payload()==header(x,1,w,3,4)+b''.join(blk)
            rb=(w+15)//16*2
            before[bm]=oracle(before[bm],pitch,4,(0,0,w,3),lambda p,i,j:(blk[p][j*rb+i//8]>>(7-i%8))&1)
            q.call_checked(DRAW,(BANK,0,0,method));good+=1
            assert q.pages()==before
            q.erase()
        q.invoke('aga screen close')
    print('M21_G3C1_CPU_PASS',good,'successes',bad,'refusals; both AP20 layouts, 16 pairs, 3 methods, bank/pixel/padding/rollback')
    return good,bad

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args();run(build(a.vasm.resolve()))
