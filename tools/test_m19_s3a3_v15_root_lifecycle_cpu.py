#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P11: run ACTUAL emitted v15 named root Enter/Leave on MC68020.

Authored from S2B_PERSIST_ROOT via verified v15 transformations; never a
Lib disassembly. Simulate Exec 39+ semaphore/AllocVec LVOs. The separate
P6 tail/slot0 scanners are tested by P6, here we exercise the genuine
Enter/Leave cleanup path, incl P5 owner pointer at the final LONG.
No native Runtime B, compiler C or DMA fence.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
from tempfile import TemporaryDirectory
from subprocess import run
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from unicorn.m68k_const import *
import m19_s3a3_v15_root_source as v15
import m19_s3a3_registry_source as v13
from m19_s3a1_lifecycle_source import S2

ANCHOR=0x80000
ROOT=ANCHOR+56
EXEC=0x38000
TASK=0x56000
OTHER=0x57000
STACK=0x1e0000
STOP=0x25000
D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
LVO={
    EXEC-132:"forbid",EXEC-138:"permit",
    EXEC-294:"task",EXEC-594:"find",
    EXEC-684:"alloc",EXEC-690:"free",
    EXEC-600:"add",EXEC-576:"attempt",
    EXEC-570:"release",EXEC-606:"remove",
    EXEC-534:"typeof",
}

def u32(u,addr):
    return unpack(">I",bytes(u.mem_read(addr,4)))[0]

def native(vasm):
    f=S2/v13.ROOT
    src=v15.transform(v13.ROOT,f.read_text(encoding="ascii"))
    for s in ("move.l #2136,d0","move.l #$000f0858,52(a3)",
              "cmpi.l #$000f0858,52(a4)","addi.l #2135,d0",
              "move.w #506,d0"):
        assert s in src,("missing critical emitted v15 property",s)
    assert src.count("    bra.w s2b_p2h_leave")==1
    assert "s2b_empty_slots:" in src
    assert "move.w #506,d0" in src and v15.OWNER_PTR==2076
    with TemporaryDirectory(prefix="m19_p11_root_v15_") as folder:
        folder=Path(folder)
        f=folder/"root_v15.s"
        f.write_text(src,encoding="ascii")
        images=[]
        for i in range(2):
            out=folder/f"root_{i}.bin"
            run([str(vasm),"-m68020","-Fbin","-no-opt","-quiet",
                 "-o",str(out),str(f)],check=True)
            images.append(out.read_bytes())
        assert len(images[0])>256 and images[0]==images[1]
        print("M19_P11_EMITTED_ROOT_DOUBLE_ASSEMBLY_PASS",len(images[0]),
              sha256(images[0]).hexdigest(),flush=True)
        return images[0]

class RootMachine:
    def __init__(self,code,base,mode):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x200000)
        self.u.mem_write(base,code)
        self.u.mem_write(4,pack(">I",EXEC))
        self.u.mem_write(EXEC+20,pack(">H",40))
        self.u.mem_write(EXEC+16,pack(">H",690))
        self.u.mem_write(ANCHOR,bytes(v15.NAMED_BYTES))
        self.base=base
        self.mode=mode
        self.lock=False
        self.registered=False
        self.allocated=False
        self.freed=False
        self.calls=[]
        self.free_count=0
        self.oom=(mode=="oom")
        self.alloc_count=0
        for address,op in LVO.items():
            self.u.mem_write(address,bytes.fromhex("4e75"))
            self.u.hook_add(UC_HOOK_CODE,self.os_call,begin=address,end=address)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
    def setl(self,addr,val):
        self.u.mem_write(addr,pack(">I",val))
    def setw(self,addr,val):
        self.u.mem_write(addr,pack(">H",val))
    def write(self,u,access,addr,size,value,user):
        # Both core/Exec are read-only; only private named root + stack may mutate.
        if STACK-4096<=addr and addr+size<=STACK+4:return
        if ANCHOR<=addr and addr+size<=ANCHOR+v15.NAMED_BYTES:return
        raise AssertionError(("foreign hardware or code write",hex(addr),size,hex(value)))
    def os_call(self,u,address,size,user):
        op=LVO[address]
        self.calls.append(op)
        if op=="forbid":
            assert not self.lock and u.reg_read(A[6])==EXEC
            self.lock=True
        elif op=="permit":
            assert self.lock and u.reg_read(A[6])==EXEC
            self.lock=False
        elif op=="task":
            assert not self.lock and u.reg_read(A[6])==EXEC
            assert u.reg_read(A[1])==0
            u.reg_write(D[0],TASK)
        elif op=="find":
            assert self.lock and u.reg_read(A[6])==EXEC
            assert u.reg_read(A[1])%2==0
            u.reg_write(D[0],ANCHOR if self.registered else 0)
        elif op=="alloc":
            assert not self.lock and u.reg_read(A[6])==EXEC
            assert u.reg_read(D[0])==v15.NAMED_BYTES
            assert u.reg_read(D[1])==0x10001
            assert not self.allocated and not self.registered
            self.alloc_count+=1
            if self.oom:
                u.reg_write(D[0],0)
            else:
                self.allocated=True
                u.reg_write(D[0],ANCHOR)
        elif op=="add":
            assert self.lock and self.allocated and not self.registered
            assert u.reg_read(A[1])==ANCHOR
            assert u32(u,ANCHOR+52)==v15.TAG
            self.registered=True
            self.u.mem_write(ANCHOR+8,b"\x0f")  # NT_SIGNALSEM
        elif op=="typeof":
            assert self.lock and u.reg_read(A[6])==EXEC
            p=u.reg_read(A[1])
            good=(ANCHOR<=p<ANCHOR+v15.NAMED_BYTES)
            if self.mode=="no_type" and p>=ANCHOR+2132:good=False
            u.reg_write(D[0],1 if good else 0)
        elif op=="attempt":
            assert self.lock and self.registered and u.reg_read(A[0])==ANCHOR
            assert u32(u,ANCHOR+40)==0
            self.setl(ANCHOR+40,TASK)
            self.setw(ANCHOR+14,1)
            u.reg_write(D[0],1)
        elif op=="release":
            # The exact source removes a clean semaphore BEFORE release.
            # ReleaseSemaphore still balances its own successful Attempt.
            assert self.lock and self.allocated and u.reg_read(A[0])==ANCHOR
            self.setl(ANCHOR+40,0)
            self.setw(ANCHOR+14,0)
        elif op=="remove":
            assert self.lock and self.registered and u.reg_read(A[1])==ANCHOR
            assert u32(u,ROOT+2076)==0,"P5 owner must never be removed"
            self.registered=False
        elif op=="free":
            assert not self.lock and self.allocated and not self.registered
            assert u.reg_read(A[1])==ANCHOR
            assert u32(u,ROOT+2076)==0,"P5 owner must never be freed"
            self.free_count+=1
            assert self.free_count==1
            self.freed=True
            self.allocated=False
        else:
            raise AssertionError(op)
    def invoke(self,entry,mode=1,a0=ROOT):
        u=self.u
        u.mem_write(STACK,pack(">I",STOP))
        for i,reg in enumerate(D+A):
            u.reg_write(reg,0x12340000+4*i)
        u.reg_write(D[0],mode)
        u.reg_write(A[0],a0)
        keep={reg:u.reg_read(reg) for reg in D[2:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.emu_start(self.base+4*entry,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4,"stack mismatch"
        assert not self.lock
        assert all(u.reg_read(reg)==v for reg,v in keep.items()),"ABI corruption"
        return u.reg_read(D[0]),u.reg_read(D[1])
    def run(self):
        if self.mode=="null_leave":
            assert self.invoke(1,a0=0)==(0,5)
            assert not self.allocated and not self.registered
            return 1
        if self.mode=="absent":
            assert self.invoke(0,mode=0)==(0,1)
            assert not self.allocated and not self.registered
            assert self.calls==["task","forbid","find","permit"],self.calls
            return 1
        if self.mode=="old_exec":
            self.setw(EXEC+20,38)
            assert self.invoke(0)==(0,5)
            assert not self.allocated and not self.registered
            return 1
        if self.mode=="oom":
            assert self.invoke(0)==(0,4)
            assert self.alloc_count==1 and not self.registered
            return 1
        rc,why=self.invoke(0)
        assert (rc,why)==(ROOT,0),(self.mode,hex(rc),why,self.calls)
        assert self.registered and self.allocated
        assert u32(self.u,ANCHOR+52)==v15.TAG
        assert u32(self.u,ROOT+2076)==0
        mode=self.mode
        bad_reason=None
        if mode in ("owner","owner_max","last_long"):
            self.setl(ROOT+2076,0xffffffff if mode=="owner_max" else 0xa6000)
        elif mode=="slot0":
            self.setl(ROOT+1848,0xa6000)
        elif mode=="slot0_last":
            self.setl(ROOT+2072,0xa6000)
        elif mode=="reserved":
            self.setl(ROOT+1844,0xa6000)
        elif mode=="session":
            self.setl(ROOT+1656,1)
        elif mode=="v14_tag":
            self.setl(ANCHOR+52,0x000e0854)
            bad_reason=3
        elif mode=="bad_borrow":
            self.setl(ANCHOR+72,OTHER)
            bad_reason=2
        elif mode=="wrong_task":
            self.setl(ANCHOR+40,OTHER)
            bad_reason=2
        elif mode=="foreign_root":
            bad_reason=3
        elif mode=="waiter":
            self.setw(ANCHOR+44,1)
            bad_reason=2
        elif mode=="no_type":
            bad_reason=3
        elif mode!="clean":
            raise AssertionError(mode)
        before_owner=u32(self.u,ROOT+2076)
        before_free=self.free_count
        arg=ROOT+4 if mode=="foreign_root" else ROOT
        rc,why=self.invoke(1,a0=arg)
        if bad_reason is not None:
            assert (rc,why)==(0,bad_reason),(mode,rc,why,self.calls)
            assert self.registered and self.allocated and not self.freed
        else:
            assert (rc,why)==(1,0),(mode,rc,why,self.calls)
            if mode=="clean":
                assert not self.registered and not self.allocated
                assert self.freed and self.free_count==1
                assert self.calls[-5:]==["find","typeof","typeof","permit","free"] or "remove" in self.calls
            else:
                assert self.registered and self.allocated
                assert not self.freed and self.free_count==0
        assert before_owner==u32(self.u,ROOT+2076)
        if mode=="owner":
            # A second full same-task borrow still cannot clean owner.
            rc,why=self.invoke(0)
            assert (rc,why)==(ROOT,0)
            rc,why=self.invoke(1)
            assert (rc,why)==(1,0)
            assert self.registered and self.free_count==0
            # Only an externally certified release of the private owner
            # permits the legacy root to become empty again. This is a
            # mock lifecycle: NOT a DMA fence / no real OS FreeVec here.
            self.setl(ROOT+2076,0)
            rc,why=self.invoke(0)
            assert (rc,why)==(ROOT,0)
            rc,why=self.invoke(1)
            assert (rc,why)==(1,0)
            assert not self.registered and self.free_count==1
        assert self.free_count>=before_free
        print("M19_P11_ROOT_LIFECYCLE_CASE",hex(self.base),mode,rc,why,flush=True)
        return 1

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vasm",required=True,type=Path)
    code=native(p.parse_args().vasm)
    cases=("absent","null_leave","old_exec","oom","clean",
           "owner","owner_max","last_long","slot0","slot0_last",
           "reserved","session","v14_tag","bad_borrow",
           "wrong_task","foreign_root","waiter","no_type")
    n=0
    for base in (0x10000,0x18000):
        for case in cases:
            RootMachine(code,base,case).run()
            n+=1
    print("M19_P11_V15_ROOT_LIFECYCLE_PASS",n,len(code),
          sha256(code).hexdigest(),flush=True)
