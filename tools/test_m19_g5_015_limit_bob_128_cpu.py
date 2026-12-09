#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 Limit Bob private 129-rectangle table and native GetP ABI.

Unicorn MC68020 in interpreted/compiled address models; actual source
P5lc/P5lb/B8 owner, B5 IDLE and exception-free signed arithmetic.
No RasterPort/B7 clipping or public token yet; hardware DMA not tested.
"""
from __future__ import annotations
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_limit_bob_128_emit import emit,ENTRY,ROOT,TABLE,R,TABLE_BYTES
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from m19_b8_page_manager_emit import R as B8
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

ARG=0x5C000
MASK=(1<<32)-1

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    code,all_labels,meta=emit(
        raw,labels,source_prefix=raw,with_dispatcher=False)
    assert code.startswith(raw) and meta["max_id"]==128
    m.uc.mem_write(m.frame_base,relocate(code,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(code))
    m.frame_labels.update(all_labels)
    return m,meta

def invoke(m,n,x,y,w,h,*,owner=AMOS,count=8000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[3],ARG)
    m.uc.reg_write(DR[3],h&MASK)
    for i,value in enumerate((w,y,x,n)):
        m.put(ARG+4*i,value&MASK)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Limit Bob native",n,x,y,w,h,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4 and m.a(3)==ARG+16
    for reg,val in before.items():
        if reg in (DR[2],DR[3],AR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def rect(m,n):
    at=m.frame_base+m.frame_labels[TABLE]+n*16
    return tuple(m.get(at+i*4) for i in range(4))

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        table=m.frame_base+m.frame_labels[TABLE]
        root=m.frame_base+m.frame_labels[ROOT]
        assert invoke(m,0,1,1,3,3)==0 and m.get(root)==0
        assert m.public_compat("p5k_boot_entry")==1
        assert invoke(m,0,1,1,3,3)==0 and m.get(root)==0
        assert m.page("bind")==1
        epoch=m.get(m.b8root()+B8["epoch"])
        assert epoch!=0 and m.get(m.p5lbroot()+4)==epoch
        checks+=5

        good=((0,-5,2,17,9),(64,11,13,7,5),
              (65,-2147483648,-2147483648,1,1),
              (128,31,-17,29,25))
        for n,x,y,w,h in good:
            assert invoke(m,n,x,y,w,h)==1
            assert rect(m,n)==tuple(z&MASK for z in (x,y,x+w,y+h))
            checks+=2
        assert m.get(root+R["owner"])==AMOS
        assert m.get(root+R["epoch"])==epoch
        original=bytes(m.uc.mem_read(table,TABLE_BYTES))
        checks+=2

        bad=(
            (-1,0,0,1,1),(129,0,0,1,1),
            (0,0,0,-1,1),(64,0,0,1,-1),
            (65,0,0,1,0),(128,7,0,0,0),
            (128,0,1,0,0),(0,0,0,0,1),
            (64,2147483647,0,1,1),
            (64,0,2147483647,1,1),
            (65,-2147483648,0,0x80000000,1),
        )
        for params in bad:
            assert invoke(m,*params)==0, (layout,params)
            assert bytes(m.uc.mem_read(table,TABLE_BYTES))==original
            assert m.get(root+R["epoch"])==epoch
            checks+=3

        assert invoke(m,64,0,0,0,0)==1
        assert rect(m,64)==(0,0,0,0)
        assert rect(m,0)==tuple(z&MASK for z in(-5,2,12,11))
        checks+=3
        before=bytes(m.uc.mem_read(table,TABLE_BYTES))
        assert invoke(m,128,0,0,4,4,owner=AMOS+0x2000)==0
        assert bytes(m.uc.mem_read(table,TABLE_BYTES))==before
        checks+=2
        guard=m.entry+m.labels["frame_guard_state"]
        for status in (READY,DIRTY):
            m.put(guard,status)
            assert invoke(m,128,0,0,4,4)==0
            assert bytes(m.uc.mem_read(table,TABLE_BYTES))==before
            m.put(guard,0)
            checks+=2

        # A foreign/old epoch invalidates all 129 table slots before
        # committing the new valid rectangle, without stale clipping.
        m.put(root+R["epoch"],epoch+1)
        assert invoke(m,65,20,30,4,5)==1
        assert rect(m,65)==(20,30,24,35)
        assert rect(m,0)==(0,0,0,0)
        assert rect(m,128)==(0,0,0,0)
        assert m.get(root+R["epoch"])==epoch
        checks+=5

        assert m.island_allocs==1 and len(m.snap_allocs)==2
        m.invoke_guard("close")
        assert m.page("retire")==1
        assert invoke(m,0,0,0,0,0)==0
        checks+=3
    print("G5_015_LIMIT_BOB_0_128_SIGNED_SCREEN_EPOCH_PRIVATE_MC68020_CPU_PASS",checks,
          dict(layouts=2,slots=129,max_id=128,global_and_local=True,
               signed_overflow_refused=True,reset_after_epoch=True,
               AMOS_A3_pops=16,source_P5lb_B8=True,
               B7_render_clipping="PENDING",installable=False,
               Gate_B_C_D="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
