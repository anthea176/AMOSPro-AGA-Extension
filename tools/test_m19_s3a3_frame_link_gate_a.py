#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise real linked frame packing + Copper publication, modeled OS.
Independent pixel/stream oracle; no physical DMA/AMOS claim.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unicorn.m68k_const import *
import test_m19_s3a3_lease_link_gate_a as leased
import m19_s3a3_frame_source as frame
from m19_s3a3_v14_checkpoint import linked
from compiler_relocation import unpack_ap20,RBSR
from build_m19_s2r_in_memory import assemble_bin
from test_m19_s3a3_exclusive_stream_gate_a import header,oracle

prior=leased.prior
f,w=leased.f,leased.w
D,A=leased.D,leased.A
ROOT,PAIR,CTL=leased.ROOT,leased.PAIR,leased.CTL
READY,SAFEGEN,JOURNAL=leased.READY,leased.SAFEGEN,leased.JOURNAL
REQ,SRC0,SRC1=0x50000,0x51000,0x53000
BANKS=prior.BANKS

class Machine(leased.Machine):
    def __init__(self,width,relay,**kw):
        super().__init__(width,relay,**kw)
        self.framing=False
        self.pack_writes=[]
        if kw.get('flat') is not None:
            self.frame_entry=prior.CORE_BASE+18
        else:
            image,info=kw['image'],kw['info']
            _,parts,_=unpack_ap20(image)
            core=parts[142]
            site,off=info['frame_site'],info['frame_offset']
            at=prior.CORE_BASE+site
            assert core[site:site+8]==RBSR+pack('>HH',143,off)+b'\x4e\x75'
            disp=prior.CORE_BASE+len(core)-at-2
            assert disp==info['frame_pc16']
            self.u.mem_write(at,pack('>Hh',0x6100,disp))
            self.frame_entry=at
            self.regions[0]=(prior.CORE_BASE,bytes(self.u.mem_read(prior.CORE_BASE,len(core))))

    def write(self,u,access,address,size,value,user):
        if self.framing and any(lo<=address and address+size<=lo+self.alloc for lo in BANKS[1-self.rl(CTL+24)]):
            assert self.rl(CTL)==1 and self.rl(READY)==2
            assert self.depth>=1 and not self.disabled
            self.pack_writes.append((address,size))
            return
        return super().write(u,access,address,size,value,user)

    def bodies(self):
        return tuple(bytes(self.u.mem_read(p,self.alloc)) for bank in BANKS for p in bank)

    def request(self,mode=2,h0=16,h1=7,y0=0,y1=31,x0=21,x1=301,v0=1,v1=1):
        if mode==4:h1,y1,x1,v1=h0,y0,x0,v0
        n0,n1=self.width//4*h0,self.width//4*h1
        b0=bytes((17*i+31)&255 for i in range(n0))
        b1=bytes((29*i+7)&255 for i in range(n1))
        q=[mode,v0,y0,h0,x0,SRC0,n0,v1,y1,h1,x1,SRC1,n1]
        self.u.mem_write(SRC0-8,b'\x9c'*8+b0+b'\x9c'*8)
        self.u.mem_write(SRC1-8,b'\x9c'*8+b1+b'\x9c'*8)
        self.u.mem_write(REQ-8,b'\x9b'*8+pack('>13I',*q)+b'\x9b'*8)
        want=(oracle(self.width,header(x0,44+y0,44+y0+h0),b0,self.alloc,v0),
              oracle(self.width,header(x1,44+y1,44+y1+h1)|(128 if mode==4 else 0),b1,self.alloc,v1))
        return q,want

    def frame(self,action=0,*,proof=1,ptr=REQ,beams=(0,1),injection=None,width=None):
        u=self.u
        self.framing=True;self.publication=True;self.swapping=True
        self.beams=list(beams);self.injection=injection
        self.depth=0;self.locked=False;self.calls=[];self.irq_events=[]
        self.pack_writes=[];self.patch_writes=[]
        u.mem_write(f.STACK-4112,prior.GUARD)
        u.mem_write(f.STACK+4,prior.GUARD)
        u.mem_write(f.STACK,pack('>I',f.STOP))
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        for reg,val in ((D[0],action),(D[1],self.width if width is None else width),
                        (D[2],proof),(D[3],self.other),(A[0],ROOT),(A[1],ptr),
                        (A[3],w.CACHE),(A[5],prior.AMOS)):
            u.reg_write(reg,val)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        before=bytes(u.mem_read(REQ-8,68))
        try:
            u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,f.STACK)
            u.emu_start(self.frame_entry,f.STOP,count=1500000)
            assert u.reg_read(UC_M68K_REG_PC)==f.STOP
            assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
            assert all(u.reg_read(reg)==v for reg,v in keep.items())
            assert not self.depth and not self.disabled and not self.locked
            assert bytes(u.mem_read(f.STACK-4112,16))==bytes(u.mem_read(f.STACK+4,16))==prior.GUARD
            assert bytes(u.mem_read(ROOT-72,16))==bytes(u.mem_read(ROOT+prior.SIZE-56,16))==prior.GUARD
            assert bytes(u.mem_read(REQ-8,68))==before
            for addr,data in self.regions:assert bytes(u.mem_read(addr,len(data)))==data
        finally:
            self.framing=False;self.publication=False;self.swapping=False;self.injection=None
        rc=u.reg_read(D[0])
        return rc if rc<0x80000000 else rc-0x100000000

def flat_bundle(vasm,source_root):
    with TemporaryDirectory(prefix='m19_frame_') as tmp:
        folder=Path(tmp);p=folder/'frame.s'
        s='frame_test_start:\n    bra.l AGSP_S3A3_OWNER\n    bra.l AGSP_S3A3_LEASE\n    bra.l s3x_backend_dispatch\n    bra.l AGSP_S3A3_FRAME\n'
        s+=frame.life_source(source_root/'src/native/m19_s3')
        p.write_text(s,encoding='ascii')
        raw=assemble_bin(vasm,folder,p,'frame.bin')
        assert raw==assemble_bin(vasm,folder,p,'frame-second.bin')
        assert all(raw[x:x+2]==b'\x60\xff' for x in (0,6,12,18))
        return raw

def qualify(factory,*,late_attempts=1):
    assert late_attempts in (1,3)
    count=0
    for width in prior.WIDTHS:
        for relay in (False,True):
            def fresh(**kw):
                m=factory(width,relay,**kw)
                assert m.service(0)==1;m.adopted()
                assert m.action(0)==1
                return m
            for db in (False,True):
                for other in (0,0xfc):
                    m=fresh(db=db,other=other)
                    # Four successive frames, both banks, both forms,
                    # maximum height, hidden/visible and independent geometry.
                    cases=[dict(mode=2,h0=256,h1=1,y1=255,x0=511),
                           dict(mode=4,h0=256,x0=1),
                           dict(mode=2,v0=0,h1=31,y1=225),
                           dict(mode=4,v0=0,h0=1,y0=255)]
                    for gen,params in enumerate(cases,1):
                        q,want=m.request(**params)
                        before=m.bodies()
                        source=[bytes(m.u.mem_read(q[i]-8,q[i+1]+16)) for i in (5,11)]
                        assert m.frame()==1,(width,relay,gen,m.rl(READY),m.rl(CTL))
                        front=m.rl(CTL+24)
                        assert m.rl(CTL)==2 and m.rl(CTL+28)==gen and front==gen%2
                        assert m.rl(READY)==2 and m.rl(SAFEGEN)==gen-1
                        assert m.bodies()[2*front:2*front+2]==want
                        old=1-front
                        assert m.bodies()[2*old:2*old+2]==before[2*old:2*old+2]
                        assert m.pack_writes
                        assert [bytes(m.u.mem_read(q[i]-8,q[i+1]+16)) for i in (5,11)]==source
                        saved=m.snapshot();bodies=m.bodies()
                        assert m.frame()==0 and m.snapshot()==saved and m.bodies()==bodies and not m.pack_writes
                        assert m.frame(1)==0 and not m.pack_writes
                        assert m.action(1)==1 and m.rl(READY)==1 and m.rl(SAFEGEN)==gen
                        count+=5
                    assert m.service(1)==1;m.close_owned();assert m.service(2)==1;m.empty()
                    count+=2
            m=fresh();_,want=m.request(mode=4,h0=64)
            before=m.bodies()
            assert m.frame(beams=(7,)*late_attempts)==0
            assert m.rl(READY)==3 and m.rl(CTL)==1 and m.rl(CTL+28)==0
            assert m.bodies()[:2]==before[:2] and m.bodies()[2:]==want
            staged=m.bodies();saved=m.snapshot()
            assert m.frame()==0 and not m.pack_writes and m.snapshot()==saved
            assert m.action(1)==0 and m.snapshot()==saved
            assert m.frame(1,ptr=0,beams=(8,)*late_attempts)==0 and not m.pack_writes and m.bodies()==staged
            assert m.frame(1,ptr=0)==1 and not m.pack_writes and m.bodies()==staged
            assert m.rl(READY)==2 and m.rl(CTL+28)==1
            assert m.action(1)==1 and m.rl(READY)==1
            count+=6
            # Every invalid descriptor is refused BEFORE lease consumption.
            for field,value in ((0,3),(1,2),(2,256),(3,0),(3,257),(4,512),
                                (5,0),(5,ROOT),(5,f.S0),(5,BANKS[1][0]),
                                (6,1),(7,2),(8,256),(9,257),(10,512),
                                (11,SRC0),(11,SRC0+2),(12,0)):
                m=fresh();m.request(h0=16,h1=16)
                m.l(REQ+4*field,value)
                saved=m.snapshot();bodies=m.bodies()
                assert m.frame()==0 and m.snapshot()==saved and m.bodies()==bodies and not m.pack_writes,(width,field,value)
                count+=1
            m=fresh();m.request(mode=4);m.l(REQ+4*10,1)
            saved=m.snapshot();assert m.frame()==0 and m.snapshot()==saved
            count+=1
            for kw in (dict(proof=0),dict(width=17),dict(ptr=0),dict(ptr=ROOT),dict(ptr=REQ+1)):
                m=fresh();m.request();saved=m.snapshot();bodies=m.bodies()
                assert m.frame(**kw)==0 and m.snapshot()==saved and m.bodies()==bodies
                count+=1
            # DB pending and changed view prevent even detached writes.
            m=fresh(db=True);m.request();m.l(w.DB+20,3)
            assert m.frame()==0 and m.rl(READY)==1 and not m.pack_writes;count+=1
            m=fresh();m.request();m.l(leased.SPECIAL,0x1235)
            assert m.frame()==0 and m.rl(READY)==1 and not m.pack_writes;count+=1
            # IRQ loss during I2h publication: no repack/free on uncertainty.
            m=fresh();m.request()
            assert m.frame(injection='focus_irq')==-211
            assert m.rl(JOURNAL)==(0x80000000|width)
            saved=m.snapshot();bodies=m.bodies()
            assert m.frame(1,ptr=0)==-211 and m.snapshot()==saved and m.bodies()==bodies and not m.free_events
            count+=2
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
        print('M19_FRAME_TARGETED_PASS',n,len(raw),sha256(raw).hexdigest(),flush=True)
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,a.cache)
    old,oldinfo=linked(*args,leased.lease)
    image,info=linked(*args,frame)
    assert (image,info)==linked(*args,frame)
    frame.compare_lease(old,oldinfo,image,info)
    with prior.v14_addresses():
        n2=qualify(lambda width,relay,**kw:Machine(width,relay,image=image,info=info,**kw))
        n3=leased.qualify(lambda width,relay,**kw:leased.Machine(width,relay,image=image,info=info,**kw))
        n4=prior.qualify(lambda width,relay,**kw:prior.Machine(width,relay,image=image,info=info,**kw))
    assert n2==n
    import test_m19_s3a3_slot0_link_gate_a as old_tests
    for base,relay in ((0x100000,False),(0x180000,True)):
        old_tests.qualify_lifetime(image,info,base,relay)
    for base in (0x10000,0x18000):old_tests.qualify_planner(image,info,base)
    old_tests.qualify_backend(image,info)
    print('M19_FRAME_LINK_PASS',n2,'LEASE_REGRESSION',n3,'OWNER_REGRESSION',n4,
          info['sha256'],info['unit142_free'],info['lifecycle_free'],flush=True)

if __name__=='__main__':main()
