#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5 source-only actual MC68020 code, OS allocation/Copper mocks.
No AP20 integration, no actual Copper execution, no DMA retirement."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from test_m19_s3a3_first_low_os_bridge_cpu import (
    Machine, D, A, ROOT, VP, GFX, EXEC, INTUI, OLD_UCL, NEW_UCL,
    BANKS, STACK, LOF, ul)

OWNER=0x90000
SLOT=ROOT+2076
NEW_COP,NEW_INS,OLD_COP,OLD_INS=0xa2000,0xa3000,0xa4000,0xa5000
PENDING=(-211)&0xffffffff
EXTRA={EXEC-198:"alloc",EXEC-210:"free",EXEC-534:"type",
       GFX-594:"init",GFX-378:"wait",GFX-372:"move",GFX-366:"bump"}

def instructions(s0,s1,mark=0):
    return b"".join(pack(">HHH",*x) for x in [
        (1|mark,0xffe2,0x40),(mark,0x120,s0>>16),
        (mark,0x122,s0&0xffff),(mark,0x124,s1>>16),
        (mark,0x126,s1&0xffff),(1,10000,255)])

class OwnerMachine(Machine):
    def __init__(self,code,base,front,fault):
        super().__init__(code,base,front,os_fail=fault if fault in ("make","rethink") else None)
        self.fault=fault
        self.allocated=set()
        self.alloc_calls=0
        self.freed=[]
        self.ops=[]
        self.setl(ROOT-8,0x41475350)
        self.setl(ROOT-4,0x000e0854 if fault=="v14" else 0x000f0858)
        self.u.mem_write(ROOT-42,pack(">H",0 if fault=="borrow" else 1))
        self.setl(ROOT+1720,44)
        self.u.mem_write(GFX+16,pack(">H",1032))
        self.setl(OLD_UCL+4,OLD_COP)
        self.setl(OLD_UCL+8,OLD_COP)
        self.setl(OLD_COP+12,OLD_INS)
        self.u.mem_write(OLD_COP+28,pack(">HH",6,12))
        self.u.mem_write(OLD_INS,instructions(*BANKS[2*front:2*front+2],0x2000))
        if fault=="old_bad":
            self.u.mem_write(OLD_INS+4,pack(">H",0x42))
        for addr in EXTRA:
            self.u.mem_write(addr,b"\x4e\x75")
            self.u.hook_add(UC_HOOK_CODE,self.extra,begin=addr,end=addr)

    def write(self,u,access,address,size,value,user):
        def span(lo,n): return lo<=address and address+size<=lo+n
        if span(STACK-8192,8192) or span(SLOT,4):
            return
        if OWNER in self.allocated and span(OWNER,76):
            return
        if span(VP+20,4):
            assert self.lock and size==4 and value==NEW_UCL
            return
        raise AssertionError(("forbidden CPU write",hex(address),size,hex(value)))

    def extra(self,u,address,size,user):
        op=EXTRA[address]
        self.ops.append(op)
        assert not self.lock
        d0,d1=u.reg_read(D[0]),u.reg_read(D[1])
        a0,a1=u.reg_read(A[0]),u.reg_read(A[1])
        if op=="alloc":
            self.alloc_calls+=1
            ptr,n=(OWNER,76) if self.alloc_calls==1 else (NEW_UCL,12)
            assert d0==n and d1==0x10001 and self.alloc_calls<=2
            if (self.fault=="owner_alloc" and ptr==OWNER or
                self.fault=="ucl_alloc" and ptr==NEW_UCL):
                ptr=0
            if ptr:
                self.allocated.add(ptr)
                u.mem_write(ptr,bytes(n))
            u.reg_write(D[0],ptr)
        elif op=="free":
            assert a1 in self.allocated and d0==(76 if a1==OWNER else 12)
            assert ul(u,VP+20)==OLD_UCL
            self.allocated.remove(a1)
            self.freed.append(a1)
        elif op=="type":
            u.reg_write(D[0],1)
        elif op=="init":
            assert a0==NEW_UCL and d0==12 and NEW_UCL in self.allocated
            if self.fault=="init_empty":
                u.reg_write(D[0],0)
                return
            cop=OLD_COP if self.fault=="init_alias" else NEW_COP
            self.setl(NEW_UCL+4,cop)
            self.setl(NEW_UCL+8,cop)
            if cop==NEW_COP:
                self.setl(NEW_COP+12,NEW_INS)
                u.mem_write(NEW_COP+28,pack(">HH",0,12))
            u.reg_write(D[0],0 if self.fault=="init_partial" else cop)
        else:
            assert a1==NEW_UCL and ul(u,VP+20)==OLD_UCL
            count=int.from_bytes(u.mem_read(NEW_COP+28,2),"big")
            assert count<12
            if op=="bump":
                u.mem_write(NEW_COP+28,pack(">H",count+1))
            elif op=="wait":
                u.mem_write(NEW_INS+6*count,pack(">HHH",1,d0&0xffff,d1&0xffff))
            else:
                assert d0 in (0xdff120,0xdff122,0xdff124,0xdff126)
                if self.fault=="bad_move" and count==2:
                    d1^=1
                u.mem_write(NEW_INS+6*count,pack(">HHH",0,d0&0x1ff,d1&0xffff))
        # Deliberately clobber documented volatile regs for all void OS
        # operations; no caller may depend on their results.
        if op in ("free","wait","move","bump"):
            u.reg_write(D[0],0xdeadbeef)
        u.reg_write(D[1],0xfeedbeef)
        u.reg_write(A[0],0x11110000)
        u.reg_write(A[1],0x22220000)

    def call(self,u,address,size,user):
        super().call(u,address,size,user)
        if self.fault=="race" and address==EXEC-132:
            self.setl(VP+20,0xa6000)

    def exercise(self):
        u=self.u
        before=bytes(u.mem_read(ROOT-56,2132))
        old=bytes(u.mem_read(OLD_UCL,12))
        oldins=bytes(u.mem_read(OLD_INS,72))
        lof=bytes(u.mem_read(LOF,128))
        rc=self.invoke(0)
        clean=("v14","borrow","owner_alloc","ucl_alloc","old_bad","init_empty")
        held=("init_alias","init_partial","bad_move")
        if self.fault in clean:
            assert rc==0,(self.fault,rc)
            assert ul(u,SLOT)==0 and not self.allocated
            assert not self.calls
        elif self.fault in held:
            assert rc==PENDING,(self.fault,rc)
            assert ul(u,SLOT)==OWNER and ul(u,OWNER+4)==7
            assert self.allocated=={OWNER,NEW_UCL} and not self.freed
            assert self.invoke(0)==PENDING and self.invoke(1)==PENDING
            assert not self.calls
        else:
            assert rc==1,(self.fault,rc)
            assert ul(u,SLOT)==OWNER and ul(u,OWNER+4)==2
            assert self.allocated=={OWNER,NEW_UCL}
            assert bytes(u.mem_read(NEW_INS,36))==instructions(*BANKS[2-2*self.front:4-2*self.front])
            assert self.invoke(0)==0
            if self.fault=="stale":
                self.setl(VP+20,0xa6000)
                rc=self.invoke(1)
                assert rc==PENDING and not self.calls
                self.setl(VP+20,OLD_UCL)
            elif self.fault=="race":
                rc=self.invoke(1)
                assert rc==PENDING and self.calls==["forbid","permit"]
                assert ul(u,VP+20)==0xa6000
                self.setl(VP+20,OLD_UCL)
            elif self.fault=="mutated":
                u.mem_write(NEW_INS+10,pack(">H",0xffff))
                rc=self.invoke(1)
                assert rc==PENDING and not self.calls
            else:
                rc=self.invoke(1)
                expected=PENDING if self.os_fail else 1
                assert rc==expected,(self.fault,rc)
                assert ul(u,VP+20)==NEW_UCL
                assert ul(u,OWNER+4)==(7 if self.os_fail else 3)
                assert ul(u,OWNER+16+40)==1
                assert self.invoke(1)==(PENDING if self.os_fail else 0)
                assert self.calls==["forbid","permit","make"]+([] if self.os_fail=="make" else ["rethink"])
            assert self.allocated=={OWNER,NEW_UCL} and not self.freed
        assert self.invoke(2)==0
        assert bytes(u.mem_read(ROOT-56,2132))==before
        assert bytes(u.mem_read(OLD_UCL,12))==old
        assert bytes(u.mem_read(OLD_INS,72))==oldins
        assert bytes(u.mem_read(LOF,128))==lof
        for b in BANKS:
            assert bytes(u.mem_read(b,80))==bytes(80)
        return rc

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",required=True,type=Path)
    code=p.parse_args().binary.read_bytes()
    n=0
    for base in (0x10000,0x18000):
        for front in (0,1):
            for fault in (None,"v14","borrow","owner_alloc","ucl_alloc","old_bad",
                          "init_empty","init_alias","init_partial","bad_move",
                          "stale","race","mutated","make","rethink"):
                m=OwnerMachine(code,base,front,fault)
                rc=m.exercise()
                n+=1
                print("M19_P5_UCL_CASE",hex(base),front,fault or "ok",rc,flush=True)
    print("M19_P5_UCL_OWNER_PASS",n,len(code),sha256(code).hexdigest(),flush=True)
