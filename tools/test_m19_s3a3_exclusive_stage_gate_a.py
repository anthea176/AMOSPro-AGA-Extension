#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I2e.1 detached geometry + body interleave on real MC68020 instructions.
No header, publication, DMA or timing claims.
"""
import argparse
import random
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from m19_s2j_geometry import geometry,plane,SCREEN,EMPTY,MIN,MAX

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
REQ,SRC,WORK,O0,O1,RESULT,STOP,STACK=(0x30000,0x31000,0x34000,0x37000,
                                     0x39000,0x3b000,0x20000,0x70000)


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

    def run(self,args,depth,src,request=None,proof=1,ptr=REQ,expected=None):
        u=self.u
        w,h=args[4:6]
        # Invalid request tests use a valid backing allocation explicitly.
        n=len(src)//depth
        total=len(src);body=2*n
        q=list(args)+[depth,SRC,total,WORK,total,O0,O1 if depth==4 else 0,body,RESULT]
        if request is not None:q=request
        raw=pack('>20I',*(v&0xffffffff for v in q))
        u.mem_write(REQ-8,b'\xa7'*8+raw+b'\xa7'*8)
        u.mem_write(SRC-8,b'\xa7'*8+src+b'\xa7'*8)
        for a,k in ((WORK,total),(O0,body),(O1,body),(RESULT,32)):
            u.mem_write(a-8,b'\x5a'*(k+16))
        u.mem_write(STACK-784,b'\x91'*16);u.mem_write(STACK+4,b'\x91'*16)
        u.mem_write(STACK,pack('>I',STOP))
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        u.reg_write(D[0],proof&0xffffffff);u.reg_write(A[0],ptr&0xffffffff)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK)
        self.reads=[(self.base,self.base+len(self.code)),(STACK-768,STACK+4),
                    (REQ,REQ+80),(SRC,SRC+total),(WORK,WORK+total)]
        self.writes=[(STACK-768,STACK)]
        if expected!=0:
            self.writes += [(WORK,WORK+total),(O0,O0+body),(RESULT,RESULT+32)]
            if depth==4:self.writes.append((O1,O1+body))
        u.emu_start(self.base,STOP,count=3000000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(reg)==val for reg,val in keep.items())
        rc=u.reg_read(D[0])
        assert bytes(u.mem_read(REQ-8,96))==b'\xa7'*8+raw+b'\xa7'*8
        assert bytes(u.mem_read(SRC-8,total+16))==b'\xa7'*8+src+b'\xa7'*8
        assert bytes(u.mem_read(STACK-784,16))==bytes(u.mem_read(STACK+4,16))==b'\x91'*16
        for a,k in ((WORK,total),(O0,body),(O1,body),(RESULT,32)):
            assert bytes(u.mem_read(a-8,8))==bytes(u.mem_read(a+k,8))==b'\x5a'*8
        if expected==0:
            assert rc==0
            for a,k in ((WORK,total),(O0,body),(O1,body),(RESULT,32)):
                assert bytes(u.mem_read(a,k))==b'\x5a'*k
        else:
            g=geometry(*args[:7],tuple(args[7:]))
            assert rc==g.status and unpack('>8i',u.mem_read(RESULT,32))==g.words
            pp=[bytes(n) if g.status==3 else plane(src[i*n:(i+1)*n],
                w,h,args[6],g.dx,g.dy,g.clip) for i in range(depth)]
            assert bytes(u.mem_read(WORK,total))==b''.join(pp)
            stride=w//8
            for pair,addr in enumerate((O0,O1)[:depth//2]):
                want=b''.join(pp[2*pair][y*stride:(y+1)*stride]+
                              pp[2*pair+1][y*stride:(y+1)*stride] for y in range(h))
                assert bytes(u.mem_read(addr,body))==want
            if depth==2:assert bytes(u.mem_read(O1,body))==b'\x5a'*body
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        return 1


def qualify(code,base):
    m=Machine(code,base);rng=random.Random(0x53e1);n=0
    for w in (16,32,64):
        for h in (1,7,16,63,256):
            for depth in (2,4):
                raw=rng.randbytes((w//8)*h*depth)
                for flip in range(4):
                    for ox,oy,clip in ((0,0,SCREEN),(-3,-2,SCREEN),
                        (319,255,SCREEN),(27,31,(29,32,36,36)),
                        (320,256,SCREEN),(27,31,EMPTY)):
                        hx,hy=3,-5
                        x=ox+(w-1-hx if flip&1 else hx)
                        y=oy+(h-1-hy if flip&2 else hy)
                        n+=m.run((x,y,hx,hy,w,h,flip,*clip),depth,raw)
    # Negative requests must not even touch scratch.
    args=(0,0,0,0,16,16,0,*SCREEN)
    raw=bytes(128)
    q=list(args)+[4,SRC,128,WORK,128,O0,O1,64,RESULT]
    for field,values in ((4,(0,17,128,-1)),(5,(0,257,-1)),(6,(4,-1)),
                         (11,(0,1,3,5)),(13,(127,129)),(15,(127,129)),
                         (18,(63,65)),(2,(-32769,32768)),(3,(-32769,32768)),
                         (7,(-1,321)),(8,(-1,257)),(9,(321,)),(10,(257,))):
        for val in values:
            t=q.copy();t[field]=val;n+=m.run(args,4,raw,t,expected=0)
    for field in (12,14,16,17,19):
        for val in (0,1,0xfffffffe):
            t=q.copy();t[field]=val;n+=m.run(args,4,raw,t,expected=0)
    for i,field in enumerate((12,14,16,17,19)):
        for val in (REQ,*[q[j] for j in (12,14,16,17,19)[:i]]):
            t=q.copy();t[field]=val;n+=m.run(args,4,raw,t,expected=0)
            t[field]=val+2;n+=m.run(args,4,raw,t,expected=0)
    for proof in (0,2,-1):n+=m.run(args,4,raw,proof=proof,expected=0)
    for ptr in (0,REQ+1,0xfffffff0):n+=m.run(args,4,raw,ptr=ptr,expected=0)
    for pos,hx in ((MIN,1),(MAX,-1)):
        t=q.copy();t[0]=pos;t[2]=hx;n+=m.run(args,4,raw,t,expected=0)
    t=list(args)+[2,SRC,64,WORK,64,O0,O1,64,RESULT]
    n+=m.run(args,2,bytes(64),t,expected=0)
    print('I2E1_STAGE_MC68020_PASS',hex(base),n,flush=True)
    return n


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    code=p.parse_args().binary.read_bytes()
    n=sum(qualify(code,base) for base in (0x10000,0x18000))
    print('I2E1_STAGE_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
