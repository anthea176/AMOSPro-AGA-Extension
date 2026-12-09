#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5x MC68020 actual 128 Auto Update mode and B7 guarded Swap CPU.

Uses real P5s original Open completion, one P5d/B8 owner, P5t-b End
and source B7/P5lj, under mocked AmigaOS/Blitter/graphics. Both layout
placements are modeled; NO true AMOS Interpreter/Compiler/hardware DMA.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from m19_g5_p5x_auto_update_swap_128_emit import emit,MODE,SWAP,ROOT,R
from m19_g5_p5tb_dirty_ready_end_128_emit import ARM,CALLBACK
from m19_b8_page_manager_emit import R as B8
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0d_safe_bank_blit_native import oracle
from test_m19_g5_p5tb_dirty_ready_end_128_cpu import (
    loaded as loaded_p5tb,invoke as invoke_tb,done as done_tb,
)
from test_m19_g5_p5s_open_end_handoff_128_cpu import invoke as source_open
from test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu import arm as arm_guard
from test_m19_p0j_swap_barrier_gate_a import DB,DIRTY,READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

MODELS=("interpreted","compiled")


def opened(layout):
    m,_=loaded_p5tb(layout)
    raw,labels,meta=emit()
    assert labels[MODE]==len(__import__(
        "m19_g5_p5tb_dirty_ready_end_128_emit").emit()[0])
    assert labels[ROOT]+12==len(raw)
    m.uc.mem_write(m.p5tb_base,raw)
    m.uc.ctl_remove_cache(m.p5tb_base,m.p5tb_base+len(raw))
    m.p5tb_labels=labels
    assert invoke(m,MODE,mode=1)==0
    assert invoke(m,SWAP)==0
    assert source_open(m)==1
    assert invoke_tb(m,ARM)==1
    assert len(m.snap_allocs)==2 and m.island_allocs==1
    return m,meta


def invoke(m,name,*,mode=0,owner=AMOS,count=80000000):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x114400+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[3],mode & 0xffffffff)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.p5tb_base+m.p5tb_labels[name],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5-P5x actual MC68020 fault",name,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.guard_visits[-8:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in before.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("G5-P5x AMOS ABI",name,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def check():
    raw,labels,source=emit()
    assert raw==emit()[0]
    assert source["slots"]==128
    assert labels[SWAP]>labels[MODE]
    assert 0<source["p5lj_callback_delta"]<32766
    assert 0<source["b7_swap_delta"]<32766
    checks=5
    for layout in MODELS:
        m,_=opened(layout)
        # Auto Update is a real mode switch, not a one-off Update.
        assert invoke(m,MODE,mode=2)==0
        assert invoke(m,MODE,mode=-1)==0
        assert invoke(m,MODE,mode=1)==1
        root=m.p5tb_base+labels[ROOT]
        assert m.get(root+R["owner"])==AMOS
        assert m.get(root+R["enabled"])==1
        checks+=5

        assert m.run_select(10)==1
        assert m.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        image=parse_payload(m.bank_payload(10)).image(1)
        front=m.get(DB+8)
        original_back=[p[:] for p in m.read_back()]
        expected=oracle([p[:] for p in original_back],image,5,7)
        trace=[]
        hooks=[]
        native_trace=[]
        context_calls=[0]
        cs=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020)
        def context_instructions(uc,pc,size,user):
            if pc==m.p5tb_base+labels["p5tb_live_context"]:
                context_calls[0]+=1
            if context_calls[0]<2:return
            op=bytes(uc.mem_read(pc,size))
            instr=next(cs.disasm(op,pc),None)
            native_trace.append((hex(pc-m.p5tb_base),
                instr.mnemonic if instr else op.hex(),
                instr.op_str if instr else "",hex(m.d(0)),
                hex(m.d(1)),hex(m.a(0)),hex(m.a(1))))
            if len(native_trace)>34:native_trace.pop(0)
        hooks.append(m.uc.hook_add(UC_HOOK_CODE,context_instructions,
            begin=m.p5tb_base+labels["p5tb_live_context"],
            end=m.p5tb_base+labels["p5tb_context_no"]+3))
        for label in ("p5x_live","p5x_not_live","p5x_plain_swap",
                      "p5x_call_swap","p5x_auto_call_swap","p5x_rearm",
                      "p5tb_live_context","p5tb_context_no",
                      "p5tb_context_yes","p5x_refuse","p5x_accept"):
            at=m.p5tb_base+labels[label]
            def on_pc(uc,pc,size,key):
                trace.append((key,m.d(0),m.d(3),m.a(4)))
            hooks.append(m.uc.hook_add(UC_HOOK_CODE,on_pc,user_data=label,
                                        begin=at,end=at))
        for key in ("p5lj_p2d_update_then_swap_128_entry",
                    "p5lj_refuse","p5lj_success",
                    "p5ld_p2d_update_back_128_entry","p5ld_poison",
                    "p5ld_refuse","p5ld_success",
                    "p5i_draw_refuse","p5i_draw_accept",
                    "frame_agbo_full_128_entry","p5lc_consumer_guard",
                    "p5k_bob_draw_entry"):
            if key in m.frame_labels:
                at=m.frame_base+m.frame_labels[key]
                hooks.append(m.uc.hook_add(
                    UC_HOOK_CODE,on_pc,user_data="SRC_"+key,
                    begin=at,end=at))
        try:
            actual=invoke(m,SWAP)
        finally:
            for hook in hooks:m.uc.hook_del(hook)
        assert actual==1,(layout,"G5-P5x Swap first",trace,
                          m.calls[-12:],m.guard_visits[-8:],
                          m.get(DB+8),front,m.status(),m.safe,
                          m.snap_allocs,m.snap_frees,
                          getattr(m,"paint_blits",[]) [-12:],
                          "end slots",(hex(m.get(AMOS+0x1cc)),hex(m.get(AMOS+0x1d0))),
                          "original",hex(m.old_end),
                          "p5tb",hex(m.p5tb_base+labels[CALLBACK]),
                          "B7-End",hex(m.entry+m.labels["b7_end_entry"]),
                          "P0c-Bridge",hex(m.entry+m.labels["program_end_bridge_entry"]),
                          "B7-guard",m.status(),
                          "post-context-instructions",native_trace[-24:])
        assert m.get(DB+8)!=front and m.status()==0
        assert m.bitmap_bytes(1)==b"".join(expected)
        assert m.get(m.b8root()+B8["valid"])==2
        assert m.get(AMOS+0x1cc)==m.p5tb_base+labels[CALLBACK]
        assert m.get(AMOS+0x1d0)==m.p5tb_base+labels[CALLBACK]
        guard=m.entry+m.labels["frame_guard_state"]
        assert all(m.get(guard+offset)==0 for offset in range(0,24,4))
        checks+=10

        # A second auto Swap targets the other physical BACK page.
        front=m.get(DB+8)
        back=[p[:] for p in m.read_back()]
        expected2=oracle([p[:] for p in back],image,5,7)
        assert invoke(m,SWAP)==1
        assert m.get(DB+8)!=front and m.status()==0
        assert m.bitmap_bytes(0)==b"".join(expected2)
        assert m.get(m.b8root()+B8["valid"])==3
        assert m.get(AMOS+0x1cc)==m.p5tb_base+labels[CALLBACK]
        assert m.get(AMOS+0x1d0)==m.p5tb_base+labels[CALLBACK]
        assert all(m.get(guard+offset)==0 for offset in range(0,24,4))
        checks+=8

        # Auto disabled: original B7 Swap only, no P5lj pixel refresh.
        assert invoke(m,MODE,mode=0)==1
        assert m.get(root+R["enabled"])==0
        front=m.get(DB+8)
        valid=m.get(m.b8root()+B8["valid"])
        current_pixels=m.bitmap_bytes(1)
        assert invoke(m,SWAP)==1
        assert m.get(DB+8)!=front
        assert m.get(m.b8root()+B8["valid"])==valid
        assert m.bitmap_bytes(1)==current_pixels
        assert m.get(AMOS+0x1cc)==m.p5tb_base+labels[CALLBACK]
        assert all(m.get(guard+offset)==0 for offset in range(0,24,4))
        checks+=8

        # Source owner and callback must match; never paint or Swap
        # through a foreign A5 or a half-patched AMOS End pair.
        front=m.get(DB+8)
        assert invoke(m,SWAP,owner=AMOS+0x1000)==0
        assert invoke(m,MODE,mode=1,owner=AMOS+0x1000)==0
        assert m.get(DB+8)==front
        old_end=m.get(AMOS+0x1d0)
        m.put(AMOS+0x1d0,m.old_end)
        assert invoke(m,MODE,mode=1)==0
        assert invoke(m,SWAP)==0 and m.get(DB+8)==front
        m.put(AMOS+0x1d0,old_end)
        checks+=5

        # Source End must clear owner before a new Auto/Swap can run.
        invoke_tb(m,CALLBACK,callback=True)
        done_tb(m)
        assert invoke(m,MODE,mode=1)==0
        assert invoke(m,SWAP)==0
        assert m.get(root+R["enabled"])==0 # retained but disabled
        checks+=3

        # An actual P5lj failure while Auto mode is active MUST restore
        # the source P5tb End pair, preserve B5 DIRTY, and prohibit Swap.
        # This is different from entering with an already DIRTY guard.
        failure,_=opened(layout)
        assert invoke(failure,MODE,mode=1)==1
        assert failure.run_select(10)==1
        assert failure.public_compat(
            "p5k_bob_set_entry",ident=1,image=1,x=2,y=3)==1
        assert failure.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        # The FIRST painter has modified hidden BACK. Only now inject a
        # SafePort refusal at the SECOND native explicit-safe Blitter call.
        # This is a genuine partially-painted frame, requiring B5 DIRTY.
        safe_blit=failure.entry+failure.labels["explicit_safe_blit_entry"]
        paints=[0]
        def fail_second_paint(uc,pc,size,user):
            paints[0]+=1
            if paints[0]==2:
                failure.safe=False
                failure.put(DB+20,3)
        hook=failure.uc.hook_add(
            UC_HOOK_CODE,fail_second_paint,begin=safe_blit,end=safe_blit)
        ffront=failure.get(DB+8)
        try:
            assert invoke(failure,SWAP)==0
        finally:
            failure.uc.hook_del(hook)
        assert paints[0]==2
        assert failure.get(DB+8)==ffront
        assert failure.status()==DIRTY
        assert failure.get(AMOS+0x1cc)==failure.p5tb_base+labels[CALLBACK]
        assert failure.get(AMOS+0x1d0)==failure.p5tb_base+labels[CALLBACK]
        assert not failure.snap_frees
        failure.safe=True
        invoke_tb(failure,CALLBACK,callback=True)
        done_tb(failure)
        checks+=13

        # DIRTY fail-closed in auto mode: no second Swap, no B5 reset.
        d,_=opened(layout)
        assert invoke(d,MODE,mode=1)==1
        guard=arm_guard(d,DIRTY)
        front=d.get(DB+8)
        assert invoke(d,MODE,mode=0)==0
        assert invoke(d,SWAP)==0
        assert d.get(DB+8)==front
        assert d.get(guard)==DIRTY
        invoke_tb(d,CALLBACK,callback=True)
        done_tb(d)
        checks+=6

        # READY is not an edit window; mode changes must refuse.
        r,_=opened(layout)
        assert invoke(r,MODE,mode=1)==1
        guard=arm_guard(r,READY)
        front=r.get(DB+8)
        assert invoke(r,MODE,mode=0)==0
        assert invoke(r,SWAP)==0
        assert r.get(DB+8)==front
        assert r.get(guard)==READY
        invoke_tb(r,CALLBACK,callback=True)
        done_tb(r)
        checks+=6

        # Same owner but stale epoch is treated as AUTO OFF, not a
        # resurrected 128 update transaction after End/Open.
        z,_=opened(layout)
        rootz=z.p5tb_base+labels[ROOT]
        assert invoke(z,MODE,mode=1)==1
        before=z.get(rootz+R["epoch"])
        z.put(rootz+R["epoch"],(before+1)&0xffffffff)
        front=z.get(DB+8)
        assert invoke(z,SWAP)==1 # normal B7 swap, no P5lj/B8 capture
        assert z.get(DB+8)!=front
        assert z.get(z.b8root()+B8["valid"])==0
        invoke_tb(z,CALLBACK,callback=True)
        done_tb(z)
        checks+=5

    print("G5_P5X_128_AUTO_UPDATE_SWAP_MC68020_CPU_PASS",checks,dict(
        two_placements=True,slots=128,physical_pages=2,
        native_bytes=len(raw),native_sha256=source["sha256"],
        modes="0=B7 Swap;1=P5lj 128 B8 update+Swap",
        guards="owner/epoch/End pair/B5; DIRTY/READY no mode change",
        stale="epoch mismatch falls back to original B7 Swap",
        public="RAM stage only; no install",
        Gates="OS/DMA modeled; A integral/B/C/D not executed"),
        flush=True)
    return checks


if __name__=="__main__":
    check()
