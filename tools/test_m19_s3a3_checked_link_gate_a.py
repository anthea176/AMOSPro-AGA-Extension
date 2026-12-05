#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual upper receipts and checked owner/lease/frame, MC68020 + OS model."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unicorn.m68k_const import *
import test_m19_s3a3_frame_link_gate_a as framed
import m19_s3a3_checked_source as checked
from m19_s3a3_v14_checkpoint import linked
from compiler_relocation import unpack_ap20,RBSR
from build_m19_s2r_in_memory import assemble_bin
from m19_s3a2_lifecycle_source import retire_source
from emit_m19_s2d_ext_close_slice import section

leased,prior=framed.leased,framed.prior
f,w=framed.f,framed.w
D,A=framed.D,framed.A
ROOT,CTL=framed.ROOT,framed.CTL
JOURNAL,READY=framed.JOURNAL,framed.READY
BASE,STRIDE=0x200000,0x20000
CM=0x59000

def slot(ch):return ROOT+52+228*(ch-2)

class Machine(framed.Machine):
    def __init__(self,width,relay,*,layout=(),stage=False,**kw):
        mask=sum((1 if kind==2 else 3)<<ch for ch,kind in layout)
        super().__init__(width,relay,other=mask,**kw)
        self.u.mem_map(BASE,6*STRIDE)
        self.upper={}
        self.stage=stage
        self.l(f.VP+4,CM)
        for ch in range(2,8):
            self.u.mem_write(slot(ch),bytes(228))
            self.l(f.TABLE+4*ch,0)
            self.copper(ch,f.CI+176)
        self.l(ROOT,len(layout))
        for ch,kind in layout:self.record(ch,kind)
        if kw.get('flat') is not None:
            self.checked_entry=prior.CORE_BASE+24
        else:
            image,info=kw['image'],kw['info']
            _,parts,_=unpack_ap20(image);core=parts[142]
            site,off=info['checked_site'],info['checked_offset']
            at=prior.CORE_BASE+site
            assert core[site:site+8]==RBSR+pack('>HH',143,off)+b'\x4e\x75'
            disp=prior.CORE_BASE+len(core)-at-2
            assert disp==info['checked_pc16']
            self.u.mem_write(at,pack('>Hh',0x6100,disp))
            self.checked_entry=at
            self.regions[0]=(prior.CORE_BASE,bytes(self.u.mem_read(prior.CORE_BASE,len(core))))

    def copper(self,ch,p):
        self.w(f.CI+90+8*ch,p>>16)
        self.w(f.CI+94+8*ch,p&65535)

    def alloc_upper(self,p,n,flags):
        assert not any(p<q+size and q<p+n for q,(size,fl) in self.upper.items())
        self.upper[p]=(n,flags)
        self.u.mem_write(p,bytes(n))
        return p

    def record(self,ch,kind):
        at=slot(ch);base=BASE+(ch-2)*STRIDE
        h=16;cols=3 if kind==2 else 15
        rgb=bytes((17*i+3)&255 for i in range(48))
        values=((0,f.GFX),(12,self.width),(16,kind),(20,ch),(24,31),
                (36,f.VP),(40,f.VIEW),(44,f.CI),(48,f.TABLE),
                (60,h),(64,CM),(96,ch),(100,29),(104,1),(108,2),
                (116,cols),(80,int(self.stage)),(112,2 if self.stage else 0))
        for off,val in values:self.l(at+off,val)
        self.u.mem_write(at+120,rgb)
        for j,off in enumerate((4,8,52,56,72,76)):
            if (kind==2 and j%2) or (not self.stage and j>=4):continue
            ht=1 if j<2 else h
            desc=self.alloc_upper(base+j*0x40,12,5)
            data=self.alloc_upper(base+0x1000+j*0x3000,(ht+2)*self.width//4,3)
            self.l(desc,data);self.w(desc+4,ht);self.w(desc+10,ch+(j%2))
            if j%2:
                self.b(data+3,0x80)
                self.b(data+self.width//8+1,0x80)
            self.l(at+off,desc)
            if j in (2,3):
                c=ch+j-2
                self.l(f.TABLE+4*c,desc);self.copper(c,data)
        for j,off in enumerate((172,180)):
            if j and not self.stage:continue
            size=84+self.width//8*h*kind
            cache=self.alloc_upper(base+0x15000+j*0x3000,size,5)
            self.u.mem_write(cache,pack('>8I2H',0x53324643,size,self.width,h,kind,j+1,2,0,cols,0)+rgb)
            self.l(at+off,cache)

    def call(self,u,address,size,user):
        if address==prior.TYPE:
            p=u.reg_read(A[1])
            if BASE<=p<BASE+6*STRIDE:
                flags=next((fl for q,(n,fl) in self.upper.items() if q<=p<q+n),0)
                self.clobber(u,flags);return
        return super().call(u,address,size,user)

    def upper_snapshot(self):
        return (bytes(self.u.mem_read(ROOT+52,6*228)),
                bytes(self.u.mem_read(f.TABLE+8,24)),
                bytes(self.u.mem_read(f.CI+104,48)),
                tuple((p,bytes(self.u.mem_read(p,n))) for p,(n,fl) in self.upper.items()))

    def checked(self,action,**kw):
        old=self.frame_entry;self.frame_entry=self.checked_entry
        self.lease_mode=True;self.waits=0
        try:return self.frame(action,**kw)
        finally:self.frame_entry=old;self.lease_mode=False

def flat_bundle(vasm,source_root):
    with TemporaryDirectory(prefix='m19_checked_') as tmp:
        folder=Path(tmp);p=folder/'checked.s'
        # Exact already linked legacy LIFE body, not a modeled validator.
        src='checked_test_start:\n    bra.l AGSP_S3A3_OWNER\n    bra.l AGSP_S3A3_LEASE\n    bra.l s3x_backend_dispatch\n    bra.l AGSP_S3A3_FRAME\n    bra.l AGSP_S3A3_CHECKED\n'
        src+=section(retire_source(),'AGSP_S2D_EXT_RETIRE:\n')
        src+='\n'+checked.life_source(source_root/'src/native/m19_s3')
        p.write_text(src,encoding='ascii')
        raw=assemble_bin(vasm,folder,p,'checked.bin')
        assert raw==assemble_bin(vasm,folder,p,'checked-second.bin')
        return raw

def qualify(factory,*,late_attempts=1):
    assert late_attempts in (1,3)
    count=0
    layouts=((),((2,2),),((3,2),(4,4),(7,2)),
             tuple((ch,2) for ch in range(2,8)),((2,4),(4,4),(6,4)))
    for width in prior.WIDTHS:
        for relay in (False,True):
            def fresh(layout=layouts[-1],**kw):return factory(width,relay,layout=layout,**kw)
            for layout in layouts:
                for stage in (False,True):
                    m=fresh(layout,stage=stage)
                    upper=m.upper_snapshot();saved=m.snapshot()
                    assert m.checked(0)==1 and m.snapshot()==saved
                    assert m.checked(1)==1;m.adopted()
                    assert m.checked(2)==1 and m.rl(READY)==1
                    m.request(mode=4,h0=16)
                    assert m.checked(3,beams=(7,)*late_attempts)==0 and m.rl(READY)==3
                    assert m.checked(4,ptr=0)==1 and m.rl(READY)==2
                    assert m.checked(5)==1 and m.rl(READY)==1
                    assert m.upper_snapshot()==upper
                    assert m.service(1)==1;m.close_owned();assert m.service(2)==1;m.empty()
                    count+=8
            for field,value in ((0,0),(24,15),(36,0),(40,0),(44,0),(48,0),(64,0),
                                (96,65),(100,4),(104,0),(108,0),(116,16),
                                (172,0),(196,4),(80,2),(84,1)):
                m=fresh();m.l(slot(2)+field,value)
                saved=m.snapshot();assert m.checked(0)==0 and m.snapshot()==saved,(field,value)
                assert m.checked(1)==0 and not m.alloc_events
                count+=2
            for bad in ('foreign','stream','number','attach','dup','alias','cache','stage','reserved','soft'):
                m=fresh(stage=True)
                at=slot(2);desc=m.rl(at+52);stream=m.rl(desc)
                if bad=='foreign':m.l(f.TABLE+8,0x58000)
                elif bad=='stream':m.copper(2,stream+2)
                elif bad=='number':m.w(desc+10,4)
                elif bad=='attach':m.b(stream+3,128)
                elif bad=='dup':m.l(slot(4)+96,m.rl(at+96))
                elif bad=='alias':m.l(slot(4)+172,m.rl(at+172))
                elif bad=='cache':m.l(m.rl(at+172)+24,99)
                elif bad=='stage':m.l(f.TABLE+8,m.rl(at+72))
                elif bad=='reserved':m.b(f.GFX+166,1)
                else:m.b(f.GFX+448,5)
                saved=m.snapshot();assert m.checked(0)==0 and m.snapshot()==saved,bad
                count+=1
            m=fresh(((2,2),))
            m.l(f.TABLE+12,0x58000)
            assert m.checked(0)==0;count+=1
            m=fresh();assert m.checked(1)==1;assert m.checked(2)==1
            m.request()
            m.l(f.TABLE+8,0x58000)
            saved=m.snapshot();bodies=m.bodies()
            assert m.checked(3)==0 and m.snapshot()==saved and m.bodies()==bodies and not m.pack_writes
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
        print('M19_CHECKED_TARGETED_PASS',n,len(raw),sha256(raw).hexdigest(),flush=True)
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,a.cache)
    old,oldinfo=linked(*args,framed.frame)
    image,info=linked(*args,checked)
    assert (image,info)==linked(*args,checked)
    checked.compare_frame(old,oldinfo,image,info)
    with prior.v14_addresses():
        n2=qualify(lambda width,relay,**kw:Machine(width,relay,image=image,info=info,**kw))
        n3=framed.qualify(lambda width,relay,**kw:framed.Machine(width,relay,image=image,info=info,**kw))
        n4=leased.qualify(lambda width,relay,**kw:leased.Machine(width,relay,image=image,info=info,**kw))
        n5=prior.qualify(lambda width,relay,**kw:prior.Machine(width,relay,image=image,info=info,**kw))
    assert n2==n
    import test_m19_s3a3_slot0_link_gate_a as old_tests
    for base,relay in ((0x100000,False),(0x180000,True)):
        old_tests.qualify_lifetime(image,info,base,relay)
    for base in (0x10000,0x18000):old_tests.qualify_planner(image,info,base)
    old_tests.qualify_backend(image,info)
    print('M19_CHECKED_LINK_PASS',n2,'FRAME_REGRESSION',n3,'LEASE_REGRESSION',n4,
          'OWNER_REGRESSION',n5,info['sha256'],info['unit142_free'],info['lifecycle_free'],flush=True)

if __name__=='__main__':main()
