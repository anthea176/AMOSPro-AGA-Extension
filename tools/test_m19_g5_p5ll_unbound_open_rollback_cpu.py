#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5ll postclose failed-Open recovery actual MC68020, mocked AmigaOS.

Screen Close is invoked separately through ORIGINAL B7 source, NOT by
P5ll. Cases: B8 second allocation failure, Screen live, foreign owner,
half-bound B8, wrong P5d owner and retry. Both placements are CPU-only,
not real Runtime/Compiler or DMA proof.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5ll_unbound_open_rollback_emit import emit,ENTRY
from m19_g5_p5lk_close_retire_128_emit import emit as emit_p5lk
from m19_b8_page_manager_emit import R as B8
from test_m19_g5_p5lk_close_retire_128_cpu import loaded as loaded_p5lk
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5lk(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    rd=cb-m.labels["registry_state"]
    cd=cb-m.labels["registry_close_entry"]
    sd=cb-m.labels["guarded_swap_entry"]
    xd=cb-m.labels["guarded_close_entry"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    old,_,_=emit_p5lk(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    assert raw.startswith(old) and labels[ENTRY]==len(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def invoke(m,*,owner=AMOS,count=80000000):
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
        raise AssertionError(("P5ll native fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.snap_allocs,m.snap_frees)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5ll ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["objects"]==128
        assert invoke(m)==0
        assert m.public_compat("p5k_boot_entry")==1
        assert m.island_live
        assert invoke(m)==0 and m.island_live # Screen still open.
        assert invoke(m,owner=AMOS+0x2000)==0
        count+=4

        # A failed SECOND B8 snapshot allocation is atomic at B8,
        # but leaves the successfully registered P5d/P5k owner alive.
        m.fail_snap_at=2
        assert m.page("bind")==0
        assert not m.snap_allocs and len(m.snap_frees)==1
        assert m.get(m.p5lbroot())==0
        assert m.get(m.b8root()+B8["owner"])==0
        assert m.island_live
        assert invoke(m)==0 # Must not free before actual Screen Close.
        assert m.island_frees==0
        count+=7

        # Original B7 guarded Close, OS completion modeled.
        assert m.invoke_guard("close")==1
        assert m.get(m.real_state)==0
        assert invoke(m,owner=AMOS+0x2000)==0
        assert m.island_live
        assert invoke(m)==1
        assert not m.island_live and m.island_frees==1
        assert m.get(m.frame_base+
                     m.frame_labels["p5k_registration_state"])==0
        assert invoke(m)==0 and m.island_frees==1
        assert len(m.snap_frees)==1
        count+=9

        # Guard DIRTY after a nominal Close must refuse BEFORE P5d Free,
        # otherwise checked P5l unbind would leave a half-retired owner.
        z,_=loaded(layout)
        assert z.public_compat("p5k_boot_entry")==1
        z.fail_snap_at=2
        assert z.page("bind")==0 and not z.snap_allocs
        assert z.invoke_guard("close")==1
        guard=z.entry+z.labels["frame_guard_state"]
        z.put(guard,1)
        assert invoke(z)==0 and z.island_live and z.island_frees==0
        z.put(guard,0)
        assert invoke(z)==1 and not z.island_live and z.island_frees==1
        count+=7

        # A successful B8 binding has to use P5lk, never P5ll.
        x,_=loaded(layout)
        assert x.public_compat("p5k_boot_entry")==1
        assert x.page("bind")==1
        assert x.invoke_guard("close")==1
        assert invoke(x)==0
        assert x.island_live and len(x.snap_allocs)==2
        count+=5

        # A fully empty B8 pool alone is not sufficient while Screen* is
        # still present, even when the owner matches.
        y,_=loaded(layout)
        assert y.public_compat("p5k_boot_entry")==1
        assert invoke(y)==0
        assert y.island_live and y.get(y.real_state)!=0
        count+=3

    print("G5_P5LL_PRIVATE_UNBOUND_OPEN_ROLLBACK_POSTCLOSE_MC68020_CPU_PASS",
          count,dict(placements=2,objects=128,
          scenario="B8 SECOND ALLOC FAILURE AFTER P5k SUCCESS",
          guard="ACTUAL B7 SCREEN CLOSE PRECONDITION",
          frees="P5d ONCE, P5k UNBIND, B8 ALREADY EMPTY",
          OS_DMA="MODELED",public="UNBOUND",Gates_B_C_D="NOT EXECUTED"),
          flush=True)
    return count

if __name__=="__main__":
    check()
