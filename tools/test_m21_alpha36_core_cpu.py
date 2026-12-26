#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact private alpha.36 core instructions; V39 calls mocked, not WinUAE."""
import argparse
from pathlib import Path
from struct import pack
from itertools import product
import test_m21_p1c_native_cpu as c
import test_m21_p1b_native_cpu as b
from build_m21_alpha36_core_in_memory import assemble

class Machine(c.Machine):
    def __init__(self, binary, w=320, h=256, d1=4, d2=4, mode=0):
        self.binary_b = binary
        super().__init__(depth1=d1, depth2=d2, mode=mode)
        self.config = b.Config(mode=mode,w1=w,h1=h,d1=d1,w2=w+32,h2=h+16,d2=d2)
        for off,val in ((36,w),(40,h),(48,w+32),(52,h+16),(60,mode|0x440)):
            self.memput(b.CTX+off,val)
        self.uc.mem_write(b.GFX+236,b'\x0c')
        self.uc.mem_write(b.BMP1,pack('>HHBBH',((w+15)//16)*2,h,0,d1,0))
        self.bounds = (16, 16, 1024, 1024)
        self.standard_depth = 8
        self.bad_tag = False
        self.short_dims = False
        self.query_ids = []
    def os_call(self, uc, address, size, user):
        name=b.OS_VECTORS.get(address)
        if name == 'data':
            assert self.reg(b.A[6]) == b.GFX and self.reg(b.A[0])==0
            buf=self.reg(b.A[1]); n,tag,mode=[self.reg(x) for x in b.D[:3]]
            assert mode in (self.config.mode, self.config.mode|0x440)
            self.query_ids.append((mode,tag))
            self.events.append(name)
            is_dpf=mode != self.config.mode
            data=bytearray(n)
            data[:4]=pack('>I',0 if self.bad_tag else tag)
            if tag==0x80000000:
                data[16:22]=pack('>HI',0 if self.available else 1,6 if is_dpf else 0)
                result=56
            else:
                assert tag==0x80001000
                data[16:26]=pack('>5H',self.max_depth if is_dpf else self.standard_depth,*self.bounds)
                result=24 if self.short_dims else 88
            self.uc.mem_write(buf,bytes(data))
            for reg,val in ((b.D[0],result),(b.D[1],0xdeadbeef),(b.A[0],0xbad000),(b.A[1],0xbad100)):
                self.set(reg,val)
            return
        if name == 'open':
            ptr=self.reg(b.A[1]); tags={}
            while self.read(ptr):
                tags[self.read(ptr)]=self.read(ptr+4)
                ptr+=8
            x=self.config
            assert tags=={0x80000023:x.w1,0x80000024:x.h1,0x80000025:x.d1,0x80000032:x.mode,
                          0x80000028:tags[0x80000028],0x80000038:1,0x8000003c:256,0x8000003b:1}
            self.events.append(name)
            self.screen_alive=not self.fail_open
            self.set(b.D[0],b.SCREEN if self.screen_alive else 0)
            return
        return super().os_call(uc,address,size,user)
    def call(self, entry):
        return b.Machine.call(self,entry)

def main(vasm):
    binary=assemble(vasm)
    for w,h,mode in ((320,200,0),(640,512,0x8004),(800,400,0x8020),(19,23,0)):
        for d1,d2 in product(range(1,5),repeat=2):
            m=Machine(binary,w,h,d1,d2,mode)
            snapshot=bytes(m.uc.mem_read(b.CTX,96))
            assert m.call(0)==(1,0),(w,h,mode,d1,d2)
            assert bytes(m.uc.mem_read(b.CTX,96))==snapshot
            assert len(m.query_ids)==4
            assert not m.screen_alive and not m.bitmap_alive
            m.max_depth=max(2*d1-1,2*d2)-1
            assert m.call(0)==(0,5)
            m.max_depth=8
            m.uc.mem_write(b.GFX+236,b'\x04')
            assert m.call(0)==((0,5) if max(2*d1-1,2*d2)>6 else (1,0))
    for attr,val,reason in (('bounds',(321,1,1024,1024),4),('bounds',(1,1,351,1024),4),
                            ('short_dims',True,3),('bad_tag',True,3),('available',False,3),
                            ('standard_depth',3,5)):
        m=Machine(binary); setattr(m,attr,val)
        assert m.call(0)==(0,reason),(attr,m.call(0))
        assert not m.screen_alive and not m.bitmap_alive
    for offset,val,reason in ((36,0,4),(40,32768,4),(44,5,1),(56,0,1),(60,0x21440,2),
                              (48,319,4),(52,255,4)):
        m=Machine(binary); m.memput(b.CTX+offset,val)
        assert m.call(4)==(0,reason),(offset,m.call(4))
        assert not m.screen_alive and not m.bitmap_alive and 'open' not in m.events
    for d1,d2 in product(range(1,5),repeat=2):
        m=Machine(binary,640,256,d1,d2,0x8000)
        assert m.call(4)==(1,0),(d1,d2,m.events)
        assert m.read(b.CTX)==1
        assert m.call(8)==(1,0),(d1,d2,m.events)
        assert m.read(b.CTX)==3
        assert m.call(16)[0]==0 and m.bitmap_alive
        assert m.call(12)==(1,0)
        assert m.call(16)==(1,0)
        assert not m.screen_alive and not m.bitmap_alive and m.read(b.CTX)==0
    print('M21_ALPHA36_CORE_CPU_PASS 64 geometry/depth profiles, 16 lifecycle roundtrips, negative paths')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
