#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Priority-ordered 128 Bob private B8 BACK Update on two physical pages.

Two Unicorn MC68020 placements, original P5d/P0f/P5k/B8 and B7 bytes,
modelled Exec/graphics/Blitter, no real Runtime B, Compiler C or DMA D.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_priority_plan_128_emit import emit as plan_emit
from m19_g5_015_priority_paint_128_emit import emit as paint_emit
from m19_g5_015_priority_update_back_128_emit import emit as update_emit,ENTRY
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from m19_b8_page_manager_emit import R as B8
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0d_safe_bank_blit_native import oracle
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY,DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP

OBJECTS={
    1:(10,21,17), 64:(11,21,12), 65:(10,19,10),
    127:(11,20,10), 128:(10,20,17),
}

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
    native,li,meta=update_emit(
        paint,labels,source_prefix=raw,painter_entry=pt["entry"],
        with_dispatcher=False)
    assert native.startswith(paint) and meta["physical_pages"]==2
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(li)
    return m,meta

def invoke(m,mode,*,owner=AMOS,count=80000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x170000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[3],mode&0xffffffff)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Priority B8 Update",mode,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.guard_visits[-10:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",mode,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def ordering(mode):
    if mode==0:return sorted(OBJECTS)
    if mode==2:return sorted(OBJECTS,reverse=True)
    if mode==1:return sorted(OBJECTS,key=lambda i:(OBJECTS[i][2],i))
    if mode==3:return sorted(OBJECTS,key=lambda i:(OBJECTS[i][2],i),reverse=True)
    raise ValueError(mode)

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        assert invoke(m,0)==0 # P5k owner not booted
        assert m.public_compat("p5k_boot_entry")==1
        assert invoke(m,0)==1 # empty: no B8 pool allocated
        assert not m.snap_allocs and m.status()==0
        checks+=3

        for ident,(bank,x,y) in OBJECTS.items():
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1, (layout,ident)
        originals={}
        count_before=m.b7_paints
        for mode in (0,2,1,3):
            front=m.get(DB+8);back_index=1-front
            before=[p[:] for p in m.read_back()]
            if back_index not in originals:
                originals[back_index]=[p[:] for p in before]
            expected=[p[:] for p in originals[back_index]]
            for ident in ordering(mode):
                bank,x,y=OBJECTS[ident]
                img=parse_payload(m.bank_payload(bank)).image(1)
                expected=oracle(expected,img,x,y)
            front_before=m.bitmap_bytes(front)
            assert invoke(m,mode)==1,(layout,mode,m.calls[-12:],m.status())
            assert m.read_back()==expected,(layout,mode,"B8 ordered pixels")
            assert m.bitmap_bytes(front)==front_before
            assert m.status()==READY and m.get(DB+8)==front
            assert m.get(m.b8root()+B8["valid"]) & (2 if back_index else 1)
            assert m.b7_paints==count_before+len(OBJECTS)
            count_before=m.b7_paints
            assert invoke(m,mode)==0  # pending READY forbids a second draw
            assert m.read_back()==expected
            assert m.invoke_guard("swap")==1
            assert m.status()==0 and m.get(DB+8)!=front
            checks+=11
        assert m.get(m.b8root()+B8["valid"])==3
        assert len(m.snap_allocs)==2
        checks+=2

        # No active Bobs restores the original background of physical BACK.
        for ident in OBJECTS:
            assert m.public_compat("p5k_bob_off_entry",ident=ident)==1
        front=m.get(DB+8);back_index=1-front
        assert invoke(m,1)==1
        assert m.read_back()==originals[back_index]
        assert m.status()==0 and m.get(DB+8)==front
        checks+=4

        # A partial CPU destination-write failure keeps B5 DIRTY;
        # original B7 guarded Swap must refuse the poisoned page.
        m.safe=False;m.put(DB+20,1)
        front=m.get(DB+8)
        assert invoke(m,2)==0 and m.status()==DIRTY
        assert m.invoke_guard("swap")==0 and m.get(DB+8)==front
        checks+=3

        x,_=prepare(layout)
        assert x.public_compat("p5k_boot_entry")==1
        assert x.run_select(10)==1
        assert x.public_compat("p5k_bob_set_entry",
             ident=128,image=1,x=2,y=3)==1
        back=[p[:] for p in x.read_back()]
        assert invoke(x,-1)==0 and invoke(x,4)==0
        assert invoke(x,1,owner=AMOS+0x2000)==0
        assert x.read_back()==back and not x.snap_allocs and x.status()==0
        stamp=x.frame_base+x.frame_labels["identity_stamp_table"]+127*16+4
        orig=x.get(stamp);x.put(stamp,orig+1)
        assert invoke(x,3)==0 and not x.snap_allocs and x.status()==0
        x.put(stamp,orig)
        assert invoke(x,3)==1 and x.status()==READY
        checks+=9

    print("G5_015_PRIORITY_ORDERED_B8_TWO_PAGE_BACK_UPDATE_MC68020_CPU_PASS",checks,
          dict(layouts=2,priority_modes=4,capacity=128,B8_snapshots=2,
               owner_guarded=True,original_B7=True,front_intact=True,
               no_implicit_swap=True,DIRTY_protection=True,
               public="PENDING",OS_DMA="MODELED",BCD="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    check()
