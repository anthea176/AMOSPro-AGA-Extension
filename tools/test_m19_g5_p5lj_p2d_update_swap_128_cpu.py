#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5lj native 128 Update+guarded Swap; actual MC68020 CPU, mocked OS.

This tests the SAME source-built private P5li owner + P5ld B8 physical
pages and original B7 guard. Two code placements are SIMULATED, not
AMOS Runtime B, true AMOS Compiler C or hardware DMA D.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5lj_p2d_update_swap_128_emit import emit,ENTRY
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as emit_p5li
from m19_b8_page_manager_emit import R as B8
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0d_safe_bank_blit_native import oracle
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded as loaded_p5li
from test_m19_p0j_swap_barrier_gate_a import DIRTY,READY,DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5li(layout)
    callback=m.labels["p5i_b7_callback_entry"]
    registry_delta=callback-m.labels["registry_state"]
    close_delta=callback-m.labels["registry_close_entry"]
    swap_delta=callback-m.labels["guarded_swap_entry"]
    raw,labels,meta=emit(
        m.bank_delta,m.guard_delta,registry_delta,close_delta,swap_delta)
    old,_,_=emit_p5li(
        m.bank_delta,m.guard_delta,registry_delta,close_delta)
    assert raw.startswith(old) and labels[ENTRY]==len(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def update_swap(m,*,owner=AMOS,count=80000000):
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
        raise AssertionError(("P5lj native fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.guard_visits[-10:])) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5lj ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128
        front=m.get(DB+8)
        assert update_swap(m)==0 # no owner: absolutely no Swap
        assert m.get(DB+8)==front
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        assert m.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        image=parse_payload(m.bank_payload(10)).image(1)
        original_back=[p[:] for p in m.read_back()]
        expected=oracle([p[:] for p in original_back],image,5,7)
        assert update_swap(m)==1,(
            "P5lj refused valid update+swap",layout,m.calls[-12:],
            m.guard_visits[-10:])
        assert m.get(DB+8)!=front and m.status()==0
        assert m.bitmap_bytes(1)==b"".join(expected)
        assert m.get(m.b8root()+B8["valid"])==2
        count+=8

        front=m.get(DB+8)
        back0=[p[:] for p in m.read_back()]
        expected0=oracle([p[:] for p in back0],image,5,7)
        assert update_swap(m)==1
        assert m.get(DB+8)!=front and m.status()==0
        assert m.bitmap_bytes(0)==b"".join(expected0)
        assert m.get(m.b8root()+B8["valid"])==3
        count+=4

        assert m.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=17,y=21)==1
        front=m.get(DB+8)
        expected_move=oracle([p[:] for p in original_back],image,17,21)
        assert update_swap(m)==1
        assert m.get(DB+8)!=front and m.status()==0
        assert m.bitmap_bytes(1)==b"".join(expected_move)
        count+=4

        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        front=m.get(DB+8)
        assert update_swap(m)==1 # restore original physical back, no Bob
        assert m.get(DB+8)!=front and m.status()==0
        assert m.bitmap_bytes(0)==b"".join(back0)
        count+=4

        # B8 SafePort/WaitBlit fault after bound pages poisons B5 DIRTY.
        m.safe=False
        m.put(DB+20,1)
        front=m.get(DB+8)
        assert update_swap(m)==0
        assert m.get(DB+8)==front and m.status()==DIRTY
        assert update_swap(m)==0 and m.get(DB+8)==front
        count+=4

        # Stale Bob128 image stamp must fail before B8 capture or Swap.
        x,_=loaded(layout)
        assert x.public_compat("p5k_boot_entry")==1
        assert x.run_select(10)==1
        assert x.public_compat("p5k_bob_set_entry",ident=128,image=1)==1
        stamp=x.frame_base+x.frame_labels["identity_stamp_table"]+127*16+4
        x.put(stamp,x.get(stamp)+1)
        front=x.get(DB+8)
        assert update_swap(x)==0
        assert x.get(DB+8)==front and not x.snap_allocs
        count+=3

        # A foreign AMOS owner cannot touch B8 or flip the screen.
        y,_=loaded(layout)
        assert y.public_compat("p5k_boot_entry")==1
        assert y.run_select(10)==1
        assert y.public_compat("p5k_bob_set_entry",ident=128,image=1)==1
        front=y.get(DB+8)
        assert update_swap(y,owner=AMOS+0x2000)==0
        assert y.get(DB+8)==front and not y.snap_allocs
        count+=3

    print("G5_P5LJ_PRIVATE_128_BACK_UPDATE_AND_GUARDED_SWAP_MC68020_CPU_PASS",
          count,dict(placements=2,objects=128,pages=2,
          native="P5ld+B8/P5k-B7 then original guarded B7 Swap",
          failure="NO SWAP after update error; B5 DIRTY remains",
          DMA="MODELED",public="UNBOUND",Gates_B_C_D="NOT EXECUTED"),
          flush=True)
    return count

if __name__=="__main__":
    check()
