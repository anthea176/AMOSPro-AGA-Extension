#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15 Bank Free: real P5d 128 slots + real ORIGINAL B7 per-bank Chip release.

MC68020 CPU in two relocated layouts; Exec/AMOS/graphics/Blitter modeled.
Original AGBO bank remains. Never perform real OS/DMA or install a Lib.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_bank_free_128_emit import emit,ENTRY
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_frame_preflight_128_cpu import ISLAND
from test_m19_p0j_swap_barrier_gate_a import READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP


def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    registry_delta=cb-m.labels["registry_state"]
    free_delta=cb-m.labels["registry_free_entry"]
    old,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        registry_delta,cb-m.labels["registry_close_entry"])
    assert old and old.startswith(bytes.fromhex("48e7"))
    extended,all_labels,meta=emit(
        old,labels,source_prefix=old,
        bank_delta=m.bank_delta,registry_delta=registry_delta,
        free_delta=free_delta,with_dispatcher=False)
    assert extended.startswith(old) and meta["limit"]==128
    assert (all_labels[ENTRY],meta["entry"])==(len(old),len(old))
    m.uc.mem_write(m.frame_base,relocate(extended,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(extended))
    m.frame_labels.update(all_labels)
    return m,meta


def free(m,bank,*,owner=AMOS,count=35000000):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x195000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x44000+i*256)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[3],0x5C000)
    m.uc.reg_write(DR[3],bank&0xffffffff)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as e:
        raise AssertionError(("0.15 Bank Free real B7 source fault",
          bank,str(e),hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-15:],
          m.selected_triple(),m.status())) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4,("Bank Free SP",bank)
    for reg,value in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==value,("Bank Free ABI",bank,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,meta=prepare(layout)
        assert meta["limit"]==128
        data10=m.bank_payload(10)
        data11=m.bank_payload(11)
        assert free(m,10)==0
        assert m.bank_payload(10)==data10
        checks+=3

        assert m.public_compat("p5k_boot_entry")==1
        for n,bank in ((65,10),(128,10),(64,11)):
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                                   ident=n,image=1,x=4+n%10,y=7+n%9)==1
            checks+=2
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_draw_entry",count=60000000)==1
        assert m.status()==READY
        records=m.records()
        chip=dict(m.chip_live)
        assert len(chip)==2
        assert free(m,10)==0 and m.status()==READY
        assert m.records()==records and dict(m.chip_live)==chip
        checks+=5

        assert m.invoke_guard("swap")==1 and m.status()==0
        assert free(m,10,owner=AMOS+0x2000)==0
        assert dict(m.chip_live)==chip
        # Corrupted last slot active flag must not partially free 65.
        bad=ISLAND+(128-1)*24+16
        old=m.get(bad)
        m.put(bad,2)
        assert free(m,10)==0
        assert dict(m.chip_live)==chip
        assert m.records()[64*24+16:64*24+20]==records[64*24+16:64*24+20]
        m.put(bad,old)
        checks+=5

        m.pending_dma=True
        prior_waits=m.waits
        assert free(m,10)==1,("original per-bank B7 Free refused",layout,m.calls[-15:])
        assert m.waits>prior_waits and not m.pending_dma
        assert len(m.chip_live)==1
        assert m.bank_payload(10)==data10 and m.bank_payload(11)==data11
        assert m.selected_triple()==bytes(12)
        for n in (65,128):
            assert m.private("identity_check_entry",ident=n,bank=10)==0
            checks+=1
        assert m.private("identity_check_entry",ident=64,bank=11)==1
        assert free(m,10)==1
        assert len(m.chip_live)==1
        # Selection is intentionally invalidated: no new Bob Set until
        # explicit Aga Bob Bank 10 (source P0a) is executed.
        assert m.public_compat("p5k_bob_set_entry",ident=65,image=1)==0
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",ident=65,image=1)==1
        checks+=11
        assert m.island_live and m.island_allocs==1

    print("G5_015_BANK_FREE_128_P5D_B7_PER_BANK_NATIVE_MC68020_CPU_PASS",checks,
        dict(layouts=2,source="P5d 128 records + existing B7 registry_free WaitBlit",
             flags="all slots preflight before write",
             per_bank_release=True,owner_and_B8_gate=True,
             AGA_bank_preserved=True, selected_shadow_cleared=True,
             Gates_B_C_D="NOT EXECUTED",OS_DMA="MODELED"),
        flush=True)
    return checks

if __name__=="__main__":
    check()
