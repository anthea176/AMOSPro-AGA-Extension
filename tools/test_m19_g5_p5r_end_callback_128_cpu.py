#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5r source B7 End hook and post-End 128-retirement MC68020 CPU model.

B7 End registration is deliberately staged: the test puts the EXACT B7
source callback into the pair as the future owner would after B7 Draw.
No public Open integration, actual AMOS Runtime B, true Compiler C or
physical DMA is inferred from this OS-mocked CPU execution.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5r_end_callback_128_emit import (
    emit,END_ARM,END_CALLBACK,POST_RECOVER,END1,END2,
)
from m19_g5_p5q_close_guard_128_emit import emit as emit_p5q
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY
from test_m19_p0j_swap_barrier_gate_a import DB
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import BUSY
from test_m19_g5_p5q_close_guard_128_cpu import loaded as loaded_p5q
from test_m19_g5_p5lm_open_completion_transaction_cpu import invoke as complete_open
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import arm as arm_guard
from test_m5_generic import AMOS,DR,AR,STACK,STOP,GFX
from test_m19_g5_p5lb_two_page_cpu import Combined

# The default P5lb CPU fixture has no pending-End WaitTOF model because
# its older tests never exercised the OS timeout loop. Supply ONLY this
# graphics.library LVO in the P5r test process; do not change production
# code, historical unit fixtures or genuine native timeout semantics.
_PREVIOUS_P5LB_OS_CALL=Combined.os_call
def _p5r_os_waittof(self,uc,address,size,user):
    if address==GFX-270:
        self.p5r_waittof_calls=getattr(self,"p5r_waittof_calls",0)+1
        return self._os_return(0)
    return _PREVIOUS_P5LB_OS_CALL(self,uc,address,size,user)
Combined.os_call=_p5r_os_waittof

def loaded(layout):
    m,_=loaded_p5q(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    deltas=tuple(cb-m.labels[k] for k in (
        "registry_state","registry_close_entry",
        "guarded_swap_entry","guarded_close_entry","b7_end_entry"))
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,*deltas)
    old,_,_=emit_p5q(m.bank_delta,m.guard_delta,*deltas[:4])
    assert raw.startswith(old) and labels[END_ARM]==len(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def invoke(m,label,*,owner=AMOS,count=90000000,callback=False):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[label],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("P5r MC68020 End fault",label,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-16:],m.snap_allocs,m.snap_frees)) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for r,value in before.items():
        if callback or r not in (DR[2],DR[3]):
            assert m.uc.reg_read(r)==value,("P5r End ABI",label,r)
    if callback:return None
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def callbacks(m):return (m.get(AMOS+END1),m.get(AMOS+END2))
def b7_callback(m):return m.entry+m.labels["b7_end_entry"]
def p5r_callback(m):return m.frame_base+m.frame_labels[END_CALLBACK]
def seed_b7(m):
    # This simulates the *source-authenticated* B7 End hook having been
    # installed by the existing B7 Draw path (not P5r's private Open).
    end=b7_callback(m)
    assert m.get(end)==0x48e7fffe
    m.put(AMOS+END1,end)
    m.put(AMOS+END2,end)
    return end

def still_live(m):
    assert m.get(m.real_state)!=0
    assert m.island_live and m.island_frees==0
    assert len(m.snap_allocs)==2 and not m.snap_frees

def retired(m):
    assert m.get(m.real_state)==0
    assert not m.island_live and m.island_frees==1
    assert not m.snap_allocs and len(m.snap_frees)==2
    assert m.get(m.frame_base+m.frame_labels["p5r_end_root"])==0

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128
        assert invoke(m,END_ARM)==0
        assert complete_open(m)==1
        still_live(m)
        # Default original AGA callback is NOT auto replaced.
        initial=callbacks(m)
        assert invoke(m,END_ARM)==0 and callbacks(m)==initial
        b7=seed_b7(m)
        assert invoke(m,END_ARM,owner=AMOS+0x2000)==0
        assert callbacks(m)==(b7,b7)
        assert invoke(m,END_ARM)==1
        assert callbacks(m)==(p5r_callback(m),)*2
        assert invoke(m,END_ARM)==0 # no duplicate registration
        still_live(m)
        count+=10

        # A foreign or a half-patched pair cannot be captured.
        foreign,_=loaded(layout)
        assert complete_open(foreign)==1
        seed_b7(foreign)
        foreign.put(AMOS+END2,0x123450)
        assert invoke(foreign,END_ARM)==0
        assert callbacks(foreign)==(b7_callback(foreign),0x123450)
        still_live(foreign)
        count+=4

        # A known source hook but unsafe B5 state must fail even before
        # our callback registration. No premature End/free.
        for value in (DIRTY,READY,BUSY):
            blocked,_=loaded(layout)
            assert complete_open(blocked)==1
            b7=seed_b7(blocked)
            g=arm_guard(blocked,value)
            assert invoke(blocked,END_ARM)==0
            assert callbacks(blocked)==(b7,b7)
            assert blocked.get(g+B5["status"])==value
            still_live(blocked)
            count+=5

        # Callback ownership and the exact installed AMOS pair matter.
        m.put(AMOS+END2,b7)
        invoke(m,END_CALLBACK,callback=True)
        assert callbacks(m)==(p5r_callback(m),b7)
        still_live(m)
        m.put(AMOS+END2,p5r_callback(m))
        invoke(m,END_CALLBACK,owner=AMOS+0x2000,callback=True)
        assert callbacks(m)==(p5r_callback(m),)*2
        still_live(m)
        count+=6

        # Fail-close BUSY/reentrancy guard at callback entry.
        g=arm_guard(m,BUSY)
        invoke(m,END_CALLBACK,callback=True)
        assert callbacks(m)==(p5r_callback(m),)*2
        still_live(m)
        for off in range(0,24,4):
            m.put(g+off,0)
        count+=3

        # ORIGINAL source B7 End callback (with OS modeled): if End is
        # genuinely successful, release two snapshots + P5d/P5k once.
        # If B7 refuses, P5r must keep its owner and callback retriable.
        invoke(m,END_CALLBACK,callback=True)
        # REQUIRED: in the normal ready-Safe/Disp fixture, this must be
        # the ACTUAL source B7/P0c/AGA End path, not just a pending
        # no-op with a still-live screen and an unchanged callback.
        assert m.get(m.real_state)==0, ("P5r End never closed screen",
            layout,callbacks(m),m.calls[-16:],m.snap_allocs,m.snap_frees)
        retired(m)
        assert callbacks(m)==(m.old_end,m.old_end),(
            "original B7 End failed to restore AGA callback pair",layout,
            callbacks(m),m.old_end)
        assert invoke(m,POST_RECOVER)==0
        invoke(m,END_CALLBACK,callback=True)
        assert len(m.snap_frees)==2 and m.island_frees==1
        count+=8

        # Source B7 End must not destroy B8 or P5d if Safe/Disp replies
        # are still outstanding. It should restore the registered P5r
        # End callback ONLY while the actual screen remains live.
        pending,_=loaded(layout)
        assert complete_open(pending)==1
        seed_b7(pending)
        assert invoke(pending,END_ARM)==1
        pending.safe=False
        pending.put(DB+20,3)
        invoke(pending,END_CALLBACK,callback=True)
        still_live(pending)
        assert getattr(pending,"p5r_waittof_calls",0)>0,(
            "Safe/Disp timeout never entered original B7 native WaitTOF")
        assert callbacks(pending)==(p5r_callback(pending),)*2,(
            "P5r did not rearm End on pending Safe/Disp",layout,
            callbacks(pending),pending.calls[-16:])
        # Permit mocked OS notifications on the second attempt; the
        # ORIGINAL source B7/P0c/AGA End should now finish the job.
        pending.safe=True
        invoke(pending,END_CALLBACK,callback=True)
        retired(pending)
        assert callbacks(pending)==(pending.old_end,pending.old_end)
        assert invoke(pending,POST_RECOVER)==0
        count+=9

        # Source B7 End cleanup may already be finished but B8 retirement
        # still pending. Never free while Screen* remains non-NULL.
        recover,_=loaded(layout)
        assert complete_open(recover)==1
        seed_b7(recover)
        assert invoke(recover,END_ARM)==1
        assert invoke(recover,POST_RECOVER)==0
        still_live(recover)
        # Emulate only the OS-owned Screen=NULL postcondition of an
        # ALREADY completed historical End; no fake B7 End claim.
        recover.put(recover.real_state,0)
        # A dead Screen alone is NOT enough while our P5r callback is
        # still installed: the original End must have restored the
        # source-authenticated AGA callback pair, never foreign hooks.
        assert invoke(recover,POST_RECOVER)==0
        assert recover.island_live and len(recover.snap_allocs)==2
        recover.put(AMOS+END1,recover.old_end)
        assert invoke(recover,POST_RECOVER)==0 # half-patched pair
        assert recover.island_live
        recover.put(AMOS+END2,recover.old_end)
        assert invoke(recover,POST_RECOVER)==1
        retired(recover)
        assert callbacks(recover)==(recover.old_end,recover.old_end)
        assert invoke(recover,POST_RECOVER)==0
        assert len(recover.snap_frees)==2 and recover.island_frees==1
        count+=11

    print("G5_P5R_STAGED_PRIVATE_B7_END_CALLBACK_128_MC68020_CPU_PASS",count,dict(
        placements=2,objects=128,snapshots=2,
        arm="ONLY SOURCE B7 END PAIR, B5 IDLE, P5d/B8 SAME OWNER",
        callback="B7 REAL END FIRST; P5lb POSTCLOSE AFTER",
        pending="REARM ONLY EXACT B7 PAIR, ZERO FREE BEFORE SCREEN NULL",
        foreign="REJECTED",public="UNBOUND / REGISTER NOT WIRED TO OPEN",
        B5="DIRTY/READY/BUSY REFUSED (STAGED)",
        OS_DMA="MODELED",BCD="NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
