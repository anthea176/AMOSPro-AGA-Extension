#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-a: execute source-built checked unbind in Unicorn MC68020.

This is a private P5k-only teardown precondition, not B8/DMA quiescence.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5l_checked_unbind_emit import emit
from test_m19_g5_p5k_public_compat_128_cpu import ready
from test_m5_generic import DR,AR,AMOS,STACK,STOP


def prepare(layout):
    m=ready(layout)
    raw,lab,report=emit(m.bank_delta,m.guard_delta)
    assert raw.startswith(m.p5k_native)
    assert len(raw)==report["native_bytes"]
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=lab
    return m,lab,report


def invoke(m,owner=AMOS):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels["p5l_checked_unbind_entry"],
                       STOP,count=4000000)
    except Exception as error:
        raise AssertionError(("P5l source CPU fault",str(error),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from error
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in before.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5l AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,lab,_=prepare(layout)
        assert invoke(m)==0  # P5k is not booted.
        assert m.public_compat("p5k_boot_entry")==1
        root=m.frame_base+lab["p5k_registration_state"]
        guard=m.get(root+12)
        callback=m.get(root+4)
        assert guard==m.entry+m.labels["frame_guard_state"]
        assert callback==m.bridge_ptr
        assert invoke(m)==0  # P5d allocation still live.
        assert invoke(m,owner=AMOS+0x2000)==0
        assert m.island_live and m.island_frees==0
        checks+=5

        # Object state can only be released by the original owner.
        assert m.private("object_close_entry")==1
        assert not m.island_live and m.island_frees==1
        assert invoke(m,owner=AMOS+0x2000)==0
        assert m.get(root)==AMOS
        checks+=4

        for address in (guard,guard+23,callback-4,callback+3):
            m.refuse_type_at=address
            assert invoke(m)==0,("mapped-span refusal",layout,address)
            assert m.get(root)==AMOS
            m.refuse_type_at=None
            checks+=2

        for status in (1,2):
            m.put(guard,status)
            assert invoke(m)==0,("B5 must be idle",status)
            assert m.get(root)==AMOS
            m.put(guard,0)
            checks+=2

        assert invoke(m)==1
        assert all(m.get(root+off)==0 for off in (0,4,8,12))
        assert invoke(m)==0  # Idempotence: no owner to release twice.
        assert m.island_frees==1
        checks+=3

        # Direct stale-pointer mutation after P5d close must never succeed.
        m,lab,_=prepare(layout)
        assert m.public_compat("p5k_boot_entry")==1
        assert m.private("object_close_entry")==1
        root=m.frame_base+lab["p5k_registration_state"]
        saved=m.get(root+12)
        m.put(root+12,0xffffffff)
        assert invoke(m)==0
        assert m.get(root)==AMOS
        m.put(root+12,saved)
        assert invoke(m)==1
        checks+=4

    print("G5_P5L_CHECKED_UNBIND_PRIVATE_MC68020_CPU_PASS",checks,dict(
        placements=2,callback_mapped=True,B5_idle=True,
        P5d_owner_retired=True,public="NOT REBOUND",
        B8_quiescence="NOT QUALIFIED",B_C_D="NOT EXECUTED"),flush=True)
    return checks


if __name__=="__main__":
    check()
