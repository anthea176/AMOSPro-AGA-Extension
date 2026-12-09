#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5ln private physical BACK restore CPU, two placements/planes/geometry.

Exec/graphics/SafePort/WaitBlit are MODELED; NOT real AMOS Runtime,
Compiler, DMA or Amiga hardware. Original source P5lb is executed.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5ln_b8_clear_back_128_emit import emit,ENTRY
from m19_g5_p5lm_open_completion_transaction_emit import emit as emit_p5lm
from m19_b8_page_manager_emit import R as B8
from test_m19_g5_p5lm_open_completion_transaction_cpu import (
    loaded as loaded_p5lm,invoke as complete_open)
from test_m19_p0j_swap_barrier_gate_a import DB
from test_m19_p0d_safe_bank_blit_native import BM0,BM1
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5lm(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    rd=cb-m.labels["registry_state"]
    cd=cb-m.labels["registry_close_entry"]
    sd=cb-m.labels["guarded_swap_entry"]
    xd=cb-m.labels["guarded_close_entry"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    old,_,_=emit_p5lm(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    assert raw.startswith(old) and labels[ENTRY]==len(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def invoke(m,*,owner=AMOS,count=90000000):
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
        raise AssertionError(("P5ln MC68020 fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.snap_allocs,m.snap_frees)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5ln ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128
        # A live B7 screen alone is not enough; both snapshots and the
        # same P5k owner must have been booted through P5lm.
        assert invoke(m)==0
        assert complete_open(m)==1 and len(m.snap_allocs)==2
        assert invoke(m)==0 # no B8 snapshot captured yet
        assert m.page("capture")==1 # front0, physical back1
        root=m.b8root()
        assert m.get(root+B8["valid"])==2
        before1=m.bitmap_bytes(1)
        front0=m.bitmap_bytes(0)
        ptr1=m.get(BM1+8)
        m.uc.mem_write(ptr1,b"\xa5"*16)
        assert m.bitmap_bytes(1)!=before1
        assert invoke(m,owner=AMOS+0x2000)==0
        assert m.bitmap_bytes(1)!=before1
        assert invoke(m)==1
        assert m.bitmap_bytes(1)==before1
        assert m.bitmap_bytes(0)==front0
        assert m.get(root+B8["valid"])==2
        assert m.island_allocs==1 and len(m.snap_allocs)==2
        count+=12

        # Switch actual physical front. Must restore the OTHER Bitmap,
        # not rely on a front-index-related CPU copy.
        m.put(DB+8,1)
        assert invoke(m)==0
        assert m.page("capture")==1
        assert m.get(root+B8["valid"])==3
        before0=m.bitmap_bytes(0)
        ptr0=m.get(BM0+8)
        m.uc.mem_write(ptr0,b"\x5a"*16)
        assert m.bitmap_bytes(0)!=before0
        assert invoke(m)==1
        assert m.bitmap_bytes(0)==before0
        assert m.bitmap_bytes(1)==before1
        count+=7

        # No foreign owners, stale B8 epoch or B5 DIRTY/READY.
        epoch=m.get(m.p5lbroot()+4)
        m.put(m.p5lbroot()+4,epoch+1)
        assert invoke(m)==0
        m.put(m.p5lbroot()+4,epoch)
        guard=m.entry+m.labels["frame_guard_state"]
        for status in (1,2):
            m.put(guard,status)
            old0=m.bitmap_bytes(0)
            assert invoke(m)==0 and m.bitmap_bytes(0)==old0
            m.put(guard,0)
        count+=5

        # Neither Clear nor its refusal closes a screen or frees memory.
        assert m.get(m.real_state)!=0 and m.island_frees==0
        assert len(m.snap_allocs)==2 and not m.snap_frees
        assert m.invoke_guard("close")==1
        assert invoke(m)==0
        count+=4

        # Exact physical BytesPerRow * Rows * Depth, not 320x256x8:
        # two additional legal indexed geometries on BOTH code placements.
        for depth,bpr,rows in ((1,8,16),(4,12,24)):
            geo,_=loaded(layout)
            for bitmap in (BM0,BM1):
                geo.uc.mem_write(bitmap,bpr.to_bytes(2,"big")+
                                 rows.to_bytes(2,"big"))
                geo.uc.mem_write(bitmap+5,bytes([depth]))
            geo.put(geo.real_state+12,bpr*8)
            geo.put(geo.real_state+16,rows)
            geo.put(geo.real_state+28,depth)
            assert complete_open(geo)==1
            byte_count=bpr*rows*depth
            assert geo.get(geo.b8root()+B8["bytes"])==byte_count
            assert geo.page("capture")==1
            original=geo.bitmap_bytes(1)
            assert len(original)==byte_count
            first=geo.get(BM1+8)
            geo.uc.mem_write(first,bytes([0x77])*8)
            assert geo.bitmap_bytes(1)!=original
            assert invoke(geo)==1 and geo.bitmap_bytes(1)==original
            assert geo.island_allocs==1 and len(geo.snap_allocs)==2
            count+=8

    print("G5_P5LN_PRIVATE_128_B8_CLEAR_SAFE_BACK_MC68020_CPU_PASS",
          count,dict(placements=2,objects=128,pages=2,
          geometry="B8 live BitMap BPR*Rows*Depth",
          paths="ORIGINAL P5lb SafePort WaitBlit physical BACK",
          no_public_clear=True,OS_DMA="MODELED",BCD="NOT EXECUTED"),
          flush=True)
    return count

if __name__=="__main__":
    check()
