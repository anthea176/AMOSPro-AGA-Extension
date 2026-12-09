#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 private 128 Bob pair P0f checked-read: atomic 48-byte copy.

Actual shared P5d/P0f source under Unicorn in two layouts; not
full Bob Col nor real AMOS Runtime/Compiler or DMA.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_col_pair_128_emit import emit,ENTRY,PAIR_BYTES
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m5_generic import AMOS,DR,AR,STACK,STOP

OUT=0x5D000
GUARD=bytes([0xA5])*PAIR_BYTES

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    code,all_labels,meta=emit(
        raw,labels,source_prefix=raw,with_dispatcher=False)
    assert code.startswith(raw) and meta["slots"]==128
    m.uc.mem_write(m.frame_base,relocate(code,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(code))
    m.frame_labels.update(all_labels)
    return m,meta

def invoke(m,a,b,*,owner=AMOS,out=OUT,count=10000000):
    m.uc.mem_write(out,GUARD)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[0],a&0xffffffff)
    m.uc.reg_write(DR[1],b&0xffffffff)
    m.uc.reg_write(AR[1],out)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 pair 128 CPU",a,b,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3),bytes(m.uc.mem_read(out,PAIR_BYTES))

def record(m,ident):
    root=m.frame_base+m.frame_labels["object_root"]
    table=m.get(root+4)
    return bytes(m.uc.mem_read(table+(ident-1)*24,24))

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        assert invoke(m,1,65)==(0,GUARD)
        assert m.public_compat("p5k_boot_entry")==1
        assert invoke(m,1,65)==(0,GUARD)
        checks+=3

        rows={1:(10,20,21),64:(11,24,17),65:(10,31,9),
              127:(11,-5,-3),128:(10,40,41)}
        for ident,(bank,x,y) in rows.items():
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1
            checks+=2
        for a,b in ((1,65),(64,128),(65,127),(127,128),(128,1)):
            ok,pair=invoke(m,a,b)
            assert ok==1 and pair==record(m,a)+record(m,b),(layout,a,b,ok)
            checks+=2
        for a,b in ((0,1),(129,1),(-1,1),(1,0),(1,129),
                    (1,-1),(64,64),(1,1),(128,128),(63,1),(1,63)):
            assert invoke(m,a,b)==(0,GUARD),(layout,a,b)
            checks+=1
        # A foreign A5 owner must not cause partial data disclosure.
        assert invoke(m,1,65,owner=AMOS+0x2000)==(0,GUARD)
        checks+=1

        # A P0f stale-bank generation must invalidate the full pair.
        table=m.get(m.frame_base+m.frame_labels["object_root"]+4)
        stamp=m.frame_base+m.frame_labels["identity_stamp_table"]+64*16+4
        before=m.get(stamp)
        m.put(stamp,before+1)
        assert invoke(m,1,65)==(0,GUARD)
        m.put(stamp,before)
        ok,pair=invoke(m,1,65)
        assert ok==1 and pair==record(m,1)+record(m,65)
        checks+=3

        # A read-only pair remains valid while the original B5 reports
        # a pending READY or DIRTY frame (no DMA/Chip write occurs).
        from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY
        guard=m.entry+m.labels["frame_guard_state"]
        for status in (READY,DIRTY):
            m.put(guard,status)
            ok,pair=invoke(m,127,128)
            assert ok==1 and pair==record(m,127)+record(m,128)
            m.put(guard,0)
            checks+=2

        assert m.public_compat("p5k_bob_off_entry",ident=65)==1
        assert invoke(m,1,65)==(0,GUARD)
        assert invoke(m,127,128)[0]==1
        checks+=2
        assert not m.chip_live and not m.snap_allocs
        checks+=2
    print("G5_015_COL_PAIR_EXACT_P0F_128_ATOMIC_READ_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,source_P0f=True,
               atomic_48_output=True,stale_bank_rejected=True,
               B5_READY_DIRTY_read_only=True,real_collision="NOT LINKED",
               public="PENDING",Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    check()
