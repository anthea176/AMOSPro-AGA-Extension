#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5lm true emitted MC68020 Open-completion CPU, original Close modeled.

Do not confuse private after-Open completion with public Aga Screen Open,
or two CPU placements with real AMOS Compiler/physical DMA.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5lm_open_completion_transaction_emit import emit,ENTRY
from m19_g5_p5ll_unbound_open_rollback_emit import emit as emit_p5ll
from m19_b8_page_manager_emit import R as B8
from test_m19_g5_p5ll_unbound_open_rollback_cpu import loaded as loaded_p5ll
from test_m19_g5_p5lk_close_retire_128_cpu import invoke as close_and_retire
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5ll(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    rd=cb-m.labels["registry_state"]
    cd=cb-m.labels["registry_close_entry"]
    sd=cb-m.labels["guarded_swap_entry"]
    xd=cb-m.labels["guarded_close_entry"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    old,_,_=emit_p5ll(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    assert raw.startswith(old) and labels[ENTRY]==len(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def invoke(m,*,owner=AMOS,callback=None,count=90000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    if callback is None:
        callback=m.bridge_ptr
    m.uc.reg_write(AR[0],callback)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as e:
        raise AssertionError(("P5lm CPU fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.snap_allocs,m.snap_frees)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in before.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5lm ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        # Valid source B7 screen is already opened by original OS/source.
        m,meta=loaded(layout)
        assert meta["slots"]==128
        assert invoke(m)==1
        assert len(m.snap_allocs)==2 and m.island_live
        assert m.island_allocs==1 and m.island_frees==0
        assert m.get(m.real_state)!=0
        assert m.get(m.b8root()+B8["owner"])==AMOS
        assert invoke(m)==0 # duplicate boot cannot acquire another owner
        assert m.island_allocs<=2 and len(m.snap_allocs)==2
        # The normal release must use P5lk, never P5ll.
        assert close_and_retire(m)==1
        assert len(m.snap_frees)==2 and m.island_frees>=1
        count+=9

        # Exact failure point: the FIRST B8 snapshot was allocated,
        # SECOND failed; B8 rolls first back, then original guarded B7
        # closes Screen and P5ll frees the single P5d owner and P5k.
        x,_=loaded(layout)
        x.fail_snap_at=2
        assert invoke(x)==0
        assert x.get(x.real_state)==0
        assert not x.snap_allocs and len(x.snap_frees)==1
        assert not x.island_live
        assert x.island_frees==1 and x.island_allocs==1
        assert x.get(x.frame_base+
                     x.frame_labels["p5k_registration_state"])==0
        assert x.get(x.p5lbroot())==0
        assert x.get(x.b8root()+B8["owner"])==0
        assert invoke(x)==0
        assert len(x.snap_frees)==1 and x.island_frees==1
        count+=11

        # If B7 callback identity is forged, do not allocate or close.
        bad,_=loaded(layout)
        assert invoke(bad,callback=bad.bridge_ptr+2)==0
        assert bad.island_allocs==0 and bad.island_frees==0
        assert not bad.snap_allocs
        assert bad.get(bad.real_state)!=0
        count+=4

        # Wrong owner cannot obtain the shared registered P5d table.
        foreign,_=loaded(layout)
        assert invoke(foreign,owner=AMOS+0x2000)==0
        assert foreign.island_allocs==0
        assert not foreign.snap_allocs
        count+=3

        # First B8 allocation failing must also close/retire cleanly.
        first,_=loaded(layout)
        first.fail_snap_at=1
        assert invoke(first)==0
        assert first.get(first.real_state)==0
        assert not first.snap_allocs and not first.snap_frees
        assert first.island_allocs==first.island_frees==1
        count+=4

    print("G5_P5LM_PRIVATE_OPEN_COMPLETION_TRANSACTION_MC68020_CPU_PASS",
          count,dict(placements=2,objects=128,
          flow="ORIGINAL B7 ALREADY OPEN; P5k BOOT -> B8 TWO PAGES",
          fail="ORIGINAL B7 CLOSE -> P5ll POSTCLOSE ROLLBACK",
          OS_DMA="MODELED",public="UNBOUND",Gates_B_C_D="NOT EXECUTED"),
          flush=True)
    return count

if __name__=="__main__":
    check()
