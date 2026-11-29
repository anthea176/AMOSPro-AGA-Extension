#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2k private CPU qualification at two relocations, no AMOS or OS."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from m19_s2k_collision import collision,at,EMPTY,MIN,MAX
from test_m19_s2k_collision import cases,image,sparse

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
MASK=0xffffffff
DESC=(0x30000,0x31000)
DATA=(0x100000,0x400000)
STACK,STOP=0x80000,0x20000


def descriptor(v,ptr):
    im=v.image
    return (*v.rect,*v.origin,im.w,im.h,im.stride,im.plane,v.mode,im.n,
            ptr if im.n else 0,len(im.data))


class Machine:
    def __init__(self,code,base):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x700000)
        self.u.mem_write(base,code)
        self.base=base
        self.code=code
        self.readable=[]
        self.u.hook_add(UC_HOOK_MEM_READ,self.on_read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.on_write)

    def on_read(self,uc,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in self.readable),(
            'unexpected read',hex(address),size)

    def on_write(self,uc,access,address,size,value,user):
        assert STACK-160<=address and address+size<=STACK,(
            'write outside private stack',hex(address),size)

    def call(self,a,b,mode,*,bad=None,ptrs=DESC,allow_pixels=True):
        u=self.u
        reqs=[]
        for i,v in enumerate((a,b)):
            req=list(descriptor(v,DATA[i]))
            if bad is not None and bad[0]==i:
                req[bad[1]]=bad[2]
            raw=pack('>14I',*(x&MASK for x in req))
            reqs.append(raw)
            u.mem_write(DESC[i]-8,b'\xa3'*8+raw+b'\x3a'*8)
            u.mem_write(DATA[i]-8,b'\x59'*8+v.image.data+b'\x95'*8)
        for i,reg in enumerate(D+A):
            u.reg_write(reg,0x12340000+i)
        u.reg_write(D[0],mode&MASK)
        for reg,ptr in zip(A,ptrs):
            u.reg_write(reg,ptr&MASK)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.mem_write(STACK,pack('>I',STOP))
        self.readable=[(STACK-160,STACK+4),(self.base,self.base+len(self.code))]
        self.readable.extend((p,p+56) for p in DESC)
        if mode==1 and allow_pixels:
            self.readable.extend((p,p+len(v.image.data)) for p,v in zip(DATA,(a,b)))
        u.emu_start(self.base,STOP,count=8000000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(reg)==val for reg,val in keep.items())
        for i,v in enumerate((a,b)):
            assert bytes(u.mem_read(DESC[i]-8,72))==b'\xa3'*8+reqs[i]+b'\x3a'*8
            assert bytes(u.mem_read(DATA[i]-8,len(v.image.data)+16))==(
                b'\x59'*8+v.image.data+b'\x95'*8)
        rc=u.reg_read(D[0])
        return rc if rc<0x80000000 else rc-0x100000000


def qualify(code,base):
    m=Machine(code,base)
    count=0
    for a,b in cases():
        for mode in (0,1):
            want=collision(a,b,mode)
            assert m.call(a,b,mode)==want,(base,count,mode,a.rect,b.rect)
            assert m.call(b,a,mode)==want,(base,count,'reverse',mode)
            count+=2
    # Full validity check even when first object is invisible or no overlap.
    a=at(image(16,7,2,0,0),(0,0),0)
    b=at(image(17,7,1,0,255),(0,0),0)
    empty=at(a.image,(0,0),0,EMPTY)
    bads=(
        (0,(-1,321,17)),(1,(-1,257,8)),(2,(-1,321,0)),(3,(-1,257,0)),
        (4,(MIN,MAX,1)),(5,(MIN,MAX,1)),
        (6,(0,4097,-1)),(7,(0,4097,-1)),
        (8,(0,1,3)),(9,(0,1,999)),(10,(-1,4)),
        (11,(-1,3,5)),(12,(0,1,0xfffffff0)),(13,(0,1,999))
    )
    refusals=0
    for field,values in bads:
        for val in values:
            for index in (0,1):
                av,bv=(a,b) if index==0 else (empty,b)
                assert m.call(av,bv,1,bad=(index,field,val),allow_pixels=False)==-1,(
                    field,val,index)
                refusals+=1
    # Sprite-only constraints; both plane counts verified independently.
    for field,val in ((6,17),(7,257),(11,0),(11,1),(13,14)):
        assert m.call(a,b,1,bad=(0,field,val),allow_pixels=False)==-1
        refusals+=1
    opaque=at(image(17,7,0,0),(0,0),3)
    for field,val in ((12,DATA[0]),(13,1)):
        assert m.call(opaque,b,1,bad=(0,field,val),allow_pixels=False)==-1
        refusals+=1
    for ptrs in ((0,DESC[1]),(DESC[0],0),(DESC[0]+1,DESC[1]),
                 (DESC[0],DESC[1]+1),(0xfffffff0,DESC[1]),
                 (DESC[0],0xfffffff0)):
        assert m.call(a,b,1,ptrs=ptrs,allow_pixels=False)==-1
        refusals+=1
    for mode in (-1,2,MAX):
        assert m.call(a,b,mode,allow_pixels=False)==-1
        refusals+=1
    assert m.call(empty,b,1,allow_pixels=False)==0
    assert m.call(a,at(b.image,(100,100),0),1,allow_pixels=False)==0
    print('S2K_COLLISION_MC68020_PASS',hex(base),count,'REFUSALS',refusals,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',required=True,type=Path)
    args=p.parse_args()
    code=args.binary.read_bytes()
    for base in (0x10000,0x18000):
        qualify(code,base)
    print('S2K_PRIVATE_KERNEL_GATE_A_PASS',len(code),sha256(code).hexdigest(),flush=True)
