#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise priority-ordered P5i/B7 native pixels, not just sorted IDs.

Unicorn MC68020 in interpreted/compiled address models; actual B7
Safe Blitter code executes with simulated Exec/AMOS/graphics/DMA.
No public Priority token nor real Runtime B/Compiler C/DMA D.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_priority_plan_128_emit import emit as plan_emit
from m19_g5_015_priority_paint_128_emit import emit as paint_emit,ENTRY,LOCAL
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0d_safe_bank_blit_native import oracle
from test_m19_p0j_swap_barrier_gate_a import READY,DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP

OBJECTS={
    1:(10,24,16), 64:(11,24,13), 65:(10,23,11),
    127:(11,23,11), 128:(10,23,16),
}

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    plan,_,pm=plan_emit(raw,labels,source_prefix=raw,with_dispatcher=False)
    code,newlabels,meta=paint_emit(
        plan,labels,source_prefix=raw,planner_entry=pm["entry"],
        with_dispatcher=False)
    assert code.startswith(plan) and meta["stack_bytes"]==LOCAL
    m.uc.mem_write(m.frame_base,relocate(code,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(code))
    m.frame_labels.update(newlabels)
    return m,meta

def invoke(m,mode,*,owner=AMOS,count=80000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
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
        raise AssertionError(("G5 Priority painter",mode,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",mode,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def expected_ids(mode):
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
        assert invoke(m,0)==0
        assert m.public_compat("p5k_boot_entry")==1
        for ident,(bank,x,y) in OBJECTS.items():
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1, (layout,ident)
        count_before=m.b7_paints
        for mode in (0,2,1,3):
            front=m.get(DB+8)
            front_before=m.bitmap_bytes(front)
            back=[p[:] for p in m.read_back()]
            expected=[p[:] for p in back]
            for ident in expected_ids(mode):
                bank,x,y=OBJECTS[ident]
                img=parse_payload(m.bank_payload(bank)).image(1)
                expected=oracle(expected,img,x,y)
            assert invoke(m,mode)==1,(layout,mode,m.calls[-12:])
            assert m.read_back()==expected,(layout,mode,"priority pixels")
            assert m.bitmap_bytes(front)==front_before
            assert m.get(DB+8)==front and m.status()==READY
            assert m.b7_paints==count_before+len(OBJECTS)
            count_before=m.b7_paints
            assert invoke(m,mode)==0  # READY refuses new BEGIN
            assert m.read_back()==expected
            assert m.invoke_guard("swap")==1
            assert m.status()==0 and m.get(DB+8)!=front
            checks+=10
        # The four priorities must distinguish the top overlapping bank.
        assert invoke(m,-1)==0 and invoke(m,4)==0
        assert m.status()==0
        checks+=3

        m2,_=prepare(layout)
        assert m2.public_compat("p5k_boot_entry")==1
        assert m2.run_select(10)==1
        assert m2.public_compat("p5k_bob_set_entry",
               ident=128,image=1,x=8,y=9)==1
        before=[p[:] for p in m2.read_back()]
        assert invoke(m2,1,owner=AMOS+0x2000)==0
        assert m2.read_back()==before and m2.status()==0
        stamp=m2.frame_base+m2.frame_labels["identity_stamp_table"]+127*16+4
        orig=m2.get(stamp);m2.put(stamp,orig+1)
        assert invoke(m2,1)==0
        assert m2.read_back()==before and m2.status()==0
        m2.put(stamp,orig)
        assert invoke(m2,1)==1 and m2.status()==READY
        checks+=8

        # FULL 128-object ordered PIXEL render, not merely a sorted-ID
        # planner check. Two B7 banks, both physical back pages, modes
        # Y ascending and Y descending, and one real Blitter paint/Bob.
        full,_=prepare(layout)
        assert full.public_compat("p5k_boot_entry")==1
        objects={
            ident:(10 if ident&1 else 11,
                   16+(ident%3),8+((ident*11)%23))
            for ident in range(1,129)
        }
        imgs={bank:parse_payload(full.bank_payload(bank)).image(1)
              for bank in (10,11)}
        for ident,(bank,x,y) in objects.items():
            assert full.run_select(bank)==1
            assert full.public_compat("p5k_bob_set_entry",
                  ident=ident,image=1,x=x,y=y)==1, (layout,ident)
        for turn,mode in enumerate((1,3),start=1):
            front=full.get(DB+8)
            front_before=full.bitmap_bytes(front)
            back=[p[:] for p in full.read_back()]
            expected=[p[:] for p in back]
            ids=sorted(objects,
                  key=lambda i:(objects[i][2],i),
                  reverse=(mode==3))
            for ident in ids:
                bank,x,y=objects[ident]
                expected=oracle(expected,imgs[bank],x,y)
            assert invoke(full,mode,count=160000000)==1,(
                  layout,mode,full.calls[-12:])
            assert full.read_back()==expected,(
                  layout,mode,"full 128-Bob priority pixel oracle")
            assert full.bitmap_bytes(front)==front_before
            assert full.get(DB+8)==front and full.status()==READY
            assert full.b7_paints==128*turn
            assert full.invoke_guard("swap")==1
            assert full.status()==0 and full.get(DB+8)!=front
            checks+=7
        assert full.island_allocs==1 and full.chip_allocs==2
        checks+=2
    print("G5_015_PRIORITY_ORDERED_REAL_B7_PIXELS_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,priority_modes=4,
               all_128_drawn=True,two_page_pixel_oracle_128=True,
               all_AGBO_before_DMA=True,B7_original=True,
               no_implicit_swap=True,front_unchanged=True,
               real_draw_order=True,public="PENDING",
               Gates_B_C_D="NOT EXECUTED",OS_DMA="MODELED"),flush=True)
    return checks

if __name__=="__main__":
    check()
