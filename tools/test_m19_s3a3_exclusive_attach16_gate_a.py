#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I2a private ATTACH16 builder on actual MC68020, with I1e.1 LVO mocks.

The inherited Machine checks ABI, stack, canaries, writes, full outputs,
unchanged inputs/request/code and exact intermediate Copper instructions.
No DMA, fusion, real ROM or AMOS qualification.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from test_m19_s3a3_exclusive_pair16_gate_a import (
    Machine, header, REQ, S0, S1, O0, O1, UCL, CL, GFX)


def pair(m, *, top=44, dy=96, x=0x40, header0=None, header1=None, **kw):
    even=header(top+dy,x)
    odd=even[:3]+bytes((even[3]|0x80,))
    return m.invoke(top=top,dy0=dy,dy1=dy,
                    header0=even if header0 is None else header0,
                    header1=odd if header1 is None else header1,**kw)


def ctl(p,c):
    return pack('>HH',p,c)


def colors(m):
    # Independent host decoding of the two interleaved plane pairs.
    rows0=bytes(m.u.mem_read(O0+4,64))
    rows1=bytes(m.u.mem_read(O1+4,64))
    observed=set()
    for row in range(16):
        lo=unpack('>HH',rows0[4*row:4*row+4])
        hi=unpack('>HH',rows1[4*row:4*row+4])
        for bit in range(16):
            observed.add(sum(((w>>bit)&1)<<i for i,w in enumerate(lo+hi)))
    assert observed==set(range(16)),observed
    assert bytes(m.u.mem_read(O0+68,4028))==bytes(4028)
    assert bytes(m.u.mem_read(O1+68,4028))==bytes(4028)


def qualify(code,base):
    m=Machine(code,base)
    n=0
    # Positive paired positions at both raster boundaries and HSTART parity.
    for version in (39,40,47):
        for top in (0,32,44,60,64):
            for dy in (96,100,239-top):
                for x in (0,1,0x40,0x61,0xfe,0xff):
                    n+=pair(m,version=version,top=top,dy=dy,x=x)
    colors(m)
    no=dict(expected=0,call_count=0)
    for proof in (0,2,-1):
        n+=pair(m,proof=proof,**no)
    for reqptr in (0,REQ+1,0xfffffff0):
        n+=pair(m,reqptr=reqptr,**no)
    for field in range(1,6):
        for val in (0,1,0xfffffffe):
            q=[44,S0,S1,O0,O1,UCL,GFX];q[field]=val
            n+=pair(m,request=q,**no)
    # All fifteen pairs of half-open spans, plus partial overlaps.
    for i in range(1,6):
        for j in range(i):
            q=[44,S0,S1,O0,O1,UCL,GFX]
            q[i]=REQ if j==0 else q[j]
            n+=pair(m,request=q,**no)
            q[i]+=2
            n+=pair(m,request=q,**no)
    for top in (65,-1,256):
        n+=pair(m,request=(top,S0,S1,O0,O1,UCL,GFX),**no)
    for dy in (0,95):
        n+=pair(m,dy=dy,**no)
    n+=pair(m,header0=ctl(0xf020,0),header1=ctl(0xf020,0x80),**no)
    p,c=unpack('>HH',header(140,0x40))
    # Neither, even only, both attached, and reversed source pointers.
    n+=pair(m,header1=ctl(p,c),**no)
    n+=pair(m,header0=ctl(p,c|0x80),header1=ctl(p,c),**no)
    n+=pair(m,header0=ctl(p,c|0x80),**no)
    n+=pair(m,request=(44,S1,S0,O0,O1,UCL,GFX),**no)
    # Both halves with the same invalid vertical/doublescan bits or height.
    for bit in (2,4,32,64):
        n+=pair(m,header0=ctl(p,c|bit),header1=ctl(p,c|bit|0x80),**no)
    n+=pair(m,header0=ctl(p|128,c),header1=ctl(p|128,c|0x80),**no)
    n+=pair(m,header0=ctl(p,c+256),header1=ctl(p,(c+256)|0x80),**no)
    # Flip every individual POS/CTL bit on the odd half; only the exact
    # even|ATTACH pair is legal. Check all bits of the full 32-bit header.
    odd=(p<<16)|c|0x80
    for bit in range(32):
        n+=pair(m,header1=pack('>I',odd^(1<<bit)),**no)
    # Equal H/V extents but differing X parity, X high part, Y or VSTOP.
    n+=pair(m,header1=ctl(p,c|0x81),**no)
    n+=pair(m,header1=ctl(p+1,c|0x80),**no)
    n+=pair(m,header1=ctl(p+256,(c+256)|0x80),**no)
    n+=pair(m,header1=ctl(p,(c+256)|0x80),**no)
    for v,neg,pos in ((38,594,34),(40,593,34),(40,594,33)):
        n+=pair(m,version=v,neg=neg,pos=pos,**no)
    for g in (0,1,592,0xfffffff0):
        n+=pair(m,request=(44,S0,S1,O0,O1,UCL,g),**no)
    for ucl in ((1,0,0),(0,CL,0),(0,0,CL)):
        n+=pair(m,ucl=ucl,**no)
    n+=pair(m,fail='null',expected=0,call_count=1)
    for fail in ('partial','foreign','capacity'):
        n+=pair(m,fail=fail,expected=-211,call_count=1)
    for fail in ('count','chain','badreg','badvalue','badop','badend'):
        n+=pair(m,fail=fail,expected=-211,call_count=21)
    n+=pair(m)
    colors(m)
    print('I2A_ATTACH16_MC68020_PASS',hex(base),n,flush=True)
    return n


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    code=a.binary.read_bytes()
    n=sum(qualify(code,base) for base in (0x10000,0x18000))
    print('I2A_ATTACH16_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
