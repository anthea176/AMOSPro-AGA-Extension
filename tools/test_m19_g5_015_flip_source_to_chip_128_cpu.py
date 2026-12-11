#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""ONE Bob genuine P0f/P0j/AGBO origin -> P2b Chip pipeline CPU oracle.

This invokes the native private wrapper, not two Python-mediated stages.
OS, AMOS, CPU layouts and Chip DMA are MODELED; no Gate B/C/D claim.
"""
from __future__ import annotations

from struct import unpack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from m19_p0a_multi_bob_abk import parse_payload,set_hotspot
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET,TABLE as FLIP_TABLE
from m19_g5_015_flip_source_to_chip_128_emit import (
    ENTRY,POST_ORIGIN,OUTPUT_BYTES)
from m19_g5_015_flip_chip_retire_128_emit import ENTRY as RETIRE
from test_m19_g5_015_flip_p0j_chip_128_cpu import prepare
from test_m19_g5_015_flip_source_origin_128_cpu import origin
from test_m19_g5_015_flip_pixels_128_cpu import mirror
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip_set
from test_m19_p0j_swap_barrier_gate_a import READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

OUT=0x75000
TMP=0x76000
GUARD=bytes([0x4c])*16
CANARY=bytes([0xa5])*OUTPUT_BYTES
MASK32=0xffffffff


def stage(m,ident,*,out=OUT,tmp=TMP,owner=AMOS,count=35000000):
    m.uc.mem_write(out-16,GUARD)
    m.uc.mem_write(out,CANARY)
    m.uc.mem_write(out+OUTPUT_BYTES,GUARD)
    # Do NOT initialize an intentionally aliased/overlapping scratch:
    # this negative fixture must prove the native stage refuses without
    # mutating its output CANARY, not overwrite the CANARY in Python.
    if (tmp+OUTPUT_BYTES<=out-len(GUARD)
            or tmp>=out+OUTPUT_BYTES+len(GUARD)):
        m.uc.mem_write(tmp,bytes([0xcc])*OUTPUT_BYTES)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],out)
    m.uc.reg_write(AR[1],tmp)
    m.uc.reg_write(DR[3],ident&MASK32)
    saved={r:m.uc.reg_read(r) for r in DR+AR[:7]
           if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 one-Bob Flip source->Chip",ident,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
    for reg,val in saved.items():
        assert m.uc.reg_read(reg)==val,("G5 source->Chip ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    assert bytes(m.uc.mem_read(out-16,16))==GUARD
    assert bytes(m.uc.mem_read(out+OUTPUT_BYTES,16))==GUARD
    return m.d(3),bytes(m.uc.mem_read(out,OUTPUT_BYTES))


def release(m,where=OUT+80):
    before_waits,before_frees=m.waits,m.chip_frees
    m.pending_dma=True  # detect any FreeMem BEFORE the real WaitBlit call
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],AMOS)
    m.uc.reg_write(AR[0],where)
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    m.uc.emu_start(m.frame_base+m.frame_labels[RETIRE],STOP,count=6000000)
    assert m.a(7)==STACK+4 and m.d(2)==0 and m.d(3)==1
    assert m.waits==before_waits+1 and m.chip_frees==before_frees+1
    assert not m.pending_dma
    assert bytes(m.uc.mem_read(where,36))==bytes(36)


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,meta=prepare(layout)
        assert meta["capacity"]==128
        bank=10
        source=set_hotspot(m.bank_payload(bank),1,-3,2)
        m.uc.mem_write(m.find(bank)+24,source)
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1
        assert m.run_select(bank)==1
        assert m.public_compat("p5k_bob_set_entry",
                      ident=65,image=1,x=27,y=41)==1
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY
        assert m.invoke_guard("swap")==1 and m.status()==0
        original_chip=dict(m.chip_live)
        original_bank=bytes(m.bank_payload(bank))
        src=parse_payload(original_bank).image(1)
        raw=src.planes+(src.mask or b"")
        checks+=10

        # No second active Bob is constructed. Both source stages must
        # execute as native subcalls within a SINGLE private entry.
        for mode in (1,2,3):
            assert flip_set(m,FLIP_SET,65,mode)==1
            status,payload=stage(m,65)
            assert status==1,(layout,mode,m.calls[-12:])
            accepted,authentic=origin(m,65)
            assert accepted==1 and payload[:80]==authentic
            plane,mask,w,h,stride,depth,plane_bytes,chip,size=(
                unpack(">9I",payload[80:]))
            assert (w,h,stride,depth,plane_bytes)==(
                src.width,src.height,src.stride,src.depth,
                src.stride*src.height)
            assert chip==plane and m.chip_live[chip]==size==len(raw)
            assert mask==(chip+len(src.planes) if src.mask else 0)
            assert bytes(m.uc.mem_read(chip,size))==mirror(
                raw,w,h,stride,depth+int(src.mask is not None),mode)
            assert bytes(m.bank_payload(bank))==original_bank
            release(m)
            assert m.chip_live==original_chip
            checks+=12

        # Fail-closed: mode zero, invalid owner/ID, alias/overlap, and
        # allocator refusal must never publish an unmirrored descriptor.
        assert flip_set(m,FLIP_SET,65,0)==1
        assert stage(m,65)==(0,CANARY)
        assert flip_set(m,FLIP_SET,65,3)==1
        for ident in (0,66,129):
            assert stage(m,ident)==(0,CANARY)
        assert stage(m,65,owner=AMOS+0x1000)==(0,CANARY)
        assert stage(m,65,tmp=OUT)==(0,CANARY)
        assert stage(m,65,tmp=OUT+4)==(0,CANARY)
        assert m.chip_live==original_chip
        checks+=9

        before=m.chip_allocs
        m.chip_fail=True
        try:
            assert stage(m,65)==(0,CANARY)
        finally:
            m.chip_fail=False
        assert m.chip_allocs==before+1 and m.chip_live==original_chip
        checks+=2

        frees=m.chip_frees
        m.flip_corrupt_new_chip_type=True
        try:
            assert stage(m,65)==(0,CANARY)
        finally:
            m.flip_corrupt_new_chip_type=False
            m.bad_type=None
        assert m.chip_frees==frees+1 and m.chip_live==original_chip
        checks+=2

        # Change only the authentic Flip mode exactly after the first
        # native source/stamp read. P2b must refuse without publishing.
        table=m.frame_base+m.frame_labels[FLIP_TABLE]+64*4
        assert m.get(table)==3
        point=m.frame_base+m.frame_labels[POST_ORIGIN]
        touched=[]
        def race(uc,address,size,user):
            touched.append(address)
            m.put(table,0)
        hook=m.uc.hook_add(UC_HOOK_CODE,race,begin=point,end=point)
        try:
            assert stage(m,65)==(0,CANARY)
        finally:
            m.uc.hook_del(hook)
            m.put(table,3)
        assert touched==[point] and m.chip_live==original_chip
        assert bytes(m.bank_payload(bank))==original_bank
        checks+=3

    print("G5_015_SINGLE_BOB_SOURCE_ORIGIN_TO_P2B_CHIP_MC68020_CPU_PASS",
          checks,dict(layouts=2,capacity=128,one_bob=True,
          exact_source="P5d/P0f/P0j/AGBO signed hotspot",
          source_to_chip_native_chain=True,pixel_mask_oracle=True,
          rollback="AllocMem, TypeOfMem, owner, mode and alias",
          output_on_failure="UNTOUCHED 116B",
          retired="WaitBlit BEFORE FreeMem, no cached variants",
          public="PENDING P0d/B7/Col",installable=False,
          Gates_B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks


if __name__=="__main__":
    check()
