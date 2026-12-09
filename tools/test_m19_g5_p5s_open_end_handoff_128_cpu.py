#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5s real source-emitted MC68020 post-Open -> B7 End handoff CPU.

Two simulated placements, OS/graphics.library/DMA modeled. Tests verify
unmodified AMOS ABI, source AGA End callback authentication, failure
rollback, exactly-once B8/P5d retirement and remaining unsafe B5 status.
NOT an AMOS Runtime B, true Compiler C or Amiga hardware Gate D test.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5s_open_end_handoff_128_emit import emit,ENTRY
from m19_g5_p5r_end_callback_128_emit import emit as emit_p5r,END_CALLBACK,POST_RECOVER
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import BUSY
from test_m19_g5_p5r_end_callback_128_cpu import (
    loaded as loaded_p5r,invoke as invoke_p5r,callbacks,
    p5r_callback,retired,still_live,
)
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import arm as arm_guard
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5r(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    delta=tuple(cb-m.labels[k] for k in (
        "registry_state","registry_close_entry","guarded_swap_entry",
        "guarded_close_entry","b7_end_entry"))
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,*delta)
    old,_,_=emit_p5r(m.bank_delta,m.guard_delta,*delta)
    assert raw.startswith(old) and labels[ENTRY]==len(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def invoke(m,*,owner=AMOS,callback=None,count=90000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],m.bridge_ptr if callback is None else callback)
    saved={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("P5s MC68020 native fault",str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.snap_allocs,m.snap_frees)) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in saved.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==val,("P5s AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["objects"]==128
        assert callbacks(m)==(m.old_end,m.old_end)
        assert invoke(m)==1
        assert m.island_allocs==1 and m.island_frees==0
        assert len(m.snap_allocs)==2 and not m.snap_frees
        assert callbacks(m)==(p5r_callback(m),)*2
        assert invoke(m)==0, "duplicate Open mutated live owner"
        still_live(m)
        invoke_p5r(m,END_CALLBACK,callback=True)
        retired(m)
        assert callbacks(m)==(m.old_end,m.old_end)
        assert invoke_p5r(m,POST_RECOVER)==0
        assert len(m.snap_frees)==2 and m.island_frees==1
        count+=12

        # No foreign or half-patched callbacks can be overridden before
        # any P5d/B8 allocation; the caller owns the still-open screen.
        for pair in ((0x123450,0x123450),(None,0x123450)):
            foreign,_=loaded(layout)
            orig=foreign.old_end
            original=(orig if pair[0] is None else pair[0],pair[1])
            foreign.put(AMOS+0x1cc,original[0])
            foreign.put(AMOS+0x1d0,original[1])
            assert invoke(foreign)==0
            assert callbacks(foreign)==original
            assert foreign.island_allocs==0 and not foreign.snap_allocs
            assert foreign.get(foreign.real_state)!=0
            count+=5

        # A fake callback cannot allocate or close original AGA Screen.
        fake,_=loaded(layout)
        assert invoke(fake,callback=fake.bridge_ptr+2)==0
        assert fake.island_allocs==0 and not fake.snap_allocs
        assert callbacks(fake)==(fake.old_end,fake.old_end)
        assert fake.get(fake.real_state)!=0
        count+=4

        # Mismatched source AGA End prologue refuses before P5lm alloc.
        signature,_=loaded(layout)
        data=bytes(signature.uc.mem_read(signature.old_end,12))
        signature.uc.mem_write(signature.old_end,b"\x4e\x71\x4e\x71")
        assert invoke(signature)==0
        assert signature.island_allocs==0 and not signature.snap_allocs
        signature.uc.mem_write(signature.old_end,data)
        assert invoke(signature)==1
        assert callbacks(signature)==(p5r_callback(signature),)*2
        count+=5

        # P5lm can succeed, but B7 End may be corrupted before the new
        # registrar is staged. This is a POST-ALLOCATION failure: P5q
        # must close and retire both snapshots instead of leaking them.
        invalid_end,_=loaded(layout)
        b7end=invalid_end.entry+invalid_end.labels["b7_end_entry"]
        invalid_end.uc.mem_write(b7end,b"\\x4e\\x71\\x4e\\x71")
        assert invoke(invalid_end)==0
        assert invalid_end.get(invalid_end.real_state)==0
        assert not invalid_end.island_live and invalid_end.island_frees==1
        assert not invalid_end.snap_allocs and len(invalid_end.snap_frees)==2
        assert callbacks(invalid_end)==(invalid_end.old_end,invalid_end.old_end)
        count+=6

        # Failure in B8 snapshot 1/2 executes original P5lm rollback,
        # not private End, never producing a false Open success.
        for fail_at in (1,2):
            fail,_=loaded(layout)
            fail.fail_snap_at=fail_at
            assert invoke(fail)==0
            assert not fail.island_live and not fail.snap_allocs
            assert fail.get(fail.real_state)==0
            assert fail.island_allocs==fail.island_frees==1
            assert len(fail.snap_frees)==fail_at-1
            assert callbacks(fail)==(fail.old_end,fail.old_end)
            count+=6

        # A pre-existing End registrar conflict after P5lm must not
        # turn into an untracked owner/success. Original P5q performs
        # checked Close/postclose, with original End restored.
        conflict,_=loaded(layout)
        root=conflict.frame_base+conflict.frame_labels["p5r_end_root"]
        conflict.put(root,AMOS+0x2000)
        assert invoke(conflict)==0
        assert conflict.get(conflict.real_state)==0
        assert not conflict.snap_allocs and conflict.island_frees==1
        assert callbacks(conflict)==(conflict.old_end,conflict.old_end)
        count+=5

        # B5 non-IDLE is STILL a blocking future public End case.
        for status in (DIRTY,READY,BUSY):
            blocked,_=loaded(layout)
            assert invoke(blocked)==1
            g=arm_guard(blocked,status)
            invoke_p5r(blocked,END_CALLBACK,callback=True)
            still_live(blocked)
            assert blocked.get(g+B5["status"])==status
            assert callbacks(blocked)==(p5r_callback(blocked),)*2
            count+=5

    print("G5_P5S_OPEN_TO_B7_END_PRIVATE_128_MC68020_CPU_PASS",count,dict(
        placements=2,objects=128,snapshots=2,
        open="ORIGINAL OPEN -> P5lm P5d/B8 -> STAGED B7 -> P5r ARM",
        end="ORIGINAL B7/P0c/AGA End -> P5lb POSTCLOSE",
        refusal="FOREIGN/HALF-PATCHED AGA END; FORGED P5i; STALE SIGNATURE",
        rollback="P5lm ALLOCATION FAIL OR P5q CLOSE AFTER P5r ARM FAIL",
        remaining="DIRTY/READY/BUSY END STILL REFUSED; NOT PUBLIC",
        os_dma="MODELED",gates_B_C_D="NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
