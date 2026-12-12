#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 0.15 single native Col Flip atomic SOURCE/Chip CPU regression.

Two modeled AMOS address layouts; all invoked code is source-emitted
MC68020 within ONE private <65534-byte native group. P0f/P0j original
Chip descriptors, native signed LONG Flip hotspot projection, native
P2a 129 Limit geometry, original AGBO mask X/Y mirror bit lookup and
P0f/Chip/Flip/Limit/epoch post-rechecks execute inside ONE synchronous
AMOS-preserving call. Compare 192 pixel collision cases against an
independent AGBO per-pixel oracle. Fault injection mutates *live source*
Flip, Limit and P5lb epoch inside the mask phase and requires -1.

This test is NOT an installed binary, a public 0.15 Col token, AMOS
Runtime B, real AMOS Compiler C or physical DMA/Amiga D qualification.
"""
from __future__ import annotations

from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_limit_bob_128_emit import (
    emit as emit_limit, ROOT as LIMIT_ROOT,TABLE as LIMIT_TABLE,R as LIMIT_R,
)
from m19_g5_015_limit_context_128_emit import emit as emit_context
from m19_g5_015_bob_col_pair_128_emit import emit as emit_pair,ENTRY as PAIR_ENTRY
from m19_g5_015_bob_col_pair_chip_128_emit import (
    emit as emit_chip, ENTRY as CHIP_ENTRY,
)
from m19_g5_015_bob_flip_128_emit import (
    emit as emit_flip, SET as FLIP_SET, ROOT as FLIP_ROOT,TABLE as FLIP_TABLE,
)
from m19_g5_015_col_source_flip_pair_hotspots_128_emit import (
    emit as emit_projection, ENTRY as PROJECTION_ENTRY,
)
from m19_g5_015_bob_col_pair_geometry_128_emit import source_verified_variant as emit_geometry_long
from m19_g5_015_col_flip_bit_kernel_128_emit import emit as emit_mask
from m19_g5_015_col_flip_atomic_128_emit import (
    emit as emit_atomic, ENTRY as ATOMIC_ENTRY, FRAME,
)
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_015_bob_flip_128_cpu import invoke as set_flip
from test_m19_g5_015_limit_bob_128_cpu import invoke as set_limit
from test_m19_g5_015_col_source_flip_hotspots_128_cpu import invoke as chip_read
from test_m19_g5_015_col_flip_long_geometry_mask_cpu import (
    source_descriptors,pixel_oracle,screen_size,PAIR,
)
from test_m19_g5_015_bob_col_source_kernel_128_cpu import BOBS
from m19_p0a_multi_bob_abk import parse_payload,set_hotspot
from test_m5_generic import AMOS,DR,AR,STACK,STOP

MASK32=0xffffffff


def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    explicit=m.labels["explicit_image_resolve_entry"]
    raw,labels,_=p5li_emit(m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],cb-m.labels["registry_close_entry"])
    lim,ll,_=emit_limit(raw,labels,source_prefix=raw,with_dispatcher=False)
    ctx,cl,cm=emit_context(lim,labels,source_prefix=raw,
        limit_labels=ll,guard_delta=m.guard_delta,with_dispatcher=False)
    pair,pi,_=emit_pair(ctx,labels,source_prefix=raw,with_dispatcher=False)
    chip,ci,chip_meta=emit_chip(pair,labels,source_prefix=raw,
        pair_entry=pi[PAIR_ENTRY],
        resolver_delta=cb-explicit,with_dispatcher=False)
    flipped,fl,flip_meta=emit_flip(chip,labels,source_prefix=raw,
                                    with_dispatcher=False)
    projected,pl,proj_meta=emit_projection(
        flipped,labels,source_prefix=raw,
        flip_root_entry=flip_meta["mode_root"],
        flip_table_entry=flip_meta["mode_table"],with_dispatcher=False)
    geometry=emit_geometry_long(long_hotspots=True)
    mask,kl,mask_meta=emit_mask()
    geom_off=len(projected)
    kernel_off=geom_off+len(geometry)
    base=projected+geometry+mask
    assert len(base)==kernel_off+len(mask)
    native,al,meta=emit_atomic(base,labels,source_prefix=raw,
        pair_entry=pi[PAIR_ENTRY],chip_entry=ci[CHIP_ENTRY],
        geometry_entry=geom_off,kernel_entry=kernel_off,
        context_entry=cm["entry"],projection_entry=pl[PROJECTION_ENTRY],
        with_dispatcher=False)
    assert native.startswith(base)
    assert len(native)<65534 and meta["atomic_single_native_entry"]
    assert meta["limit_three_slots_rechecked"] is True
    assert meta["source_chip_rechecked"] and meta["flip_modes_rechecked"]
    assert meta["installable"] is False
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    for group in (ll,cl,pi,ci,fl,pl,al):
        m.frame_labels.update(group)
    m.frame_labels["g5_015_col_flip_mask_footprint_native"]=kernel_off
    return m,meta,len(native)


def invoke(m,a,b,mode,*,owner=AMOS,fault=None,count=40000000):
    """No caller descriptors/hotspots/Limit. Fault applied INSIDE P2a."""
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x151000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[0],a&MASK32)
    m.uc.reg_write(DR[1],b&MASK32)
    m.uc.reg_write(DR[4],mode&MASK32)
    # Engine must IGNORE these decoy pointers unconditionally.
    for i,reg in enumerate((AR[0],AR[1],AR[4])):
        m.uc.reg_write(reg,0xdead0000+i*4)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]
            if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    hook=None
    seen=[0]
    if fault is not None:
        site=m.frame_base+m.frame_labels["g5_015_col_flip_mask_footprint_native"]
        def on_code(uc,address,size,user):
            if address==site:
                seen[0]+=1
                fault(m)
        hook=m.uc.hook_add(UC_HOOK_CODE,on_code,begin=site,end=site)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ATOMIC_ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 source atomic Flip MC68020 fault",
            a,b,mode,str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            "calls",m.calls[-12:],"status",m.status())) from exc
    finally:
        if hook is not None:
            m.uc.hook_del(hook)
    if fault is not None:assert seen[0]==1,("mask not reached",seen)
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in before.items():
        assert m.uc.reg_read(reg)==value,("AMOS ABI",reg,hex(value))
    assert m.d(2)==0
    v=m.d(3)
    v=v-0x100000000 if v&0x80000000 else v
    assert v in (-1,0,1)
    return v


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt,native_bytes=prepare(layout)
        assert receipt["public"] is False and receipt["frame_bytes"]==FRAME
        # Original bank metadata and signed AGBO hotspots, set BEFORE
        # source Bob registration so P0f stamps bind to these banks.
        for bank,hx,hy in ((10,-3,-2),(11,3,0)):
            new=set_hotspot(m.bank_payload(bank),1,hx,hy)
            assert len(new)==len(m.bank_payload(bank))
            m.uc.mem_write(m.find(bank)+24,new)
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1
        for ident,bank,x,y in BOBS:
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                  ident=ident,image=1,x=x,y=y)==1
        assert invoke(m,65,128,0)==-1 # P0j Chip not staged yet
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert chip_read(m,CHIP_ENTRY)==1
        assert m.invoke_guard("swap")==1
        live_masks=dict(m.chip_live)
        checks+=10

        cases=(
            ("none",None,None),
            ("global",(25,30,18,23),None),
            ("global_local",(25,30,18,23),(31,39,9,14)),
        )
        for cname,global_box,local_box in cases:
            assert set_limit(m,0,0,0,0,0)==1
            assert set_limit(m,128,0,0,0,0)==1
            if global_box:assert set_limit(m,0,*global_box)==1
            if local_box:assert set_limit(m,128,*local_box)==1
            native_limits=bytes(m.uc.mem_read(
                 m.frame_base+m.frame_labels[LIMIT_TABLE],129*16))
            screen=screen_size(m)
            assert screen[0]>0 and screen[1]>0
            for fa in range(4):
                for fb in range(4):
                    assert set_flip(m,FLIP_SET,65,fa)==1
                    assert set_flip(m,FLIP_SET,128,fb)==1
                    source,images=source_descriptors(m,(fa,fb),native_limits,screen)
                    for mode in (0,1):
                        want=pixel_oracle(source,images,(fa,fb),mode)
                        actual=invoke(m,65,128,mode)
                        assert actual==want,(
                            "atomic pixel oracle",layout,cname,fa,fb,mode,
                            actual,want)
                        checks+=1
                    checks+=2
            checks+=1

        # The input ABI rejects invalid IDs, modes and foreign owner.
        for a,b,mode in ((0,128,0),(65,129,1),(65,65,0),
                          (65,128,2),(65,128,-1)):
            assert invoke(m,a,b,mode)==-1
            checks+=1
        assert invoke(m,65,128,0,owner=AMOS+0x2000)==-1
        checks+=1
        # Even with READY, collision is a read-only authenticated query.
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert chip_read(m,CHIP_ENTRY)==1
        fa=fb=3
        assert set_flip(m,FLIP_SET,65,fa)==0
        source,images=source_descriptors(
            m,(fa,fb),
            bytes(m.uc.mem_read(m.frame_base+m.frame_labels[LIMIT_TABLE],129*16)),
            screen_size(m))
        assert invoke(m,65,128,1)==pixel_oracle(source,images,(fa,fb),1)
        assert dict(m.chip_live)==live_masks
        assert m.invoke_guard("swap")==1
        checks+=5

        # Force mutations *inside* the same native call, between the
        # first owner snapshot and the post-kernel source rechecks.
        flipat=m.frame_base+m.frame_labels[FLIP_TABLE]+64*4
        orig=m.get(flipat)
        assert orig==3
        assert invoke(m,65,128,1,fault=lambda mm:mm.put(flipat,2))==-1
        m.put(flipat,orig)
        checks+=2

        limitat=m.frame_base+m.frame_labels[LIMIT_TABLE]
        orig=m.get(limitat)
        assert invoke(m,65,128,1,fault=lambda mm:mm.put(limitat,orig+1))==-1
        m.put(limitat,orig)
        checks+=2

        epochat=m.p5lbroot()+4
        orig=m.get(epochat)
        assert invoke(m,65,128,1,fault=lambda mm:mm.put(epochat,orig+1))==-1
        m.put(epochat,orig)
        checks+=2

        # Complete 120-byte original P0j Chip pairs remain source-owned.
        assert dict(m.chip_live)==live_masks
        assert chip_read(m,CHIP_ENTRY)==1
        assert m.status() in (0,1,2)
        checks+=3
        print("G5_015_COL_FLIP_ATOMIC_NATIVE_LAYOUT_PASS",
              layout,dict(native_bytes=native_bytes,frame=FRAME,
                          capacity=128,source_pair=120,pixel_checks=96,
                          limit_slots=129,epoch_faults_refused=True,
                          masks="original P0j Chip",installable=False),
              flush=True)
    print("G5_015_COL_FLIP_ATOMIC_P0F_P0J_B8_MC68020_CPU_PASS",checks,
          dict(layouts=2,flips=(0,1,2,3),pixel_oracle=True,
               masks="original AGBO P0j Chip",no_mirror_cache=True,
               recheck="P0f AGBO Chip, Flip modes, 3 Limit slots, P5lb/B8 epoch",
               one_source_native_entry=True,capacity=128,
               public="UNCHANGED FAIL-CLOSED",installable=False,
               gates="MODELED MC68020, NOT TRUE B/C/D/DMA"),flush=True)
    return checks


if __name__=="__main__":
    check()
