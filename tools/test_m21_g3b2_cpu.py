#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Relocated AP20 G3B2, independent bitplane oracle, modeled DOS/Gfx."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack
from build_m21_g3b2_in_memory import build
from test_m21_g3b1_cpu import Machine as G3B1, oracle, db
from test_m21_g2b_palette_cpu import chunk, iff, HEAP
from test_m21_g2_palette_cpu import replica

LOAD='aga iff load'
FILE=b'RAM:G3B2.IFF'

class Machine(G3B1):
    extra_entries=G3B1.extra_entries+(LOAD,)
    def __init__(self,*args):
        self.flags=[];self.after_read=None;self.negative_read=False
        super().__init__(*args)
    def os(self,m,addr,*args):
        op=db.V[addr]
        if op=='allocvec':
            flags=self.rg(db.D[1]);self.flags.append(flags)
            if flags==5: m.reg_write(db.D[1],1) # host allocator models Fast separately by recording flag
        result=super().os(m,addr,*args)
        if op=='g2read' and self.negative_read:m.reg_write(db.D[0],0xffffffff)
        if op=='g2close' and self.after_read:
            self.after_read()
        return result

def fixture(w,h,d,comp,mask,nc=None,camg=0):
    rb=(w+15)//16*2
    # Pixel oracle is derived from distinct row/plane bytes, not native decoder.
    rows=[]
    for y in range(h):
        for p in range(d+(mask==1)):
            if (y+p)%2==0:
                row=bytes([(y*37+p*91+0x96)&255])*rb
            else:
                row=bytes((y*29+p*73+i*19+0x55)&255 for i in range(rb))
            rows.append(row)
    data=b''
    for row in rows:
        if comp==0:data+=row;continue
        data+=b'\x80'
        for i in range(0,len(row),128):
            s=row[i:i+128]
            data+=(bytes([257-len(s),s[0]]) if len(s)>1 and len(set(s))==1 else bytes([len(s)-1])+s)
    if comp:data+=b'\x80\x80'
    if nc is None:nc=1<<d
    colors=[((i*37+3)&255,(i*71+5)&255,(i*13+127)&255) for i in range(nc)]
    bmhd=pack('>HHhhBBBBHBBhh',w,h,0,0,d,mask,comp,0,0,1,1,w,h)
    ch=[chunk(b'BMHD',bmhd),chunk(b'JUNK',b'x'),chunk(b'CMAP',bytes(c for rgb in colors for c in rgb))]
    if camg is not None:ch.append(chunk(b'CAMG',pack('>I',camg)))
    ch.append(chunk(b'BODY',data))
    def bit(p,x,y):return (rows[y*(d+(mask==1))+p][x//8]>>(7-x%8))&1
    return iff(*ch),bit,colors,ch

def invoke(q,data,rc=1):
    q.files[FILE]=data;q.next=HEAP;q.alloc_calls=0;q.flags=[]
    q.invoke(LOAD,(q.string(FILE),),rc)
    assert not q.g2b_heap and not q.dos_open and not q.handle

def ok(q,pf,w,h,d,comp,mask,nc=None,camg=0):
    data,bit,colors,_=fixture(w,h,d,comp,mask,nc,camg)
    bm=q.c(108 if pf==1 else 144)
    stride,rows,physical=q.spec[bm]
    for p in range(physical):
        q.m.mem_write(q.get(bm+8+4*p),bytes([0xa5^p])*(stride*rows))
    before=q.pages();expect=q.colors[:]
    before[bm]=oracle(before[bm],stride,d,(0,0,w,h),bit)
    base=0 if pf==1 else 16
    expect[base:base+len(colors)]=[replica(rgb) for rgb in colors]
    waits=q.waits;tofs=q.tofs;loads=len(q.loads);start=len(q.events)
    invoke(q,data)
    assert q.pages()==before and q.colors==expect,(pf,w,h,d,comp,mask)
    assert q.waits==waits+1 and q.tofs==tofs+1 and len(q.loads)==loads+1
    assert q.flags==[0x10001,0x10001,5,1]
    assert q.loads[-1][0]==base
    assert q.events[start:].index('g2close')<q.events[start:].index('g2load')
    if pf==2:assert q.c(188)==1

def no(q,data,check_ctx=True):
    before=q.pages();colors=q.colors[:];ctx=bytes(q.m.mem_read(db.CTX,848))
    waits=q.waits;tofs=q.tofs;loads=len(q.loads)
    invoke(q,data,0)
    assert q.pages()==before and colors==q.colors
    if check_ctx:assert bytes(q.m.mem_read(db.CTX,848))==ctx
    assert (q.waits,q.tofs,len(q.loads))==(waits,tofs,loads)

def faults(q,w,h,d,pf):
    raw,_,_,ch=fixture(w,h,d,0,0)
    comp,_,_,cch=fixture(w,h,d,1,1)
    bad=[b'',raw[:11],b'JUNK'+raw[4:],raw[:4]+pack('>I',0x80000000)+raw[8:],raw[:-1],
         iff(*ch[:-1]),iff(*ch[1:]),iff(*ch[:2],*ch[3:]),iff(*ch,ch[0]),iff(*ch,ch[2]),iff(*ch,ch[-2]),iff(*ch,ch[-1]),
         iff(*ch[:-1],chunk(b'BODY',b'')),iff(*ch[:-1],chunk(b'BODY',ch[-1][8:-1])),
         iff(*cch[:-1],chunk(b'BODY',b'\x7f')),iff(*cch[:-1],chunk(b'BODY',b'\x81\x00')),
         iff(*cch[:-1],chunk(b'BODY',b'\x80')),iff(*cch[:-1],chunk(b'BODY',cch[-1][8:8+int.from_bytes(cch[-1][4:8],'big')]+b'\x00')),
         iff(*ch[:2],chunk(b'CMAP',b'\x00\x01'),*ch[3:]),
         fixture(w,h,d,0,0,(1<<d)+1)[0],fixture(w+1,h,d,0,0)[0],fixture(w,h+1,d,0,0)[0],
         fixture(w,h,5 if d!=5 else 4,0,0)[0],
         fixture(w,h,d,0,3)[0],fixture(w,h,d,2,0)[0],
         *[fixture(w,h,d,0,0,camg=mode)[0] for mode in (0x400,0x800,0x80,0x8000,0x10000,0x11000)]]
    # Broken odd chunk missing pad, declared length overflow, malformed BMHD/CAMG.
    bad.extend([iff(*ch[:1],b'JUNK'+pack('>I',1)+b'x',*ch[2:]),iff(*ch[:1],b'JUNK'+pack('>I',0xffffffff),*ch[2:]),
                iff(chunk(b'BMHD',b'\0'*19),*ch[1:]),iff(*ch[:-2],chunk(b'CAMG',b'\0'*3),ch[-1])])
    count=0
    for data in bad:no(q,data);count+=1
    for attr in ('fail_lib','fail_open','fail_close'):
        setattr(q,attr,True);no(q,raw);setattr(q,attr,False);count+=1
    q.negative_read=True;no(q,raw);q.negative_read=False;count+=1
    for i in (1,2):
        q.fail_read=i;no(q,raw);q.fail_read=0;count+=1
    for i in (1,2,3,4):
        q.fail_at=i;no(q,raw);q.fail_at=0;count+=1
    desc=108 if pf==1 else 144
    for off in (desc+28,desc+32,100):
        old=q.c(off);q.after_read=lambda off=off:q.ctx(off,0)
        no(q,raw,False);q.after_read=None;q.ctx(off,old);count+=1
    # A fully regenerated pair is valid in isolation but must not receive old stage.
    offsets=(100,136,172);oldgen=[q.c(off) for off in offsets]
    q.after_read=lambda:[q.ctx(off,val+1) for off,val in zip(offsets,oldgen)]
    no(q,raw,False);q.after_read=None
    for off,val in zip(offsets,oldgen):q.ctx(off,val)
    count+=1
    old=q.c(104);q.after_read=lambda:q.ctx(104,3-old)
    no(q,raw,False);q.after_read=None;q.ctx(104,old);count+=1
    q.after_read=lambda:setattr(q,'raw_bases',(8,0))
    no(q,raw,False);q.after_read=None;q.raw_bases=(16,0);count+=1
    q.after_read=lambda:setattr(q,'mode',0xdead)
    no(q,raw,False);q.after_read=None;q.mode=0x440;count+=1
    return count

def run(image):
    passed=denied=0
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            w,h=((64,5),(81,7),(17,3))[(l1+l2)%3]
            q=Machine(image,layout,l1,l2,w,h)
            no(q,fixture(w,h,l1,0,0)[0]);denied+=1
            q.invoke('aga double buffer')
            for pf,d in ((1,l1),(2,l2)):
                q.invoke('aga playfield select',(pf,))
                for comp,mask in product((0,1),(0,1,2)):
                    ok(q,pf,w,h,d,comp,mask,nc=1 if mask==2 else None,camg=None if mask==2 else 0)
                    passed+=1
                if (l1,l2) in ((4,2),(2,4)):
                    denied+=faults(q,w,h,d,pf)
            q.invoke('aga swap');q.invoke('aga playfield select',(2,))
            no(q,fixture(w,h,l2,0,0)[0]);denied+=1
            q.invoke('aga screen close')
        for w,h in ((1,1),(641,400),(2049,3)):
            q=Machine(image,layout,4,2,w,h);q.invoke('aga double buffer')
            for pf,d in ((1,4),(2,2)):
                q.invoke('aga playfield select',(pf,));ok(q,pf,w,h,d,1,1);passed+=1
            q.invoke('aga swap');q.invoke('aga screen close')
        # Model the standard/DPF mode pair stored by the owner at Open.
        q=Machine(image,layout,4,2,81,7);q.invoke('aga double buffer')
        q.ctx(32,0x8000);q.ctx(60,0x8440);q.mode=0x8440
        q.invoke('aga playfield select',(1,))
        ok(q,1,81,7,4,1,0,camg=0x8002);passed+=1
        for mode in (None,0,0x8440,0x19000):
            no(q,fixture(81,7,4,0,0,camg=mode)[0]);denied+=1
        q.ctx(32,0);q.ctx(60,0x440);q.mode=0x440
        q.invoke('aga screen close')
    print('M21_G3B2_CPU_PASS',passed,'imports,',denied,'refusals; both AP20 layouts, 16 depth pairs, local RGB24, masks, compression, atomic refusals and cleanup')


def run_legacy():
    # Historical R2 is reconstructed from source; verify opaque mask semantics
    # and WaitBlit ordering with the same independently generated files.
    from build_m5_generic_r2 import build as build_r2
    from test_m5_generic import Machine as R2
    from validate_ilbm import inspect,decode
    r2,_=build_r2()
    count=0
    for comp,mask in product((0,1),(0,1,2)):
        data,_,_,_=fixture(81,7,4,comp,mask)
        meta,body=inspect(data);planes,_=decode(meta,body)
        q=R2(r2,data,meta,pending_blit=True)
        assert q.execute(13)==1
        q.assert_pixels(planes[:4]);assert not q.pending_blit
        count+=1
    print('GENERIC_R2_IFF_COMPARATIVE_PASS',count,'imports (historical mono; current mono path byte-exact)')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args();run(build(a.vasm.resolve()));run_legacy()
