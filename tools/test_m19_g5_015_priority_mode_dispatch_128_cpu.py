#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Real P5I!/B8 pixels for screen-epoch mode-aware private dispatch.

Uses two Unicorn placements and source B7 Safe/Blitter, with modeled
Exec/AMOS/graphics and physical DMA; NOT real Runtime B/Compiler C/D.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_priority_plan_128_emit import emit as plan_emit
from m19_g5_015_priority_paint_128_emit import emit as paint_emit
from m19_g5_015_priority_update_back_128_emit import emit as update_emit
from m19_g5_015_priority_update_swap_128_emit import emit as swap_emit
from m19_g5_015_priority_mode_128_emit import emit as mode_emit,SET,ROOT,R,READ
from m19_g5_015_priority_mode_dispatch_128_emit import (
    emit as dispatch_emit,DRAW,UPDATE,EXPLICIT_SWAP)
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_015_priority_mode_128_cpu import invoke as set_mode
from test_m19_g5_015_priority_update_back_128_cpu import OBJECTS,ordering
from m19_p0a_multi_bob_abk import parse_payload
from m19_b8_page_manager_emit import R as B8
from test_m19_p0d_safe_bank_blit_native import oracle
from test_m19_p0j_swap_barrier_gate_a import READY,DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    plan,_,pm=plan_emit(raw,labels,source_prefix=raw,with_dispatcher=False)
    paint,_,pt=paint_emit(
        plan,labels,source_prefix=raw,planner_entry=pm["entry"],
        with_dispatcher=False)
    update,_,um=update_emit(
        paint,labels,source_prefix=raw,painter_entry=pt["entry"],
        with_dispatcher=False)
    swap,_,sm=swap_emit(
        update,labels,source_prefix=raw,update_entry=um["entry"],
        swap_delta=cb-m.labels["guarded_swap_entry"],with_dispatcher=False)
    mode,mode_labels,mm=mode_emit(
        swap,labels,source_prefix=raw,with_dispatcher=False)
    native,li,meta=dispatch_emit(
        mode,source_prefix=raw,mode_read_entry=mm["entries"][READ],
        painter_entry=pt["entry"],update_entry=um["entry"],
        swap_entry=sm["entry"],with_dispatcher=False)
    assert native.startswith(mode) and meta["slots"]==128
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(mode_labels)
    m.frame_labels.update(li)
    return m,meta

def invoke(m,name,*,owner=AMOS,count=80000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[3],0x12345678)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[name],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 mode-aware private dispatch",name,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",name,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def setup(m):
    assert m.public_compat("p5k_boot_entry")==1
    assert m.page("bind")==1
    for ident,(bank,x,y) in OBJECTS.items():
        assert m.run_select(bank)==1
        assert m.public_compat("p5k_bob_set_entry",
             ident=ident,image=1,x=x,y=y)==1

def oracle_mode(m,mode):
    expected=[p[:] for p in m.read_back()]
    for ident in ordering(mode):
        bank,x,y=OBJECTS[ident]
        img=parse_payload(m.bank_payload(bank)).image(1)
        expected=oracle(expected,img,x,y)
    return expected

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,_=prepare(layout)
        assert invoke(m,DRAW)==0 and invoke(m,UPDATE)==0
        setup(m)
        assert set_mode(m,SET,1)==1
        front=m.get(DB+8);prior=m.bitmap_bytes(front)
        expected=oracle_mode(m,1)
        assert invoke(m,DRAW)==1
        assert m.read_back()==expected and m.bitmap_bytes(front)==prior
        assert m.status()==READY
        assert invoke(m,DRAW)==0
        assert set_mode(m,SET,3)==0 # can't change priority while READY
        checks+=8

        n,_=prepare(layout);setup(n)
        assert set_mode(n,SET,3)==1
        front=n.get(DB+8);prior=n.bitmap_bytes(front)
        expected=oracle_mode(n,3)
        assert invoke(n,UPDATE)==1
        assert n.read_back()==expected and n.bitmap_bytes(front)==prior
        assert n.status()==READY and n.get(DB+8)==front
        assert n.get(n.b8root()+B8["valid"])==2
        assert n.invoke_guard("swap")==1
        assert n.status()==0 and n.get(DB+8)!=front
        assert set_mode(n,SET,0)==1
        front=n.get(DB+8)
        expected=oracle_mode(n,0)
        assert invoke(n,UPDATE)==1
        assert n.read_back()==expected and n.get(DB+8)==front
        assert n.get(n.b8root()+B8["valid"])==3
        checks+=14

        z,_=prepare(layout);setup(z)
        assert set_mode(z,SET,2)==1
        front=z.get(DB+8);expected=oracle_mode(z,2)
        swaps=z.swap_count
        assert invoke(z,EXPLICIT_SWAP)==1
        assert z.bitmap_bytes(1-front)==b"".join(expected)
        assert z.get(DB+8)==1-front and z.status()==0
        assert z.swap_count==swaps+1
        assert invoke(z,EXPLICIT_SWAP,owner=AMOS+0x2000)==0
        assert z.swap_count==swaps+1
        checks+=7

        # A stale saved epoch must never restore a previous mode: the
        # next screen logically starts in mode0 without painting early.
        x,_=prepare(layout);setup(x)
        assert set_mode(x,SET,3)==1
        root=x.frame_base+x.frame_labels[ROOT]
        x.put(root+R["epoch"],x.get(root+R["epoch"])+1)
        expected=oracle_mode(x,0)
        assert invoke(x,UPDATE)==1
        assert x.read_back()==expected and x.status()==READY
        checks+=4
    print("G5_015_PRIORITY_MODE_AWARE_DRAW_UPDATE_EXPLICIT_SWAP_MC68020_CPU_PASS",checks,
          dict(layouts=2,priority_modes=4,source_B7=True,
               source_B8_two_pages=True,epoch_reset_default_zero=True,
               auto_update="P5x NOT ROUTED",no_public_token=True,
               Gate_B_C_D="NOT EXECUTED",OS_DMA="MODELED"),flush=True)
    return checks

if __name__=="__main__":
    check()
