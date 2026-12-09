#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private Priority 128 sorted B8 Update -> real guarded B7 Swap.

Two Unicorn MC68020 placements; Exec, SafePort, graphics and DMA are
modelled. No public AP20 token or true AMOS Runtime/Compiler run.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_priority_plan_128_emit import emit as plan_emit
from m19_g5_015_priority_paint_128_emit import emit as paint_emit
from m19_g5_015_priority_update_back_128_emit import emit as update_emit
from m19_g5_015_priority_update_swap_128_emit import emit as swap_emit,ENTRY
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_015_priority_update_back_128_cpu import OBJECTS,ordering
from m19_b8_page_manager_emit import R as B8
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0d_safe_bank_blit_native import oracle
from test_m19_p0j_swap_barrier_gate_a import DIRTY,DB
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
    swap,li,meta=swap_emit(
        update,labels,source_prefix=raw,update_entry=um["entry"],
        swap_delta=cb-m.labels["guarded_swap_entry"],
        with_dispatcher=False)
    assert swap.startswith(update) and meta["physical_pages"]==2
    m.uc.mem_write(m.frame_base,relocate(swap,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(swap))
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
        raise AssertionError(("G5 Priority Update+Swap",mode,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",mode,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        front=m.get(DB+8)
        assert invoke(m,0)==0 and m.get(DB+8)==front
        assert m.public_compat("p5k_boot_entry")==1
        for ident,(bank,x,y) in OBJECTS.items():
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1, (layout,ident)
        originals={}
        previous_swaps=m.swap_count
        for mode in (0,2,1,3):
            front=m.get(DB+8);back_index=1-front
            if back_index not in originals:
                originals[back_index]=[p[:] for p in m.read_back()]
            expected=[p[:] for p in originals[back_index]]
            for ident in ordering(mode):
                bank,x,y=OBJECTS[ident]
                img=parse_payload(m.bank_payload(bank)).image(1)
                expected=oracle(expected,img,x,y)
            assert invoke(m,mode)==1,(layout,mode,m.calls[-12:],m.status())
            assert m.get(DB+8)==back_index and m.status()==0
            assert m.bitmap_bytes(back_index)==b"".join(expected)
            assert m.get(m.b8root()+B8["valid"]) & (2 if back_index else 1)
            assert m.swap_count==previous_swaps+1
            previous_swaps=m.swap_count
            checks+=7
        assert m.get(m.b8root()+B8["valid"])==3
        checks+=1
        # The original B8 page remains the source of the restore; a
        # failure BEFORE the guarded Swap must leave the visible page.
        m.safe=False;m.put(DB+20,1)
        old_front=m.get(DB+8)
        assert invoke(m,1)==0 and m.get(DB+8)==old_front
        assert m.status()==DIRTY
        assert m.invoke_guard("swap")==0
        checks+=3

        x,_=prepare(layout)
        assert x.public_compat("p5k_boot_entry")==1
        assert x.run_select(10)==1
        assert x.public_compat("p5k_bob_set_entry",
             ident=128,image=1,x=2,y=3)==1
        front=x.get(DB+8)
        for mode in (-1,4):
            assert invoke(x,mode)==0
            assert x.get(DB+8)==front and not x.snap_allocs
        assert invoke(x,0,owner=AMOS+0x2000)==0
        assert x.get(DB+8)==front and not x.snap_allocs
        stamp=x.frame_base+x.frame_labels["identity_stamp_table"]+127*16+4
        orig=x.get(stamp);x.put(stamp,orig+1)
        assert invoke(x,3)==0 and x.get(DB+8)==front
        x.put(stamp,orig)
        assert invoke(x,3)==1 and x.get(DB+8)!=front
        checks+=8
    print("G5_015_PRIORITY_UPDATE_THEN_ORIGINAL_B7_GUARDED_SWAP_MC68020_CPU_PASS",checks,
          dict(layouts=2,priority_modes=4,physical_pages=2,
               sorted_pixels=True,single_swap=True,DIRTY_blocks_swap=True,
               original_B7=True,public="PENDING",OS_DMA="MODELED",
               B_C_D="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    check()
