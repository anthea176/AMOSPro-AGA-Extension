#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5t-b real source MC68020 End for valid B5 DIRTY/READY, OS modeled.

Third AP20 native group, no public End token. After P5s Open registers
P5r, private ARM switches both A5 End pointers to P5t-b. Real AMOS End
callback then calls original B7/P0c/AGA End (never P5q Close) and retires
the one B8/P5d/P5k owner AFTER original Screen*=NULL. OS/DMA mocked.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from m19_g5_p5tb_dirty_ready_end_128_emit import (
    emit,ARM,CALLBACK,CLOSE,RECOVER,ROOT,R
)
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import BUSY
from test_m19_g5_p5t_private_close_split_128_cpu import loaded as loaded_p5ta
from test_m19_g5_p5r_end_callback_128_cpu import (
    callbacks,p5r_callback,retired,still_live,invoke as invoke_p5r,
    END_CALLBACK
)
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import arm as arm_guard
from test_m19_p0j_swap_barrier_gate_a import DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP

BASE={"interpreted":0xe60000,"compiled":0xe80000}

def loaded(layout):
    m,_=loaded_p5ta(layout)
    raw,labels,meta=emit()
    assert raw and len(raw)<32766 and labels[ROOT]+12==len(raw)
    m.p5tb_base=BASE[layout]
    m.p5tb_labels=labels
    m.uc.mem_write(m.p5tb_base,raw)
    m.uc.ctl_remove_cache(m.p5tb_base,m.p5tb_base+len(raw))
    return m,meta

def invoke(m,name,*,owner=AMOS,count=2500000,callback=False,use_slot=True):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x114400+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    prev={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    target=m.p5tb_base+m.p5tb_labels[name]
    if callback and use_slot:
        assert name==CALLBACK
        assert m.get(AMOS+0x1cc)==target, "AMOS End slot not truly armed"
        assert m.get(AMOS+0x1d0)==target
        target=m.get(AMOS+0x1cc)
    try:
        m.uc.emu_start(target,STOP,count=count)
    except Exception as exc:
        raise AssertionError(("P5t-b MC68020 fault",name,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.snap_allocs,m.snap_frees)) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in prev.items():
        if callback or reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==val,("P5t-b AMOS ABI",name,reg)
    if callback:return None
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def arm_open(layout):
    m,meta=loaded(layout)
    assert m.p5tb_labels[CALLBACK]>m.p5tb_labels[ARM]
    assert m.p5tb_labels[ROOT]>m.p5tb_labels[RECOVER]
    assert m.get(m.p5tb_base+m.p5tb_labels[ROOT])==0
    assert invoke(m,ARM)==0
    from test_m19_g5_p5s_open_end_handoff_128_cpu import invoke as source_open
    assert source_open(m)==1
    assert callbacks(m)==(p5r_callback(m),)*2
    assert invoke(m,ARM)==1
    cb=m.p5tb_base+m.p5tb_labels[CALLBACK]
    assert callbacks(m)==(cb,cb)
    assert invoke(m,ARM)==0, "double arm must refuse"
    assert len(m.snap_allocs)==2 and m.island_allocs==1
    return m

def bridges(m):
    p=m.p5tb_base+m.p5tb_labels[CALLBACK]
    assert callbacks(m)==(p,p)
    assert m.get(m.p5tb_base+m.p5tb_labels[ROOT]+R["owner"])==AMOS
    still_live(m)

def done(m):
    retired(m)
    assert callbacks(m)==(m.old_end,m.old_end)
    root=m.p5tb_base+m.p5tb_labels[ROOT]
    assert all(m.get(root+off)==0 for off in R.values())
    assert len(m.snap_frees)==2 and m.island_frees==1
    assert invoke(m,RECOVER)==0
    assert invoke(m,CLOSE)==0
    assert len(m.snap_frees)==2 and m.island_frees==1

def check():
    count=0
    raw,labels,meta=emit()
    assert meta["prior_close_bytes"]==1312
    assert raw.startswith(__import__("m19_g5_p5t_private_close_split_128_emit").emit()[0])
    count+=3
    for layout in ("interpreted","compiled"):
        # Original P5r source unchanged, the new ARM must be requested
        # only after the actual source P5s Open completion.
        m=arm_open(layout)
        assert meta["slots"]==128
        invoke(m,CALLBACK,callback=True)
        done(m)
        count+=12

        # Real B7/P0c original End, for BOTH latched frame states.
        for status in (DIRTY,READY):
            m=arm_open(layout)
            guard=arm_guard(m,status)
            # Instrument ACTUAL executed entry PCs, not the fixture's
            # optional OS-call log: B7/P0c/AGA End are native code.
            visits=[]
            paths=(m.entry+m.labels["b7_end_entry"],
                   m.entry+m.labels["program_end_bridge_entry"],
                   m.old_end)
            for address in paths:
                m.uc.hook_add(UC_HOOK_CODE,
                    lambda uc,pc,size,user: visits.append(pc),
                    begin=address,end=address)
            invoke(m,CALLBACK,callback=True)
            done(m)
            assert all(m.get(guard+o)==0 for o in range(0,24,4))
            assert all(pc in visits for pc in paths),(
                "real source B7/P0c/AGA End path not executed",
                layout,status,paths,visits[-12:])
            count+=9

        # B5 BUSY and unknown must not run OS End or touch callbacks,
        # snapshots or root. Fix the guard and then allow normal End.
        for status in (BUSY,4):
            m=arm_open(layout)
            guard=arm_guard(m,status)
            # When blocked, invoke the exact callback pointer.
            invoke(m,CALLBACK,callback=True)
            bridges(m)
            assert m.get(guard+B5["status"])==status
            assert not m.snap_frees
            for off in range(0,24,4):m.put(guard+off,0)
            invoke(m,CALLBACK,callback=True)
            done(m)
            count+=8

        # Stale READY physical guard rejects without mutating End, then
        # corrected owner-context passes and releases exactly twice.
        stale=arm_open(layout)
        g=arm_guard(stale,READY)
        old=stale.get(g+B5["front"])
        stale.put(g+B5["front"],old^1)
        invoke(stale,CALLBACK,callback=True)
        bridges(stale)
        assert stale.get(g+B5["front"])==old^1
        stale.put(g+B5["front"],old)
        invoke(stale,CALLBACK,callback=True)
        done(stale)
        count+=8

        # Callback pair foreign or half-patched: direct invocation of
        # the same private code refuses and does not clobber foreign End.
        foreign=arm_open(layout)
        old=foreign.get(AMOS+0x1d0)
        foreign.put(AMOS+0x1d0,foreign.old_end)
        # no "callback=True" because deliberately half-patched.
        invoke(foreign,CALLBACK,callback=True,use_slot=False)
        assert callbacks(foreign)==(old,foreign.old_end)
        still_live(foreign)
        foreign.put(AMOS+0x1d0,old)
        invoke(foreign,CALLBACK,callback=True)
        done(foreign)
        count+=8

        # Foreign AMOS owner may not invoke the protected End callback.
        owner=arm_open(layout)
        invoke(owner,CALLBACK,owner=AMOS+0x1000,callback=True)
        bridges(owner)
        invoke(owner,CALLBACK,callback=True)
        done(owner)
        count+=7

        # Pending Safe/Disp: actual B7 attempts End, calls WaitTOF,
        # re-arms private End only while Screen is live. Retry closes.
        pending=arm_open(layout)
        g=arm_guard(pending,READY)
        pending.safe=False
        pending.put(DB+20,3)
        invoke(pending,CALLBACK,callback=True)
        assert getattr(pending,"p5r_waittof_calls",0)>0
        bridges(pending)
        assert pending.get(g+B5["status"])==READY
        assert not pending.snap_frees
        pending.safe=True
        invoke(pending,CALLBACK,callback=True)
        done(pending)
        count+=10

        # Explicit Close remains reachable through the SAME new pair:
        # delegate to exact P5t-a code copied as an immutable prefix.
        for status in (0,DIRTY,READY):
            close=arm_open(layout)
            if status:arm_guard(close,status)
            assert invoke(close,CLOSE)==1
            done(close)
            count+=7

        # Close BUSY remains refused, then succeeds on recovery.
        close_busy=arm_open(layout)
        g=arm_guard(close_busy,BUSY)
        assert invoke(close_busy,CLOSE)==0
        bridges(close_busy)
        for off in range(0,24,4):close_busy.put(g+off,0)
        assert invoke(close_busy,CLOSE)==1
        done(close_busy)
        count+=6

        # Real post-End recovery service never calls End again.
        # Only an ALREADY closed Screen and original End pair qualify.
        recover=arm_open(layout)
        assert invoke(recover,RECOVER)==0
        recover.put(recover.real_state,0)
        assert invoke(recover,RECOVER)==0  # P5t-b still armed
        recover.put(AMOS+0x1cc,recover.old_end)
        assert invoke(recover,RECOVER)==0  # half-patched
        recover.put(AMOS+0x1d0,recover.old_end)
        assert invoke(recover,RECOVER)==1
        done(recover)
        count+=10

    print("G5_P5TB_PRIVATE_128_END_DIRTY_READY_MC68020_CPU_PASS",count,dict(
        two_placements=True,slots=128,snapshots=2,
        real_end="SOURCE B7/P0c/AGA End, NOT Screen Close",
        allowed="IDLE/valid DIRTY/READY, no premature B5 clear",
        refused="BUSY/unknown/stale B5/foreign End/wrong owner",
        retries="B7 SafePort/WaitTOF pending, rearm only live Screen",
        close="P5t-a byte-exact private Close through same End bridge",
        recovery="source P5r P5lb AFTER original AGA callbacks",
        public="NO AP20 TOKENS; NOT INSTALLABLE",
        Gates="OS/DMA MODELED, B/C/D NOT RUN"),flush=True)
    return count

if __name__=="__main__":
    check()
