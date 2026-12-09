#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5q original B7 guarded Close + B8/P5d/P5k retirement, CPU OS model.

Two placements are models, NOT interpreted/Runtime AMOS Gate B, actual
Compiler Gate C, hardware DMA or Amiga Gate D. No installed public Close.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5q_close_guard_128_emit import emit,ENTRY
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import emit as emit_p5lo,BUSY
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import loaded as loaded_p5lo,arm
from test_m19_g5_p5lm_open_completion_transaction_cpu import invoke as complete_open
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5lo(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    rd=cb-m.labels["registry_state"]
    cd=cb-m.labels["registry_close_entry"]
    sd=cb-m.labels["guarded_swap_entry"]
    xd=cb-m.labels["guarded_close_entry"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    original,_,_=emit_p5lo(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    assert raw.startswith(original) and labels[ENTRY]==len(original)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def invoke(m,*,owner=AMOS,count=90000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    prev={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as e:
        raise AssertionError(("P5q MC68020 native fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.snap_allocs,m.snap_frees)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5q AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def freed(m,*,snapshots=2):
    assert m.get(m.real_state)==0
    assert not m.snap_allocs and len(m.snap_frees)==snapshots
    assert m.island_frees==1 and not m.island_live
    assert m.get(m.p5lbroot())==0
    assert m.get(m.frame_base+
                 m.frame_labels["p5k_registration_state"])==0
    assert invoke(m)==0 # second Close must be a no-op, no double free
    assert len(m.snap_frees)==snapshots and m.island_frees==1

def unchanged(m,guard=None,status=None):
    assert m.get(m.real_state)!=0
    assert len(m.snap_allocs)==2 and len(m.snap_frees)==0
    assert m.island_live and m.island_frees==0
    if guard is not None:
        assert m.get(guard+B5["status"])==status

def clear_guard(m,g):
    for off in range(0,24,4):
        m.put(g+off,0)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        # P5q must NEVER close before P5k Open completion owns B8.
        empty,_=loaded(layout)
        assert invoke(empty)==0 and empty.get(empty.real_state)!=0
        assert empty.island_frees==0 and not empty.snap_frees
        count+=3

        # Exact completed Open: single P5d owner and two B8 pages.
        busy,meta=loaded(layout)
        assert meta["slots"]==128
        assert complete_open(busy)==1
        g=arm(busy,BUSY)
        assert invoke(busy)==0
        unchanged(busy,g,BUSY)
        assert invoke(busy,owner=AMOS+0x2000)==0
        unchanged(busy,g,BUSY)
        clear_guard(busy,g)
        assert invoke(busy)==1
        freed(busy)
        count+=10

        # Unknown B5 status is not a valid Close, even if all fields match.
        unknown,_=loaded(layout)
        assert complete_open(unknown)==1
        g=arm(unknown,4)
        assert invoke(unknown)==0
        unchanged(unknown,g,4)
        clear_guard(unknown,g)
        assert invoke(unknown)==1
        freed(unknown)
        count+=8

        # B5 IDLE with stale owner metadata cannot be freed/closed.
        stale_idle,_=loaded(layout)
        assert complete_open(stale_idle)==1
        g=arm(stale_idle,0)
        assert invoke(stale_idle)==0
        unchanged(stale_idle,g,0)
        clear_guard(stale_idle,g)
        assert invoke(stale_idle)==1
        freed(stale_idle)
        count+=8

        # Original B7 Close IS allowed with authenticated DIRTY/READY.
        for value in (DIRTY,READY):
            valid,_=loaded(layout)
            assert complete_open(valid)==1
            g=arm(valid,value)
            assert invoke(valid)==1
            assert all(valid.get(g+i)==0 for i in range(0,24,4))
            freed(valid)
            count+=8

        # Mismatched B5 context: wrong physical front must not close.
        for field in ("owner","front","screen","db"):
            stale,_=loaded(layout)
            assert complete_open(stale)==1
            g=arm(stale,READY)
            original=stale.get(g+B5[field])
            stale.put(g+B5[field],original ^ 1)
            assert invoke(stale)==0
            unchanged(stale,g,READY)
            stale.put(g+B5[field],original)
            assert invoke(stale)==1
            freed(stale)
            count+=6

        # P5k registered guard pointer can never be trusted blindly.
        forged,_=loaded(layout)
        assert complete_open(forged)==1
        reg=forged.frame_base+forged.frame_labels["p5k_registration_state"]
        g=arm(forged,DIRTY)
        ptr=forged.get(reg+P5K["guard_ptr"])
        forged.put(reg+P5K["guard_ptr"],ptr+4)
        assert invoke(forged)==0
        unchanged(forged,g,DIRTY)
        forged.put(reg+P5K["guard_ptr"],ptr)
        assert invoke(forged)==1
        freed(forged)
        count+=6

        # Original P5lb epoch check still controls actual two-page retire.
        stale_epoch,_=loaded(layout)
        assert complete_open(stale_epoch)==1
        root=stale_epoch.p5lbroot()
        old=stale_epoch.get(root+4)
        stale_epoch.put(root+4,old+1)
        assert invoke(stale_epoch)==0
        unchanged(stale_epoch)
        stale_epoch.put(root+4,old)
        assert invoke(stale_epoch)==1
        freed(stale_epoch)
        count+=6

    print("G5_P5Q_PRIVATE_128_GUARDED_CLOSE_MC68020_CPU_PASS",count,dict(
        two_placements=True,slots=128,snapshots=2,
        permitted=["IDLE cleared","DIRTY matched","READY matched"],
        refused=["BUSY","unknown","stale guard","foreign owner",
                 "forged guard ptr","stale epoch","repeated Close"],
        cleanup="ORIGINAL B7 guarded Close then P5lb two-page/P5d/P5k",
        public="UNBOUND",OS_DMA="MODELED",Gates_B_C_D="NOT EXECUTED"),
        flush=True)
    return count

if __name__=="__main__":
    check()
