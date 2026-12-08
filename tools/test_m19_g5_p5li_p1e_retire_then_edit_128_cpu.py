#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c1: actual 68020 private retire+P1e wrapper regression.

The OS/AMOS/graphics and DMA services are MOCKED. No Runtime/Compiler
Gate B/C, physical DMA, or public 128-command claim.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit,ENTRY
from m19_g5_p5lh_b7_retire_chip_128_emit import emit as emit_p5lh
from test_m19_g5_p5lh_b7_retire_chip_128_cpu import loaded as loaded_p5lh
from test_m19_g5_p5le_p1e_prepared_128_cpu import signature
from m19_p0a_multi_bob_abk import delete_images,insert_blank_image
from test_m19_p0j_swap_barrier_gate_a import READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5lh(layout)
    callback=m.labels["p5i_b7_callback_entry"]
    registry_delta=callback-m.labels["registry_state"]
    close_delta=callback-m.labels["registry_close_entry"]
    raw,labels,meta=emit(
        m.bank_delta,m.guard_delta,registry_delta,close_delta)
    old,_,_=emit_p5lh(
        m.bank_delta,m.guard_delta,registry_delta,close_delta)
    assert raw.startswith(old) and labels[ENTRY]==len(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def edit(m,bank,first,last=0,width=8,height=7,depth=8,
         *,owner=AMOS,count=40000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    for reg,value in ((DR[1],bank),(DR[2],first),(DR[3],last),
                      (DR[4],width),(DR[5],height),(DR[6],depth)):
        m.uc.reg_write(reg,value&0xffffffff)
    prev={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("P5li MC68020 fault",str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4,("P5li SP",hex(m.a(7)))
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,(
                "P5li ABI",reg,hex(value),hex(m.uc.reg_read(reg)))
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128 and meta["public"].startswith("UNBOUND")
        original=m.bank_payload(10)
        before=signature(m,10)
        assert edit(m,10,1,1)==0
        assert signature(m,10)==before
        count+=2

        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        assert m.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY and m.chip_live
        # P5k registration/selection may change bank metadata before edit.
        before=signature(m,10)
        cache=dict(m.chip_live)
        # READY is non-quiescent: do not free or modify the AGBO bank.
        assert edit(m,10,1,1)==0
        assert signature(m,10)==before and dict(m.chip_live)==cache
        assert m.invoke_guard("swap")==1
        assert m.status()==0
        # A successful Swap also advances frame state: snapshot after it.
        before=signature(m,10)
        count+=5

        # Foreign AMOS A5 fails before B7 frees anything.
        assert edit(m,10,1,1,owner=AMOS+0x2000)==0
        assert dict(m.chip_live)==cache and signature(m,10)==before
        count+=2

        # Original B7's WaitBlit must finish before Chip release,
        # followed by native last-image delete in the same private call.
        m.pending_dma=True
        previous_waits=m.waits
        assert edit(m,10,1,1)==1,(
            "P5li refused valid cache+edit",layout,m.calls[-12:])
        assert m.waits>previous_waits and not m.pending_dma
        assert not m.chip_live and not m.metadata
        assert m.bank_payload(10)==delete_images(original,1,1)
        assert m.status()==0
        count+=6

        # Already-empty cache is idempotent and can insert into the
        # canonical empty bank; 1/4/8-plane paths are P5lg's native ones.
        expected=insert_blank_image(m.bank_payload(10),3,17,9,4)
        assert edit(m,10,3,0,17,9,4)==1
        assert m.bank_payload(10)==expected
        count+=2

        # Isolate the invalid-edit case on a fresh known-good B7 cache,
        # rather than making it depend on unrelated post-edit draw policy.
        bad,_=loaded(layout)
        assert bad.public_compat("p5k_boot_entry")==1
        assert bad.run_select(10)==1
        assert bad.public_compat(
            "p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        assert bad.public_compat("p5k_bob_draw_entry")==1
        assert bad.invoke_guard("swap")==1
        assert bad.chip_live
        after=signature(bad,10)
        assert edit(bad,10,0,0,17,9,4)==0
        # The bank, objects and stamps must stay intact. B7's cache
        # owner is deliberately zeroed by the prior P5lh call.
        assert signature(bad,10)[:6]==after[:6]
        assert not bad.chip_live and bad.status()==0
        count+=5

    print("G5_P5LI_PRIVATE_B7_RETIRE_THEN_P1E_128_MC68020_CPU_PASS",count,
          dict(placements=2,source="P5lh original B7 + P5lg native",
               status="PRIVATE; NO AP20 PUBLIC REBIND",
               safe_refusal="READY/FOREIGN A5: no Chip or bank mutation",
               partial_effect="invalid edit may retire Chip cache",
               OS_DMA="MODELED",Gates_B_C_D="NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
