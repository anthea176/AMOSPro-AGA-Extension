#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15 P5d/P0f live 128 getters: real source MC68020 CPU, modeled OS.

Actual signed X/Y and image-ID reads for 1/64/65/127/128; inactive,
ID0/129, foreign owner, stale source-bank stamp; getters during READY.
Two CPU placement layouts; all register/stack/AMOS arguments preserved.
This is NOT a real Runtime/Compiler/physical DMA qualification.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_bob_getters_128_emit import (
    emit, FIELDS, INVALID, OUTPUT, COUNT,
)
from test_m19_g5_p5k_public_compat_128_cpu import ready
from test_m5_generic import DR, AR, AMOS, STACK, STOP

ARG=0x5E000
POSITIVE=((1,10,5,7),(64,11,9,11),(65,10,17,13),
          (127,11,26,19),(128,10,-3,29))


def invoke(m, label: str, ident: int, *, owner=AMOS, count=15000000):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x170000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x45000+i*256)
    m.uc.reg_write(AR[3],ARG)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[3],ident & 0xFFFFFFFF)
    before={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[label],STOP,count=count)
    except Exception as error:
        raise AssertionError(("0.15 128 Bob getter native MC68020 fault",
            label,ident,str(error),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-16:])) from error
    assert m.uc.reg_read(UC_M68K_REG_PC) == STOP, (label,ident,"no RTS")
    assert m.a(7)==STACK+4, (label,ident,"SP imbalance",hex(m.a(7)))
    for reg,value in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==value, (
            label,ident,"AMOS register changed",reg,hex(value),
            hex(m.uc.reg_read(reg)))
    assert m.d(2)==0, (label,ident,"D2 must be zero")
    return m.d(3)


def check() -> int:
    checks=0
    for layout in ("interpreted","compiled"):
        m=ready(layout)
        # Native fixture is source P5k without AP20 dispatcher; add ONLY
        # the source-proven 34-byte dispatcher to the emitter's input.
        # Strip the dispatcher for emulated source-native execution.
        prefix=m.p5k_native
        extended, labels, meta=emit(
            DISPATCH_V2+prefix, m.frame_labels, source_prefix=prefix,
            require_p5ah_marker=False)
        assert extended.startswith(DISPATCH_V2+prefix)
        assert len(extended)>len(DISPATCH_V2)+len(prefix)
        assert meta["limit"]==COUNT==128 and meta["invalid"]==INVALID
        assert tuple(meta["entries"]) == tuple(name for name,_,_ in FIELDS)
        assert sha256(extended).hexdigest()==meta["sha256"]
        for name,label,_ in FIELDS:
            assert labels[label]-len(DISPATCH_V2)==meta["entries"][name]
        tail=extended[len(DISPATCH_V2)+len(prefix):]
        cs=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020)
        instructions=list(cs.disasm(tail,0x20000+len(prefix)))
        assert instructions and sum(i.size for i in instructions)==len(tail)
        assert all(not insn.mnemonic.startswith("dc.") for insn in instructions)
        # Identical private P5k/P0f code and registration root.
        m.uc.mem_write(m.frame_base,relocate(
            extended[len(DISPATCH_V2):],m.frame_base,{},m.uc))
        m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(extended))
        m.frame_labels.update(
            {label:labels[label]-len(DISPATCH_V2) for _,label,_ in FIELDS})
        assert m.public_compat("p5k_boot_entry")==1
        assert m.island_live and m.island_allocs==1
        assert invoke(m,FIELDS[0][1],128) == (INVALID & 0xffffffff)
        checks+=10

        for ident,bank,x,y in POSITIVE:
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                                   ident=ident,image=1,x=x,y=y)==1
            for name,label,off in FIELDS:
                expected={8:x,12:y,4:1}[off]
                assert invoke(m,label,ident)==(expected & 0xffffffff), (
                    layout,ident,name)
                checks+=1
        # Read-only: do not invalidate or change 128 records/stamps.
        before=m.records(),m.stamps(),m.read_back()
        for bad in (0,66,129,65535,0xffffffff):
            for _,label,_ in FIELDS:
                assert invoke(m,label,bad)==(INVALID & 0xffffffff), (
                    layout,bad,label)
                checks+=1
        for _,label,_ in FIELDS:
            assert invoke(m,label,128,owner=AMOS+0x2000)==(
                INVALID&0xffffffff)
            checks+=1
        assert (m.records(),m.stamps(),m.read_back())==before
        checks+=2

        # A committed frame may be READY; getters are READ-ONLY, unlike
        # P5k mutation. They must work without changing the B5 latch.
        assert m.public_compat("p5k_bob_draw_entry",count=60000000)==1
        assert m.status()==2
        for _,label,off in FIELDS:
            assert invoke(m,label,128)==({8:-3,12:29,4:1}[off]&0xffffffff)
            assert m.status()==2
            checks+=2
        assert m.invoke_guard("swap")==1 and m.status()==0
        checks+=2

        # P0f stamp-table source tampering must invalidate the result.
        # Do not fake result via an independent Python object table.
        stamp=m.frame_base+m.frame_labels["identity_stamp_table"]
        at=stamp+(128-1)*16
        old=m.get(at)
        m.put(at,old^0x100)
        for _,label,_ in FIELDS:
            assert invoke(m,label,128)==(INVALID&0xffffffff)
            checks+=1
        m.put(at,old)
        assert invoke(m,FIELDS[0][1],128)==(0xfffffffd)
        checks+=1
    print("G5_015_BOB_XYI_128_ACTUAL_NATIVE_MC68020_CPU_PASS",checks,
          dict(layouts=2,roles=tuple(name for name,_,_ in FIELDS),
               count=COUNT, invalid=INVALID, source_only=True,
               stage="one existing owner; no public .Lib",
               gates="MODELED MC68020/AMOS/Exec/B7 only, not Runtime B/Compiler C/DMA"),
          flush=True)
    return checks


if __name__=="__main__":
    check()
