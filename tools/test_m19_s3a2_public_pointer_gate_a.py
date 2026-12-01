#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2c: source-built v12 public AP20, V39/V40 OS vector models.

Uses the complete qualified v11 fixture, including relocated lifecycle.
A modeled OS pointer is never owned by the extension. These are CPU
execution models, NOT real Intuition, AMOS Runtime/Compiler or DMA.
Run in the exact pinned alpha.10 source worktree with the v12 overlays.
"""
import argparse,json,os,gc
from pathlib import Path
from itertools import product
from struct import pack
from unicorn.m68k_const import *
import test_m19_s3a1_integrated_gate_a as prior
from build_m19_s3a2_in_memory import build_s3a2, protected
from m19_s2k_gate_identity import protected_identity
from m19_s3a2_channels import CHANNELS
from test_m19_s2d_public_display_gate_a import GFX,VP,NEUTRAL,FAST_TABLE
from test_m19_s2a_public_gate_a import VIEW
from test_m19_s1p2i_gate_a import CI,STATE
from test_m19_s1p1c_amos_bank_commit import EXEC
from m19_s2d_visual_fixture import RGB,pixels
from m19_s1_agsp_bank import put_capture
from test_m19_s2k_sprite_gate_a import sprite_view
from m19_s2k_collision import collision

# This process-only fixture adaptation expands peer/ownership assertions
# to every physical channel. Historical test files remain unmodified.
prior.CHANNELS=CHANNELS
CPR1,CPR2,LOF,SHF=0x96100,0x96120,0x97000,0x97100
VP_TAIL=0x96200


class V12(prior.V11):
    def __init__(self,image,info,layout,width,version,placement,progressive_shf=None,chain_len=0):
        self.pointer_ready=False
        super().__init__(image,info,layout,width,version,placement)
        self.erase()
        for ident,phase in ((11,0),(12,1)):
            self.payload=put_capture(self.payload,ident,pixels(width,16,3,phase),
                width,16,0,0,width,16,bytes(3)+RGB[:9],0,mode='s2')
        self.node=self.make_bank(29,b'AGASPRT ',self.payload)
        assert self.select(29)==1
        self.put32(VIEW+4,CPR1);self.put32(VIEW+8,CPR2)
        self.put32(GFX+50,LOF);self.put32(GFX+54,SHF)
        self.put16(GFX+444,width//16)
        self.put16(GFX+450,width//16)
        self.uc.mem_write(GFX+452,b'\0')
        fmode={16:0,32:4,64:12}[width]
        self.put16(GFX+446,fmode)
        self.put16(CI+28,0x1fc);self.put16(CI+30,fmode|3)
        self.uc.mem_write(VP+34,b'\x0c')
        for cpr,stream in ((CPR1,LOF),(CPR2,SHF)):
            self.put32(cpr+4,stream);self.put16(cpr+8,4)
            self.uc.mem_write(stream,pack('>4I',0x0104000c,
                0x010c0011,0x01fc0000|fmode|3,0xfffffffe))
        if progressive_shf is not None:
            self.put32(VIEW+8,0)
            self.put16(VIEW+16,0)
            self.put16(GFX+158,0)
            self.put32(GFX+54,progressive_shf)
            self.put32(SHF,0x01240000)  # inactive, must not be scanned
        self.chain_len=chain_len
        assert 0<=chain_len<=16
        for i in range(chain_len):
            p=VP_TAIL+64*i
            self.uc.mem_write(p,bytes([0xa7])*64)
            self.put32(p,p+64 if i+1<chain_len else 0)
        self.put32(VP,VP_TAIL if chain_len else 0)
        self.copper(0,0x78000)
        self.pointer_ready=True

    def record(self,ch):
        assert self.named and ch in CHANNELS
        return self.named+108+228*CHANNELS.index(ch)

    def model_move(self,p,x,y):
        assert p in self.ext
        c=self.word(p+10);data,w,h,att=self.ext[p]
        assert c in CHANNELS
        assert c!=1 or not att
        self.put16(p+6,x);self.put16(p+8,y)
        self.put32(FAST_TABLE+4*c,p)
        self.copper(c,NEUTRAL if y>256 else data)
        if not c&1:
            odd=self.get(FAST_TABLE+4*(c+1))
            if odd in self.ext and self.ext[odd][3]:
                self.model_move(odd,x,y)

    def os_pointer(self):
        return (self.snapshot_channel(0),self.read(GFX+448,1),
                self.read(CI+88,8),self.read(VP,4),
                self.read(VP_TAIL,64*self.chain_len) if self.chain_len else b'')

    def on_code(self,uc,address,size,user):
        if not self.pointer_ready:
            return super().on_code(uc,address,size,user)
        if address==EXEC-534:
            a1=uc.reg_read(UC_M68K_REG_A1)
            if LOF<=a1<LOF+16 or SHF<=a1<SHF+16:
                self.volatile(uc,3)
                return
        if address==GFX-1020:
            super().on_code(uc,address,size,user)
            p=uc.reg_read(UC_M68K_REG_D0)
            if p:
                assert p in self.ext
                self.put16(p+12,self.ext[p][1]//16)
            return
        if address not in (GFX-930,GFX-426,GFX-1026,GFX-414,GFX-1032):
            return super().on_code(uc,address,size,user)
        before=self.os_pointer()
        if address==GFX-930:
            c=self.get(uc.reg_read(UC_M68K_REG_A1)+4)
            assert c in CHANNELS and self.depth==int(c==1)
        if address==GFX-414:
            assert uc.reg_read(UC_M68K_REG_D0) in CHANNELS
        super().on_code(uc,address,size,user)
        # Match the fixture's actual default pointer width, not an
        # implicit assumption that Intuition always wants 16 pixels.
        if address==GFX-414 and self.read(GFX+166,1)[0]==1:
            self.put16(GFX+444,self.word(GFX+450))
        assert self.os_pointer()==before

    def empty_wide(self):
        super().empty_wide()
        assert self.get(FAST_TABLE+4)==0 and self.pointer(1)==NEUTRAL


def exercise(image,info,placement,width,version,progressive_shf=None,chain_len=0):
    layout='runtime' if placement=='runtime' else 'compiled'
    m=V12(image,info,layout,width,version,placement,progressive_shf,chain_len)
    ptr=m.os_pointer()
    def invariant():
        assert m.os_pointer()==ptr
    # Default priorities and palette of pair0 are inherited.
    # Saturate the original six slots first; seventh needs compatible RGB.
    for ch in range(2,8):
        ident=2*(ch//2)-1
        rc=m.sprite5(n=ch,image=ident,layer=ch//2,x=60+ch,y=80)
        assert rc==1,('initial simple',placement,width,version,progressive_shf,ch,ident,rc,tuple(m.ext_events))
        m.rendered(ch,ident,60+ch,80,0)
    assert m.get(m.root())==6
    assert m.sprite(n=1,image=1,x=64,y=96)<0
    assert m.sprite5(n=1,image=11,layer=1,x=64,y=96)<0
    # Foreign reservation and Copper drift may never trigger Get1.
    for address,value in ((GFX+166,0xff),(GFX+448,3),(GFX+452,2)):
        original=m.read(address,1)
        m.uc.mem_write(address,bytes([value]))
        before=tuple(m.ext_events)
        assert m.sprite(n=1,image=11,x=64,y=96)<0
        assert tuple(m.ext_events)==before
        m.uc.mem_write(address,original)
    before=tuple(m.ext_events)
    active_test=LOF if progressive_shf is not None else SHF
    m.put32(active_test+4,0x010c0021)
    assert m.sprite(n=1,image=11,x=64,y=96)<0
    assert tuple(m.ext_events)==before
    m.put32(active_test+4,0x010c0011)
    invariant()
    assert m.sprite(n=1,image=11,x=64,y=96)==1
    m.rendered(1,11,64,96,0)
    assert m.get(m.root())==7 and m.read(GFX+166,1)==b'\xff'
    assert m.sprite(n=64,image=11,x=64,y=96)<0
    for i in range(2):
        ident=12-i
        assert m.sprite(n=1,image=ident,x=70+i,y=100)==1
        assert m.flip(1,i+1)==1
        m.rendered(1,ident,70+i,100,i+1)
        invariant()
    av=sprite_view(m.payload,11,71,100,2)
    bv=sprite_view(m.payload,1,62,80,0)
    for mode in (0,1):
        assert m.col(1,2,mode)==collision(av,bv,mode)
    assert m.sprite5(n=1,image=11,layer=1,x=71,y=100)<0
    # While 1 is published, a different old slot can be reused after
    # validating the *existing* palette/receipt of channel1.
    peer=m.peer(1)
    assert m.off(2)==1
    assert m.sprite5(n=2,image=1,layer=1,x=62,y=80)==1
    assert m.peer(1)==peer
    invariant()
    assert m.off(1)==1 and m.get(m.root())==6
    assert m.sprite(n=1,image=11,x=64,y=96)==1
    assert m.bankfree(29)==1
    m.empty_wide();invariant()
    # Re-select bank after Bank Free only if present; the independent
    # close case below uses a fresh fixture, not a stale bank.
    del m;gc.collect()
    m=V12(image,info,layout,width,version,placement,progressive_shf,chain_len)
    ptr=m.os_pointer()
    for ch in (2,4,6):
        assert m.sprite5(n=ch,image=7,layer=ch//2,x=64+ch,y=96)==1
    assert m.sprite(n=1,image=11,x=64,y=96)==1
    m.rendered(1,11,64,96,0)
    assert m.get(m.root())==4
    invariant()
    from test_m19_s1p1c_amos_bank_commit import CODE
    m.uc.mem_write(CODE,b'\x4a\xfc'*(len(m.code)//2))
    m.uc.ctl_remove_cache(CODE,CODE+len(m.code))
    m.life_visits.clear()
    m.close(end=(version==39))
    assert m.get(STATE)==0 and m.life_visits==[0,4]*4
    m.empty_wide();invariant()
    print('S3A2_PUBLIC_POINTER_CPU_PASS',placement,width,version,
          'progressive residual='+hex(progressive_shf) if progressive_shf is not None else 'two lists',
          'viewport successors='+str(chain_len),flush=True)
    del m;gc.collect()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical',required=True,type=Path)
    p.add_argument('--active-alpha10',required=True,type=Path)
    p.add_argument('--placement',choices=('runtime','direct','relay'),required=True)
    p.add_argument('--width',choices=(16,32,64),required=True,type=int,nargs='+')
    p.add_argument('--version',required=True,type=int)
    a=p.parse_args()
    for k in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[k]=str(a.historical)
    before=protected();witnesses=protected_identity()
    image,info=build_s3a2(a.vasm,a.active_alpha10)
    print('S3A2_V12_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    for width in a.width:
        exercise(image,info,a.placement,width,a.version)
    assert protected()==before and protected_identity()==witnesses


if __name__=='__main__':main()
