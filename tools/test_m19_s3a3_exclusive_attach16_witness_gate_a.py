#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I2b actual MC68020 ATTACH16 fusion/context/raster witnesses, mocked OS.

Use the actual I1e.2/I1e.4 code through the new wrapper. Actual I2a builder
outputs also pass into the model, with the mocked UCL re-based to the
fusion fixture's addresses. This is not hardware, DMA or AMOS validation.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from test_m19_s3a3_exclusive_witness_gate_a import (
    Machine as Witness, hdr, W, STATE, WIN, CACHE, DB, RI, BM1, TAIL, BLANK)
from test_m19_s3a3_exclusive_fusion_gate_a import (
    R, GFX, VP, UCL, CL, INS, S0, S1, LOF, VIEW, CPR, DATA, TABLE, NEUT)
from test_m19_s3a3_exclusive_pair16_gate_a import (
    Machine as Builder, O0 as BUILD0, O1 as BUILD1, header)


class Machine(Witness):
    def __init__(self,code,base):
        super().__init__(code,code,base)

    def reset(self,top=44,version=40,width=1,other=0):
        super().reset(top,version,width,other)
        even=hdr(top+96,65)
        self.u.mem_write(S0,pack('>I',even)+bytes(range(64))+bytes(4028))
        self.u.mem_write(S1,pack('>I',even|128)+bytes(range(63,-1,-1))+bytes(4028))

    def list_image(self):
        super().list_image()
        if self.fail=='lateheader':
            self.l(S1,self.rl(S1)^1)

    def check(self,action,expected,state=4,proof=1,ptrs=(R,W,STATE,CACHE)):
        before=bytes(self.u.mem_read(W,64))
        n=self.execute(self.gbase+4,(action,proof),ptrs,expected)
        assert self.rl(R)==state
        if expected!=1 or action==1:
            assert bytes(self.u.mem_read(W,64))==before
        return n

    def raster(self,top,h0,h1,beam,pre,expected):
        return self.execute(self.gbase+8,(top,h0,h1,beam,pre),(),expected)


def qualify(code,builder,base):
    m=Machine(code,base)
    build=Builder(builder,base)
    n=0
    for v in (39,40,47):
        for top in (0,32,44,60,64):
            for width,other in ((1,0),(1,0xfc),(2,0),(4,0)):
                m.code,m.base=m.fusion_code,m.fbase
                n+=m.prep(top,v,width,other)
                # Actual prepared ATTACH16 bytes (not a synthetic header
                # only); mock UCL uses the same eight register writes and
                # relocated S0/S1 pointers.
                h=header(top+96,65)
                n+=build.invoke(top=top,version=v,header0=h,
                                header1=h[:3]+bytes((h[3]|128,)))
                for dst,src in ((S0,BUILD0),(S1,BUILD1)):
                    m.u.mem_write(dst,bytes(build.u.mem_read(src,4096)))
                before=[bytes(m.u.mem_read(a,4096)) for a in (S0,S1)]
                n+=m.invoke(3,1,4,('make','rethink','tof','tof'))
                n+=m.invoke(4,1,4)
                assert [bytes(m.u.mem_read(a,4096)) for a in (S0,S1)]==before
                assert m.rl(VP+20)==UCL
    # Invalid detached pair never attaches the list or invokes display APIs.
    for addr,val in (
        (S0,hdr(140)|128),(S1,hdr(140)),(S1,hdr(140,67)|128),
        (S1,hdr(141,65)|128),(S1+68,1),(S0+68,1),
        (R+36,0),(R+40,S0),(R+40,S0+2),(R+40,S1+1),
        (R+40,0xfffffffe),(R+40,0xfffff000),(R+40,0x48000),
        (R+44,65),(INS+12,0),(UCL+8,CL+2)):
        n+=m.prep()
        m.l(addr,val)
        n+=m.invoke(3,0,2)
        assert m.rl(VP+20)==0
    for a in (S0,S0+4095,S1,S1+4095):
        n+=m.prep();m.unmapped={a}
        n+=m.invoke(3,0,2)
        assert m.rl(VP+20)==0
    # Legacy merged-list safety is still enforced on valid attached data.
    for fail in ('make','rethink','badwait','badmove','skip','jump','compete',
                 'duplicate','fmode','palette','priority','missingmap',
                 'noend','wronglof','shf','focus','count','lateheader'):
        n+=m.prep()
        calls=('make',) if fail=='make' else ('make','rethink') if fail=='rethink' else ('make','rethink','tof','tof')
        n+=m.invoke(3,-211,3,calls,fail)
        assert m.rl(VP+20)==UCL
        n+=m.invoke(3,0,3)
        n+=m.invoke(4,0,3)
    for addr,value in ((S0,hdr(140)|128),(S1,hdr(140)),
                       (S1+68,1),(R+40,S0),(GFX+50,LOF+4)):
        n+=m.prep();n+=m.invoke(3,1,4,('make','rethink','tof','tof'))
        m.l(addr,value);n+=m.invoke(4,-211,3)
        n+=m.invoke(4,0,3)
    # Focus and DB use the real original witness through the ATTACH guard.
    for v in (39,40,47):
        for top in (0,32,64):
            for db in (False,True):
                for tail in (False,True):
                    n+=m.start(top,v,db,tail,0xfc)
                    n+=m.check(0,1);n+=m.check(1,1)
                    if db:
                        for index in (1,0):
                            m.swap(index,relocate=(index==1))
                            for pending in (1,2,3):
                                m.l(DB+20,pending);n+=m.check(2,0)
                            m.l(DB+20,0)
                            n+=m.check(2,1);n+=m.check(1,1)
    for addr,value in ((S1,hdr(140)),(S1+68,1),(WIN+24,0),
                       (WIN+74,BLANK+2),(GFX+50,LOF+4),(VP+20,0)):
        n+=m.start(db=True)
        n+=m.check(0,1)
        m.l(addr,value)
        n+=m.check(1,-211,3)
        n+=m.check(0,-211,3)
    n+=m.start(db=True);n+=m.check(0,1)
    m.swap(1);m.l(DB+20,3);n+=m.check(2,0)
    m.l(DB+20,0);m.l(S1+68,1);n+=m.check(2,-211,3)
    n+=m.start();m.l(S1+68,1)
    n+=m.check(1,0);n+=m.check(0,0,proof=0)
    n+=m.check(0,0,ptrs=(R,R,STATE,CACHE))
    n+=m.check(0,-211,3)
    # Pure sample witness: both edges, every calibrated top, bitwise
    # negative headers, clean pre-refusal and sticky post-copy uncertainty.
    for top in range(65):
        for y in (top+96,239):
            h=hdr(y,65);odd=h|128
            for beam in (0,top+16,top+17,top+31,top+32,311,0xffffffff):
                n+=m.raster(top,h,odd,beam,-1,int(beam<=top+16))
                n+=m.raster(top,h,odd,beam,top+16,1 if top+16<=beam<top+32 else -211)
            n+=m.raster(top,h,odd,top+15,top+17,-211)
        h=hdr(top+96,65);odd=h|128
        for bit in range(32):
            n+=m.raster(top,h,odd^(1<<bit),0,-1,0)
            n+=m.raster(top,h,odd^(1<<bit),0,0,-211)
        for bad in (hdr(top+95),hdr(240),h|128,h|0x800000,h|2,h^0x100):
            n+=m.raster(top,bad,bad|128,0,-1,0)
            n+=m.raster(top,bad,bad|128,0,0,-211)
    for top in (65,0xffffffff):
        n+=m.raster(top,hdr(140),hdr(140)|128,0,-1,0)
    print('I2B_ATTACH16_WITNESS_MC68020_PASS',hex(base),n,flush=True)
    return n


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--builder',type=Path,required=True)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    code=a.binary.read_bytes()
    n=sum(qualify(code,a.builder.read_bytes(),b) for b in (0x10000,0x18000))
    print('I2B_ATTACH16_WITNESS_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
