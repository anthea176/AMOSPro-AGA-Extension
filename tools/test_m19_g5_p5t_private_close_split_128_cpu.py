#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5t independent AP20-group MC68020 guarded Close, OS/DMA model.

The tested code is an isolated source-emitted MC68020 unit. It calls
P5q across AP20 units ONLY via the installed original P5r callback and
exact pinned native offset, with all checks performed by real 68k
instructions. All source P5s/P5r/P5q code remains byte-exact.

These two CPU placements DO NOT mean real AMOS Runtime B, Compiler C
or physical Amiga Gate D. No installed Library or public tokens.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from m19_g5_p5t_private_close_split_128_emit import emit,ENTRY
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import BUSY
from test_m19_g5_p5s_open_end_handoff_128_cpu import (
    loaded as loaded_p5s,invoke as open_p5s
)
from test_m19_g5_p5r_end_callback_128_cpu import (
    invoke as invoke_p5r,END_CALLBACK,callbacks,p5r_callback,
    retired,still_live,
)
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import arm as arm_guard
from test_m19_p0j_swap_barrier_gate_a import DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP

BASE={"interpreted":0xe20000,"compiled":0xe40000}

def loaded(layout):
    m,_=loaded_p5s(layout)
    raw,labels,meta=emit()
    assert labels[ENTRY]==0 and 0<len(raw)<8192
    m.p5t_base=BASE[layout]
    m.p5t_labels=labels
    m.uc.mem_write(m.p5t_base,raw)
    m.uc.ctl_remove_cache(m.p5t_base,m.p5t_base+len(raw))
    return m,meta

def invoke(m,*,owner=AMOS,count=12000000):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x114400+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    prev={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.p5t_base+m.p5t_labels[ENTRY],STOP,count=count)
    except Exception as e:
        raise AssertionError(("P5t split MC68020 fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-16:],m.snap_allocs,m.snap_frees)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==val,("P5t AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def open_ready(layout):
    m,meta=loaded(layout)
    assert open_p5s(m)==1
    assert callbacks(m)==(p5r_callback(m),)*2
    still_live(m)
    return m,meta

def closed(m):
    retired(m)
    assert callbacks(m)==(m.old_end,m.old_end)
    assert m.get(m.frame_base+m.frame_labels["p5k_registration_state"])==0
    assert len(m.snap_frees)==2 and m.island_frees==1
    assert invoke(m)==0 # no second Close/FreeMem
    assert len(m.snap_frees)==2 and m.island_frees==1

def check():
    count=0
    raw,labels,meta=emit()
    assert meta["base_p5s_native_bytes"]==32204
    assert meta["bytes"]==len(raw)
    assert meta["source_deltas"]["close"]<0
    assert meta["source_deltas"]["root"]>0
    count+=5
    for layout in ("interpreted","compiled"):
        # No P5r hook: never claim/close a screen opened by a stranger.
        empty,_=loaded(layout)
        assert invoke(empty)==0 and empty.get(empty.real_state)!=0
        assert empty.island_frees==0
        count+=3

        for status in (0,DIRTY,READY):
            m,_=open_ready(layout)
            guard=None
            if status:
                guard=arm_guard(m,status)
            assert invoke(m)==1,("P5t source P5q Close",layout,status)
            closed(m)
            if guard is not None:
                assert all(m.get(guard+off)==0 for off in range(0,24,4))
            invoke_p5r(m,END_CALLBACK,callback=True)
            assert len(m.snap_frees)==2 and m.island_frees==1
            count+=8

        # B5 BUSY cannot be bypassed to free live DMA.
        busy,_=open_ready(layout)
        g=arm_guard(busy,BUSY)
        assert invoke(busy)==0
        assert busy.get(g+B5["status"])==BUSY
        assert callbacks(busy)==(p5r_callback(busy),)*2
        still_live(busy)
        for off in range(0,24,4):busy.put(g+off,0)
        assert invoke(busy)==1
        closed(busy)
        count+=9

        # Wrong owner cannot swap callbacks, close OS or free snapshots.
        foreign,_=open_ready(layout)
        assert invoke(foreign,owner=AMOS+0x1000)==0
        still_live(foreign)
        assert callbacks(foreign)==(p5r_callback(foreign),)*2
        assert invoke(foreign)==1
        closed(foreign)
        count+=7

        # Foreign/half-patched hooks are never modified.
        pair,_=open_ready(layout)
        cb=p5r_callback(pair)
        pair.put(AMOS+0x1d0,pair.old_end)
        assert invoke(pair)==0
        assert callbacks(pair)==(cb,pair.old_end)
        still_live(pair)
        pair.put(AMOS+0x1d0,cb)
        assert invoke(pair)==1
        closed(pair)
        count+=7

        # Unknown B5 status must refuse before callbacks are modified.
        unknown,_=open_ready(layout)
        g=arm_guard(unknown,4)
        assert invoke(unknown)==0
        assert callbacks(unknown)==(p5r_callback(unknown),)*2
        still_live(unknown)
        for off in range(0,24,4):unknown.put(g+off,0)
        assert invoke(unknown)==1
        closed(unknown)
        count+=7

        # Forged READY physical identity is rejected by source P5q even
        # though the P5t fast preflight only checks the status range.
        stale,_=open_ready(layout)
        g=arm_guard(stale,READY)
        old=stale.get(g+B5["front"])
        stale.put(g+B5["front"],old^1)
        assert invoke(stale)==0
        assert stale.get(g+B5["status"])==READY
        assert callbacks(stale)==(p5r_callback(stale),)*2
        still_live(stale)
        stale.put(g+B5["front"],old)
        assert invoke(stale)==1
        closed(stale)
        count+=8

        # Original B7/OS Close times out with outstanding Safe/Disp:
        # Keep BOTH snapshots and P5r End for a later successful Close.
        pending,_=open_ready(layout)
        pending.safe=False
        pending.put(DB+20,3)
        assert invoke(pending)==0
        assert getattr(pending,"p5r_waittof_calls",0)>0
        still_live(pending)
        assert callbacks(pending)==(p5r_callback(pending),)*2
        pending.safe=True
        assert invoke(pending)==1
        closed(pending)
        count+=8

        # Epoch mismatch must not route to P5q or mutate End slots.
        epoch,_=open_ready(layout)
        root=epoch.p5lbroot()
        old=epoch.get(root+4)
        epoch.put(root+4,old+1)
        assert invoke(epoch)==0
        assert callbacks(epoch)==(p5r_callback(epoch),)*2
        still_live(epoch)
        epoch.put(root+4,old)
        assert invoke(epoch)==1
        closed(epoch)
        count+=7

        # Forged P5r callback prologue: source ownership is no longer
        # reliable and even a valid P5k owner must not be retired.
        forged,_=open_ready(layout)
        cb=p5r_callback(forged)
        start=bytes(forged.uc.mem_read(cb,4))
        forged.uc.mem_write(cb,b"\x4e\x71\x4e\x71")
        forged.uc.ctl_remove_cache(cb,cb+4)
        assert invoke(forged)==0
        still_live(forged)
        forged.uc.mem_write(cb,start)
        forged.uc.ctl_remove_cache(cb,cb+4)
        assert invoke(forged)==1
        closed(forged)
        count+=7

    print("G5_P5T_SPLIT_PRIVATE_128_CLOSE_MC68020_CPU_PASS",count,dict(
        two_placements=True,source_group="P5s 263 unchanged",
        new_unit="P5t independent dynamically source-anchored",
        B5="IDLE/valid DIRTY/READY Close PASS; BUSY/unknown refuses",
        AGA_End="restore before original P5q, re-arm only live Screen",
        two_pages="FreeMem exactly once after real B7 Close",
        faults="foreign End/owner, stale epoch/guard, OS Safe/Disp timeout",
        public="NO CLOSE/END REBIND; END DIRTY/READY UNRESOLVED",
        Gates="CPU OS/DMA MODELED; B/C/D NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
