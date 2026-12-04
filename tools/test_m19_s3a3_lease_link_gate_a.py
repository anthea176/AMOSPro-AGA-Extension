#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private P11/P12 lease on real MC68020 instructions, modeled OS/DMA.
No AMOS or physical DMA claim. Caller receipts are still modeled.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unicorn.m68k_const import *
import test_m19_s3a3_owner_link_gate_a as prior
import m19_s3a3_lease_source as lease
from m19_s3a3_v14_checkpoint import linked
from compiler_relocation import unpack_ap20,RBSR
from build_m19_s2r_in_memory import assemble_bin

f,w=prior.f,prior.w
D,A=prior.D,prior.A
ROOT,PAIR,CTL=prior.ROOT,prior.PAIR,prior.CTL
VIEWGEN,SAFEGEN,READY=ROOT+1828,ROOT+1832,ROOT+1836
JOURNAL=prior.JOURNAL
SPECIAL,DBLIST,COUNTER=f.GFX+472,f.GFX+476,f.GFX+500

class Machine(prior.Machine):
    def __init__(self,width,relay,**kw):
        super().__init__(width,relay,**kw)
        self.owner_entry=self.entry
        self.lease_mode=False
        self.stall=False
        self.stall_after=None
        self.waits=0
        self.change=False
        self.publication=False
        self.u.mem_map(0xdff000,0x1000)
        self.w(0xdff002,0x02a0)
        self.w(f.GFX+18,504)
        self.l(SPECIAL,0x1234)
        self.l(COUNTER,100)
        # Model the exact P12 CopInit producer layout. Slot1 is the
        # actual neutral descriptor data and no slot points to the banks.
        for ch in range(8):
            addr=(w.BLANK if ch==0 else f.DATA if ch==1 else 0x58000+ch*16)
            at=f.CI+88+8*ch
            self.w(at,0x120+4*ch);self.w(at+2,addr>>16)
            self.w(at+4,0x122+4*ch);self.w(at+6,addr&65535)
        if kw.get('flat') is not None:
            self.lease_entry=prior.CORE_BASE+6
            self.backend_entry=prior.CORE_BASE+12
        else:
            image,info=kw['image'],kw['info']
            _,parts,_=unpack_ap20(image)
            core=parts[142]
            adjacent=prior.CORE_BASE+len(core)
            for name in ('lease','backend'):
                site,off=info[name+'_site'],info[name+'_offset']
                at=prior.CORE_BASE+site
                assert core[site:site+8]==RBSR+pack('>HH',143,off)+b'\x4e\x75'
                disp=adjacent-at-2
                assert disp==info[name+'_pc16']
                self.u.mem_write(at,pack('>Hh',0x6100,disp))
                setattr(self,name+'_entry',at)
            self.regions[0]=(prior.CORE_BASE,bytes(self.u.mem_read(prior.CORE_BASE,len(core))))

    def call(self,u,address,size,user):
        super().call(u,address,size,user)
        if address==f.GFX-270 and self.lease_mode:
            self.waits+=1
            if not self.stall and (self.stall_after is None or self.waits<=self.stall_after):
                self.l(COUNTER,(self.rl(COUNTER)+1)&0xffffffff)
            if self.change:self.l(SPECIAL,self.rl(SPECIAL)+1)

    def write(self,u,access,address,size,value,user):
        if self.publication and size==2:
            block=self.rl(f.GFX+50)
            if address in ({block+x for x in (6,10,14,18)}|{f.INS+x for x in (10,16,22,28)}):
                assert self.disabled and self.depth==1
                return
        return super().write(u,access,address,size,value,user)

    def action(self,action,**kw):
        self.entry=self.lease_entry;self.lease_mode=True;self.waits=0
        kw.setdefault('proof',1)  # lease consume is not owner dispose
        try:return self.service(action,**kw)
        finally:self.entry=self.owner_entry;self.lease_mode=False

    def publish_hidden(self):
        # Actual I2h publication of the never-written all-zero back pair.
        # This tests the lease generation transition without claiming a
        # production pack adapter (none exists yet).
        assert self.rl(READY)==2
        u=self.u;self.publication=True;self.swapping=True
        self.beams=[0,1];self.depth=0;self.locked=False
        self.irq_events=[];self.patch_writes=[];self.calls=[]
        u.mem_write(f.STACK,pack('>I',f.STOP))
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        for reg,val in ((D[0],1),(D[1],1),(D[6],7),(D[7],self.width),
                        (A[0],PAIR),(A[1],prior.WITNESS),(A[2],w.STATE),
                        (A[3],w.CACHE),(A[4],CTL)):
            u.reg_write(reg,val)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,f.STACK)
        try:
            u.emu_start(self.backend_entry,f.STOP,count=1000000)
            assert u.reg_read(UC_M68K_REG_PC)==f.STOP
            assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
            assert u.reg_read(D[0])==1
            assert all(u.reg_read(reg)==v for reg,v in keep.items())
            assert not self.depth and not self.disabled and not self.locked
        finally:self.publication=False;self.swapping=False
        assert self.rl(CTL)==2 and self.rl(READY)==2

def flat_bundle(vasm,source_root):
    with TemporaryDirectory(prefix='m19_lease_') as tmp:
        folder=Path(tmp);p=folder/'lease.s'
        s='lease_test_start:\n    bra.l AGSP_S3A3_OWNER\n    bra.l AGSP_S3A3_LEASE\n    bra.l s3x_backend_dispatch\n'
        s+=lease.life_source(source_root/'src/native/m19_s3')
        p.write_text(s,encoding='ascii')
        raw=assemble_bin(vasm,folder,p,'lease.bin')
        assert raw==assemble_bin(vasm,folder,p,'lease-second.bin')
        assert raw[:2]==raw[6:8]==raw[12:14]==b'\x60\xff'
        return raw

def qualify(factory):
    count=0
    for width in prior.WIDTHS:
        for relay in (False,True):
            def fresh(**kw):
                m=factory(width,relay,**kw)
                assert m.service(0)==1;m.adopted()
                return m
            for other in (0,0xfc):
                for db in (False,True):
                    m=fresh(other=other,db=db)
                    assert m.action(0)==1
                    assert (m.rl(VIEWGEN),m.rl(SAFEGEN),m.rl(READY))==(0x1234,0,1)
                    before=m.snapshot()
                    assert m.action(0)==0 and m.snapshot()==before
                    assert m.action(1)==0 and m.snapshot()==before
                    for gen in (1,2):
                        assert m.action(2)==1 and m.rl(READY)==2
                        before=m.snapshot()
                        assert m.action(2)==0 and m.snapshot()==before
                        assert m.action(0)==0 and m.snapshot()==before
                        m.publish_hidden()
                        assert m.rl(CTL+28)==gen and m.rl(CTL+24)==gen%2
                        assert m.action(1)==1 and m.waits==4
                        assert m.rl(READY)==1 and m.rl(SAFEGEN)==gen
                        before=m.snapshot()
                        assert m.action(1)==0 and m.snapshot()==before
                        count+=6
                    assert m.service(1)==1;m.close_owned();assert m.service(2)==1;m.empty()
                    count+=5
            for addr,value in ((SPECIAL,0),(DBLIST,1),(CTL+4,0),(CTL+16,f.S0),
                               (CTL+24,1),(CTL+28,1)):
                m=fresh();m.l(addr,value)
                if addr==SPECIAL:
                    assert m.action(0)==1 and m.rl(VIEWGEN)==0
                    assert m.action(2)==1 and m.action(0)==0
                else:
                    before=m.snapshot()
                    assert m.action(0)==0 and m.snapshot()==before
                count+=1
            for addr,value in ((f.CI+152,0x0d01fffe),(f.CI+0,0x00880000),
                               (f.CI+0,0x00960020),(f.CI+88,0x01240000)):
                m=fresh();m.l(addr,value);before=m.snapshot()
                rc=m.action(0)
                assert rc in (0,-211) and m.rl(READY)==0
                assert not m.free_events
                count+=1
            m=fresh();m.w(0xdff002,0x0200);assert m.action(0)==0 and m.rl(READY)==0;count+=1
            m=fresh(db=True);m.l(w.DB+20,3);assert m.action(0)==0 and m.rl(READY)==0;count+=1
            m=fresh();m.w(f.GFX+20,39);assert m.action(0)==0 and m.rl(READY)==0;count+=1
            m=fresh();assert m.action(0)==1
            m.l(SPECIAL,0x1235);assert m.action(2)==0 and m.rl(READY)==1;count+=1
            for fail in ('stall','change','late'):
                m=fresh();assert m.action(0)==1;assert m.action(2)==1;m.publish_hidden()
                if fail=='stall':m.stall=True
                elif fail=='change':m.change=True
                else:m.stall_after=2
                rc=m.action(1)
                assert rc==(-211 if fail=='late' else 0)
                assert m.rl(READY)==2 and m.rl(SAFEGEN)==0 and not m.free_events
                if fail=='late':
                    assert m.rl(JOURNAL)==0x80000000|width and m.action(1)==-211
                else:assert m.rl(CTL)==2
                count+=1
            # Counter wrap is unsigned progress, not a stale lease.
            m=fresh();assert m.action(0)==1;assert m.action(2)==1;m.publish_hidden()
            m.l(COUNTER,0xfffffffe)
            assert m.action(1)==1 and m.rl(COUNTER)==2 and m.rl(SAFEGEN)==1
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
        print('M19_LEASE_TARGETED_PASS',n,len(raw),sha256(raw).hexdigest(),flush=True)
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,a.cache)
    old,oldinfo=linked(*args,prior.owner)
    image,info=linked(*args,lease)
    assert (image,info)==linked(*args,lease)
    lease.compare_owner(old,oldinfo,image,info)
    with prior.v14_addresses():
        n2=qualify(lambda width,relay,**kw:Machine(width,relay,image=image,info=info,**kw))
        n3=prior.qualify(lambda width,relay,**kw:prior.Machine(width,relay,image=image,info=info,**kw))
    assert n2==n
    import test_m19_s3a3_slot0_link_gate_a as old_tests
    for base,relay in ((0x100000,False),(0x180000,True)):
        old_tests.qualify_lifetime(image,info,base,relay)
    for base in (0x10000,0x18000):old_tests.qualify_planner(image,info,base)
    old_tests.qualify_backend(image,info)
    print('M19_LEASE_LINK_PASS',n2,'OWNER_REGRESSION',n3,info['sha256'],info['unit142_free'],info['lifecycle_free'],flush=True)

if __name__=='__main__':main()
