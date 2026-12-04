#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3c.1 actual AP20-linked I2g/I2h backend CPU qualification.

Run the prior natural-swap suites through a TEST-ONLY argument shim and
the real new CORE Rbsr -> LIFE dispatcher -> width-specialized entry.
The shim replaces the old fixture entry table, not a byte of the real
candidate kernel. Intuition/graphics/beam/CPU memory remain modeled.
No public sprite ownership, AMOS Runtime, Compiler, focus or DMA claim.
"""
import argparse
import json
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
import test_m19_s3a3_exclusive_natural_gate_a as natural
import test_m19_s3a3_cursor_link_gate_a as cursor_tests
import test_m19_s3a3_lifetime_gate_a as lifetime_tests
from m19_s3a3_lifetime_source import link_candidate
import m19_s3a3_backend_source as backend
from compiler_relocation import unpack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2

f,w=natural.f,natural.w
CTL=natural.swap.CTL
BANKS=natural.swap.BANKS
CORE_BASE=0x100000
FAR=0x42000000
STEPS=['tof','disable','beam','beam','enable']
Original=natural.Natural


def shim_table(width,site):
    # Eight 4-byte branches followed by eight test-only call adapters:
    # MOVEM.L D6-D7,-(SP); MOVEQ #width,D7; MOVEQ #index,D6;
    # JSR abs.l; MOVEM.L (SP)+,D6-D7; RTS.
    # No production code is emitted by these fixture instructions.
    adapters=[bytes.fromhex('48e70300')+pack('>HHHI',0x7e00+width,
                0x7c00+i,0x4eb9,site)+bytes.fromhex('4cdf00c04e75')
              for i in range(8)]
    assert all(len(a)==20 for a in adapters)
    table=b''.join(pack('>Hh',0x6000,32+20*i-(4*i+2)) for i in range(8))
    return table+b''.join(adapters)


class Routed(Original):
    def __init__(self,image,info,code,base,words,attach):
        _,parts,_=unpack_ap20(image)
        core,life=parts[142],parts[143]
        width=16*words
        off=info['backend_variants'][width]
        size=info['backend_sizes'][width]
        assert code==life[len(DISPATCH_V2)+off:len(DISPATCH_V2)+off+size]
        site=CORE_BASE+info['backend_site']
        super().__init__(shim_table(width,site),base,words,attach)
        self.width=width
        self.site=site
        adjacent=CORE_BASE+len(core)
        self.life_start=FAR if base==0x18000 else adjacent
        self.u.mem_map(CORE_BASE,0x20000)
        if self.life_start==FAR:
            self.u.mem_map(FAR,0x10000)
            self.u.mem_write(adjacent,pack('>HI',0x4ef9,FAR))
        self.u.mem_write(CORE_BASE,core)
        self.u.mem_write(self.life_start,life)
        i=info['backend_site']
        assert core[i:i+8]==RBSR+pack('>HH',143,info['backend_offset'])+b'\x4e\x75'
        disp=adjacent-(site+2)
        assert disp==info['backend_pc16']
        self.u.mem_write(site,pack('>Hh',0x6100,disp))
        self.core_bytes=bytes(self.u.mem_read(CORE_BASE,len(core)))
        self.life_bytes=life
        self.targets={self.life_start+len(DISPATCH_V2)+off+4*i:i for i in range(8)}
        self.visits=[]
        for pc in self.targets:
            self.u.hook_add(UC_HOOK_CODE,self.visit,begin=pc,end=pc)

    def visit(self,u,address,size,user):
        assert u.reg_read(f.D[7])==self.width
        assert u.reg_read(f.D[6])==4*self.targets[address]
        self.visits.append(self.targets[address])

    def unchanged(self):
        assert bytes(self.u.mem_read(CORE_BASE,len(self.core_bytes)))==self.core_bytes
        assert bytes(self.u.mem_read(self.life_start,len(self.life_bytes)))==self.life_bytes

    def reject_selector(self,width,operation):
        u=self.u
        before=len(self.visits)
        u.mem_write(f.STACK,pack('>I',f.STOP))
        for i,reg in enumerate(f.D+f.A):
            u.reg_write(reg,0x12340000+4*i)
        u.reg_write(f.D[6],operation&0xffffffff)
        u.reg_write(f.D[7],width&0xffffffff)
        keep={reg:u.reg_read(reg) for reg in f.D[1:]+f.A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,f.STACK)
        u.emu_start(self.site,f.STOP,count=10000)
        assert u.reg_read(UC_M68K_REG_PC)==f.STOP and u.reg_read(UC_M68K_REG_A7)==f.STACK+4
        assert u.reg_read(f.D[0])==0 and len(self.visits)==before
        assert all(u.reg_read(reg)==v for reg,v in keep.items())
        self.unchanged()


def transitions(image,info,code,base,words):
    m=Routed(image,info,code,base,words,False)
    n=m.setup()
    n+=m.execute(m.fbase+16,(1,),(f.R,),1)
    n+=m.tx(0,1,1,events=[])
    for attach in (True,False,True,False,True,False):
        m.attach=attach
        n+=m.stage(256,0,20,7)
        n+=m.tx(1,1,2,beams=(6,9),patch=True,events=STEPS)
        n+=m.tx(2,1,1,events=['tof','tof'])
        assert bool(m.rl(m.rl(f.R+40))&128)==attach
        n+=m.check(1,1)
    # A malformed ATTACH back bank must not publish or overwrite either
    # list. Flip only odd X in the header, leaving the CTL duplication intact.
    m.attach=True
    n+=m.stage(64,0,20,9)
    odd=BANKS[1-m.rl(CTL+24)][1]
    m.l(odd,m.rl(odd)^0x00010000)
    n+=m.tx(1,0,1,events=[])
    m.l(odd,m.rl(odd)^0x00010000)
    n+=m.tx(1,1,2,beams=(6,9),patch=True,events=STEPS)
    n+=m.tx(2,1,1,events=['tof','tof'])
    n+=m.run_retire(1,10,natural.r.LIVE)
    m.close()
    n+=m.run_retire(1,11,natural.r.DISPOSE,action=2)
    n+=m.tx(3,1,5,events=[])
    assert m.freed=={'cop','ucl','data',*BANKS[0],*BANKS[1]}
    assert set(m.visits)==set(range(8)),m.visits
    for width,operation in ((0,0),(17,0),(48,0),(-1,0),(16,8),(32,-1),(64,256)):
        m.reject_selector(width,operation);n+=1
    m.unchanged()
    print('I3C1_TRANSITION_AP20_CPU_PASS',words*16,hex(base),n,flush=True)
    return n


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical-alpha10',required=True,type=Path)
    p.add_argument('--exact-alpha14',required=True,type=Path)
    p.add_argument('--source-root',required=True,type=Path)
    a=p.parse_args()
    args=(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,backend)
    image,info=link_candidate(*args)
    assert (image,info)==link_candidate(*args)
    assert info['stage']=='I3c.1' and not info['installable']
    _,parts,_=unpack_ap20(image)
    life=parts[143]
    count=0
    # Keep the qualified I3b.2 regression exact with the enlarged LIFE.
    for base,relay in ((0x100000,False),(0x180000,True)):
        lifetime_tests.qualify(image,info,base,relay)
        cursor_tests.qualify(image,info,base,relay)
    for words in (1,2,4):
        width=words*16
        off=len(DISPATCH_V2)+info['backend_variants'][width]
        code=life[off:off+info['backend_sizes'][width]]
        for base in (0x10000,0x18000):
            for attach in (False,True):
                machines=[]
                def routed(code,base,words,attach):
                    m=Routed(image,info,code,base,words,attach)
                    machines.append(m)
                    return m
                natural.Natural=routed
                try:
                    count+=natural.qualify_linked(code,base,words,attach)
                    assert len(machines)==1
                    m=machines[0]
                    assert {0,1,2,3,5,6,7}.issubset(m.visits)
                    m.unchanged()
                finally:
                    natural.Natural=Original
                del machines,m
            count+=transitions(image,info,code,base,words)
    print('I3C1_BACKEND_LINK_PASS',count,json.dumps(info,sort_keys=True),flush=True)


if __name__=='__main__':main()
