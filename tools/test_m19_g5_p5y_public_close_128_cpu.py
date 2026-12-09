#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5y actual MC68020 128 Bob Screen Close INSTRUCTION path.

Calls exact P5tb native Close from a new public-shaped entry, not a
model of Screen Close. P5s private Open/End+ARM remains a prerequisite.
All AmigaOS graphics/Exec/Blitter effects modeled; two code placements
are simulated, not true AMOS Interpreter/Compiler/hardware DMA.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from m19_g5_p5y_public_close_128_emit import emit,ENTRY,P5X_NATIVE_SHA256
from m19_g5_p5x_auto_update_swap_128_emit import (
    emit as emit_p5x,MODE,SWAP,ROOT,R,
)
from m19_g5_p5tb_dirty_ready_end_128_emit import ARM,CALLBACK
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import BUSY
from test_m19_g5_p5x_auto_update_swap_128_cpu import (
    opened as opened_p5x,invoke as invoke_p5x,
)
from test_m19_g5_p5tb_dirty_ready_end_128_cpu import (
    loaded as loaded_p5tb, invoke as invoke_tb,done as done_tb,
)
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import arm as arm_guard
from test_m19_p0j_swap_barrier_gate_a import DB,DIRTY,READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

MODELS=("interpreted","compiled")


def add_adapter(m):
    raw,labels,meta=emit()
    prefix,previous_labels,_=emit_p5x()
    assert raw.startswith(prefix)
    assert len(prefix)==meta["entry_offset"]
    assert meta["p5x_native_sha256"]==P5X_NATIVE_SHA256
    assert labels[ROOT]+12<len(raw)
    # CRITICAL: the preexisting native P5tb End root was armed by Open,
    # and is DATA inside its source code group. Rewriting the whole
    # emitted native group would erase the live End owner/epoch!
    # Append only the immutable 46 new instruction bytes.
    m.uc.mem_write(m.p5tb_base+len(prefix),raw[len(prefix):])
    m.uc.ctl_remove_cache(m.p5tb_base+len(prefix),m.p5tb_base+len(raw))
    m.p5tb_labels=labels
    return m,meta


def loaded(layout):
    m,_=loaded_p5tb(layout)
    # Before Open no P5tb owner or Auto mode data exists. Install the
    # exact P5x prefix once, then append P5y without rewriting it.
    prefix,_,_=emit_p5x()
    m.uc.mem_write(m.p5tb_base,prefix)
    m.uc.ctl_remove_cache(m.p5tb_base,m.p5tb_base+len(prefix))
    return add_adapter(m)


def opened(layout):
    m,_=opened_p5x(layout)
    return add_adapter(m)


def close(m,*,owner=AMOS,count=8000000):
    # AMOS *instruction* ABI; unlike function-mode P5x, D2/D3 are
    # preserved exactly. A3 must not advance, including on failure.
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x114400+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    was_open=m.get(m.real_state)!=0
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.p5tb_base+m.p5tb_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5-P5y real MC68020 Close fault",
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.snap_allocs,m.snap_frees)) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in before.items():
        assert m.uc.reg_read(reg)==value,("G5-P5y AMOS instruction ABI",reg)
    # Report an actual Open -> Closed transition, not merely an already
    # closed screen. Repeated Close should be idempotent and return False.
    return was_open and m.get(m.real_state)==0


def mode_root(m):
    root=m.p5tb_base+m.p5tb_labels[ROOT]
    return tuple(m.get(root+R[key]) for key in ("owner","epoch","enabled"))


def protected_pair(m):
    callback=m.p5tb_base+m.p5tb_labels[CALLBACK]
    return m.get(AMOS+0x1cc)==callback and m.get(AMOS+0x1d0)==callback


def check():
    raw,labels,meta=emit()
    assert raw==emit()[0]
    assert len(raw)<32766 and not len(raw)&1
    assert meta["abi"].startswith("AMOS instruction")
    count=5
    for layout in MODELS:
        # Without the FULL privately completed P5s Open+End/ARM pair,
        # the staged public Close cannot touch foreign/legacy screens.
        absent,_=loaded(layout)
        before=(absent.get(AMOS+0x1cc),absent.get(AMOS+0x1d0))
        mem_before=(len(absent.snap_frees),absent.island_frees)
        assert not close(absent)
        assert (absent.get(AMOS+0x1cc),absent.get(AMOS+0x1d0))==before
        assert (len(absent.snap_frees),absent.island_frees)==mem_before
        count+=4

        # Real P5s->P5tb staged path with a live ID128 and 2 B8
        # snapshots. Public close retires resources and zeros Auto mode.
        m,_=opened(layout)
        assert protected_pair(m)
        assert invoke_p5x(m,MODE,mode=1)==1
        assert m.run_select(10)==1
        assert m.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        assert mode_root(m)[0]==AMOS and mode_root(m)[2]==1
        assert close(m)
        done_tb(m)
        assert mode_root(m)==(0,0,0)
        assert not close(m)
        assert len(m.snap_frees)==2 and m.island_frees==1
        count+=10

        # The original P5tb close already authenticated DIRTY / READY,
        # never a guessed forced B5 clear or extra legacy Screen Close.
        for status in (DIRTY,READY):
            x,_=opened(layout)
            assert invoke_p5x(x,MODE,mode=1)==1
            g=arm_guard(x,status)
            assert x.get(g)==status
            assert close(x)
            done_tb(x)
            assert mode_root(x)==(0,0,0)
            count+=6

        # Refuse B5 BUSY: callbacks/snapshots/P5x root retained intact.
        busy,_=opened(layout)
        assert invoke_p5x(busy,MODE,mode=1)==1
        guard=arm_guard(busy,BUSY)
        root_before=mode_root(busy)
        assert not close(busy)
        assert busy.get(guard)==BUSY
        assert protected_pair(busy)
        assert not busy.snap_frees
        assert mode_root(busy)==root_before
        for off in range(0,24,4):
            busy.put(guard+off,0)
        assert close(busy)
        done_tb(busy)
        assert mode_root(busy)==(0,0,0)
        count+=9

        # Wrong owner cannot write/retire anything; correct owner may
        # resume the identical P5tb authenticated source Close.
        foreign,_=opened(layout)
        assert invoke_p5x(foreign,MODE,mode=1)==1
        root_before=mode_root(foreign)
        assert not close(foreign,owner=AMOS+0x2000)
        assert protected_pair(foreign)
        assert mode_root(foreign)==root_before
        assert not foreign.snap_frees
        assert close(foreign)
        done_tb(foreign)
        count+=7

        # External End hook/half-patched pair: never destroy or
        # overwrite unknown callback, nor clear mode on refusal.
        alien,_=opened(layout)
        assert invoke_p5x(alien,MODE,mode=1)==1
        root_before=mode_root(alien)
        own=alien.get(AMOS+0x1d0)
        alien.put(AMOS+0x1d0,alien.old_end)
        assert not close(alien)
        assert alien.get(AMOS+0x1d0)==alien.old_end
        assert mode_root(alien)==root_before
        assert not alien.snap_frees
        alien.put(AMOS+0x1d0,own)
        assert close(alien)
        done_tb(alien)
        assert mode_root(alien)==(0,0,0)
        count+=9

        # End path with active mode remains exact P5tb End, NOT a
        # second call to Screen Close; stale mode is refused afterwards.
        ended,_=opened(layout)
        assert invoke_p5x(ended,MODE,mode=1)==1
        invoke_tb(ended,CALLBACK,callback=True)
        done_tb(ended)
        assert not close(ended)
        assert invoke_p5x(ended,MODE,mode=1)==0
        count+=4

    print("G5_P5Y_128_SCREEN_CLOSE_AMOS_INSTRUCTION_MC68020_CPU_PASS",
          count,dict(two_placements=True,slots=128,b8_snapshots=2,
          native_bytes=len(raw),native_sha256=meta["sha256"],
          real_close="P5tb guarded Close -> original B7/OS/B8/P5d/P5k",
          guards="DIRTY/READY accepted; BUSY/stale/foreign End refused",
          auto="P5x mode root cleared ONLY after successful real Close",
          abi="all D0-D7/A0-A6 preserved; includes D2/D3 and A3",
          public="RAM stage, Open still legacy, NOT INSTALLABLE",
          Gates="OS/DMA modeled; B/C/D NOT RUN"),flush=True)
    return count


if __name__=="__main__":
    check()
