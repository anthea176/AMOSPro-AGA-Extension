#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2b native v12 drain/Retire/Reclaim; V39/V40 OS vectors modeled.
Publication fixtures are not a real acquisition or DMA proof.
"""
import argparse
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from struct import pack
import shutil
import tempfile
from m19_s3a2_lifecycle_source import retire_source
from m19_s3a2_channels import CHANNELS, Record, layouts, members, count, owned
import test_m19_s3a2_registry_gate_a as reg
from build_m19_s2r_in_memory import assemble_bin
from m19_s2k_gate_identity import protected_identity

P2A_SHA='292edcc54001882a202b81012de40c2508482d234a8e5ec8df888fb7064ba1dc'
GFX,ROOT,TASK,A,D=reg.GFX,reg.ROOT,reg.TASK,reg.A,reg.D
CI,TAB,LOF,SHF,VIEW=0x90000,0x91000,0x92000,0x93000,0x94000
NEUTRAL=CI+176
PTRS=reg.PTRS
slot=reg.slot
EMPTY=(None,)*7


class NativeRegistry(reg.Machine):
    def __init__(self,code,base,version):
        super().__init__(code,base,model_lifecycle=False)
        self.holders={}
        self.foreign={0}
        self.exposed=set()
        self.waits={}
        self.releases=[]
        self.free_data=[]
        self.fault=None
        self.descriptor_owner={}
        self.w16(GFX+16,1100);self.w16(GFX+18,450);self.w16(GFX+20,version)
        self.w32(GFX+38,CI);self.w32(GFX+208,TAB)
        self.w32(GFX+50,LOF);self.w32(GFX+54,SHF)
        self.w16(GFX+444,1)
        self.u.mem_write(GFX+448,b'\x01')
        for off in (270,414,1032):self.u.mem_write(GFX-off,b'\x4e\x75')
        for ch in range(8):
            self.w16(CI+88+8*ch,0x120+4*ch)
            self.w16(CI+92+8*ch,0x122+4*ch)
            self.copper(ch,NEUTRAL)
        self.set_foreign(0)
        self.sync()

    def valid(self,a,n):
        for base,length,flags in ((GFX,450,1),(CI,192,3),(TAB,32,1),
                                  (LOF,16,1),(SHF,16,1),(VIEW,18,1)):
            if base<=a and a+n<=base+length:return flags
        return super().valid(a,n)
    def sync(self):
        self.u.mem_write(GFX+166,bytes([sum(1<<c for c in set(self.holders)|self.foreign)]))
    def copper(self,ch,p):
        self.w16(CI+90+8*ch,p>>16);self.w16(CI+94+8*ch,p&65535)
    def copper_read(self,ch):
        return self.word(CI+90+8*ch)<<16|self.word(CI+94+8*ch)
    def channel_snapshot(self,ch):
        return self.read(CI+88+8*ch,8),self.get(TAB+4*ch),bool(self.read(GFX+166,1)[0]&(1<<ch))
    def set_foreign(self,ch):
        assert ch not in self.holders
        self.foreign.add(ch)
        self.w32(TAB+4*ch,0x151000+0x100*ch)
        self.copper(ch,0x155000+0x100*ch)
    def fill_native(self,records,*,height=16,stage=False,foreign=()):
        self.fill(records,height=height,stage=stage)
        for r in records:
            if not r:continue
            ch=r.channel;p=slot(ch)
            self.w16(GFX+444,r.width//16)
            for off in PTRS:
                desc=self.get(p+off)
                if desc:self.descriptor_owner[desc]=ch
            if r.state:self.exposed.add(ch)
            self.waits[ch]=0
            held=(members(ch,r.kind) if r.state in (7,15,31)
                  else {ch} if r.state==5 else set())
            for c in held:
                assert c not in self.holders and c not in self.foreign
                self.holders[c]=ch
                if r.state in (15,31):
                    desc=self.get(p+52+4*(c-ch))
                    assert desc
                    self.w32(TAB+4*c,desc)
                    self.copper(c,self.get(desc))
        for c in foreign:self.set_foreign(c)
        self.sync()

    def os(self,u,address,size,user):
        if address not in (GFX-414,GFX-270,GFX-1032):
            return super().os(u,address,size,user)
        assert self.op==reg.DRAIN and self.depth==0 and self.get(ROOT+16)==TASK
        assert u.reg_read(A[6])==GFX
        p=u.reg_read(A[3])
        ch=CHANNELS[(p-ROOT-52)//228]
        assert ch in CHANNELS and p==slot(ch) and self.get(p+96)
        if address==GFX-414:
            c=u.reg_read(D[0])
            assert self.holders.get(c)==ch and c not in self.foreign
            assert not self.get(p+24)&(1<<(c-ch))
            assert self.get(p+84)&0x80000000
            del self.holders[c];self.sync()
            self.w32(TAB+4*c,0);self.copper(c,NEUTRAL)
            self.releases.append(c);self.events.append(('FreeSprite',c))
            if self.fault==('release',c):
                self.w32(TAB+4*c,0x159000)
        elif address==GFX-270:
            assert ch not in self.holders.values() and self.get(p+24)==4
            self.waits[ch]+=1;self.events.append(('WaitTOF',ch))
            if self.fault==('wait',ch):
                self.fault=None
                self.w32(GFX+50,LOF+4)
        else:
            desc=u.reg_read(A[2])
            assert self.descriptor_owner[desc]==ch and self.get(p+24)==32
            assert ch not in self.holders.values()
            assert desc not in [self.get(p+off) for off in PTRS]
            if ch in self.exposed:assert self.waits[ch]>=2
            stream=self.get(desc)
            length,flags=self.allocs[stream]
            assert flags==3
            for c in range(8):
                assert self.get(TAB+4*c)!=desc
                assert not stream<=self.copper_read(c)<stream+length
            assert self.allocs.pop(desc)[1]==1 and self.allocs.pop(stream)[1]==3
            self.free_data.append(desc);self.events.append(('FreeSpriteData',desc))
        self.volatile()


def one(r):
    return tuple(r if ch==r.channel else None for ch in CHANNELS)


def qualify_registry(code,base,version):
    def fresh(records,**kw):
        m=NativeRegistry(code,base,version)
        assert m.enter()==(ROOT,0) and m.scan()==(0,127)
        m.fill_native(records,**kw)
        return m
    cases=drains=0
    for i,layout in enumerate(layouts()):
        width=(16,32,64)[i%3]
        records=tuple(replace(r,width=width) if r else None for r in layout)
        m=fresh(records,stage=bool(i%2),height=(1,16,256)[i%3])
        assert m.scan()==(0,sum(1<<j for j,ch in enumerate(CHANNELS) if not owned(records)&(1<<ch)))
        for r in records:
            if not r:continue
            ch=r.channel;target=members(ch,r.kind)
            other={c:m.channel_snapshot(c) for c in range(8) if c not in target}
            peers={c:m.read(slot(c),228) for c in CHANNELS if c!=ch}
            before=len(m.releases)
            assert m.drain(2,r.ident)==(1,0),(version,records,ch)
            assert m.releases[before:]==sorted(target,reverse=True)
            assert m.waits[ch]==2 and m.read(slot(ch),228)==bytes(228)
            assert all(m.channel_snapshot(c)==s for c,s in other.items())
            assert all(m.read(slot(c),228)==s for c,s in peers.items())
            drains+=1
        if not count(records):assert m.drain(2,64)==(1,0)
        assert not m.holders and not m.allocs and m.leave()==(1,0)
        assert not m.root_size
        cases+=1
    # Partial/refused Get, private blank, and active/uncertain publication,
    # including a foreign even or odd physical neighbour.
    for ch in CHANNELS:
        for state in (0,4,5,15,31):
            r=Record(ch,ch,2,32,state)
            m=fresh(one(r),foreign=(ch^1,),stage=True)
            peer=m.channel_snapshot(ch^1)
            assert m.drain(2,ch)==(1,0)
            assert m.releases==([ch] if state in (5,15,31) else [])
            assert m.waits[ch]==(0 if state==0 else 2)
            assert m.channel_snapshot(ch^1)==peer and not m.allocs
            assert m.leave()==(1,0)
            cases+=1
    for ch in (2,4,6):
        for state in (0,4,5,7,15,31):
            r=Record(ch,ch,4,64,state)
            m=fresh(one(r),foreign=(ch+1,) if state in (0,4,5) else (),stage=True)
            before=m.channel_snapshot(ch+1)
            assert m.drain(2,ch)==(1,0)
            expected=([ch+1,ch] if state in (7,15,31) else [ch] if state==5 else [])
            assert m.releases==expected and m.waits[ch]==(0 if state==0 else 2)
            if state in (0,4,5):assert m.channel_snapshot(ch+1)==before
            assert not m.allocs and m.leave()==(1,0)
            cases+=1
    # Fail closed on observed ownership drift, stale release receipt,
    # changed list start or any foreign table/Copper reference into ours.
    for ch in CHANNELS:
        for fault in ('lost','release','wait','table','copper','quarantine'):
            m=fresh(one(Record(ch,ch,2,32)),foreign=(ch^1,),stage=True)
            p=slot(ch);desc=m.get(p+52);stream=m.get(desc)
            peer=m.channel_snapshot(ch^1)
            if fault=='lost':
                m.u.mem_write(GFX+166,bytes([m.read(GFX+166,1)[0]&~(1<<ch)]))
            elif fault=='release':m.fault=('release',ch)
            elif fault=='wait':m.fault=('wait',ch)
            elif fault=='table':m.w32(TAB+4*(0 if ch!=1 else 2),desc)
            elif fault=='copper':m.copper(0 if ch!=1 else 2,stream+2)
            else:m.w32(p+24,0x80000005)
            assert m.drain(2,ch)==(0,0) and not m.free_data,(ch,fault)
            assert m.channel_snapshot(ch^1)==peer and m.get(ROOT)==1
            if fault in ('lost','quarantine'):assert not m.releases
            else:assert m.releases==[ch]
            # Quarantine cannot be cleared automatically.
            if fault=='quarantine':
                assert m.drain(0)==(0,0) and not m.free_data
                cases+=1
                continue
            if fault=='lost':m.sync()
            elif fault=='release':m.w32(TAB+4*ch,0);m.fault=None
            elif fault=='wait':m.w32(GFX+50,LOF)
            elif fault in ('table','copper'):
                c=0 if ch!=1 else 2
                if c==0:m.set_foreign(0)
                else:m.w32(TAB+4*c,0);m.copper(c,NEUTRAL)
            assert m.drain(2,ch)==(1,0) and m.releases==[ch]
            assert not m.allocs and m.channel_snapshot(ch^1)==peer
            assert m.leave()==(1,0)
            cases+=1
    # Missing/unmapped short field in a progressive View. Refuse an
    # interlaced/ambiguous state, retain allocations, then retry after
    # restoring the proven progressive context.
    for residual in (0,0xdead0000):
        for lace in (0,4):
            m=fresh(one(Record(1,1,2,32)),stage=True)
            m.w32(GFX+34,VIEW);m.w32(GFX+54,residual)
            m.w32(VIEW+8,0);m.w16(VIEW+16,lace);m.w16(GFX+158,lace)
            peer=m.channel_snapshot(0)
            if lace:
                assert m.drain(2,1)==(0,0) and not m.free_data
                m.w16(VIEW+16,0);m.w16(GFX+158,0)
            assert m.drain(2,1)==(1,0) and not m.allocs
            assert m.channel_snapshot(0)==peer and m.leave()==(1,0)
            cases+=1
    # Preclose across mixed records; native drain never uses the P2a
    # Python callbacks. Successful OS Close is outside this slice.
    mixed=next(x for x in layouts() if count(x)==4 and any(r and r.kind==4 for r in x))
    m=fresh(mixed,stage=True)
    assert m.drain(0)==(1,0) and not m.holders and not m.allocs
    m.w32(ROOT+12,0);m.w32(ROOT+48,0)
    assert m.drain(1)==(1,0) and m.leave()==(1,0)
    cases+=1
    print('S3A2_V12_NATIVE_DRAIN_CPU_PASS',hex(base),'V'+str(version),
          'cases',cases,'layout drains',drains,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    vasm=p.parse_args().vasm.resolve()
    witnesses=protected_identity()
    assert sha256(reg.bundle(vasm,12)).hexdigest()==P2A_SHA
    native=reg.bundle(vasm,12,retirement=retire_source())
    print('S3A2_V12_NATIVE_LIFECYCLE_BUNDLE',len(native),sha256(native).hexdigest(),flush=True)
    for base in reg.BASES:
        for version in (39,40,47):qualify_registry(native,base,version)
    assert protected_identity()==witnesses
    print('S3A2_V12_LIFECYCLE_TARGETED_PASS',sha256(native).hexdigest(),flush=True)


if __name__=='__main__':main()
