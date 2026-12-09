#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15 Del/Ins Bob: real source P5li 128, AMOS numeric function ABI.

Execute native MC68020 wrapper and original P5li B7 WaitBlit / P5lg
bank edit under two layouts; services modeled. Exact HUNK/public token
linking is covered separately in the ONE v0.15 candidate test.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_image_edit_128_emit import emit as wrappers,API
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_p5le_p1e_prepared_128_cpu import signature
from m19_p0a_multi_bob_abk import delete_images,insert_blank_image
from test_m19_p0j_swap_barrier_gate_a import READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

ARG=0x5C000


def load(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],cb-m.labels["registry_close_entry"])
    assert labels==m.frame_labels
    extended,entries,report=wrappers(raw,labels,source_prefix=raw,
                                      with_dispatcher=False)
    assert extended.startswith(raw) and report["added_bytes"]>0
    assert report["source_p5li_offset"]==labels[
        "p5li_p1e_retire_then_edit_128_entry"]
    assert report["signatures"]==dict(
        (name,signature) for name,_label,signature in API)
    m.uc.mem_write(m.frame_base,relocate(extended,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(extended))
    m.frame_labels.update(entries)
    return m,report


def call(m,name,params,*,owner=AMOS,count=40000000):
    names={x[0]:x[1] for x in API}
    assert name in names
    last=params[-1]
    on_stack=list(reversed(params[:-1]))
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x173700+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x48000+i*256)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[3],ARG)
    m.uc.reg_write(DR[3],last & 0xFFFFFFFF)
    for i,value in enumerate(on_stack):
        m.put(ARG+i*4,value & 0xFFFFFFFF)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[names[name]],
                       STOP,count=count)
    except Exception as exc:
        raise AssertionError(("0.15 Del/Ins native 128 fault",name,
            params,str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-16:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4,("unbalanced AMOS stack",name)
    assert m.a(3)==ARG+4*len(on_stack),("GetP args not consumed",name)
    for reg,value in before.items():
        if reg in (DR[2],DR[3],AR[3]):continue
        assert m.uc.reg_read(reg)==value,("AMOS ABI",name,reg,value)
    assert m.d(2)==0 and m.d(3) in (0,1),("status ABI",name)
    return m.d(3)


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=load(layout)
        assert receipt["owner"].startswith("ONE P5d 128")
        original=m.bank_payload(10)
        before=signature(m,10)
        assert call(m,"aga del bob",(10,1,1))==0
        assert signature(m,10)==before
        checks+=3

        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY
        before=signature(m,10)
        cache=dict(m.chip_live)
        assert call(m,"aga del bob",(10,1,1))==0
        assert signature(m,10)==before and dict(m.chip_live)==cache
        assert call(m,"aga ins bob",(10,3,17,9,4))==0
        assert signature(m,10)==before
        checks+=9

        assert m.invoke_guard("swap")==1 and m.status()==0
        assert call(m,"aga del bob",(10,1,1),owner=AMOS+0x2000)==0
        assert dict(m.chip_live)==cache
        checks+=3

        m.pending_dma=True
        waits=m.waits
        assert call(m,"aga del bob",(10,1,1))==1
        assert m.waits>waits and not m.pending_dma
        assert not m.chip_live and not m.metadata
        assert m.bank_payload(10)==delete_images(original,1,1)
        checks+=5

        expected=insert_blank_image(m.bank_payload(10),3,17,9,4)
        assert call(m,"aga ins bob",(10,3,17,9,4))==1
        assert m.bank_payload(10)==expected
        assert call(m,"aga del bob",(10,0,1))==0
        assert call(m,"aga ins bob",(10,0,17,9,4))==0
        assert m.bank_payload(10)==expected
        checks+=5

    print("G5_015_PUBLIC_DEL_INS_BOB_128_SOURCE_P5LI_MC68020_CPU_PASS",checks,
          dict(layouts=2,commands=[n for n,_,_ in API],
               strict_limit=128,b7_waitblit_and_rollback=True,
               AMOS_arg_consumption={"del":2,"ins":4},
               OS_AMOS_DMA="MODELED",Gate_B_C_D="NOT EXECUTED"),
          flush=True)
    return checks

if __name__=="__main__":
    check()
