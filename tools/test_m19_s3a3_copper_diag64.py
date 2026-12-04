#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P9c geometry and detached body, real MC68020 instructions, two relocations.
The historical P3c complete OS model is replayed separately in CI.
This is not a model of Copper timing, sprite DMA or native pixels.
"""
from pathlib import Path
from struct import pack, unpack_from
import sys
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import *

raw=Path(sys.argv[1]).read_bytes()
assert raw.count(b'P9CM')==1
geo,copy,case,state,size=unpack_from('>5I',raw,raw.index(b'P9CM')+4)
assert 0<geo<copy<len(raw) and 0<case<state<len(raw) and size==108
CASES=((32,96,16),(-4,96,16),(-4,0,16),(-4,0,256))
STOP,STACK,SRC,DST=0x80000,0x90000,0x50000,0x54000

def header(vs,ve,x):
    return ((vs&255)<<24)|((x>>1)<<16)|((ve&255)<<8)|((vs>>8)<<2)|((ve>>8)<<1)|(x&1)

def run(base):
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0,0x100000)
    u.mem_write(base,raw)
    st=base+state
    def w(off,val):
        u.mem_write(st+off,pack('>I',val&0xffffffff))
    def r(off):
        return unpack_from('>I',u.mem_read(st+off,4))[0]
    def call(off):
        u.mem_write(STACK,pack('>I',STOP))
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.reg_write(UC_M68K_REG_A5,st)
        u.emu_start(base+off,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        return u.reg_read(UC_M68K_REG_D0)
    n=0
    body=bytes((i*73+17)&255 for i in range(256))
    u.mem_write(SRC,body)
    for top in (29,30,31,44,48,49):
        for ph in range(5):
            for x in (100,101,158,159):
                original=header(top+96,top+112,x)
                u.mem_write(st,bytes(size))
                w(44,original);w(88,0x12345678);w(92,0xabcdef00)
                w(100,0xdeadbeef);w(104,0xabcdef00)
                u.mem_write(base+case,pack('>I',ph))
                before=bytes(u.mem_read(st,size))
                ok=30<=top<=48 and ph<4
                assert call(geo)==int(ok),(top,ph,x)
                if not ok:
                    assert bytes(u.mem_read(st,size))==before
                    n+=1
                    continue
                wait,y,h=CASES[ph]
                assert r(44)==header(top+y,top+y+h,x)
                assert r(88)==(((top+wait+1)<<8)<<16)|0x5678
                assert r(92)==((top+wait)<<24)|0x0041fffe
                assert r(100)==h and r(104)==wait&0xffffffff
                # Both even and odd bodies use exactly the same copy helper.
                for k in range(2):
                    dst=DST+k*8192
                    u.mem_write(dst-8,b'\xa7'*(8192+16))
                    u.reg_write(UC_M68K_REG_A0,SRC)
                    u.reg_write(UC_M68K_REG_A1,dst)
                    call(copy)
                    nbytes=h*16
                    assert bytes(u.mem_read(dst,nbytes))==body*(h//16)
                    assert u.reg_read(UC_M68K_REG_A1)==dst+nbytes
                    assert bytes(u.mem_read(dst-8,8))==b'\xa7'*8
                    assert bytes(u.mem_read(dst+nbytes,8192-nbytes+8))==b'\xa7'*(8192-nbytes+8)
                    assert bytes(u.mem_read(SRC,256))==body
                n+=1
    print('P9C_CPU_PASS',hex(base),n,flush=True)
    return n

assert run(0x10000)+run(0x20000)==240
