#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15 Get/Make/No Mask guarded by P5lc/B8 then original B7 Get/Mask.

Two MC68020 placements with mocked Exec/AMOS/graphics.library/Blitter.
B7 native source and P5d 128 are actually executed. Physical DMA,
WinUAE Runtime B and true AMOS Compiler C are NOT executed.
"""
from __future__ import annotations

from struct import pack
from m19_g5_p5ah_rjsr_witness_b7_getter_emit import RJSR

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_agbo_b8_128_emit import emit,API
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_p0j_swap_barrier_gate_a import READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP
from m19_p0a_multi_bob_abk import parse_payload

ARG=0x5C000


def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    marker_at=len(raw)
    code,all_labels,meta=emit(
        raw+RJSR,labels,source_prefix=raw,b7_labels=m.labels,
        rjsr_at=marker_at,with_dispatcher=False)
    assert code.startswith(raw+RJSR) and meta["capacity"]==128
    # CPU-only Loader/Compiler relocation model, never execute JSR.L.
    patched=bytearray(code)
    patched[marker_at:marker_at+6]=bytes.fromhex("4eb9")+pack(">I",m.entry)
    m.uc.mem_write(m.frame_base,relocate(bytes(patched),m.frame_base,{},m.uc))
    m.rjsr_at=marker_at
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(code))
    m.frame_labels.update(all_labels)
    m.get_entry=m.entry+m.labels["get_entry"]
    m.make_entry=m.entry+m.labels["mask_make_entry"]
    m.no_entry=m.entry+m.labels["mask_no_entry"]
    return m,meta


def invoke(m,name,args,*,owner=AMOS,count=35000000):
    route=[route for route in API if route[0]==name]
    assert len(route)==1
    _,label,_sig,_b7,used=route[0]
    assert len(args)==used//4+1
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x170000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x44000+i*256)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[3],ARG)
    m.uc.reg_write(DR[3],args[-1]&0xFFFFFFFF)
    for i,value in enumerate(reversed(args[:-1])):
        m.put(ARG+4*i,value & 0xFFFFFFFF)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[label],
                       STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5-015 guarded B7 AGBO fault",name,
            args,str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-16:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP,(name,"not RTS")
    assert m.a(7)==STACK+4,("SP",name)
    assert m.a(3)==ARG+used,("A3 GetP consumption",name)
    for reg,value in before.items():
        if reg in (DR[2],DR[3],AR[3]):continue
        assert m.uc.reg_read(reg)==value,("AMOS ABI",name,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert tuple(receipt["signatures"])==tuple(row[0] for row in API)
        original=m.bank_payload(10)
        # Without a real closed screen the old no-owner fixture is NOT
        # a pre-Open session: refuse instead of bypassing B8/READY.
        assert invoke(m,"no aga bob mask",(1,))==0
        assert m.bank_payload(10)==original
        count+=2
        # A separate exact-source B7 session with no AGA Screen/DB and
        # no P5d/P5k/B7 cache may still alter an AGBO mask pre-Open.
        p,_=prepare(layout)
        assert p.run_select(10)==1
        screen=p.get(p.real_state)
        db=p.get(p.real_state+32)
        assert screen and db
        p.put(p.real_state,0)
        p.put(p.real_state+32,0)
        assert invoke(p,"make aga bob mask",(1,0))==1,(
            "historical pre-Open Make Mask blocked",layout,p.calls[-12:])
        assert parse_payload(p.bank_payload(10)).image(1).mask is not None
        assert invoke(p,"no aga bob mask",(1,))==1
        assert parse_payload(p.bank_payload(10)).image(1).mask is None
        assert invoke(p,"get aga bob",(2,4,5,10,9))==0
        # Spoofed/never-relocated JSR witness must refuse BEFORE mutation.
        p.uc.mem_write(p.frame_base+p.rjsr_at,RJSR)
        p.uc.ctl_remove_cache(p.frame_base+p.rjsr_at,
                              p.frame_base+p.rjsr_at+6)
        snapshot=p.bank_payload(10)
        assert invoke(p,"make aga bob mask",(1,0))==0
        assert p.bank_payload(10)==snapshot
        count+=9
        assert m.public_compat("p5k_boot_entry")==1
        for ident,bank in ((65,10),(128,10),(64,11)):
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=5,y=7)==1
            count+=2
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY
        before=m.bank_payload(10)
        before11=m.bank_payload(11)
        chip=dict(m.chip_live)
        assert len(chip)==2
        assert invoke(m,"get aga bob",(2,4,5,10,9))==0
        assert invoke(m,"make aga bob mask",(1,0))==0
        assert invoke(m,"no aga bob mask",(1,))==0
        assert m.bank_payload(10)==before and dict(m.chip_live)==chip
        assert m.status()==READY
        count+=7
        assert m.invoke_guard("swap")==1 and m.status()==0
        assert invoke(m,"get aga bob",(2,4,5,10,9),owner=AMOS+0x2000)==0
        assert m.bank_payload(10)==before and dict(m.chip_live)==chip
        count+=3
        waits=m.waits
        m.pending_dma=True
        assert invoke(m,"get aga bob",(2,4,5,10,9))==1,(
            "valid source B7 Get refused",layout,m.calls[-12:])
        assert m.waits>waits and not m.pending_dma
        assert len(m.chip_live)==1 and set(m.nodes())=={11}
        after=m.bank_payload(10)
        assert after!=before and parse_payload(after).image(2).depth in (1,2,3,4,5,6,7,8)
        assert m.bank_payload(11)==before11
        for ident in (65,128):
            assert m.private("identity_check_entry",ident=ident,bank=10)==0
            count+=1
        assert m.private("identity_check_entry",ident=64,bank=11)==1
        count+=7

        assert m.run_select(10)==1
        for ident in (65,128):
            assert m.public_compat("p5k_bob_set_entry",
                    ident=ident,image=2,x=11,y=15)==1
            assert m.private("identity_check_entry",ident=ident,bank=10)==1
            count+=2
        # Both masks use original B7 AGBO transaction, not a local
        # duplicate parser/repacker, and invalidate old stamp generations.
        assert invoke(m,"make aga bob mask",(2,0))==1
        assert parse_payload(m.bank_payload(10)).image(2).mask is not None
        assert m.private("identity_check_entry",ident=128,bank=10)==0
        count+=3
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=2)==1
        assert invoke(m,"no aga bob mask",(2,))==1
        assert parse_payload(m.bank_payload(10)).image(2).mask is None
        assert m.private("identity_check_entry",ident=128,bank=10)==0
        assert m.bank_payload(11)==before11
        assert m.status()==0
        count+=6

    print("G5_015_B7_AGBO_GET_MASK_B8_P5D_128_MC68020_CPU_PASS",count,
          dict(layouts=2,commands=[row[0] for row in API],
               strict_limit=128,all_getp_consumed=True,
               B5_READY_refused_without_cache_retirement=True,
               selected_bank_per_bank_WaitBlit=True,
               other_bank_still_owns_Chip=True,
               stale_P0f_generations_fail_closed=True,
               pre_open_live_state_rejected=True,
               pre_open_mask_requires_relocated_witness=True,
               actual_AMOS_linker_not_executed=True,BCDDMA="NOT EXECUTED"),
          flush=True)
    return count


if __name__=="__main__":
    check()
