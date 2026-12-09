#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5lo private DIRTY/READY recovery CPU: exact MC68020 source, OS modeled."""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import emit,ENTRY,BUSY
from m19_g5_p5ln_b8_clear_back_128_emit import emit as emit_p5ln
from m19_b8_page_manager_emit import R as B8
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY
from test_m19_g5_p5ln_b8_clear_back_128_cpu import loaded as loaded_p5ln
from test_m19_g5_p5lm_open_completion_transaction_cpu import invoke as complete_open
from test_m19_p0j_swap_barrier_gate_a import DB
from test_m19_p0d_safe_bank_blit_native import BM0,BM1
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5ln(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    rd=cb-m.labels["registry_state"]
    cd=cb-m.labels["registry_close_entry"]
    sd=cb-m.labels["guarded_swap_entry"]
    xd=cb-m.labels["guarded_close_entry"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
    old,_,_=emit_p5ln(m.bank_delta,m.guard_delta,rd,cd,sd,xd)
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
        raise AssertionError(("P5lo MC68020 fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.snap_allocs,m.snap_frees)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5lo ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def arm(m,status):
    guard=m.entry+m.labels["frame_guard_state"]
    m.put(guard+B5["status"],status)
    m.put(guard+B5["owner"],AMOS)
    m.put(guard+B5["state"],m.real_state)
    m.put(guard+B5["db"],DB)
    m.put(guard+B5["front"],m.get(DB+8))
    m.put(guard+B5["screen"],m.get(m.real_state))
    return guard

def watch_restore_latch(m,guard):
    # Observe the exact native B8 Safe entry before its first instruction.
    # This catches a transient B5 IDLE exposure during a Safe restore.
    states=[]
    entry=m.frame_base+m.frame_labels["b8_service_safe_restore_entry"]
    def observe(_uc,_address,_size,_user_data):
        states.append(m.get(guard+B5["status"]))
    handle=m.uc.hook_add(UC_HOOK_CODE,observe,begin=entry,end=entry)
    return states,handle

def check():
    count=0
    for layout in ("interpreted","compiled"):
        for initial in (DIRTY,READY):
            m,meta=loaded(layout)
            assert meta["slots"]==128
            assert invoke(m)==0
            assert complete_open(m)==1
            assert m.page("capture")==1
            root=m.b8root()
            assert m.get(root+B8["valid"])==2
            old_back=m.bitmap_bytes(1)
            old_front=m.bitmap_bytes(0)
            m.uc.mem_write(m.get(BM1+8),bytes([0xa5])*16)
            guard=arm(m,initial)
            assert invoke(m,owner=AMOS+0x2000)==0
            assert m.get(guard)==initial
            seen,hook=watch_restore_latch(m,guard)
            assert invoke(m)==1
            m.uc.hook_del(hook)
            assert seen==[BUSY],('B5 exposed during restore',seen)
            assert m.bitmap_bytes(1)==old_back
            assert m.bitmap_bytes(0)==old_front
            assert all(m.get(guard+off)==0 for off in range(0,24,4))
            assert m.island_allocs==1 and len(m.snap_allocs)==2
            count+=10

            # Set the opposite physical back, recapture and recover.
            m.put(DB+8,1)
            assert m.page("capture")==1
            old_back0=m.bitmap_bytes(0)
            old_front1=m.bitmap_bytes(1)
            m.uc.mem_write(m.get(BM0+8),bytes([0x5a])*16)
            guard=arm(m,initial)
            assert invoke(m)==1
            assert m.bitmap_bytes(0)==old_back0
            assert m.bitmap_bytes(1)==old_front1
            assert m.get(guard)==0
            count+=5

        # No valid snapshot: reject without unlocking B5.
        no,_=loaded(layout)
        assert complete_open(no)==1
        g=arm(no,DIRTY)
        assert invoke(no)==0 and no.get(g)==DIRTY
        assert no.get(no.b8root()+B8["valid"])==0
        count+=3

        # Guard belongs to a stale physical front: reject without edits.
        stale,_=loaded(layout)
        assert complete_open(stale)==1
        assert stale.page("capture")==1
        g=arm(stale,READY)
        stale.put(g+B5["front"],1)
        assert invoke(stale)==0 and stale.get(g)==READY
        count+=2

        # A stale epoch or another P5k callback is not recoverable.
        epoch,_=loaded(layout)
        assert complete_open(epoch)==1
        assert epoch.page("capture")==1
        g=arm(epoch,DIRTY)
        epoch.put(epoch.p5lbroot()+4,
                  epoch.get(epoch.p5lbroot()+4)+1)
        assert invoke(epoch)==0 and epoch.get(g)==DIRTY
        count+=2

        # Failure after temporary unarm is conservative: DIRTY remains.
        fail,_=loaded(layout)
        assert complete_open(fail)==1
        assert fail.page("capture")==1
        g=arm(fail,READY)
        # B8 Safe acquisition only calls GetMsg while DB pending Safe
        # bit0 is set; m.safe=False alone does not inject a failure.
        fail.safe=False
        fail.put(DB+20,3)
        seen,hook=watch_restore_latch(fail,g)
        assert invoke(fail)==0 and fail.get(g)==DIRTY
        fail.uc.hook_del(hook)
        assert seen==[BUSY],('Safe failure must remain non-IDLE',seen)
        assert fail.get(fail.real_state)!=0
        assert fail.island_frees==0
        count+=3

        # A concurrent/reentrant recovery sees BUSY, not a clean IDLE.
        busy,_=loaded(layout)
        assert complete_open(busy)==1
        assert busy.page("capture")==1
        g=arm(busy,BUSY)
        assert invoke(busy)==0 and busy.get(g)==BUSY
        assert busy.island_frees==0
        count+=2

    print("G5_P5LO_PRIVATE_128_B8_CLEAR_GUARD_RECOVERY_MC68020_CPU_PASS",
          count,dict(placements=2,objects=128,pages=2,
          statuses=["DIRTY","READY"],guard="source B7 + P5k + B8",
          success="BUSY DURING SAFE BACK RESTORE THEN B5 RESET",
          failure="DIRTY; NO SWAP",OS_DMA="MODELED",
          public="UNBOUND",BCD="NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
