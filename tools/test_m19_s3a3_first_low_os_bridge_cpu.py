#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise the actual P4 AMOS-root -> P2_OS bridge on MC68020 with OS mocks.

SOURCE-ONLY integration qualification, NOT an AMOS Runtime / native DMA fence.
Tests both bank indices, 2 relocations, clean refusals and post-effect failures.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
ROOT,CTX=0x80000,0x90000
OLD_UCL,NEW_UCL=0xa0000,0xa1000
SCREEN,VP=0x50000,0x5002c
GFX,INTUI,EXEC=0x40000,0x43000,0x38000
VIEW,LOF=0xd0000,0xd1000
BANKS=(0x60000,0x61000,0x62000,0x63000)
WINDOW,STACK,STOP=0x56000,0x1e0000,0x25000
MAGIC=0x50324832
LVOS={EXEC-132:"forbid",EXEC-138:"permit",
      INTUI-378:"make",INTUI-390:"rethink"}

def ul(u,addr):
    return unpack(">I",bytes(u.mem_read(addr,4)))[0]

class Machine:
    def __init__(self,code,base,front=0,mode=None,os_fail=None):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x200000)
        self.u.mem_write(base,code)
        self.base,self.code,self.front,self.os_fail=base,code,front,os_fail
        self.lock=False
        self.calls=[]
        self.writes=[]
        self.u.mem_write(4,pack(">I",EXEC))
        self.u.mem_write(INTUI+20,pack(">H",40))
        self.u.mem_write(GFX+20,pack(">H",40))
        for addr in LVOS:
            self.u.mem_write(addr,b"\x4e\x75")
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
        self.setl(ROOT+1656,2)
        self.setl(ROOT+1660,SCREEN)
        self.setl(ROOT+1664,WINDOW)
        self.setl(ROOT+1668,INTUI)
        self.setl(ROOT+1676,4)
        self.setl(ROOT+1680,GFX)
        self.setl(ROOT+1688,SCREEN)
        self.setl(ROOT+1692,VP)
        self.setl(ROOT+1708,OLD_UCL)
        self.setl(ROOT+1712,BANKS[2*front])
        self.setl(ROOT+1716,BANKS[2*front+1])
        self.setl(ROOT+1732+16,VIEW)
        self.setl(ROOT+1732+24,LOF)
        self.setl(ROOT+1796,1)
        self.setl(ROOT+1800,ROOT+1676)
        for i,b in enumerate(BANKS):
            self.setl(ROOT+1804+4*i,b)
        self.setl(ROOT+1820,front)
        self.setl(ROOT+1840,GFX)
        self.setl(VP+20,OLD_UCL)
        self.setl(GFX+34,VIEW)
        self.setl(GFX+50,LOF)
        self.u.mem_write(STACK,pack(">I",STOP))
        if mode=="screen":
            self.setl(ROOT+1660,0)
        elif mode=="view":
            self.setl(GFX+34,0xd2000)
        elif mode=="vp":
            self.setl(ROOT+1692,0xd0000)
        elif mode=="other_ucl":
            self.setl(VP+20,0xa4000)
        elif mode=="old_alias":
            self.setl(ROOT+1712,BANKS[0])
            self.setl(ROOT+1716,BANKS[1])
            self.setl(ROOT+1820,1)
        elif mode=="bank_zero":
            self.setl(ROOT+1804+12,0)
        elif mode=="phase":
            self.setl(ROOT+1796,2)
        elif mode=="ctx":
            self.setl(CTX+56,1)
        elif mode=="gfx":
            self.setl(ROOT+1840,0)
        elif mode=="intui":
            self.setl(ROOT+1668,0)

    def setl(self,addr,val):
        self.u.mem_write(addr,pack(">I",val))

    def write(self,u,access,address,size,value,user):
        # The P4 source must NEVER write a CHIP bank, active LOF, old UCL,
        # Root, Screen/Window, Exec or any custom register.
        def span(lo,n): return lo<=address and address+size<=lo+n
        if span(STACK-8192,8192) or span(CTX,60) or span(VP+20,4):
            self.writes.append((address,size,value))
            if span(VP+20,4):
                assert self.lock and size==4 and value==NEW_UCL
            return
        raise AssertionError(("foreign/hardware write",hex(address),size,hex(value)))

    def call(self,u,address,size,user):
        op=LVOS[address]
        self.calls.append(op)
        if op=="forbid":
            assert not self.lock and u.reg_read(A[6])==EXEC
            self.lock=True
            u.reg_write(D[0],0)
        elif op=="permit":
            assert self.lock and u.reg_read(A[6])==EXEC
            self.lock=False
            u.reg_write(D[0],0)
        elif op=="make":
            assert not self.lock and u.reg_read(A[6])==INTUI
            assert u.reg_read(A[0])==SCREEN
            u.reg_write(D[0],9 if self.os_fail=="make" else 0)
        elif op=="rethink":
            assert not self.lock and u.reg_read(A[6])==INTUI
            u.reg_write(D[0],9 if self.os_fail=="rethink" else 0)
        else:
            raise AssertionError(op)

    def invoke(self,entry,d0=0,a0=ROOT,a1=CTX,a2=NEW_UCL,a6=INTUI):
        u=self.u
        u.mem_write(STACK,pack(">I",STOP))
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        u.reg_write(D[0],d0)
        u.reg_write(A[0],a0)
        u.reg_write(A[1],a1)
        u.reg_write(A[2],a2)
        u.reg_write(A[6],a6)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.emu_start(self.base+4*entry,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(reg)==v for reg,v in keep.items()),"ABI corruption"
        assert not self.lock
        return u.reg_read(D[0])

    def run(self,mode=None):
        root=bytes(self.u.mem_read(ROOT,1900))
        old=bytes(self.u.mem_read(OLD_UCL,128))
        oldlof=bytes(self.u.mem_read(LOF,128))
        if mode=="new_alias":
            rc=self.invoke(0,d0=1,a2=OLD_UCL)
        elif mode=="unaligned":
            rc=self.invoke(0,d0=1,a2=NEW_UCL+1)
        elif mode=="epoch":
            rc=self.invoke(0,d0=0)
        else:
            rc=self.invoke(0,d0=1)
        if mode or self.os_fail:
            # if ONLY OS fault is supplied, binding succeeds; the OS
            # result will be sticky -211, but still must be pinned.
            expected=1 if self.os_fail else 0
            assert rc==expected,(mode,self.os_fail,rc)
        else:
            assert rc==1,(mode,rc)
        assert bytes(self.u.mem_read(ROOT,1900))==root
        assert bytes(self.u.mem_read(OLD_UCL,128))==old
        assert bytes(self.u.mem_read(LOF,128))==oldlof
        if rc==0:
            assert bytes(self.u.mem_read(CTX,56))==bytes(56) or mode=="ctx"
            assert self.invoke(1,d0=0,a0=CTX)==0
            assert self.invoke(2,d0=0,a0=CTX)==0
            assert not self.calls
            return 0
        ctx=unpack(">15I",bytes(self.u.mem_read(CTX,60)))
        expect=[MAGIC,1,SCREEN,VP,OLD_UCL,NEW_UCL,
                *BANKS[2*self.front:2*self.front+2],
                *BANKS[2-2*self.front:4-2*self.front],
                1,VIEW,LOF,0,1]
        assert list(ctx)==expect,(ctx,expect)
        result=self.invoke(1,d0=0,a0=CTX)
        assert result==(-211&0xffffffff if self.os_fail else 1),(result,self.os_fail)
        assert ul(self.u,VP+20)==NEW_UCL
        assert ul(self.u,CTX+4)==(7 if self.os_fail else 3)
        assert self.invoke(2,d0=0,a0=CTX)==0
        assert ul(self.u,CTX+40)==1,"old+new streams retained"
        assert self.calls==(["forbid","permit","make"]+
                            ([] if self.os_fail=="make" else ["rethink"]))
        assert bytes(self.u.mem_read(ROOT,1900))==root
        assert bytes(self.u.mem_read(OLD_UCL,128))==old
        assert bytes(self.u.mem_read(LOF,128))==oldlof
        for b in BANKS:assert bytes(self.u.mem_read(b,80))==bytes(80)
        return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",required=True,type=Path)
    opt=p.parse_args()
    code=opt.binary.read_bytes()
    assert len(code)>256,("unexpected small P4 compiled source",len(code))
    n=0
    faults=[None,"screen","view","vp","other_ucl","old_alias","bank_zero",
            "phase","ctx","gfx","intui","new_alias","unaligned","epoch"]
    for base in (0x10000,0x18000):
        for front in (0,1):
            for mode in faults:
                m=Machine(code,base,front,mode)
                rc=m.run(mode)
                print("M19_P4_AMOS_OS_BIND_CASE",hex(base),front,mode or "ok",rc,flush=True)
                n+=1
            for fail in ("make","rethink"):
                m=Machine(code,base,front,os_fail=fail)
                rc=m.run()
                print("M19_P4_AMOS_OS_BIND_CASE",hex(base),front,fail,rc,flush=True)
                n+=1
    print("M19_P4_AMOS_OS_BIND_PASS",n,len(code),sha256(code).hexdigest(),flush=True)
