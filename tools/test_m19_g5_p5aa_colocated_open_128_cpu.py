#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual MC68020 CPU: source P5s and P5z COLLOCATED Open completion.

Two independent source-native code blocks are co-located in the CPU
address space and run via the new wrapper's actual BSR.W calls. B7/OS/
Blitter operations are mocked by existing fixtures. No historical
public Screen Open executed, no true Compiler/Runtime/hardware test.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from m19_g5_p5aa_colocated_open_128_emit import (
    emit,source_parts,ENTRY
)
from m19_g5_p5s_open_end_handoff_128_emit import ENTRY as P5S_ENTRY
from m19_g5_p5z_open_arm_rollback_128_emit import ENTRY as P5Z_ENTRY
from m19_g5_p5tb_dirty_ready_end_128_emit import (
    ARM,CALLBACK,ROOT as P5TB_ROOT,R as P5TB_R,
)
from m19_g5_p5x_auto_update_swap_128_emit import MODE
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import BUSY
from test_m19_g5_p5z_open_arm_rollback_128_cpu import (
    loaded as loaded_p5z,protected_pair,close_and_done,tb_root
)
from test_m19_g5_p5y_public_close_128_cpu import (
    mode_root,close as close_p5y
)
from test_m19_g5_p5s_open_end_handoff_128_cpu import invoke as source_open
from test_m19_g5_p5x_auto_update_swap_128_cpu import invoke as invoke_p5x
from test_m19_g5_p5tb_dirty_ready_end_128_cpu import invoke as invoke_tb
from test_m19_g5_p5r_end_callback_128_cpu import (
    callbacks,p5r_callback,retired,
)
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import arm as arm_guard
from test_m19_p0j_swap_barrier_gate_a import DB,DIRTY,READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

MODELS=("interpreted","compiled")


def loaded(layout):
    m,_=loaded_p5z(layout)
    native,labels,meta=emit()
    p5s,source_labels,p5z,zlabels,_,_=source_parts()
    assert native.startswith(p5s+p5z)
    assert m.frame_labels==source_labels
    assert m.p5tb_labels==zlabels
    # The existing P5s fixture has *already* relocated the source
    # RJSR references to its modeled AMOS main library. Preserve that
    # relocated prefix and append the unchanged P5z source bytes and
    # true wrapper in the SAME mapped CPU memory region. Never overwrite
    # a mutable owner root after it has been armed.
    m.uc.mem_write(m.frame_base+len(p5s),native[len(p5s):])
    m.uc.ctl_remove_cache(m.frame_base+len(p5s),m.frame_base+len(native))
    m.p5tb_base=m.frame_base+len(p5s)
    m.p5tb_labels=dict(zlabels)
    m.p5aa_base=m.frame_base
    m.p5aa_labels=labels
    m.p5aa_meta=meta
    return m,meta


def invoke(m,*,owner=AMOS,count=90000000):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x114400+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],m.bridge_ptr)
    saved={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    called=[]
    for label in ("p5s_"+P5S_ENTRY,"p5z_"+P5Z_ENTRY):
        pc=m.p5aa_base+m.p5aa_labels[label]
        called.append((label,pc))
    try:
        m.uc.emu_start(m.p5aa_base+m.p5aa_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5-P5aa CPU colocated native exception",
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),called,
            m.calls[-12:],m.snap_allocs,m.snap_frees)) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in saved.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==val,("G5-P5aa AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def inject_at_p5z(m,value,*,once=True):
    """Inject REAL B5 status just before wrapper enters P5z after P5s."""
    pos=m.p5tb_base+m.p5tb_labels[P5Z_ENTRY]
    hits=[0]
    def mutate(uc,address,size,user):
        hits[0]+=1
        if not once or hits[0]==1:
            guard=arm_guard(m,value)
            assert m.get(guard)==value
    hook=m.uc.hook_add(UC_HOOK_CODE,mutate,begin=pos,end=pos)
    return hook,hits


def check():
    native,labels,meta=emit()
    assert native==emit()[0]
    assert meta["installable"] is False
    assert meta["p5s_bytes"]==32204 and meta["p5z_bytes"]==5390
    assert labels[ENTRY]==37594
    count=6
    for layout in MODELS:
        # Co-located genuine source P5s -> P5z: one ID128 registration,
        # two B8 buffers, actual source B7 End, P5y Close and Auto mode.
        success,_=loaded(layout)
        assert callbacks(success)==(success.old_end,success.old_end)
        visits=[]
        hooks=[]
        for key in ("p5s_"+P5S_ENTRY,"p5z_"+P5Z_ENTRY):
            at=success.p5aa_base+success.p5aa_labels[key]
            def on_pc(uc,pc,size,user):
                visits.append(user)
            hooks.append(success.uc.hook_add(
                UC_HOOK_CODE,on_pc,user_data=key,begin=at,end=at))
        try:
            assert invoke(success)==1
        finally:
            for h in hooks: success.uc.hook_del(h)
        assert visits==["p5s_"+P5S_ENTRY,"p5z_"+P5Z_ENTRY]
        assert protected_pair(success)
        assert tb_root(success)[0]==AMOS
        assert success.island_allocs==1 and len(success.snap_allocs)==2
        assert invoke(success)==0 # repeat never closes the live owner
        assert protected_pair(success)
        assert invoke_p5x(success,MODE,mode=1)==1
        assert success.run_select(10)==1
        assert success.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        close_and_done(success)
        assert mode_root(success)==(0,0,0)
        count+=16

        # No unregistered source P5s callback or post-Open roots accepted:
        # a forged original End pair is not overwritten or closed.
        alien,_=loaded(layout)
        alien.put(AMOS+0x1d0,alien.old_end+4)
        assert invoke(alien)==0
        assert callbacks(alien)==(alien.old_end,alien.old_end+4)
        assert not alien.snap_allocs and alien.island_allocs==0
        assert alien.get(alien.real_state)!=0
        count+=5

        # A P5s B8 failure runs P5s's OWN rollback, and the wrapper
        # must not enter P5z, forge End or retire anything twice.
        snap,_=loaded(layout)
        snap.fail_snap_at=2
        hits=[]
        at=snap.p5tb_base+snap.p5tb_labels[P5Z_ENTRY]
        h=snap.uc.hook_add(
            UC_HOOK_CODE,lambda uc,pc,size,user:hits.append(pc),
            begin=at,end=at)
        try:
            assert invoke(snap)==0
        finally:
            snap.uc.hook_del(h)
        assert hits==[]
        assert snap.get(snap.real_state)==0
        assert snap.island_allocs==snap.island_frees==1
        assert len(snap.snap_frees)==1 and not snap.snap_allocs
        assert tb_root(snap)==(0,0,0)
        count+=8

        # P5s has succeeded but B5 is DIRTY/READY before P5z ARM:
        # P5z invokes byte-exact P5t-a Close, not a naive End reset.
        for state in (DIRTY,READY):
            rollback,_=loaded(layout)
            hook,hits=inject_at_p5z(rollback,state)
            try:
                assert invoke(rollback)==0
            finally:
                rollback.uc.hook_del(hook)
            assert hits[0]==1
            assert rollback.get(rollback.real_state)==0
            assert callbacks(rollback)==(rollback.old_end,rollback.old_end)
            assert len(rollback.snap_frees)==2
            assert rollback.island_frees==1
            assert tb_root(rollback)==(0,0,0)
            count+=8

        # BUSY during the P5z ARM triggers safe refusal of P5t-a.
        # The source P5r owner survives with both snapshots. Once the
        # real guard is reset, the existing private P5z can ARM.
        busy,_=loaded(layout)
        hook,hits=inject_at_p5z(busy,BUSY)
        try:
            assert invoke(busy)==0
        finally:
            busy.uc.hook_del(hook)
        assert hits[0]==1
        assert busy.get(busy.real_state)!=0
        assert callbacks(busy)==(p5r_callback(busy),)*2
        assert not busy.snap_frees and busy.island_frees==0
        guard=arm_guard(busy,BUSY)
        for offset in range(0,24,4):
            busy.put(guard+offset,0)
        assert invoke_tb(busy,P5Z_ENTRY)==1
        assert protected_pair(busy)
        close_and_done(busy)
        count+=11

        # The original P5z End recovery after a co-located Open follows
        # the source B7/P0c/AGA End route, not Screen Close.
        ended,_=loaded(layout)
        assert invoke(ended)==1
        assert protected_pair(ended)
        invoke_tb(ended,CALLBACK,callback=True)
        retired(ended)
        assert callbacks(ended)==(ended.old_end,ended.old_end)
        assert len(ended.snap_frees)==2
        count+=7

    print("G5_P5AA_128_COLOCATED_POST_OPEN_MC68020_CPU_PASS",count,dict(
        placements=2,slots=128,snapshots=2,
        native_bytes=len(native),native_sha256=meta["sha256"],
        true_local_calls="P5s source completed Open -> P5z ARM/rollback",
        failure="DIRTY/READY real Close; BUSY keeps original owner",
        public="Original AGA Screen Open and other tokens UNBOUND",
        group="ONE source-native unit; cloned roots only for private tests",
        Gates="OS/DMA mocked; AMOS Runtime B/Compiler C/D NOT executed"),
        flush=True)
    return count


if __name__=="__main__":
    check()
