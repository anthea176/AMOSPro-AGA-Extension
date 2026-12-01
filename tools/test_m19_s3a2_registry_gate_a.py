#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S3a.2 P2a: native shared v12 schema/scan/drain, modeled retirement ABI.

Derived from qualified S3a.1 P2a harness. The actual MC68020 overlay runs;
OS semaphore and lifecycle callbacks are test models, never a proof of
channel-1 acquisition, DMA detachment, or AP20/AMOS integration.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from
import shutil
import tempfile
from dataclasses import replace
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from m19_s3a1_registry_source import transform as v11
from m19_s3a2_registry_source import transform as v12, REG, ROOT as ROOT_FILE
from m19_s3a2_channels import CHANNELS, layouts, owned, count
from emit_m19_s2d_ext_close_slice import emit, section
from build_m19_s2r_in_memory import assemble_bin
from m19_s2k_gate_identity import protected_identity
from verify_m19_sprite_channels_delivery import verify_library, verify_asc

REPO = Path(__file__).resolve().parents[1]
S2 = REPO/'src/native/m19_s2'
S3 = REPO/'src/native/m19_s3'
BASES = (0x20000, 0x40000)
ANCHOR, SIZE = 0x180000, 1712
ROOT = ANCHOR+56
EXEC, GFX, STACK, STOP, TASK = 0x60000, 0x70000, 0xb0000, 0x50000, 0x170000
NAME = b'AMOSPro.AGA.AGSP.S1.root.v1\0'
GUARD = b'\x9d'*16
PTRS = (4,8,52,56,72,76)
D = (UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
     UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A = (UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
     UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
ENTER,LEAVE,SCAN,DRAIN,RETIRE,RECLAIM = range(0,24,4)
MASK=0xffffffff


def bundle(vasm, version, *, retirement=None):
    """Assemble from the qualified source transforms, never binary decoding."""
    assert version in (11, 12) and (retirement is None or version == 12)
    transform = v12 if version == 12 else v11
    with tempfile.TemporaryDirectory(prefix='s3a2_registry_') as tmp:
        work = Path(tmp)
        for name in (REG, ROOT_FILE):
            s = transform(name, (S2/name).read_text(encoding='ascii'))
            if name == ROOT_FILE:
                prefix = '    bra.w s2b_p2h_enter\n    bra.w s2b_p2h_leave\n'
                assert s.count(prefix) == 1
                s = s.replace(prefix, '', 1)
            (work/name).write_text(s, encoding='ascii')
        shutil.copyfile(S2/'M19_S2F_RECEIPT_MC68020.s', work/'M19_S2F_RECEIPT_MC68020.s')
        shutil.copyfile(S3/'M19_S3A1_REGISTRY_CHECK_MC68020.s',
                        work/'M19_S3A1_REGISTRY_CHECK_MC68020.s')
        shutil.copyfile(S3/'M19_S3A2_REGISTRY_CHECK_MC68020.s',
                        work/'M19_S3A2_REGISTRY_CHECK_MC68020.s')
        span = section(emit(compact=True), 's2d_c_span:\n')
        tail = (span+'\n; Test-only ABI endpoints, intercepted by CPU harness.\n'
                'AGSP_S2D_EXT_RETIRE:\n    rts\n'
                'AGSP_S2D_EXT_RECLAIM:\n    rts\n' if retirement is None
                else section(retirement, 'AGSP_S2D_EXT_RETIRE:\n'))
        master = work/'registry_link.s'
        master.write_text(
            '; AGA_NATIVE_MIN_CPU: MC68020\n'
            '    bra.w s2b_p2h_enter\n    bra.w s2b_p2h_leave\n'
            '    bra.w AGSP_S2B_SCAN\n    bra.w AGSP_S2B_DRAIN\n'
            '    bra.w AGSP_S2D_EXT_RETIRE\n    bra.w AGSP_S2D_EXT_RECLAIM\n'
            '    include "'+ROOT_FILE+'"\n'
            '    include "'+REG+'"\n'+tail, encoding='ascii')
        raw = assemble_bin(vasm,work,master,'registry.bin')
        assert raw == assemble_bin(vasm,work,master,'registry-second.bin')
        return raw


def slot(ch):
    return ROOT+52+228*CHANNELS.index(ch)


def signed(n):
    return n if n<0x80000000 else n-0x100000000


class Machine:
    def __init__(self,code,base,*,model_lifecycle=True):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x400000)
        self.code,self.base=code,base
        self.u.mem_write(base,code)
        self.life={}
        for off in (RETIRE,RECLAIM):
            assert code[off:off+2]==b'\x60\x00'
            target=base+off+2+unpack_from('>h',code,off+2)[0]
            if model_lifecycle:
                assert code[target-base:target-base+2]==b'\x4e\x75'
                self.life[target]=off
            else:
                assert code[target-base:target-base+2]!=b'\x4e\x75'
        self.named=0
        self.root_size=0
        self.last_size=SIZE
        self.depth=0
        self.allocs={}
        self.events=[]
        self.probes=[]
        self.pending=None
        self.retired=set()
        self.fail_alloc=False
        self.fail_lock=False
        self.op=None
        self.w32(4,EXEC)
        self.w16(EXEC+16,702)
        self.w16(EXEC+20,40)
        for off in (132,138,294,534,552,570,576,594,600,606,684,690):
            self.u.mem_write(EXEC-off,b'\x4e\x75')
        self.u.hook_add(UC_HOOK_CODE,self.os)
        self.u.hook_add(UC_HOOK_MEM_READ,self.watch_read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.watch_write)

    def read(self,a,n):return bytes(self.u.mem_read(a,n))
    def get(self,a):return unpack_from('>I',self.read(a,4))[0]
    def word(self,a):return unpack_from('>H',self.read(a,2))[0]
    def w32(self,a,v):self.u.mem_write(a,pack('>I',v&MASK))
    def w16(self,a,v):self.u.mem_write(a,pack('>H',v))
    def valid(self,a,n):
        if self.root_size and ANCHOR<=a and a+n<=ANCHOR+self.root_size:
            return 1
        for p,(length,flags) in self.allocs.items():
            if p<=a and a+n<=p+length:return flags
        return 0
    def watch_read(self,u,access,a,n,v,user):
        assert ((STACK-4096<=a and a+n<=STACK+4)
                or (self.base<=a and a+n<=self.base+len(self.code))
                or (4<=a and a+n<=8)
                or (EXEC<=a and a+n<=EXEC+64)
                or self.valid(a,n)),('unexpected read',hex(a),n,self.op)
    def watch_write(self,u,access,a,n,v,user):
        assert (STACK-4096<=a and a+n<=STACK
                or (self.op!=SCAN and self.root_size and
                    ANCHOR<=a and a+n<=ANCHOR+self.root_size)),(
                    'unexpected native write',hex(a),n,self.op)
    def root_alloc(self,size):
        assert not self.root_size
        self.root_size=self.last_size=size
        self.u.mem_write(ANCHOR-16,GUARD+bytes(size)+GUARD)
    def alloc(self,p,length,flags):
        assert p and length and not self.valid(p,1)
        assert not any(p<q+n and q<p+length for q,(n,f) in self.allocs.items())
        self.allocs[p]=(length,flags)
        self.u.mem_write(p,bytes(length))
        return p
    def volatile(self,rc=0):
        for reg,v in ((D[0],rc),(D[1],0xdead1001),(A[0],0xdead2000),(A[1],0xdead3000)):
            self.u.reg_write(reg,v&MASK)
    def os(self,u,address,size,user):
        d0,d1=u.reg_read(D[0]),u.reg_read(D[1])
        a0,a1=u.reg_read(A[0]),u.reg_read(A[1])
        if address in self.life:
            # This is deliberately a modeled lifecycle contract, not P2b.
            assert self.op==DRAIN and self.depth==0
            assert u.reg_read(A[6])==GFX and self.get(ROOT+16)==TASK
            i=(a0-ROOT-52)//228
            assert 0<=i<len(CHANNELS)
            ch=CHANNELS[i]
            assert a0==slot(ch) and self.get(a0+96)
            if self.life[address]==RETIRE:
                self.events.append(('retire',ch))
                if self.pending==ch:
                    rc,reason=0,2
                else:
                    self.retired.add(ch)
                    rc,reason=2 if self.get(a0+24)==0 else 1,0
            else:
                assert ch in self.retired
                self.retired.remove(ch)
                self.events.append(('reclaim',ch))
                for off in PTRS:
                    p=self.get(a0+off)
                    if p:
                        stream=self.get(p)
                        assert self.allocs.pop(p)[1]==1
                        assert self.allocs.pop(stream)[1]==3
                        self.w32(a0+off,0)
                self.w32(a0+24,32)
                self.w32(a0+80,0)
                rc,reason=1,0
            u.reg_write(D[0],rc)
            u.reg_write(D[1],reason)
            return
        if not EXEC-690<=address<EXEC:return
        rc=0
        if address==EXEC-534:
            self.probes.append(a1)
            rc=self.valid(a1,1)
        elif address==EXEC-132:
            assert self.depth==0;self.depth=1
        elif address==EXEC-138:
            assert self.depth==1;self.depth=0
        elif address==EXEC-294:
            assert a1==0;rc=TASK
        elif address==EXEC-594:
            assert self.depth==1 and self.read(a1,len(NAME))==NAME
            rc=self.named
        elif address==EXEC-684:
            assert self.depth==0 and d0==SIZE and d1==0x10001
            if not self.fail_alloc:self.root_alloc(SIZE);rc=ANCHOR
        elif address==EXEC-600:
            assert self.depth==1 and a1==ANCHOR and not self.named
            assert self.get(a1+52)==0x000c06b0 and self.read(self.get(a1+10),len(NAME))==NAME
            self.named=a1
            self.u.mem_write(a1+8,b'\x0f')
            self.w16(a1+14,0);self.w16(a1+44,65535)
        elif address==EXEC-576:
            assert self.depth==1 and a0==self.named and not self.get(a0+40)
            if not self.fail_lock:
                self.w32(a0+40,TASK);self.w16(a0+14,1);self.w16(a0+44,0);rc=1
        elif address==EXEC-606:
            assert self.depth==1 and a1==self.named and self.get(a1+40)==TASK
            assert self.read(ROOT,16)==bytes(16) and self.get(ROOT+48)==0
            assert self.read(ROOT+52,1604)==bytes(1604)
            self.named=0
        elif address==EXEC-570:
            assert self.depth==1 and a0==ANCHOR and self.get(a0+40)==TASK
            assert not self.get(a0+72)
            self.w32(a0+40,0);self.w16(a0+14,0);self.w16(a0+44,65535)
        elif address==EXEC-690:
            assert self.depth==0
            if a1==ANCHOR:
                assert self.root_size==SIZE and not self.named and not self.get(ANCHOR+40)
                self.root_size=0
            else:
                assert self.op==DRAIN and self.get(ROOT+16)==TASK
                assert all(a1!=self.get(slot(ch)+off) for ch in CHANNELS for off in (172,180))
                assert self.allocs.pop(a1)[1]==1
                self.events.append(('cache',a1))
        else:
            raise AssertionError(('unexpected Exec call',hex(address)))
        self.volatile(rc)

    def call(self,op,d0=0,d1=0,ptr=ROOT):
        u=self.u
        self.op=op
        u.reg_write(UC_M68K_REG_SR,0x2000)
        for i,r in enumerate(D+A):u.reg_write(r,0x55000000+i)
        u.reg_write(D[0],d0&MASK);u.reg_write(D[1],d1&MASK)
        u.reg_write(A[0],ptr&MASK);u.reg_write(A[1],GFX)
        keep={r:u.reg_read(r) for r in D[2:]+A}
        u.reg_write(UC_M68K_REG_A7,STACK);self.w32(STACK,STOP)
        u.emu_start(self.base+op,STOP,count=1000000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP and u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(r)==v for r,v in keep.items()) and self.depth==0
        assert self.read(self.base,len(self.code))==self.code
        if self.last_size and (self.root_size or self.read(ANCHOR-16,16)==GUARD):
            assert self.read(ANCHOR-16,16)==self.read(ANCHOR+self.last_size,16)==GUARD
        return signed(u.reg_read(D[0])),signed(u.reg_read(D[1]))

    def scan(self,ident=0,ptr=ROOT):
        before=self.snapshot()
        rc=self.call(SCAN,ident,ptr=ptr)
        assert self.snapshot()==before
        return rc
    def snapshot(self):
        return (self.read(ANCHOR,self.last_size),dict(self.allocs),tuple(self.events),
                self.named,self.root_size)
    def enter(self,create=1):return self.call(ENTER,create)
    def leave(self):return self.call(LEAVE)
    def drain(self,mode,selector=0):return self.call(DRAIN,mode,selector)
    def own(self):
        for off,v in ((4,0x150000),(8,0x150100),(12,0x150200),(48,TASK)):
            self.w32(ROOT+off,v)
    def record(self,r,height=16,stage=False,bank=29):
        ch=r.channel;p=slot(ch);base=0x200000+CHANNELS.index(ch)*0x20000
        assert not self.get(p+96)
        cols=3 if r.kind==2 else 15
        values=((0,GFX),(12,r.width),(16,r.kind),(20,ch),(24,r.state),
                (36,0x150244),(40,0x150300),(44,0x90000),(48,0x91000),
                (60,height),(96,r.ident),(100,bank),(104,1),(108,2),
                (116,cols),(80,int(stage)),(112,2 if stage else 0))
        for off,v in values:self.w32(p+off,v)
        for j,off in enumerate(PTRS):
            if (r.kind==2 and j%2) or (not stage and j>=4):continue
            h=1 if j<2 else height
            desc=self.alloc(base+j*0x40,12,1)
            stream=self.alloc(base+0x1000+j*0x3000,(h+2)*r.width//4,3)
            self.w32(desc,stream);self.w16(desc+4,h)
            self.w16(desc+10,ch+(j%2))
            self.w32(p+off,desc)
        for j,off in enumerate((172,180)):
            if j and not stage:continue
            n=84+r.width//8*height*r.kind
            cache=self.alloc(base+0x14000+j*0x3000,n,1)
            self.u.mem_write(cache,pack('>8I2H',0x53324643,n,r.width,height,r.kind,j+1,2,0,cols,0))
            self.w32(p+off,cache)
        self.w32(ROOT,self.get(ROOT)+1)
    def fill(self,records,stage=False,height=16):
        self.own()
        for r in records:
            if r:self.record(r,height,stage,29+r.channel%2)
    def legacy(self,version=0x000b05cc,size=1484):
        self.root_alloc(size)
        self.named=ANCHOR
        self.w32(ANCHOR+48,0x41475350);self.w32(ANCHOR+52,version)
        self.u.mem_write(ANCHOR+8,b'\x0f')
        self.w32(ANCHOR+10,ANCHOR+76);self.u.mem_write(ANCHOR+76,NAME)


def qualify(code,base):
    def fresh():
        m=Machine(code,base)
        assert m.enter()==(ROOT,0) and m.get(ANCHOR+52)==0x000c06b0
        assert m.scan()==(0,127)
        return m
    m=Machine(code,base);assert m.enter(0)==(0,1)
    m.fail_alloc=True;assert m.enter()==(0,4)
    m.fail_alloc=False;assert m.enter()==(ROOT,0)
    assert m.enter(0)==(0,6);assert m.leave()==(1,0) and not m.root_size
    # Both predecessor schemas must fail before reading their short tail.
    for version,size in ((0x000a0320,800),(0x000b05cc,1484)):
        m=Machine(code,base);m.legacy(version,size)
        before=m.snapshot()
        assert m.enter(0)==(0,3) and m.enter(1)==(0,3) and m.scan()==(0,-1)
        assert m.snapshot()==before and all(p<ANCHOR+size for p in m.probes)
    # A v12 tag on a short allocation is still insufficient.
    m=Machine(code,base);m.legacy(0x000c06b0,1484)
    before=m.snapshot()
    assert m.enter(0)==(0,3) and m.scan()==(0,-1) and m.snapshot()==before
    n=drained=0
    for i,layout in enumerate(layouts()):
        width=(16,32,64)[i%3]
        records=tuple(replace(r,width=width) if r else None for r in layout)
        m=fresh();m.fill(records,stage=bool(i%2),height=(1,16,256)[i%3])
        mask=sum(1<<j for j,ch in enumerate(CHANNELS) if not owned(records)&(1<<ch))
        assert m.scan()==(0,mask)
        for r in records:
            if r:assert m.scan(r.ident)==(slot(r.channel),mask)
        assert m.scan(64)==(0,mask)
        for r in records:
            if not r:continue
            peers={ch:m.read(slot(ch),228) for ch in CHANNELS if ch!=r.channel}
            assert m.drain(2,r.ident)==(1,0)
            assert m.read(slot(r.channel),228)==bytes(228)
            assert all(m.read(slot(ch),228)==raw for ch,raw in peers.items())
            drained+=1
        # The initially empty layout retains its owner until a drain call.
        # A nonempty layout's final successful Off has ALREADY detached
        # the lifetime. Do not expect another live-root drain to succeed.
        if count(records)==0:
            assert m.drain(2,64)==(1,0)
        else:
            before=m.snapshot()
            assert m.drain(2,64)==(0,0) and m.snapshot()==before
        assert m.get(ROOT)==0 and not m.allocs
        assert m.leave()==(1,0) and not m.root_size
        n+=1
    # Mixed-bank selective drain; pending receipt blocks collective Close.
    m=fresh();records=tuple(replace(r,width=32) if r else None
                             for r in next(x for x in layouts() if count(x)==7))
    m.fill(records,stage=True)
    odd={ch:m.read(slot(ch),228) for ch in (3,5,7,1)}
    assert m.drain(3,29)==(1,0) and m.get(ROOT)==4
    assert all(m.read(slot(ch),228)==raw for ch,raw in odd.items())
    m.pending=1
    assert m.drain(0)==(0,0) and m.get(ROOT)==1
    assert m.read(slot(1),228)==odd[1]
    assert m.drain(1)==(0,0) and m.drain(4,30)==(0,0)
    m.pending=None
    assert m.drain(0)==(1,0) and not m.get(ROOT) and not m.allocs
    # Real close result would invalidate the two lifetime fields.
    m.w32(ROOT+12,0);m.w32(ROOT+48,0)
    assert m.drain(1)==(1,0) and m.leave()==(1,0) and not m.root_size
    # Global limits keep even an empty named allocation pinned.
    m=fresh();m.own();m.w32(ROOT+1648,0x00000140);m.w32(ROOT+1652,0x00000100)
    assert m.leave()==(1,0) and m.root_size==SIZE
    assert m.enter(0)==(ROOT,0) and m.drain(0)==(1,0)
    m.w32(ROOT+12,0);m.w32(ROOT+48,0)
    assert m.drain(1)==(1,0) and m.read(ROOT+1648,8)==bytes(8)
    assert m.leave()==(1,0) and not m.root_size
    # Every malformed receipt must refuse before any retire or cache free.
    full=next(x for x in layouts() if count(x)==7)
    bad=0
    mutations=(
        (ROOT,8),(ROOT,6),(slot(3)+96,2),(slot(3)+20,2),
        (slot(1)+20,0),(slot(1)+20,7),(slot(1)+16,4),
        (slot(1)+96,2),(slot(1)+12,32),(slot(1)+84,0x80000003),
        (slot(3)+16,4),(slot(3)+12,32),(slot(3)+4,0),
        (slot(3)+8,0x220040),(slot(3)+24,32),(slot(3)+24,7),
        (slot(3)+84,0x80000003),(slot(3)+108,0),(slot(3)+32,1),
        (slot(3)+72,0),(slot(3)+100,4),(slot(3)+104,4097),
        (slot(3)+172,0),(slot(3)+172,0xdead0000),
    )
    for a,v in mutations:
        m=fresh();m.fill(full,stage=True);m.w32(a,v)
        before=m.snapshot()
        assert m.scan()==(0,-1) and m.drain(0)==(0,0) and m.snapshot()==before
        bad+=1
    for mode in ('descriptor_alias','stream_alias','partial_stream','cache_alias',
                 'bad_height','bad_chip','dirty_empty','attached_overlap'):
        m=fresh();m.fill(full if mode!='dirty_empty' else tuple(full[:6])+(None,),stage=True)
        a,b=slot(2),slot(1)
        if mode=='descriptor_alias':m.w32(b+4,m.get(a+4))
        elif mode=='stream_alias':m.w32(m.get(b+52),m.get(m.get(a+52)))
        elif mode=='partial_stream':m.w32(m.get(b+4),m.get(m.get(a+52))+2)
        elif mode=='cache_alias':m.w32(b+172,m.get(a+172))
        elif mode=='bad_height':m.w16(m.get(b+52)+4,17)
        elif mode=='bad_chip':m.w32(m.get(b+4),m.get(a+172))
        elif mode=='dirty_empty':m.w32(slot(1)+12,16)
        elif mode=='attached_overlap':m.w32(a+16,4)
        before=m.snapshot()
        assert m.scan()==(0,-1) and m.drain(0)==(0,0) and m.snapshot()==before,mode
        bad+=1
    # Distinguish legitimate incomplete/quarantined states from active-only P1.
    for state,journal in ((0,0),(4,0),(5,0),(15,0),(31,0),(4,0x80000000),
                          (5,0x80000001),(20,0x80000001)):
        for ch in (2,1):
            m=fresh();m.fill(tuple(r if r.channel==ch else None for r in full))
            m.w32(slot(ch)+24,state);m.w32(slot(ch)+84,journal)
            assert m.scan(ch)==(slot(ch),127^(1<<CHANNELS.index(ch)))
            assert m.drain(2,ch)==(1,0) and m.leave()==(1,0)
    assert n==250 and drained==875 and bad==32
    print('S3A2_V12_REGISTRY_CPU_PASS',hex(base),'layouts',n,'drained',drained,
          'corruptions',bad,'retirement ABI modeled',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    vasm=a.vasm.resolve()
    witnesses=protected_identity()
    verify_library((REPO/'dist/AMOSPro_AGA.Lib').read_bytes(),
                   (REPO/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    verify_asc((REPO/'tests/current/SPRITE_PUBLIC.asc').read_bytes())
    old=bundle(vasm,11);new=bundle(vasm,12)
    assert len(old)==2570, "qualified v11 source bundle changed"
    assert sha256(old).hexdigest()=='8be3b328d857f90cb9638f82d4c0b506ba9ddf1ebcaf71872055c02e1ef6f9d5'
    growth=len(new)-len(old)
    print('S3A2_V12_BUNDLE',len(old),len(new),'delta',growth,
          'alpha.10 UNIT142 free',1492,'sha256',sha256(new).hexdigest(),flush=True)
    # Sizing witness only, not a fully linked AP20 candidate.
    assert growth<=1492
    for base in BASES:qualify(new,base)
    assert protected_identity()==witnesses
    print('S3A2_V12_REGISTRY_TARGETED_PASS',sha256(new).hexdigest(),flush=True)


if __name__=='__main__':main()
