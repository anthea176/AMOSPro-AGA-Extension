#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One native transaction gate, then the same service through actual AP20.

Reuse the modeled I2g/I2h OS/LVO fixtures, but allocate every pair
resource via the new native owner entry. Root/witness/control addresses
are the actual v14 offsets, not a second registry. The modeled caller
holds the exact named borrow. No native AMOS, DMA or focus claim.
"""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
from struct import pack,unpack_from
from tempfile import TemporaryDirectory
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
import test_m19_s3a3_exclusive_natural_gate_a as natural
import m19_s3a3_owner_source as owner
from m19_s3a3_v14_checkpoint import linked
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from build_m19_s2r_in_memory import assemble_bin

f,w,r=natural.f,natural.w,natural.r
swap=natural.swap
D,A=f.D,f.A
ROOT,AMOS,TASK=0x80000,0x81000,0x82000
SESSION,PAIR,WITNESS,CTL=ROOT+1656,ROOT+1676,ROOT+1732,ROOT+1796
GFX_RECEIPT,JOURNAL=ROOT+1840,ROOT+1844
CORE_BASE,FAR=0x100000,0x42000000
BANKS=swap.BANKS
WIDTHS=(16,32,64)
EX=f.EX
ALLOC,FREE,TYPE=EX-198,EX-210,EX-534
INITBM,ALLOCDATA,FREEDATA=f.GFX-390,f.GFX-1020,f.GFX-1032
SETPOINTER=f.INT-270
SIZE=2132
GUARD=b'\x9d'*16


@contextmanager
def v14_addresses():
    # The historical fixtures import several constants by value. Update
    # only their test variables during this new test; no files are edited.
    changes=((f,'R',PAIR),(w,'R',PAIR),(r,'R',PAIR),(w,'W',WITNESS),(swap,'CTL',CTL))
    old=[(m,k,getattr(m,k)) for m,k,v in changes]
    try:
        for m,k,v in changes:setattr(m,k,v)
        yield
    finally:
        for m,k,v in old:setattr(m,k,v)


def flat_bundle(vasm,source_root):
    with TemporaryDirectory(prefix='m19_owner_') as tmp:
        folder=Path(tmp);p=folder/'owner.s'
        s='owner_start:\n    bra.l AGSP_S3A3_OWNER\n'
        s+=owner.life_source(source_root/'src/native/m19_s3')
        p.write_text(s,encoding='ascii')
        raw=assemble_bin(vasm,folder,p,'owner.bin')
        assert raw==assemble_bin(vasm,folder,p,'owner-second.bin')
        return raw


class Machine(natural.Natural):
    def __init__(self,width,relay,*,flat=None,image=None,info=None,other=0,db=False,oldwidth=None):
        # Actual kernel code runs only in the source-built service.
        # The inherited fixture entry bodies are unused; its modeled OS
        # and Copper-list witnesses remain the original independent ones.
        base=0x18000 if relay else 0x10000
        super().__init__(b'\x4e\x75'*16,base,width//16,False)
        self.width=width
        self.u.mem_map(CORE_BASE,0x20000)
        if flat is not None:
            self.u.mem_write(CORE_BASE,flat);self.entry=CORE_BASE
            self.regions=[(CORE_BASE,flat)]
        else:
            _,parts,_=unpack_ap20(image)
            core,life=parts[142],parts[143]
            adjacent=CORE_BASE+len(core)
            life_start=FAR if relay else adjacent
            if relay:
                self.u.mem_map(FAR,0x10000)
                self.u.mem_write(adjacent,pack('>HI',0x4ef9,FAR))
            self.u.mem_write(CORE_BASE,core);self.u.mem_write(life_start,life)
            site,off=info['owner_site'],info['owner_offset']
            assert core[site:site+8]==RBSR+pack('>HH',143,off)+b'\x4e\x75'
            self.entry=CORE_BASE+site
            disp=adjacent-(self.entry+2)
            assert disp==info['owner_pc16']
            self.u.mem_write(self.entry,pack('>Hh',0x6100,disp))
            self.regions=[(CORE_BASE,bytes(self.u.mem_read(CORE_BASE,len(core)))),(life_start,life)]
        self.reset(44,40,width=self.words if oldwidth is None else oldwidth,other=other)
        self.context_setup(db)
        self.u.mem_write(ROOT-72,GUARD+bytes(SIZE)+GUARD)
        self.l(ROOT-8,0x41475350);self.l(ROOT-4,0x000e0854)
        self.l(ROOT-16,TASK);self.w(ROOT-42,1)
        for at,val in ((4,AMOS),(8,w.STATE),(12,f.SCR),(16,TASK),(48,TASK)):
            self.l(ROOT+at,val)
        self.l(AMOS+456,w.STATE)
        self.u.mem_write(w.STATE+12,pack('>5I',320,256,256,0x21000,8))
        self.u.mem_write(SESSION,pack('>5I',2,f.SCR,w.WIN,f.INT,1))
        self.l(GFX_RECEIPT,f.GFX)
        self.w(EX+16,702);self.w(EX+20,40)
        # Exact caller-validated upper layout fixture: independent
        # metadata and visible OS descriptor identities.
        n=0
        for ch in range(2,8):
            if other&(1<<ch):
                at=ROOT+52+228*(ch-2)
                self.l(at,f.GFX);self.l(at+12,width);self.l(at+16,2)
                self.l(at+20,ch);self.l(at+24,31);self.l(at+36,f.VP)
                self.l(at+96,ch);n+=1
        self.l(ROOT,n)
        self.live={}
        self.alloc_events=[];self.free_events=[]
        self.alloc_fail=None;self.data_fail=False;self.bad_data=False
        self.fail=None;self.calls=[];self.events=[];self.retiring=False
        for addr in (ALLOC,INITBM,ALLOCDATA,SETPOINTER):
            self.u.mem_write(addr,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)

    def write(self,u,access,address,size,value,user):
        # Exact private receipt fields and actual owned VP.UCopIns only.
        assert any(lo<=address and address+size<=hi for lo,hi in (
            (f.STACK-4096,f.STACK),(PAIR,GFX_RECEIPT),
            (JOURNAL,JOURNAL+4),(f.VP+20,f.VP+24))),('owner write',hex(address),size)

    def call(self,u,address,size,user):
        d0,d1,d2,d3=(u.reg_read(x) for x in D[:4])
        a0,a1,a2=(u.reg_read(x) for x in A[:3])
        if address==ALLOC:
            assert not self.depth and u.reg_read(A[6])==EX
            assert self.rl(JOURNAL)==(0x80000000|self.width)
            i=len(self.alloc_events)
            assert i<5
            ptr=(*BANKS[0],*BANKS[1],f.UCL)[i]
            n=self.alloc if i<4 else 12
            assert d0==n and d1==(0x10002 if i<4 else 0x10001)
            self.alloc_events.append((ptr,n))
            rc=0
            if i!=self.alloc_fail:
                assert ptr not in self.live
                self.live[ptr]=(n,3 if i<4 else 5)
                self.u.mem_write(ptr,bytes(n));rc=ptr
            self.clobber(u,rc);return
        if address==TYPE:
            # No stale read/probe of a freed bank/descriptor may be
            # interpreted as valid ownership by the inherited fixture.
            p=a1
            owned=(*BANKS[0],*BANKS[1],f.UCL,f.NEUT,f.DATA)
            lengths=(self.alloc,self.alloc,self.alloc,self.alloc,12,16,self.neutral_size)
            for ptr,n in zip(owned,lengths):
                if ptr<=p<ptr+n:
                    self.clobber(u,self.live[ptr][1] if ptr in self.live else 0)
                    return
            return super().call(u,address,size,user)
        if address==INITBM:
            assert not self.depth and u.reg_read(A[6])==f.GFX
            assert (d0,d1,d2)==(4,self.width,16)
            assert f.STACK-4096<a0<f.STACK-40
            self.u.mem_write(a0,pack('>HHBBH',self.width//8,16,0,4,0)+bytes(32))
            self.clobber(u,0);return
        if address==ALLOCDATA:
            assert not self.depth and u.reg_read(A[6])==f.GFX
            assert bytes(u.mem_read(a1,16))==pack('>4I',0x81000000,self.width,0,0)
            assert self.rw(a2)==self.width//8 and self.rw(a2+2)==16 and self.rb(a2+5)==4
            planes=[self.rl(a2+8+4*i) for i in range(4)]
            assert len(set(planes))==1 and bytes(u.mem_read(planes[0],self.width*2))==bytes(self.width*2)
            assert self.rl(JOURNAL)==(0x80000000|self.width) and self.rl(PAIR)==0
            if self.data_fail:
                self.clobber(u,0);return
            self.live[f.NEUT]=(16,5);self.live[f.DATA]=(self.neutral_size,3)
            self.u.mem_write(f.NEUT,bytes(16));self.u.mem_write(f.DATA,bytes(self.neutral_size))
            self.l(f.NEUT,f.DATA);self.w(f.NEUT+4,16);self.w(f.NEUT+12,self.words)
            # POS/CTL can be initialized before Get. Pixel rows and
            # the terminal row, not the entire header, must be zero.
            self.w(f.DATA+2,0x1000)
            self.w(f.DATA+self.width//8,0x1000)
            if self.bad_data:self.b(f.DATA+3,0x80)
            self.clobber(u,f.NEUT);return
        if address==SETPOINTER:
            assert not self.depth and u.reg_read(A[6])==f.INT
            assert (a0,a1,d0,d1,d2,d3)==(w.WIN,w.BLANK,16,16,0,0)
            assert self.rl(PAIR)==1
            self.l(w.WIN+74,w.BLANK);self.l(w.WIN+78,0x10100000)
            self.b(f.GFX+452,self.rb(f.GFX+452)&0xfe)
            self.calls.append('cursor');self.clobber(u,0);return
        if address==FREE:
            assert not self.depth and u.reg_read(A[6])==EX
            assert self.rl(JOURNAL)==(0x80000000|self.width)
            assert a1 in self.live and self.live[a1][0]==d0
            state=self.rl(PAIR)
            if a1!=f.UCL:
                assert state==0 or (self.closed and state in (10,11))
            self.live.pop(a1);self.free_events.append((a1,d0))
            self.freed.add('ucl' if a1==f.UCL else a1)
            self.calls.append('freemem');self.events.append('freemem')
            self.clobber(u,0);return
        if address==FREEDATA:
            assert not self.depth and u.reg_read(A[6])==f.GFX and a2==f.NEUT
            assert self.rl(JOURNAL)==(0x80000000|self.width)
            assert self.rl(PAIR)==0 or (self.closed and self.rl(PAIR)==10)
            assert self.rb(f.GFX+166)==(self.other|1)
            assert f.NEUT in self.live and f.DATA in self.live
            del self.live[f.NEUT],self.live[f.DATA]
            self.freed.add('data');self.calls.append('freedata');self.events.append('freedata')
            self.clobber(u,0);return
        return super().call(u,address,size,user)

    def snapshot(self):return bytes(self.u.mem_read(ROOT-56,SIZE))
    def service(self,action,*,proof=None,width=None,mask=None):
        self.retiring=action in (1,2)
        u=self.u
        u.mem_write(f.STACK-4112,GUARD);u.mem_write(f.STACK+4,GUARD)
        u.mem_write(f.STACK,pack('>I',f.STOP))
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        for reg,val in ((D[0],action),(D[1],self.width if width is None else width),
                        (D[2],(2 if action==2 else 1) if proof is None else proof),
                        (D[3],self.other if mask is None else mask),
                        (A[0],ROOT),(A[3],w.CACHE),(A[5],AMOS)):
            u.reg_write(reg,val&0xffffffff)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,f.STACK)
        self.calls=[];self.locked=False;self.depth=0
        u.emu_start(self.entry,f.STOP,count=1000000)
        assert u.reg_read(UC_M68K_REG_PC)==f.STOP
        assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
        assert all(u.reg_read(reg)==v for reg,v in keep.items())
        assert not self.locked and not self.depth and not self.disabled
        assert bytes(u.mem_read(f.STACK-4112,16))==bytes(u.mem_read(f.STACK+4,16))==GUARD
        assert bytes(u.mem_read(ROOT-72,16))==bytes(u.mem_read(ROOT+SIZE-56,16))==GUARD
        for a,b in self.regions:assert bytes(u.mem_read(a,len(b)))==b
        rc=u.reg_read(D[0])
        return rc if rc<0x80000000 else rc-0x100000000

    def close_owned(self):
        # Modeled actual successful CloseScreen + legacy State cleanup.
        # No production hook invokes this proof yet.
        self.close()
        self.l(w.STATE+36,0);self.l(w.STATE+32,0)

    def adopted(self):
        assert self.rl(PAIR)==4 and self.rl(JOURNAL)==self.width
        assert self.rl(CTL)==1 and self.rl(CTL+24)==self.rl(CTL+28)==0
        assert self.rl(WITNESS)==1 and self.rl(CTL+4)==PAIR
        assert self.rl(ROOT+1836)==0
        assert self.live.keys()==set((*BANKS[0],*BANKS[1],f.UCL,f.NEUT,f.DATA))
        for bank in BANKS:
            for ptr in bank:assert bytes(self.u.mem_read(ptr,self.alloc))==bytes(self.alloc)
        assert self.rb(f.GFX+166)==(self.other|3)

    def empty(self):
        assert not self.live
        assert bytes(self.u.mem_read(PAIR,GFX_RECEIPT-PAIR))==bytes(GFX_RECEIPT-PAIR)
        assert self.rl(JOURNAL)==0


def qualify(factory):
    count=0
    for width in WIDTHS:
        for relay in (False,True):
            def fresh(**kw):return factory(width,relay,**kw)
            for other in (0,0xfc):
                for db in (False,True):
                    m=fresh(other=other,db=db)
                    before=m.snapshot()
                    assert m.service(0)==1;m.adopted()
                    saved=m.snapshot();assert m.service(0)==0 and m.snapshot()==saved
                    assert m.service(2)==0 and m.snapshot()==saved
                    assert m.service(1,width=17)==0 and m.snapshot()==saved
                    assert m.service(1)==1 and m.rl(PAIR)==10
                    assert m.rb(f.GFX+166)==other|1
                    assert m.service(1)==1
                    assert f.UCL not in m.live and len(m.live)==6
                    assert m.service(2)==0
                    m.close_owned()
                    assert m.service(2)==1;m.empty()
                    assert m.service(2)==0
                    assert len(m.free_events)==5 and len(set(m.free_events))==5
                    assert bytes(m.u.mem_read(ROOT+52,6*228))==before[56+52:56+52+6*228]
                    count+=9
            # Width negotiation from 16, reapply actual hidden pointer.
            m=fresh(oldwidth=1)
            assert m.service(0)==1;m.adopted()
            assert 'cursor' in m.calls
            assert m.service(1)==1;m.close_owned();assert m.service(2)==1;m.empty()
            count+=3
            # Four CHIP blocks, UCL header, neutral descriptor OOM.
            for at in range(5):
                m=fresh();m.alloc_fail=at;before=m.snapshot()
                assert m.service(0)==0;m.empty()
                assert m.snapshot()==before and len(m.free_events)==at
                count+=1
            m=fresh();m.data_fail=True;before=m.snapshot()
            assert m.service(0)==0;m.empty();assert m.snapshot()==before
            assert len(m.free_events)==5;count+=1
            m=fresh();m.fail='getfail';before=m.snapshot()
            assert m.service(0)==0;m.empty();assert m.snapshot()==before
            count+=1
            for fail in ('getambiguous','movebad','partial','badins','make','rethink','badwait'):
                m=fresh();m.fail=fail
                assert m.service(0)==-211,(width,fail,m.rl(PAIR),m.calls)
                assert m.rl(JOURNAL)==0x80000000|width and not m.free_events
                saved=m.snapshot();calls=list(m.alloc_events)
                assert m.service(0)==-211 and m.service(1)==-211
                assert m.snapshot()==saved and m.alloc_events==calls and not m.free_events
                count+=3
            m=fresh();m.bad_data=True
            assert m.service(0)==-211 and not m.free_events
            assert m.service(1)==-211;count+=2
            m=fresh();before=m.snapshot()
            for act,proof in ((0,0),(0,2),(1,2),(2,1),(3,1)):
                assert m.service(act,proof=proof)==0 and m.snapshot()==before
                count+=1
            for address,value in ((ROOT-4,0xd0770),(ROOT+16,0),(ROOT+48,TASK+4),
                                   (SESSION+16,0),(ROOT+1848,1)):
                m=fresh();m.l(address,value);saved=m.snapshot()
                assert m.service(0)==0 and m.snapshot()==saved and not m.alloc_events
                count+=1
    return count


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical-alpha10',type=Path)
    p.add_argument('--exact-alpha14',type=Path)
    p.add_argument('--source-root',required=True,type=Path)
    p.add_argument('--cache',type=Path)
    p.add_argument('--targeted-only',action='store_true')
    a=p.parse_args()
    with v14_addresses():
        raw=flat_bundle(a.vasm.resolve(),a.source_root.resolve())
        n=qualify(lambda width,relay,**kw:Machine(width,relay,flat=raw,**kw))
        print('M19_OWNER_TARGETED_PASS',n,len(raw),sha256(raw).hexdigest(),flush=True)
    if a.targeted_only:return
    assert a.cache and a.historical_alpha10 and a.exact_alpha14
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,a.cache,owner)
    image,info=linked(*args)
    assert (image,info)==linked(*args)
    with v14_addresses():
        n2=qualify(lambda width,relay,**kw:Machine(width,relay,image=image,info=info,**kw))
    assert n2==n
    # Run every prior linked regression with the new child layout.
    import test_m19_s3a3_slot0_link_gate_a as prior
    for base,relay in ((0x100000,False),(0x180000,True)):
        prior.qualify_lifetime(image,info,base,relay)
    for base in (0x10000,0x18000):prior.qualify_planner(image,info,base)
    prior.qualify_backend(image,info)
    print('M19_OWNER_LINK_PASS',n2,json.dumps(info,sort_keys=True),flush=True)


if __name__=='__main__':main()
