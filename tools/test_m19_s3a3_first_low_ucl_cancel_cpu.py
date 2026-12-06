#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P7: actual MC68020 detached-UCL cancellation with OS/Exec mocks.

P5 source is assembled unchanged into the wrapper; P7 entry0, P5
entries1/2/3. Prove only pre-P2 detached cancellation, never hardware DMA.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from test_m19_s3a3_first_low_ucl_owner_cpu import (
    OwnerMachine,OWNER,SLOT,PENDING,NEW_COP,NEW_INS,OLD_COP,OLD_INS,
    NEW_UCL,OLD_UCL,VP,ROOT,EXEC,GFX,BANKS,STACK,LOF,ul,D,A)

CASES=(
    "empty","success","again","old_bad","v14","borrow",
    "owner_alloc","ucl_alloc","init_empty","init_partial","init_alias",
    "bad_move","request","make","rethink","race","changed_vp",
    "changed_view","changed_pair","changed_ctx","bad_count",
    "bad_next","alias_cop","bad_ins","bad_header","bad_owner_magic",
    "bad_state",
)

class CancelMachine(OwnerMachine):
    def __init__(self,code,base,front,scenario):
        fault=scenario if scenario in (
            "old_bad","v14","borrow","owner_alloc","ucl_alloc",
            "init_empty","init_partial","init_alias","bad_move",
            "make","rethink","race") else None
        super().__init__(code,base,front,fault)
        self.scenario=scenario
        self.freedcop=0
        self.u.mem_write(GFX-546,bytes.fromhex("4e75"))
        self.u.hook_add(UC_HOOK_CODE,self.freecop,begin=GFX-546,end=GFX-546)

    def freecop(self,u,address,size,user):
        assert address==GFX-546 and u.reg_read(A[6])==GFX
        assert u.reg_read(A[0])==NEW_COP,"FreeCopList expects CopList*, not UCopList*"
        assert not self.lock
        assert ul(u,VP+20)==OLD_UCL
        assert ul(u,OWNER+4)==5,"mark CANCELING before effect"
        assert OWNER in self.allocated and NEW_UCL in self.allocated
        assert self.freedcop==0
        assert ul(u,NEW_COP)==0 and ul(u,NEW_UCL+4)==NEW_COP
        self.freedcop=1
        self.ops.append("freecop")
        u.reg_write(D[0],0xdddd7777)
        u.reg_write(D[1],0xdddd1111)
        u.reg_write(A[0],0xdddd0000)
        u.reg_write(A[1],0xdddd0004)

    def extra(self,u,address,size,user):
        if address==EXEC-210 and self.freedcop:
            assert self.ops.index("freecop")<len(self.ops)
        super().extra(u,address,size,user)

    def exercise(self):
        u=self.u
        base_root=bytes(u.mem_read(ROOT-56,2136))
        old_list=bytes(u.mem_read(OLD_UCL,12))
        old_ins=bytes(u.mem_read(OLD_INS,72))
        old_lof=bytes(u.mem_read(LOF,128))
        old_banks=[bytes(u.mem_read(b,80)) for b in BANKS]
        if self.scenario=="empty":
            assert self.invoke(0)==0
            assert ul(u,SLOT)==0 and not self.allocated and self.freedcop==0
            return 0
        prep=self.invoke(1)
        unprepared=("v14","borrow","owner_alloc","ucl_alloc","old_bad","init_empty")
        held=("init_alias","init_partial","bad_move")
        if self.scenario in unprepared:
            assert prep==0,(self.scenario,prep)
            assert self.invoke(0)==0 and ul(u,SLOT)==0
            assert not self.allocated and self.freedcop==0
            return 0
        if self.scenario in held:
            assert prep==PENDING,(self.scenario,prep)
            assert self.invoke(0)==PENDING and ul(u,OWNER+4)==7
            assert self.allocated=={OWNER,NEW_UCL} and self.freedcop==0
            return PENDING
        assert prep==1,(self.scenario,prep)
        assert ul(u,OWNER+4)==2 and ul(u,SLOT)==OWNER
        if self.scenario in ("request","make","rethink"):
            rc=self.invoke(2)
            assert rc==(PENDING if self.scenario in ("make","rethink") else 1)
            assert ul(u,VP+20)==NEW_UCL
        elif self.scenario=="changed_vp":
            self.setl(VP+20,NEW_UCL)
        elif self.scenario=="changed_view":
            self.setl(GFX+34,0xd2000)
        elif self.scenario=="changed_pair":
            self.setl(ROOT+1804+8,0xb0000)
        elif self.scenario=="changed_ctx":
            self.setl(OWNER+16+48,0xb0000)
        elif self.scenario=="bad_count":
            u.mem_write(NEW_COP+28,pack(">H",5))
        elif self.scenario=="bad_next":
            self.setl(NEW_COP,0xa6000)
        elif self.scenario=="alias_cop":
            self.setl(NEW_UCL+4,OLD_COP)
            self.setl(NEW_UCL+8,OLD_COP)
        elif self.scenario=="bad_ins":
            u.mem_write(NEW_INS+10,pack(">H",0xffff))
        elif self.scenario=="bad_header":
            self.setl(NEW_UCL,0xa6000)
        elif self.scenario=="bad_owner_magic":
            self.setl(OWNER,0xdeadbeef)
        elif self.scenario=="bad_state":
            self.setl(OWNER+4,1)

        calls=len(self.calls)
        rc=self.invoke(0)
        if self.scenario in ("success","again"):
            assert rc==1,(self.scenario,rc)
            assert self.freedcop==1
            assert self.allocated==set() and ul(u,SLOT)==0
            assert self.freed==[NEW_UCL,OWNER],self.freed
            assert self.ops.index("freecop")<self.ops.index("free")
            assert self.calls[calls:]==["forbid","permit"]
            assert bytes(u.mem_read(ROOT-56,2136))==base_root
            assert self.invoke(0)==0,"repeated cancel must be idempotent"
            assert self.invoke(2)==0,"requested after cancellation must refuse"
            assert self.invoke(3)==0,"retirement never granted"
            assert self.freedcop==1 and len(self.freed)==2
        else:
            assert rc==(0 if self.scenario=="bad_owner_magic" else PENDING),(self.scenario,rc)
            assert self.freedcop==0 and not self.freed
            assert self.allocated=={OWNER,NEW_UCL}
            assert ul(u,SLOT)==OWNER
            if self.scenario not in ("request","make","rethink","bad_owner_magic","bad_state"):
                assert ul(u,OWNER+4)==7
            if self.scenario=="race":
                assert self.calls[calls:]==["forbid","permit"]
                assert ul(u,VP+20)!=OLD_UCL
            else:
                assert self.calls[calls:]==[]
            assert self.invoke(0)!=(1),"no retroactive free after refusal"
        assert bytes(u.mem_read(OLD_UCL,12))==old_list
        assert bytes(u.mem_read(OLD_INS,72))==old_ins
        assert bytes(u.mem_read(LOF,128))==old_lof
        assert [bytes(u.mem_read(b,80)) for b in BANKS]==old_banks
        return rc

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",required=True,type=Path)
    code=p.parse_args().binary.read_bytes()
    n=0
    for base in (0x10000,0x18000):
        for front in (0,1):
            for case in CASES:
                m=CancelMachine(code,base,front,case)
                rc=m.exercise()
                n+=1
                print("M19_P7_CANCEL_CASE",hex(base),front,case,rc,flush=True)
    print("M19_P7_CANCEL_PASS",n,len(code),sha256(code).hexdigest(),flush=True)
