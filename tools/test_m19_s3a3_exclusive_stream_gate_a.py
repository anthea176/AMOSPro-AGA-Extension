#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I2e.3 detached full stream packing on MC68020; no DMA or native timing."""
import argparse
import random
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
REQ,S0,S1,O0,O1,STOP,STACK=(0x30000,0x31000,0x33000,0x36000,0x39000,0x20000,0x70000)


def header(x,start,stop):
    assert 0<=x<=511 and 0<=start<stop<=511
    pos=((start&255)<<8)|(x>>1)
    ctl=((stop&255)<<8)|((start>>8)<<2)|((stop>>8)<<1)|(x&1)
    return (pos<<16)|ctl


def oracle(width,ctl,body,alloc,visible):
    if not visible:
        return bytes(alloc)
    raw=pack('>I',ctl)
    if width>16:
        stride=width//8
        pos=raw+bytes(stride-4)
        control=raw[2:]+bytes(stride-2)
        raw=pos+control
    return (raw+body).ljust(alloc,b'\0')


class Machine:
    def __init__(self,code,base):
        self.code,self.base=code,base
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x80000)
        self.u.mem_write(base,code)
        self.u.hook_add(UC_HOOK_MEM_READ,self.read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)

    def read(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in self.reads),('read',hex(address),size)

    def write(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in self.writes),('write',hex(address),size)

    def run(self,w,h,depth,visible,ctl,bodies,request=None,proof=1,ptr=REQ,ok=1):
        u=self.u
        body=w//4*h
        alloc=8192 if w==64 else 4096
        q=[w,h,depth,visible,ctl,S0,S1 if depth==4 else 0,
           O0,O1 if depth==4 else 0,body,alloc]
        raw=pack('>11I',*(v&0xffffffff for v in (q if request is None else request)))
        u.mem_write(REQ-8,b'\xa7'*8+raw+b'\xa7'*8)
        for addr,data in zip((S0,S1),bodies):
            u.mem_write(addr-8,b'\xa7'*8+data+b'\xa7'*8)
        for addr in (O0,O1):
            u.mem_write(addr-8,b'\x5a'*(alloc+16))
        u.mem_write(STACK-528,b'\x91'*16)
        u.mem_write(STACK+4,b'\x91'*16)
        u.mem_write(STACK,pack('>I',STOP))
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        u.reg_write(D[0],proof&0xffffffff)
        u.reg_write(A[0],ptr&0xffffffff)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        self.reads=[(self.base,self.base+len(self.code)),(STACK-512,STACK+4),(REQ,REQ+44)]
        self.writes=[(STACK-512,STACK)]
        if ok:
            self.writes.append((O0,O0+alloc))
            if depth==4:self.writes.append((O1,O1+alloc))
            if visible:
                self.reads.append((S0,S0+body))
                if depth==4:self.reads.append((S1,S1+body))
        u.emu_start(self.base,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(reg)==val for reg,val in keep.items())
        assert u.reg_read(D[0])==ok
        assert bytes(u.mem_read(REQ-8,60))==b'\xa7'*8+raw+b'\xa7'*8
        for addr,data in zip((S0,S1),bodies):
            assert bytes(u.mem_read(addr-8,body+16))==b'\xa7'*8+data+b'\xa7'*8
        assert bytes(u.mem_read(STACK-528,16))==bytes(u.mem_read(STACK+4,16))==b'\x91'*16
        for i,addr in enumerate((O0,O1)):
            assert bytes(u.mem_read(addr-8,8))==bytes(u.mem_read(addr+alloc,8))==b'\x5a'*8
            want=oracle(w,ctl|(0x80 if i else 0),bodies[i],alloc,visible) if ok and (i==0 or depth==4) else b'\x5a'*alloc
            assert bytes(u.mem_read(addr,alloc))==want
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        return 1


def qualify(code,base):
    m=Machine(code,base);rng=random.Random(0x53e3);n=0
    for w in (16,32,64):
        for h in (1,7,16,63,255,256):
            for depth in (2,4):
                bodies=[rng.randbytes(w//4*h) for _ in range(2)]
                for start in sorted({0,1,min(255,511-h),min(256,511-h),511-h}):
                    for x in (0,1,255,256,511):
                        n+=m.run(w,h,depth,1,header(x,start,start+h),bodies)
                n+=m.run(w,h,depth,0,0,bodies)
    w,h,depth=64,256,4
    ctl=header(511,255,511);body=w//4*h;alloc=8192
    bodies=[rng.randbytes(body) for _ in range(2)]
    q=[w,h,depth,1,ctl,S0,S1,O0,O1,body,alloc]
    for field,values in ((0,(0,17,128,-1)),(1,(0,257,-1)),(2,(0,1,3,5)),
                         (3,(2,-1)),(4,(0,ctl^0x80,ctl^8,ctl^16,ctl^32,ctl^64,ctl^2,ctl^4,ctl^0x100)),
                         (9,(body-4,body+4)),(10,(alloc-4,alloc+4,4096))):
        for val in values:
            t=q.copy();t[field]=val;n+=m.run(w,h,depth,1,ctl,bodies,t,ok=0)
    for i,field in enumerate((5,6,7,8)):
        for val in (0,1,0xfffffffe,REQ,*[q[j] for j in (5,6,7,8)[:i]]):
            t=q.copy();t[field]=val;n+=m.run(w,h,depth,1,ctl,bodies,t,ok=0)
    for field in (7,8):
        for delta in (2,4,6):
            t=q.copy();t[field]+=delta;n+=m.run(w,h,depth,1,ctl,bodies,t,ok=0)
    for field,val in ((6,S0+2),(7,S0+8),(8,O0+8),(8,REQ-8)):
        t=q.copy();t[field]=val;n+=m.run(w,h,depth,1,ctl,bodies,t,ok=0)
    for proof in (0,2,-1):n+=m.run(w,h,depth,1,ctl,bodies,proof=proof,ok=0)
    for ptr in (0,REQ+1,0xfffffff0):n+=m.run(w,h,depth,1,ctl,bodies,ptr=ptr,ok=0)
    t=q.copy();t[3]=0;n+=m.run(w,h,depth,1,ctl,bodies,t,ok=0)
    t=q.copy();t[2]=2;n+=m.run(w,h,2,1,ctl,bodies,t,ok=0)
    print('I2E3_STREAM_MC68020_PASS',hex(base),n,flush=True)
    return n


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    code=p.parse_args().binary.read_bytes()
    n=sum(qualify(code,base) for base in (0x10000,0x18000))
    print('I2E3_STREAM_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
