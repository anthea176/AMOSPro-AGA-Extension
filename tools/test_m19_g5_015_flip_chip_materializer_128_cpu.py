#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 P2b Flip Chip source materializer: modeled Exec ownership/rollback.

Runs exact same 68020 P2b native image+mask source in two placements.
Models AllocMem(MEMF_CHIP), TypeOfMem endpoints and FreeMem. Each successful
allocation is transferred to the caller, which explicitly frees it.
Injected allocation/Chip-type failures must leave no live blocks.
No B7/WaitBlit/actual DMA, AMOS Runtime B, Compiler C or hardware D.
"""
from __future__ import annotations
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import (
    UC_M68K_REG_PC,UC_M68K_REG_SR,UC_M68K_REG_A0,UC_M68K_REG_A1,
    UC_M68K_REG_A6,UC_M68K_REG_A7,UC_M68K_REG_D0,UC_M68K_REG_D1,
    UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,
    UC_M68K_REG_D6,UC_M68K_REG_D7)
from test_ap20_v2_island_dispatch import cpu
from m19_g5_015_flip_pixels_128_emit import emit,ENTRY,CHIP_ENTRY
from test_m19_g5_015_flip_pixels_128_cpu import image,mirror

EXEC=0x901000
ALLOC=EXEC-198
FREE=EXEC-210
TYPE=EXEC-534
SOURCE=0x510000
CHIP_BASE=0x741000
SP=0xA08000
STOP=0xA00100
GUARD=bytes.fromhex("AACCDD11")*4
SAVED=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D4,
       UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_A0,UC_M68K_REG_A6)

def machine(native,at):
    u=cpu()
    u.mem_write(at,native)
    for service in (ALLOC,FREE,TYPE):
        u.mem_write(service,bytes.fromhex("4e75")) # RTS
    owner=dict(live={},next=CHIP_BASE,alloc=0,free=0,
               deny_alloc=False,deny_type=False,types=0)
    def service(uc,address,size,user):
        if address==ALLOC:
            extent=u.reg_read(UC_M68K_REG_D0)
            assert u.reg_read(UC_M68K_REG_D1)==2 # MEMF_CHIP
            assert 0<extent<=32768
            owner["alloc"]+=1
            if owner["deny_alloc"]:
                u.reg_write(UC_M68K_REG_D0,0)
                return
            ptr=owner["next"]
            owner["next"]+=(extent+15)&~15
            assert owner["next"]<0x780000
            u.mem_write(ptr,bytes(extent))
            owner["live"][ptr]=extent
            u.reg_write(UC_M68K_REG_D0,ptr)
        elif address==TYPE:
            p=u.reg_read(UC_M68K_REG_A1)
            owner["types"]+=1
            good=any(ptr<=p<ptr+size for ptr,size in owner["live"].items())
            u.reg_write(UC_M68K_REG_D0,
                        0 if owner["deny_type"] else (2 if good else 0))
        elif address==FREE:
            ptr=u.reg_read(UC_M68K_REG_A1)
            extent=u.reg_read(UC_M68K_REG_D0)
            assert owner["live"].pop(ptr)==extent
            owner["free"]+=1
        else:
            raise AssertionError("Unexpected OS call")
    u.hook_add(UC_HOOK_CODE,service,begin=EXEC-540,end=EXEC)
    return u,owner

def execute(u,entry,raw,w,h,planes,mode,cap,*,alloc_fail=False,type_fail=False,
            owner=None):
    assert owner is not None and not owner["live"]
    owner["deny_alloc"]=alloc_fail
    owner["deny_type"]=type_fail
    owner["types"]=0
    u.mem_write(SOURCE-16,GUARD)
    u.mem_write(SOURCE,raw)
    u.mem_write(SOURCE+len(raw),GUARD)
    for reg,value in ((UC_M68K_REG_A0,SOURCE),(UC_M68K_REG_A1,0x600000),
                      (UC_M68K_REG_A6,EXEC),(UC_M68K_REG_D0,w),
                      (UC_M68K_REG_D1,h),(UC_M68K_REG_D4,planes),
                      (UC_M68K_REG_D5,mode),(UC_M68K_REG_D6,cap),
                      (UC_M68K_REG_D7,0)):
        u.reg_write(reg,value)
    saved={reg:u.reg_read(reg) for reg in SAVED}
    u.reg_write(UC_M68K_REG_SR,0x2000)
    u.reg_write(UC_M68K_REG_A7,SP)
    u.mem_write(SP,pack(">I",STOP))
    try:
        u.emu_start(entry,STOP,count=15000000)
    except Exception as exc:
        raise AssertionError(("G5 P2b Chip CPU fault",w,h,planes,mode,
              str(exc),hex(u.reg_read(UC_M68K_REG_PC)))) from exc
    assert u.reg_read(UC_M68K_REG_PC)==STOP
    assert u.reg_read(UC_M68K_REG_A7)==SP+4
    for reg,val in saved.items():
        assert u.reg_read(reg)==val,("G5 P2b Chip ABI",reg)
    assert u.reg_read(UC_M68K_REG_D2)==0
    assert bytes(u.mem_read(SOURCE-16,16))==GUARD
    assert bytes(u.mem_read(SOURCE,len(raw)))==raw
    assert bytes(u.mem_read(SOURCE+len(raw),16))==GUARD
    return (u.reg_read(UC_M68K_REG_D3),
            u.reg_read(UC_M68K_REG_A1),u.reg_read(UC_M68K_REG_D7))

def release(u,owner,ptr,size):
    assert owner["live"]=={ptr:size}
    u.reg_write(UC_M68K_REG_D0,size)
    u.reg_write(UC_M68K_REG_A1,ptr)
    u.reg_write(UC_M68K_REG_A7,SP)
    u.mem_write(SP,pack(">I",STOP))
    u.emu_start(FREE,STOP,count=25)
    assert owner["live"]=={} and u.reg_read(UC_M68K_REG_A7)==SP+4

def check():
    native,labels,meta=emit(b"",{},source_prefix=b"",with_dispatcher=False)
    assert meta["chip_entry"]==labels[CHIP_ENTRY]
    checks=1
    for codebase in (0x100000,0x300000):
        u,owner=machine(native,codebase)
        entry=codebase+labels[CHIP_ENTRY]
        for w,h,depth,mask,mode in ((19,7,3,True,1),
                                    (19,7,3,True,2),
                                    (19,7,3,True,3),
                                    (16,5,8,True,3),
                                    (65,4,4,False,1)):
            data,stride,planes=image(w,h,depth,mask)
            before=owner["alloc"]
            status,ptr,extent=execute(u,entry,data,w,h,planes,mode,
                                      len(data),owner=owner)
            assert status==1 and extent==len(data)
            assert ptr in owner["live"] and owner["live"][ptr]==extent
            assert owner["alloc"]==before+1 and owner["types"]==2
            assert bytes(u.mem_read(ptr,extent))==mirror(
                   data,w,h,stride,planes,mode)
            release(u,owner,ptr,extent)
            checks+=5
        raw,stride,planes=image(19,7,3,True)
        start=owner["alloc"]
        for opts in (dict(alloc_fail=True),
                     dict(type_fail=True)):
            status,ptr,extent=execute(u,entry,raw,19,7,planes,3,
                                     len(raw),owner=owner,**opts)
            assert (status,ptr,extent)==(0,0,0)
            assert not owner["live"]
            assert owner["alloc"]==start+1
            start=owner["alloc"]
            checks+=3
        status,ptr,extent=execute(u,entry,raw,19,7,planes,3,
                                 len(raw)-1,owner=owner)
        assert (status,ptr,extent)==(0,0,0)
        assert owner["alloc"]==start and not owner["live"]
        checks+=2
    print("G5_015_FLIP_P2B_CHIP_SOURCE_ROLLBACK_MC68020_CPU_PASS",checks,dict(
          layouts=2,planes_up_to_9=True,alpha_mask_mirrored=True,
          chip_alloc_memf_chip=True,chip_typeofmem_endpoints=True,
          allocation_failure_rollback=True,chip_type_failure_free=True,
          caller_explicit_FreeMem=True,source_os_mock=True,
          B7_SafePort_DMA="NOT EXECUTED",public="PENDING",
          real_Runtime_B_Compiler_C_Hardware_D="NOT EXECUTED"),
          flush=True)
    return checks
if __name__=="__main__":
    check()
