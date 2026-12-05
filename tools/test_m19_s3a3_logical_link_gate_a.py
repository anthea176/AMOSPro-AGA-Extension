#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Logical CPR0/cache/geometry/palette transaction on linked CPU.
OS calls modeled; not AMOS, physical DMA, focus or timing evidence.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
import test_m19_s3a3_checked_link_gate_a as checked
import m19_s3a3_logical_source as logical
from m19_s3a3_v14_checkpoint import linked
from build_m19_s2r_in_memory import assemble_bin
from m19_s3a2_lifecycle_source import retire_source
from emit_m19_s2d_ext_close_slice import section
from m19_s2j_geometry import geometry,plane,SCREEN
from test_m19_s3a3_exclusive_stream_gate_a import header,oracle

framed,leased,prior=checked.framed,checked.leased,checked.prior
f,w=checked.f,checked.w
D,A=checked.D,checked.A
ROOT,CTL,JOURNAL,READY=checked.ROOT,checked.CTL,checked.JOURNAL,checked.READY
CM=checked.CM
R0,R1=ROOT+1848,ROOT+52+6*228
REQUEST,WORK,CACHE=0x300000,0x301000,0x306000
VIDEO,RGB=f.GFX-708,f.GFX-900
GUARD=bytes([0xa3])*8

def item(ident=0,ptr=0,x=0,y=0,flip=0,lr=0,tb=0,bank=29):
    return [ident,bank,ptr,x,y,flip,lr,tb] if ident else [0]*8

class Machine(checked.Machine):
    def __init__(self,width,relay,**kw):
        super().__init__(width,relay,**kw)
        self.logical_mode=False
        self.u.mem_map(REQUEST,0x20000)
        self.extra={REQUEST:76,WORK:16384}
        self.cache_info={}
        self.palette=bytes([0x45])*45
        self.map_ok=True
        self.bad_rgb_after=False
        self.rgb_calls=0
        self.b(CM+18,1)
        for ch in range(2,8):
            rec=checked.slot(ch)
            if self.rl(rec+96):
                self.u.mem_write(rec+120,bytes([0x45])*48)
                for off in (172,180):
                    p=self.rl(rec+off)
                    if p:self.u.mem_write(p+36,bytes([0x45])*48)
        for addr in (VIDEO,RGB):
            self.u.mem_write(addr,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)

    def call(self,u,address,size,user):
        if address==prior.TYPE:
            p=u.reg_read(A[1])
            if REQUEST<=p<REQUEST+0x20000:
                self.clobber(u,5 if any(q<=p<q+n for q,n in self.extra.items()) else 0)
                return
        if address==VIDEO:
            assert not self.depth and u.reg_read(A[6])==f.GFX and u.reg_read(A[0])==CM
            p=u.reg_read(A[1])
            assert [self.rl(p+8*i) for i in range(4)]==[0x80000028,0x80000029,0x80000032,0x80000034]
            assert not self.rl(p+32)
            for i,v in enumerate((16,16,255,4 if self.map_ok else 8)):self.l(p+8*i+4,v)
            self.clobber(u,0);return
        if address==RGB:
            assert not self.depth and u.reg_read(A[6])==f.GFX and u.reg_read(A[0])==CM
            assert (u.reg_read(D[0]),u.reg_read(D[1]))==(17,15)
            p=u.reg_read(A[1]);self.rgb_calls+=1
            rgb=self.palette
            if self.bad_rgb_after and self.rgb_calls>=2:rgb=bytes([0x72])+rgb[1:]
            self.u.mem_write(p,b''.join(pack('>I',v*0x01010101) for v in rgb))
            self.clobber(u,0);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'logical_mode',False):
            if WORK<=address and address+size<=WORK+16384:
                assert not self.disabled
                return
            if (REQUEST+68<=address and address+size<=REQUEST+76 or
                R0<=address and address+size<=R0+228 or
                R1<=address and address+size<=R1+228 or
                (address,size)==(ROOT,4)):
                assert self.depth>=1 and not self.disabled
                assert self.rl(CTL)==2 and self.rl(READY)==2
                return
        return super().write(u,access,address,size,value,user)

    def cache(self,i,depth,h=16,hx=3,hy=-5,seed=5,rgb=0x45):
        p=CACHE+0x3000*i
        n=self.width//8*h*depth
        data=bytes((17*j+seed)&255 for j in range(n))
        hot=(hx&65535)<<16|(hy&65535)
        cols=3 if depth==2 else 15
        raw=pack('>8I2H',0x53324643,n+84,self.width,h,depth,i+1,2,hot,cols,0)+bytes([rgb])*48+data
        self.extra[p]=len(raw)
        self.cache_info[p]=(depth,h,hx,hy,data)
        self.u.mem_write(p-8,GUARD+raw+GUARD)
        return p

    def request_items(self,i0,i1):
        self.u.mem_write(REQUEST,pack('>19I',*(v&0xffffffff for v in i0+i1+[WORK,0,0])))
        self.u.mem_write(WORK-8,GUARD+bytes(16384)+GUARD)
        self.rgb_calls=0

    def records(self):
        return tuple(bytes(self.u.mem_read(a,228)) for a in (R0,R1))

    def logical(self,**kw):
        saved=bytes(self.u.mem_read(REQUEST,68))
        caches={p:bytes(self.u.mem_read(p-8,n+16)) for p,n in self.extra.items() if p>=CACHE}
        self.logical_mode=True
        try:rc=self.checked(6,ptr=REQUEST,**kw)
        finally:self.logical_mode=False
        assert bytes(self.u.mem_read(REQUEST,68))==saved
        assert bytes(self.u.mem_read(WORK-8,8))==bytes(self.u.mem_read(WORK+16384,8))==GUARD
        assert all(bytes(self.u.mem_read(p-8,len(b)))==b for p,b in caches.items())
        return rc

    def want(self,items):
        rawbase=2*self.rb(f.DATA+1)+(self.rb(f.DATA+3)&1)-20
        out=[]
        for ident,bank,p,x,y,flip,lr,tb in items:
            if not ident:
                out.append(bytes(self.alloc));continue
            depth,h,hx,hy,data=self.cache_info[p]
            limit=SCREEN if not lr else (lr>>16&0x7fff,tb>>16,lr&65535,tb&65535)
            g=geometry(x,y,hx,hy,self.width,h,flip,limit)
            assert g.status in (1,2,3)
            n=self.width//8*h;stride=self.width//8
            pp=[bytes(n) if g.status==3 else plane(data[i*n:(i+1)*n],
                  self.width,h,flip,g.dx,g.dy,g.clip) for i in range(depth)]
            for j in range(depth//2):
                body=b''.join(pp[2*j][k*stride:(k+1)*stride]+pp[2*j+1][k*stride:(k+1)*stride] for k in range(h))
                pos=header(g.words[0]+rawbase,44+g.words[1],44+g.words[1]+h) if g.status!=3 else 0
                out.append(oracle(self.width,pos|(128 if j else 0),body,self.alloc,int(g.status!=3)))
            if depth==4:break
        return tuple(out)

    def commit_items(self,a,b,*,old=(0,0),**kw):
        self.request_items(a,b)
        before=self.bodies()
        assert self.logical(**kw)==1,(self.width,self.other,a,b,self.rl(READY),self.rl(JOURNAL))
        front=self.rl(CTL+24)
        assert self.bodies()[2*front:2*front+2]==self.want((a,b))
        assert self.bodies()[2*(1-front):2*(1-front)+2]==before[2*(1-front):2*(1-front)+2]
        assert (self.rl(REQUEST+68),self.rl(REQUEST+72))==old
        for at,q in ((R0,a),(R1,b)):
            if not q[0]:
                assert bytes(self.u.mem_read(at,228))==bytes(228);continue
            assert self.rl(at+96)==q[0] and self.rl(at+100)==q[1]
            assert self.rl(at+172)==q[2] and self.rl(at+32)==0x43505230
            assert self.rl(at+188)==q[3]&0xffffffff and self.rl(at+192)==q[4]&0xffffffff
            assert self.rl(at+196)==q[5] and self.rl(at+20)==int(at==R1)
        assert self.checked(0)==1
        if a[0] or b[0]:assert self.checked(3)==0 and self.checked(4)==0

def flat_bundle(vasm,source_root):
    with TemporaryDirectory(prefix='m19_logical_') as tmp:
        folder=Path(tmp);p=folder/'logical.s'
        src='logical_test_start:\n    bra.l AGSP_S3A3_OWNER\n    bra.l AGSP_S3A3_LEASE\n    bra.l s3x_backend_dispatch\n    bra.l AGSP_S3A3_FRAME\n    bra.l AGSP_S3A3_CHECKED\n'
        src+=section(retire_source(),'AGSP_S2D_EXT_RETIRE:\n')
        src+='\n'+logical.life_source(source_root/'src/native/m19_s3')
        p.write_text(src,encoding='ascii')
        raw=assemble_bin(vasm,folder,p,'logical.bin')
        assert raw==assemble_bin(vasm,folder,p,'logical-second.bin')
        return raw

def qualify(factory,*,late_attempts=1):
    assert late_attempts in (1,3)
    count=0
    for width in prior.WIDTHS:
        for relay in (False,True):
            for layout in ((),tuple((ch,2) for ch in range(2,8)),((2,4),(4,4),(6,4))):
                for db in (False,True):
                    m=factory(width,relay,layout=layout,db=db,stage=True)
                    assert m.checked(1)==1;m.adopted()
                    upper=m.upper_snapshot();n=len(layout)
                    p=m.cache(0,2);q=m.cache(1,2,h=7);t=m.cache(2,4,h=31)
                    a,b=item(10,p,-3,-2),item(11,q,319,255,3)
                    m.request_items(a,b);saved=m.records();before=m.bodies()
                    assert m.logical(beams=(7,)*late_attempts)==0
                    assert m.records()==saved and m.rl(ROOT)==n and m.rl(READY)==1
                    assert m.bodies()[:2]==before[:2] and m.rl(CTL+28)==0
                    m.commit_items(a,b);assert m.rl(ROOT)==n+2
                    m.commit_items(item(10,p,31,42,1,0x80000080,0x00100080),b)
                    m.commit_items(item(10,p,320,256,2),item(),old=(0,q))
                    assert m.rl(ROOT)==n+1
                    m.commit_items(item(12,t,5,50,3),item(),old=(p,0))
                    assert m.rl(ROOT)==n+1
                    m.commit_items(item(),item(),old=(t,0))
                    assert m.rl(ROOT)==n and m.upper_snapshot()==upper
                    assert m.service(1)==1;m.close_owned();assert m.service(2)==1;m.empty()
                    count+=7
            def fresh():
                m=factory(width,relay,layout=((2,2),))
                assert m.checked(1)==1 and m.checked(2)==1
                return m
            for field,value in ((0,2),(0,65),(1,4),(2,0),(2,ROOT),(5,4),(6,1),(7,1),(16,ROOT),(16,CACHE)):
                m=fresh();p=m.cache(0,2);q=m.cache(1,2)
                m.request_items(item(10,p,30,40),item(11,q,40,50));m.l(REQUEST+4*field,value)
                saved=m.snapshot();bodies=m.bodies()
                assert m.logical()==0,(field,value)
                assert m.snapshot()==saved and m.bodies()==bodies and not m.pack_writes
                count+=1
            for bad in ('duplicate','alias','attach1','attachcompanion','rgb','mapping','cachegen','db'):
                m=fresh()
                p=m.cache(0,4 if bad=='attachcompanion' else 2,rgb=0x70 if bad=='rgb' else 0x45)
                q=m.cache(1,4 if bad=='attach1' else 2)
                m.request_items(item(10,p,30,40),item(10 if bad=='duplicate' else 11,p if bad=='alias' else q,20,30))
                if bad=='mapping':m.map_ok=False
                if bad=='cachegen':m.l(p+24,0)
                if bad=='db':m.l(leased.DBLIST,1)
                saved=m.snapshot();bodies=m.bodies()
                assert m.logical()==0,bad
                assert m.snapshot()==saved and m.bodies()==bodies and not m.pack_writes
                count+=1
            m=fresh();p=m.cache(0,2);m.request_items(item(10,p,40,50),item())
            m.bad_rgb_after=True
            assert m.logical()==-211
            assert m.rl(JOURNAL)==(0x80000000|width) and m.rl(ROOT)==1
            assert m.records()==(bytes(228),bytes(228)) and not m.free_events
            count+=1
    return count

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical-alpha10',required=True,type=Path)
    p.add_argument('--exact-alpha14',required=True,type=Path)
    p.add_argument('--source-root',required=True,type=Path)
    p.add_argument('--cache',required=True,type=Path)
    a=p.parse_args()
    with prior.v14_addresses():
        raw=flat_bundle(a.vasm.resolve(),a.source_root.resolve())
        n=qualify(lambda width,relay,**kw:Machine(width,relay,flat=raw,**kw))
        print('M19_LOGICAL_TARGETED_PASS',n,len(raw),sha256(raw).hexdigest(),flush=True)
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,a.cache)
    old,oldinfo=linked(*args,checked.checked)
    image,info=linked(*args,logical)
    assert (image,info)==linked(*args,logical)
    logical.compare_checked(old,oldinfo,image,info)
    with prior.v14_addresses():
        n2=qualify(lambda width,relay,**kw:Machine(width,relay,image=image,info=info,**kw))
        n3=checked.qualify(lambda width,relay,**kw:checked.Machine(width,relay,image=image,info=info,**kw))
        n4=framed.qualify(lambda width,relay,**kw:framed.Machine(width,relay,image=image,info=info,**kw))
        n5=leased.qualify(lambda width,relay,**kw:leased.Machine(width,relay,image=image,info=info,**kw))
        n6=prior.qualify(lambda width,relay,**kw:prior.Machine(width,relay,image=image,info=info,**kw))
    assert n2==n
    import test_m19_s3a3_slot0_link_gate_a as old_tests
    for base,relay in ((0x100000,False),(0x180000,True)):
        old_tests.qualify_lifetime(image,info,base,relay)
    for base in (0x10000,0x18000):old_tests.qualify_planner(image,info,base)
    old_tests.qualify_backend(image,info)
    print('M19_LOGICAL_LINK_PASS',n2,'CHECKED_REGRESSION',n3,'FRAME_REGRESSION',n4,
          'LEASE_REGRESSION',n5,'OWNER_REGRESSION',n6,info['sha256'],
          info['unit142_free'],info['lifecycle_free'],flush=True)

if __name__=='__main__':main()
