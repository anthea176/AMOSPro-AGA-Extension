#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5lk original B7 Close -> private B8/P5d/P5k retirement MC68020 tests.

OS graphics, Screen Close and DMA are modeled. Two simulated load positions
are NOT AMOS Runtime B, Compiler C or a physical Amiga Gate D.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5lk_close_retire_128_emit import emit,ENTRY
from m19_g5_p5lj_p2d_update_swap_128_emit import emit as emit_p5lj
from m19_b8_page_manager_emit import R as B8
from test_m19_g5_p5lj_p2d_update_swap_128_cpu import loaded as loaded_p5lj
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5lj(layout)
    callback=m.labels["p5i_b7_callback_entry"]
    rd=callback-m.labels["registry_state"]
    cd=callback-m.labels["registry_close_entry"]
    sd=callback-m.labels["guarded_swap_entry"]
    close_delta=callback-m.labels["guarded_close_entry"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,rd,cd,sd,close_delta)
    old,_,_=emit_p5lj(m.bank_delta,m.guard_delta,rd,cd,sd)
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
        raise AssertionError(("P5lk MC68020 fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.snap_allocs,m.snap_frees)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5lk ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128
        # Closing before boot or B8 bind may not release any resources.
        assert invoke(m)==0 and m.get(m.real_state)!=0
        assert m.public_compat("p5k_boot_entry")==1
        assert invoke(m)==0 and m.island_live
        assert m.page("bind")==1
        assert len(m.snap_allocs)==2
        count+=5

        # No foreign owner, no stale epoch, no changed B7 prologue.
        root=m.p5lbroot()
        epoch=m.get(root+4)
        assert invoke(m,owner=AMOS+0x2000)==0
        assert m.get(m.real_state)!=0 and len(m.snap_allocs)==2
        m.put(root+4,epoch+1)
        assert invoke(m)==0
        m.put(root+4,epoch)
        assert m.get(m.real_state)!=0 and m.island_live
        count+=5

        # Real original B7 Screen Close in source, modeled OS confirms
        # Screen* NULL; only then P5lb frees both snapshots + P5d owner.
        assert invoke(m)==1,("P5lk valid close refused",layout,m.calls[-12:])
        assert m.get(m.real_state)==0
        assert not m.snap_allocs and len(m.snap_frees)==2
        assert m.island_frees==1 and not m.island_live
        assert m.get(m.p5lbroot())==0
        assert m.get(m.frame_base+
                     m.frame_labels["p5k_registration_state"])==0
        assert invoke(m)==0
        assert len(m.snap_frees)==2 and m.island_frees==1
        count+=8

        # Even with a ready frame or a potentially dirty B7 frame,
        # Close needs the actual B7 primitive, not a forced frame reset.
        for status in (1,2):
            x,_=loaded(layout)
            assert x.public_compat("p5k_boot_entry")==1
            assert x.page("bind")==1
            assert x.run_select(10)==1
            assert x.public_compat(
                "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
            assert x.public_compat("p5k_bob_draw_entry")==1
            assert x.status()==2
            # Keep the original frame ownership metadata intact. DIRTY
            # models a subsequent partial paint failure, not a fake guard.
            if status==1:
                x.put(x.entry+x.labels["frame_guard_state"],1)
            assert invoke(x)==1
            assert x.get(x.real_state)==0
            assert len(x.snap_frees)==2 and x.island_frees==1
            count+=5

    print("G5_P5LK_PRIVATE_128_GUARDED_CLOSE_POSTCLOSE_B8_RETIRE_MC68020_CPU_PASS",
          count,dict(placements=2,objects=128,snapshots=2,
          native="original B7 Close -> P5lb checked postclose B8/P5d/P5k",
          refusals="unregistered/foreign/stale epoch/repeated",
          OS_DMA="MODELED",public="UNBOUND",Gates_B_C_D="NOT EXECUTED"),
          flush=True)
    return count

if __name__=="__main__":
    check()
