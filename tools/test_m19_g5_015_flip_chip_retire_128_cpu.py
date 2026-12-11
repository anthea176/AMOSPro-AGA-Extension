#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One-shot private G5 P2b Chip retirement on REAL source P0f/P0j staging.

Actual emitted MC68020 executes in two layouts. Exec/graphics, Chip
type flags and pending DMA are modeled, not hardware. The wrapper is
NOT callable by AMOS user code and accepts only internal stage outputs.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from m19_p0j_swap_barrier_emit import STATE_A5
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET
from m19_g5_015_flip_chip_retire_128_emit import (
    ENTRY as RETIRE,PRE_WAIT,POST_WAIT)
from test_m19_g5_015_flip_p0j_chip_128_cpu import (
    prepare,stage,OUT,GUARD)
from test_m19_g5_015_bob_col_pair_chip_128_cpu import (
    invoke as pair,OUT as PAIR_OUT)
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip_set
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

ZERO=bytes(36)
CANARY=bytes([0xa5])*36
MASK32=0xffffffff


def retire(m,*,owner=AMOS,where=OUT,count=6000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],where)
    saved={r:m.uc.reg_read(r) for r in DR+AR[:7]
           if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[RETIRE],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 P2b checked WaitBlit/FreeMem",str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
    for reg,val in saved.items():
        assert m.uc.reg_read(reg)==val,("G5 Flip retire ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    assert bytes(m.uc.mem_read(OUT-16,16))==GUARD
    assert bytes(m.uc.mem_read(OUT+36,16))==GUARD
    return m.d(3)


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1
        for ident,bank in ((65,10),(128,11)):
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                ident=ident,image=1,x=27,y=41)==1
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY
        assert m.invoke_guard("swap")==1 and m.status()==0
        originals=dict(m.chip_live)
        bank_bytes={bank:bytes(m.bank_payload(bank)) for bank in (10,11)}
        checks+=8
        for mode in (1,2,3):
            assert flip_set(m,FLIP_SET,65,mode)==1
            assert pair(m,65,128)[0]==1
            assert stage(m,65,PAIR_OUT+24)[0]==1
            original_receipt=bytes(m.uc.mem_read(OUT,36))
            pixel=m.get(OUT)
            extent=m.get(OUT+32)
            assert m.chip_live[pixel]==extent
            assert bytes(m.uc.mem_read(OUT,36))==original_receipt
            checks+=3

            # Preflight rejection: foreign A5 must neither WaitBlit nor
            # free the new Chip allocation.
            waits,frees=m.waits,m.chip_frees
            assert retire(m,owner=AMOS+0x2000)==0
            assert (m.waits,m.chip_frees)==(waits,frees)
            assert bytes(m.uc.mem_read(OUT,36))==original_receipt
            checks+=3

            # Corrupt P0j block pointer: cannot free guessed bank-owned
            # or unrelated Chip pointers. Repair only the private scratch.
            block=m.get(OUT+28)
            m.put(OUT+28,block+2)
            assert retire(m)==0
            m.put(OUT+28,block)
            assert bytes(m.uc.mem_read(OUT,36))==original_receipt
            checks+=2

            # A new frame can be READY or DIRTY with DMA outstanding.
            # Only the graphics.library WaitBlit call clears pending DMA;
            # the modeled FreeMem assert rejects premature freeing.
            if mode==2:
                m.bad_type="first"
                try:
                    assert retire(m)==0
                    assert m.chip_live[pixel]==extent
                finally:
                    m.bad_type=None
                checks+=2

            if mode==3:
                state=m.get(AMOS+STATE_A5)
                gfx=m.get(state+8)
                m.put(state+8,0)
                try:
                    assert retire(m)==0
                    assert m.chip_live[pixel]==extent
                finally:
                    m.put(state+8,gfx)
                checks+=2

            status=m.entry+m.labels["frame_guard_state"]  # Original B7 B5 latch, not P5lb
            prev=m.get(status)
            m.put(status,READY if mode==1 else DIRTY)
            m.pending_dma=True
            before_waits,before_frees=m.waits,m.chip_frees
            assert retire(m)==1
            assert m.waits==before_waits+1
            assert m.chip_frees==before_frees+1
            assert not m.pending_dma
            assert pixel not in m.chip_live and m.chip_live==originals
            assert bytes(m.uc.mem_read(OUT,36))==ZERO
            assert retire(m)==0
            assert m.chip_frees==before_frees+1
            m.put(status,prev)
            checks+=8
        assert all(bytes(m.bank_payload(bank))==raw
                   for bank,raw in bank_bytes.items())
        checks+=2

    print("G5_015_FLIP_P2B_SOURCE_CHIP_WAITBLIT_FREEMEM_MC68020_CPU_PASS",checks,
          dict(layouts=2,source="P0f/P0j genuine Chip 36B",
               mode=(1,2,3),source_owner="P5lb/B8 epoch",
               pending_dma="WaitBlit BEFORE FreeMem",
               b5_status="READY and DIRTY cleanup allowed",
               refuse="foreign A5, corrupt descriptor, Chip type, missing gfx",
               double_free="private descriptor fully zeroed",
               original_b7_chip="UNCHANGED",
               variant_cache="NONE",public="PENDING",
               Gates_B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks


if __name__=="__main__":
    check()
