#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P9b actual linked MC68020 bank preparation + immutable replay.
Does not emulate native graphics.library, Copper or pixel output."""
import sys
from pathlib import Path
from struct import pack,unpack_from
from hashlib import sha256
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
import test_m19_s3a3_exclusive_swap_gate_a as s

def qualify(raw,base):
    off=raw.index(b'P9M1')
    assert raw.count(b'P9M1')==1
    entry,state,banks,plan,overlay,length,core=unpack_from('>7I',raw,off+4)
    assert 0<entry<state<off<core<len(raw) and length==416
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020);u.mem_map(0,0x100000)
    u.mem_write(base,raw);st=base+state
    ptrs=(0x50000,0x54000,0x58000,0x5c000);stack=0x90000;stop=0x80000
    hdr=s.stream.header(160,44,300)
    u.mem_write(st+banks,pack('>4I',*ptrs))
    u.mem_write(st+plan+40,pack('>I',hdr))
    for a in ptrs:u.mem_write(a-8,b'\xa7'*8+b'\x69'*8192+b'\xa7'*8)
    n=0
    for bank in (0,1,1,0):
        before=[bytes(u.mem_read(a,8192)) for a in ptrs]
        u.mem_write(stack,pack('>I',stop))
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A5,st);u.reg_write(UC_M68K_REG_D7,bank)
        u.reg_write(UC_M68K_REG_A7,stack)
        u.emu_start(base+entry,stop,count=200000)
        assert u.reg_read(UC_M68K_REG_PC)==stop and u.reg_read(UC_M68K_REG_D0)==1
        assert u.reg_read(UC_M68K_REG_A7)==stack+4 and u.reg_read(UC_M68K_REG_D7)==bank
        if bank==0:
            bodies=(pack('>4I',0xffffffff,0,0,0xffffffff)*256,bytes(4096))
        else:
            bodies=((bytes(16)*16+b'\xff'*256)*8,(b'\xff'*8+bytes(8))*256)
        for i,a in enumerate(ptrs):
            if i//2==bank:
                want=s.stream.oracle(64,hdr|(0x80 if i%2 else 0),bodies[i%2],8192,True)
            else:want=before[i]
            assert bytes(u.mem_read(a,8192))==want
            assert bytes(u.mem_read(a-8,8))==bytes(u.mem_read(a+8192,8))==b'\xa7'*8
        n+=1
    u.mem_write(st+overlay,pack('>I',1))
    before=[bytes(u.mem_read(a,8192)) for a in ptrs]
    u.mem_write(stack,pack('>I',stop));u.reg_write(UC_M68K_REG_A7,stack)
    u.emu_start(base+entry,stop,count=200000)
    assert u.reg_read(UC_M68K_REG_D0)==0
    assert [bytes(u.mem_read(a,8192)) for a in ptrs]==before
    m=s.Machine(raw[core:],base,4,True)
    n+=m.setup()
    m.mark_ucl()
    n+=m.tx(0,1,1);n+=m.stage(256,0,20,7)
    n+=m.tx(4,0,1,proof=1)
    for i in range(12):
        n+=m.tx(1,1,2,patch=True)
        n+=m.tx(4,0,2,proof=2)
        n+=m.tx(4,1,1,proof=1,events=['tof','tof'])
    assert m.rl(s.CTL+28)==12 and m.rl(s.CTL+24)==0
    print('P9B_CPU_PASS',hex(base),n,flush=True)
    return n

raw=Path(sys.argv[1]).read_bytes()
old=Path(sys.argv[2]).read_bytes()
off=old.index(b'P9M1')
core=unpack_from('>7I',old,off+4)[-1]
m=s.Machine(old[core:],0x10000,4,True)
m.setup();m.mark_ucl();m.tx(0,-211,3,events=[])
print('P9_RC60_REPRODUCED_OLD_CPU',flush=True)
n=sum(qualify(raw,b) for b in (0x10000,0x18000))
print('P9B_PRIVATE_PASS',n,len(raw),sha256(raw).hexdigest(),flush=True)
