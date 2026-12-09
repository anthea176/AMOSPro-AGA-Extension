#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private Priority mode 0..3 ownership, B8 epoch and reset-on-new-screen.

Actual source-linked MC68020. Exec/AMOS/B7 CPU models, no real Gates B/C/D.
"""
from __future__ import annotations
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_priority_mode_128_emit import emit,SET,READ,ROOT,R
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from m19_b8_page_manager_emit import R as B8
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    code,all_labels,meta=emit(
        raw,labels,source_prefix=raw,with_dispatcher=False)
    assert code.startswith(raw) and meta["capacity"]==128
    m.uc.mem_write(m.frame_base,relocate(code,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(code))
    m.frame_labels.update(all_labels)
    return m,meta

def invoke(m,name,value=0,*,owner=AMOS,count=8000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[3],value&0xffffffff)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[name],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Priority epoch mode",name,value,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",name,reg)
    assert m.d(2)==0
    return m.d(3)

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        root=m.frame_base+m.frame_labels[ROOT]
        assert invoke(m,SET,1)==0 and invoke(m,READ)==0xffffffff
        assert m.public_compat("p5k_boot_entry")==1
        assert invoke(m,SET,1)==0 and invoke(m,READ)==0xffffffff
        assert m.page("bind")==1
        epoch=m.get(m.b8root()+B8["epoch"])
        assert epoch!=0 and m.get(m.p5lbroot()+4)==epoch
        assert invoke(m,READ)==0
        checks+=5

        for mode in range(4):
            assert invoke(m,SET,mode)==1
            assert invoke(m,READ)==mode
            assert m.get(root+R["owner"])==AMOS
            assert m.get(root+R["epoch"])==epoch
            assert m.get(root+R["mode"])==mode
            checks+=5
        snapshot=bytes(m.uc.mem_read(root,12))
        for mode in (-1,4,0x7fffffff):
            assert invoke(m,SET,mode)==0
            assert bytes(m.uc.mem_read(root,12))==snapshot
            checks+=2
        assert invoke(m,SET,1,owner=AMOS+0x2000)==0
        assert invoke(m,READ,owner=AMOS+0x2000)==0xffffffff
        assert bytes(m.uc.mem_read(root,12))==snapshot
        checks+=3

        guard=m.entry+m.labels["frame_guard_state"]
        for status in (READY,DIRTY):
            m.put(guard,status)
            assert invoke(m,SET,1)==0
            assert invoke(m,READ)==0xffffffff
            assert bytes(m.uc.mem_read(root,12))==snapshot
            m.put(guard,0)
            checks+=3

        # A previous screen's owner/epoch cannot restore a stale mode.
        m.put(root+R["epoch"],epoch+1)
        assert invoke(m,READ)==0
        assert invoke(m,SET,2)==1 and invoke(m,READ)==2
        assert m.get(root+R["epoch"])==epoch
        checks+=4

        m.put(m.b8root()+B8["epoch"],epoch+1)
        assert invoke(m,SET,1)==0
        assert invoke(m,READ)==0xffffffff
        assert m.get(root+R["mode"])==2
        m.put(m.b8root()+B8["epoch"],epoch)
        checks+=3

        m.put(root+R["mode"],4)
        assert invoke(m,READ)==0xffffffff
        assert invoke(m,SET,0)==1 and invoke(m,READ)==0
        checks+=3

        # Genuine B7 Close + two-page P5lb teardown; old root may remain
        # in native code but is no longer usable after Screen lifetime ends.
        m.invoke_guard("close")
        assert m.page("retire")==1
        assert invoke(m,SET,3)==0 and invoke(m,READ)==0xffffffff
        checks+=3
    print("G5_015_PRIORITY_MODE_P5LB_EPOCH_PRIVATE_MC68020_CPU_PASS",checks,
          dict(layouts=2,modes=4,mode_after_reopen=0,
               P5d_owner=True,B8_epoch_guarded=True,stale_rejected=True,
               no_second_allocation=True,public="PENDING",
               Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
