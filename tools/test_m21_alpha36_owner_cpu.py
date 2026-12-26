#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Alpha.36 actual owner/core instructions. OS and DB_CLOSE/RELEASE mocked.
Does not certify graphics DMA, real Intuition, AMOS Runtime or Compiler."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from subprocess import run
from tempfile import TemporaryDirectory
from itertools import product
import test_m21_alpha36_core_cpu as core
import test_m21_p1b_native_cpu as b
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

CM = 0x5C000
DB_TEST = 0x5D000           # two private DB counters/failure flags in test only
ROOT = Path(__file__).resolve().parents[1]
# Distinct vector slots, ABI identical to actual V39 calls.
b.OS_VECTORS.update({b.GFX-708:"vc",b.GFX-882:"loadrgb",b.GFX-900:"getrgb"})


def assemble(vasm):
    src = ROOT/"src/native/m21"
    harness = """
    bra.w M21A36_OWNER_OPEN
    bra.w M21A36_OWNER_CLOSE
    bra.w M21A36_PALETTE_SET
    bra.w M21A36_PALETTE_GET
    bra.w M21A36_PALETTE_VERIFY
    include "M21_ALPHA36_CORE_MC68020.s"
    include "M21_ALPHA36_OWNER_MC68020.s"
; DB is deliberately mocked, not a R5 coverage claim.
M21A36_DB_CLOSE:
    addq.l #1,$5d000
    tst.l $5d004
    bne.s db_mock_no
    moveq #1,d0
    rts
M21A36_DB_RELEASE:
    addq.l #1,$5d008
    tst.l (a0)
    bne.s db_mock_no
    tst.l $5d00c
    bne.s db_mock_no
    moveq #1,d0
    rts
db_mock_no:
    move.l #-211,d0
    rts
"""
    with TemporaryDirectory() as folder:
        fixture=Path(folder)/"fixture.s"
        fixture.write_text(harness,encoding="ascii")
        bins=[]
        for i in range(2):
            out=Path(folder)/f"out{i}.bin"
            run([str(vasm),"-Fbin","-m68020","-no-opt","-quiet",f"-I{src}",
                 "-o",str(out),str(fixture)],check=True,timeout=60)
            bins.append(out.read_bytes())
        assert bins[0]==bins[1]
        return bins[0]


class Machine(core.Machine):
    def __init__(self,binary,w=320,h=256,d1=4,d2=4,mode=0,swapped=True):
        super().__init__(binary,w,h,d1,d2,mode)
        self.memput(b.SCREEN+44+4,CM)
        self.uc.mem_write(CM+2,pack(">H",256))
        self.raw_bases=(8,0) if swapped else (0,8)
        self.old_raw=self.raw_bases
        self.full=False
        self.rgb=[(0,0,0)]*256
        self.fail_vc_set_once=False
        self.ignore_vc_set_once=False
        self.unknown_bases=False
        self.bad_returned_tag=False
        self.pal_calls=[]
        self.markers = tuple(0xBEEF0000+i for i in range(9))
        for i,v in enumerate(self.markers):
            self.memput(b.CTX+540+4*i,v)
    def os_call(self,uc,address,size,user):
        name=b.OS_VECTORS.get(address)
        if name=="attr" and self.reg(b.A[0])==b.BMP1:
            assert self.screen_alive
            self.events.append(name)
            x=self.config
            self.set(b.D[0],{0:x.h1,4:x.d1,8:x.w1,12:10}[self.reg(b.D[1])])
            self.set(b.D[1],0xdeadbeef)
            self.set(b.A[0],0xbad000)
            self.set(b.A[1],0xbad100)
            return
        if name in ("vc","loadrgb","getrgb"):
            assert self.screen_alive and self.bitmap_alive and self.forbidden==0
            assert self.reg(b.A[6])==b.GFX
            self.events.append(name)
            ptr=self.reg(b.A[1]); result=0
            if name=="vc":
                assert self.reg(b.A[0])==CM
                vals=unpack(">8I",uc.mem_read(ptr,32))
                self.pal_calls.append(vals)
                assert vals[-2:]==(0,0)
                if vals[0]==0x80000026:
                    assert vals[2:4]==(0x80000027,0)
                    assert vals[4:6]==(0x80000039,0)
                    p,q=self.raw_bases if not self.unknown_bases else (7,0)
                    uc.mem_write(ptr,pack(">8I",
                      0x8000002a if not self.bad_returned_tag else 0,p,
                      0x8000002b,q,0x80000038,0xffffffff if self.full else 0,0,0))
                else:
                    assert vals[0]==0x8000002a and vals[2]==0x8000002b
                    assert vals[4] in (0x80000038,0x8000003a)
                    if self.ignore_vc_set_once:
                        self.ignore_vc_set_once=False
                    else:
                        self.raw_bases=vals[1],vals[3]
                        self.full=vals[4]==0x80000038
                    if self.fail_vc_set_once:
                        self.fail_vc_set_once=False
                        result=1
            elif name=="loadrgb":
                assert self.reg(b.A[0])==b.SCREEN+44 and self.full
                head,r,g,bb,term=unpack(">5I",uc.mem_read(ptr,20))
                assert head>>16==1 and head&0xffff<32 and term==0
                self.rgb[head&0xffff]=(r,g,bb)
            else:
                assert self.reg(b.A[0])==CM and self.reg(b.D[1])==1
                first=self.reg(b.D[0])
                assert 0<=first<32
                uc.mem_write(ptr,pack(">3I",*self.rgb[first]))
            self.set(b.D[0],result)
            self.set(b.D[1],0xdeadbeef)
            self.set(b.A[0],0xbad000)
            self.set(b.A[1],0xbad100)
            return
        return super().os_call(uc,address,size,user)
    def call(self,entry,pen=0,rgb=0):
        for i,r in enumerate(b.D):
            self.set(r,0x12340000+i)
        for i,r in enumerate(b.A[:5]):
            self.set(r,0x56780000+i)
        self.set(b.D[0],pen); self.set(b.D[1],rgb)
        self.set(b.A[0],b.CTX); self.set(b.A[5],b.INTUI); self.set(b.A[6],b.GFX)
        self.set(UC_M68K_REG_SR,0x2000); self.set(b.A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        before={r:self.reg(r) for r in b.D[2:]+b.A[:7]}
        self.uc.emu_start(b.CODE+entry,b.STOP,count=1000000)
        assert self.reg(UC_M68K_REG_PC)==b.STOP
        assert self.reg(b.A[7])==b.STACK+4
        for r,v in before.items():
            assert self.reg(r)==v,(entry,r,hex(v),hex(self.reg(r)))
        assert tuple(self.read(b.CTX+540+4*i) for i in range(9))==self.markers
        return tuple(v if v<0x80000000 else v-0x100000000 for v in (self.reg(b.D[0]),self.reg(b.D[1])))
    def assert_closed(self):
        assert self.read(b.CTX)==0 and not self.screen_alive and not self.bitmap_alive
        assert self.read(b.CTX+96)==0
        assert bytes(self.uc.mem_read(b.CTX+104,76))==bytes(76)
        assert bytes(self.uc.mem_read(b.CTX+512,28))==bytes(28)
        assert self.raw_bases==self.old_raw and not self.full


def main(vasm):
    binary=assemble(vasm)
    for (d1,d2),swapped in product(product(range(1,5),repeat=2),(True,False)):
        m=Machine(binary,640,256,d1,d2,0x8000,swapped)
        assert m.call(0)==(1,0),(d1,d2,swapped,m.events)
        assert m.read(b.CTX)==3 and m.read(b.CTX+96)==1
        assert m.read(b.CTX+104)==1
        assert m.read(b.CTX+108)==b.BMP1 and m.read(b.CTX+144)==b.BMP2
        assert m.read(b.CTX+120)==d1 and m.read(b.CTX+156)==d2
        assert m.read(b.CTX+140)==m.read(b.CTX+176)==0
        assert m.raw_bases==((16,0) if swapped else (0,16))
        assert m.full and m.call(16)[0]==1
        for pf,depth,base,rgb in ((1,d1,0,0x12abfe),(2,d2,16,0x3498cd)):
            m.memput(b.CTX+104,pf)
            pen=(1<<depth)-1
            assert m.call(8,pen,rgb)[0]==1
            assert m.call(12,pen)[0]==rgb
            expected=tuple(((rgb>>shift)&255)*0x1010101 for shift in (16,8,0))
            assert m.rgb[base+pen]==expected
            old=m.rgb.copy()
            assert m.call(8,pen+1,rgb)[0]==0 and m.call(12,pen+1)[0]==-1
            assert m.call(8,-1,rgb)[0]==0 and m.call(8,0,0x1000000)[0]==0
            assert m.rgb==old
        assert m.call(4)==(1,0)
        assert m.read(DB_TEST)==m.read(DB_TEST+8)==1
        m.assert_closed()
    # Palette/DB/Close refusals must not free a live screen or authorize drawing.
    for attr in ("fail_vc_set_once","ignore_vc_set_once","bad_returned_tag","unknown_bases"):
        m=Machine(binary)
        setattr(m,attr,True)
        assert m.call(0)[0]==0,(attr,m.events)
        m.assert_closed()
    m=Machine(binary); assert m.call(0)==(1,0)
    m.memput(DB_TEST+4,1)
    assert m.call(4)[0]==-211
    assert m.screen_alive and m.bitmap_alive and m.read(b.CTX)==3
    assert m.call(8,1,0x123456)[0]==0
    m.memput(DB_TEST+4,0)
    m.fail_close_once=True
    assert m.call(4)[0]==-211
    assert m.read(b.CTX)==2 and m.bitmap_alive and m.read(DB_TEST+8)==0
    assert m.call(4)==(1,0); m.assert_closed()
    m=Machine(binary); assert m.call(0)==(1,0)
    m.memput(DB_TEST+12,1)
    assert m.call(4)[0]==-211
    assert m.read(b.CTX)==0 and not m.screen_alive and not m.bitmap_alive
    m.memput(DB_TEST+12,0)
    assert m.call(4)==(1,0); m.assert_closed()
    m=Machine(binary); assert m.call(0)==(1,0)
    m.ignore_vc_set_once=True
    assert m.call(4)[0]==-211   # ignored palette restore cannot detach/free
    assert m.screen_alive and m.bitmap_alive and m.read(b.CTX)==3
    assert m.call(4)==(1,0); m.assert_closed()
    m=Machine(binary); assert m.call(0)==(1,0)
    m.memput(b.SCREEN+44+4,CM+0x100)
    assert m.call(16)[0]==0 and m.call(8,1,0)[0]==0
    assert m.call(4)[0]==-211 and m.bitmap_alive and m.screen_alive
    m.memput(b.SCREEN+44+4,CM)
    assert m.call(4)==(1,0); m.assert_closed()
    print("M21_ALPHA36_OWNER_CPU_PASS",len(binary),sha256(binary).hexdigest(),
          "32 depth/base combinations, palette GET/SET, rollback/retry, preserved AP20 metadata")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vasm",type=Path,required=True)
    main(p.parse_args().vasm.resolve())
