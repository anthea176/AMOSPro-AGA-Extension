#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I2f: actual CPU geometry, ordered Copper list and existing detached packer.
A necessary structural witness, not emulated sprite DMA or native pixels.
"""
import argparse
import random
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import UC_CPU_M68K_M68020, UC_M68K_REG_A7, UC_M68K_REG_SR
import test_m19_s3a3_exclusive_stream_gate_a as S

REQ, LIST, STOP, STACK = 0x30000, 0x40000, 0x20000, 0x70000
END = 0xfffffffe
P0, P1 = 0x123450, 0x456780

def longs(values):
    return pack('>'+'I'*len(values), *(x & 0xffffffff for x in values))

def oracle(q):
    top, low, high, policy, y, h, x = q
    if not (0 <= top <= 64 and 0 <= low < high <= 256
            and policy in (0,1) and low <= y < high
            and 1 <= h <= 256 and y+h <= high
            and 0 <= x <= 511 and top+high <= 304):
        return None
    wait = top+32 if policy==0 else max(26,top-4)
    if wait+4 > top+low:
        return None
    return ((wait-top)&0xffffffff, (wait<<24)|0x0041fffe,
            (wait+1)<<8, S.header(x,top+y,top+y+h))

def block(wait, reset, p0=P0, p1=P1):
    return [wait,0x01200000|(p0>>16),0x01220000|(p0&65535),
            0x01240000|(p1>>16),0x01260000|(p1&65535),
            *[(r<<16)|reset for r in (0x140,0x142,0x148,0x14a)]]

class Machine:
    def __init__(self, code, base):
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

    def invoke(self, entry, q, expected, *, result=None, proof=1, ptr=REQ, words=()):
        u=self.u
        raw=longs(q)
        suffix=b'\xa7'*16 if entry==0 else b''
        original=raw+suffix
        u.mem_write(REQ-8,b'\x91'*8+original+b'\x91'*8)
        if words:
            u.mem_write(LIST-8,b'\x92'*8+longs(words)+b'\x92'*8)
        u.mem_write(STACK-256,b'\x93'*8)
        u.mem_write(STACK+4,b'\x93'*8)
        u.mem_write(STACK,longs([STOP]))
        u.reg_write(UC_M68K_REG_SR,0x2000)
        for i,reg in enumerate(S.D+S.A):
            u.reg_write(reg,0x12340000+4*i)
        u.reg_write(S.D[0],proof&0xffffffff)
        u.reg_write(S.A[0],ptr&0xffffffff)
        keep={reg:u.reg_read(reg) for reg in S.D[1:]+S.A}
        u.reg_write(UC_M68K_REG_A7,STACK)
        self.reads=[(REQ,REQ+len(original)),(STACK-248,STACK+4),
                    (self.base,self.base+len(self.code))]
        if words:
            self.reads.append((LIST,LIST+4*len(words)))
        self.writes=[(STACK-248,STACK)]
        if entry==0 and expected==1:
            self.writes.append((REQ+28,REQ+44))
        u.emu_start(self.base+entry,STOP,count=100000)
        assert u.reg_read(S.D[0])==expected&0xffffffff,(entry,q,expected,hex(u.reg_read(S.D[0])))
        assert all(u.reg_read(r)==v for r,v in keep.items())
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        want=raw+(longs(result) if result is not None else suffix)
        assert bytes(u.mem_read(REQ-8,len(want)+16))==b'\x91'*8+want+b'\x91'*8
        if words:
            assert bytes(u.mem_read(LIST-8,4*len(words)+16))==b'\x92'*8+longs(words)+b'\x92'*8
        assert bytes(u.mem_read(STACK-256,8))==bytes(u.mem_read(STACK+4,8))==b'\x93'*8
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        return 1

    def plan(self,q,**kw):
        result=oracle(q) if kw.get('proof',1)==1 and kw.get('ptr',REQ)==REQ else None
        return self.invoke(0,q,1 if result else 0,result=result,**kw)

    def scan(self,words,rc,wait,reset,**kw):
        q=[LIST,len(words),wait,P0,P1,reset]
        q=kw.pop('q',q)
        return self.invoke(4,q,rc,words=words,**kw)

def qualify(code,stream,base):
    m=Machine(code,base)
    packer=S.Machine(stream,base)
    rng=random.Random(0x53f)
    n=0
    for top in (0,16,25,26,29,30,44,48,49,64):
        for low,high in ((0,256),(1,256),(4,240),(36,240),(96,112),(255,256)):
            for policy in (0,1):
                for x in (0,1,255,256,511):
                    q=(top,low,high,policy,low,high-low,x)
                    n+=m.plan(q)
    # Check clipped/full-height and high horizontal/vertical bits through
    # actual I2e.3 machine code, not just through another Python packer.
    for width in (16,32,64):
        for h in (1,16,128,255,256):
            for x in (0,255,256,511):
                for depth in (2,4):
                    y=256-h
                    q=(44,0,256,1,y,h,x)
                    n+=m.plan(q)
                    ctl=oracle(q)[3]
                    actual=unpack('>I',m.u.mem_read(REQ+40,4))[0]
                    assert actual==ctl
                    bodies=[rng.randbytes(width//4*h) for _ in range(2)]
                    n+=packer.run(width,h,depth,1,actual,bodies)
    q=[44,0,256,1,0,256,20]
    for field,values in enumerate(((-1,65),(256,-1),(0,257,-1),(2,-1),
                                    (-1,256),(0,257,-1),(-1,512))):
        for value in values:
            t=q.copy();t[field]=value;n+=m.plan(t)
    for proof in (0,2,-1):n+=m.plan(q,proof=proof)
    for ptr in (0,REQ+1,0xfffffff0):n+=m.plan(q,ptr=ptr)
    for top,policy,low,high in ((44,1,0,256),(30,1,0,256),(16,1,96,112),(44,0,96,112)):
        wait,reset=oracle((top,low,high,policy,low,1,20))[1:3]
        b=block(wait,reset)
        prefix=[0x01000000,0x010c0011,0x0011fffe,0x01fc000c]
        normal=prefix+b+[0x01280000,0xffdffffe,0x0301fffe,END]
        n+=m.scan(normal,1,wait,reset)
        # Reproduce false witnesses accepted by the former last-WAIT-only check.
        for bad in (wait+0x01000000,wait+0x00020000,0x00117ffe,0x0011fffc):
            n+=m.scan([bad]+normal,-1,wait,reset)
        for i in range(1,9):
            t=b.copy();t[i]^=2
            n+=m.scan(prefix+t+[END],-2,wait,reset)
            n+=m.scan(prefix+b[:i]+[0x01800000]+b[i:]+[END],-2,wait,reset)
        for bad in (0x00880000,0x00820000,0x01440000,0x01200000,
                    0x00960020,0x00960080,0x00960200,0x0011ffff):
            n+=m.scan([bad]+normal,-3,wait,reset)
            n+=m.scan(prefix+b+[bad,END],-3,wait,reset)
        n+=m.scan(prefix+[END],-4,wait,reset)
        n+=m.scan(prefix+b,-4,wait,reset)
        n+=m.scan(prefix+b[:3],-2,wait,reset)
        n+=m.scan(prefix+b+b+[END],-3,wait,reset)
        # Legal DMACON set, unrelated sprites, end after the block.
        n+=m.scan([0x009682a0]+normal,1,wait,reset)
        q=[LIST,len(normal),wait,P0,P1,reset]
        for field,values in ((0,(0,LIST+1,0xfffffffe)),(1,(0,8193)),
                             (2,(0,wait^2,0x1941fffe)),(3,(0,1,P1)),
                             (4,(0,1,P0)),(5,(0,reset^0x100))):
            for value in values:
                t=q.copy();t[field]=value
                n+=m.scan(normal,0,wait,reset,q=t)
    print('I2F_RASTER_STREAM_MC68020_PASS',hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--stream-binary',type=Path,required=True)
    a=p.parse_args()
    code,stream=a.binary.read_bytes(),a.stream_binary.read_bytes()
    n=sum(qualify(code,stream,b) for b in (0x10000,0x18000))
    print('I2F_RASTER_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
