#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual 68020 P5z post-P5s Open ARM and guarded Close rollback.

P5s source Open completion, P5tb ARM, byte-exact P5t-a rollback, and
P5y public-shaped Close are executed as native MC68020 bytes by Unicorn,
with mocked OS/Blitter. Two relocations are CPU MODELS, NOT Gate B/C.
Original AGA Screen Open is already done in the harness, not replayed.
"""
from __future__ import annotations

from m19_g5_p5z_open_arm_rollback_128_emit import emit,ENTRY
from m19_g5_p5y_public_close_128_emit import emit as emit_p5y
from m19_g5_p5tb_dirty_ready_end_128_emit import CALLBACK,ROOT as TB_ROOT,R as TB_R
from m19_g5_p5x_auto_update_swap_128_emit import MODE
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import BUSY
from test_m19_g5_p5y_public_close_128_cpu import (
    loaded as loaded_p5y, close as close_p5y, mode_root,
)
from test_m19_g5_p5x_auto_update_swap_128_cpu import invoke as invoke_p5x
from test_m19_g5_p5s_open_end_handoff_128_cpu import invoke as source_open
from test_m19_g5_p5tb_dirty_ready_end_128_cpu import (
    invoke as invoke_tb,done as done_tb,
)
from test_m19_g5_p5r_end_callback_128_cpu import callbacks,p5r_callback
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import arm as arm_guard
from test_m19_p0j_swap_barrier_gate_a import DB,DIRTY,READY
from test_m5_generic import AMOS

MODELS=("interpreted","compiled")


def add_post_open(m):
    raw,labels,meta=emit()
    old,previous,_=emit_p5y()
    assert raw.startswith(old) and labels[ENTRY]==len(old)
    assert meta["entry_offset"]==len(old)
    # Append only! P5tb's mutable source root lives inside the prefix;
    # rewriting the native group after ARM would destroy real End state.
    m.uc.mem_write(m.p5tb_base+len(old),raw[len(old):])
    m.uc.ctl_remove_cache(m.p5tb_base+len(old),m.p5tb_base+len(raw))
    m.p5tb_labels=labels
    return m,meta


def loaded(layout):
    m,_=loaded_p5y(layout)
    return add_post_open(m)


def ready(layout):
    m,meta=loaded(layout)
    assert callbacks(m)==(m.old_end,m.old_end)
    assert source_open(m)==1 # ACTUAL P5s, not an Open mock callback
    assert callbacks(m)==(p5r_callback(m),)*2
    assert len(m.snap_allocs)==2 and m.island_allocs==1
    return m,meta


def finalize(m,*,owner=AMOS):
    return invoke_tb(m,ENTRY,owner=owner,count=9000000)


def tb_root(m):
    base=m.p5tb_base+m.p5tb_labels[TB_ROOT]
    return tuple(m.get(base+TB_R[key]) for key in ("owner","p5r","epoch"))


def protected_pair(m):
    target=m.p5tb_base+m.p5tb_labels[CALLBACK]
    return callbacks(m)==(target,target)


def close_and_done(m):
    assert close_p5y(m)
    done_tb(m)
    assert mode_root(m)==(0,0,0)


def check():
    native,labels,meta=emit()
    assert native==emit()[0]
    assert meta["p5y_native_sha256"]==emit_p5y()[2]["sha256"]
    assert meta["installable"] is False
    count=4

    for layout in MODELS:
        # Without source P5s completion, P5tb ARM and P5t-a rollback
        # both refuse: never take down a legacy/foreign Open.
        empty,_=loaded(layout)
        assert finalize(empty)==0
        assert empty.get(empty.real_state)!=0
        assert callbacks(empty)==(empty.old_end,empty.old_end)
        assert not empty.snap_allocs and not empty.snap_frees
        assert empty.island_allocs==0 and empty.island_frees==0
        assert tb_root(empty)==(0,0,0)
        count+=7

        # Successful complete P5s->P5tb ARM, then Bob128 and P5y Close.
        success,_=ready(layout)
        assert finalize(success)==1
        assert protected_pair(success)
        assert tb_root(success)[0]==AMOS
        assert finalize(success)==0 # double ARM must not force Close
        assert protected_pair(success)
        assert not success.snap_frees
        assert invoke_p5x(success,MODE,mode=1)==1
        assert success.run_select(10)==1
        assert success.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        close_and_done(success)
        assert len(success.snap_frees)==2 and success.island_frees==1
        count+=12

        # ARM refuses when a legitimate B5 frame is already DIRTY or
        # READY; byte-exact P5t-a guarded Close is allowed to retire.
        for state in (DIRTY,READY):
            rollback,_=ready(layout)
            guard=arm_guard(rollback,state)
            assert rollback.get(guard)==state
            assert finalize(rollback)==0 # even rollback success is 0
            assert rollback.get(rollback.real_state)==0
            assert callbacks(rollback)==(rollback.old_end,rollback.old_end)
            assert len(rollback.snap_frees)==2
            assert rollback.island_frees==1
            assert tb_root(rollback)==(0,0,0)
            done_tb(rollback)
            count+=8

        # BUSY is neither an admissible ARM state nor an admissible
        # Close/rollback state. Preserve screen and both snapshots.
        busy,_=ready(layout)
        guard=arm_guard(busy,BUSY)
        p5r_pair=callbacks(busy)
        assert finalize(busy)==0
        assert busy.get(guard)==BUSY
        assert callbacks(busy)==p5r_pair
        assert busy.get(busy.real_state)!=0
        assert not busy.snap_frees and busy.island_frees==0
        assert tb_root(busy)==(0,0,0)
        for offset in range(0,24,4):
            busy.put(guard+offset,0)
        assert finalize(busy)==1
        assert protected_pair(busy)
        close_and_done(busy)
        count+=10

        # Half-patched End is foreign to both ARM and P5t-a Close.
        # Neither action overwrites it; a restored P5r pair can ARM.
        half,_=ready(layout)
        expected=p5r_callback(half)
        half.put(AMOS+0x1d0,half.old_end)
        assert finalize(half)==0
        assert callbacks(half)==(expected,half.old_end)
        assert not half.snap_frees
        assert half.get(half.real_state)!=0
        half.put(AMOS+0x1d0,expected)
        assert finalize(half)==1
        assert protected_pair(half)
        close_and_done(half)
        count+=8

        # Wrong A5 owner is refused by both P5tb ARM and P5t-a Close.
        foreign,_=ready(layout)
        assert finalize(foreign,owner=AMOS+0x1000)==0
        assert callbacks(foreign)==(p5r_callback(foreign),)*2
        assert not foreign.snap_frees and foreign.island_frees==0
        assert finalize(foreign)==1
        close_and_done(foreign)
        count+=5

        # Safe/Disp timeout on a rollback leaves the P5r owner and
        # snapshots live, and does NOT fabricate ARM success.
        pending,_=ready(layout)
        guard=arm_guard(pending,DIRTY)
        pending.safe=False
        pending.put(DB+20,3)
        assert finalize(pending)==0
        assert pending.get(pending.real_state)!=0
        assert callbacks(pending)==(p5r_callback(pending),)*2
        assert pending.get(guard)==DIRTY
        assert not pending.snap_frees and pending.island_frees==0
        pending.safe=True
        assert finalize(pending)==0
        assert pending.get(pending.real_state)==0
        assert len(pending.snap_frees)==2 and pending.island_frees==1
        done_tb(pending)
        count+=9

        # P5s itself rolls back an allocation failure BEFORE P5z;
        # P5z must refuse and not do another OS Close/FreeMem.
        fail,_=loaded(layout)
        fail.fail_snap_at=2
        assert source_open(fail)==0
        assert fail.get(fail.real_state)==0
        assert fail.island_allocs==fail.island_frees==1
        assert len(fail.snap_frees)==1
        frees_before=(len(fail.snap_frees),fail.island_frees)
        assert finalize(fail)==0
        assert (len(fail.snap_frees),fail.island_frees)==frees_before
        assert tb_root(fail)==(0,0,0)
        count+=7

    print("G5_P5Z_128_PRIVATE_AFTER_OPEN_ARM_ROLLBACK_MC68020_CPU_PASS",
          count,dict(two_placements=True,slots=128,snapshots=2,
          native_bytes=len(native),native_sha256=meta["sha256"],
          success="P5s completed -> P5tb ARM -> P5y Close/End",
          rollback="exact P5t-a guarded Close when ARM refuses",
          fail_closed="BUSY/foreign/half-patched/timeout no premature FreeMem",
          ABI="D0-D7/A0-A6 preserved except numeric D2/D3; A3 unchanged",
          public="ORIGINAL OPEN UNBOUND; PRIVATE ONLY NOT INSTALLABLE",
          Gates="MC68020 CPU, OS/DMA modeled; B/C/D NOT RUN"),flush=True)
    return count


if __name__=="__main__":
    check()
