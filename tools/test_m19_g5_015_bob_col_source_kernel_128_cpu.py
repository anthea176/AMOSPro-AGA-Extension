#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 0.15 P0f/P0j -> real P2a source geometry -> real mask kernel.

MC68020 in Unicorn, two independent address layouts. OS/AMOS/graphics
are MODELED, no real AMOS Runtime, Compiler, Blitter or DMA. Original
AGBO hotspots, screen geometry and current-epoch Limit are read from
native source state. The original fixture's A0/A1/A4 are decoys.
No public Aga Bob Col token.
"""
from __future__ import annotations

from struct import pack, unpack
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_col_pair_128_emit import emit as pair_emit,ENTRY as PAIR_ENTRY
from m19_g5_015_limit_bob_128_emit import emit as limit_emit,ROOT as LIMIT_ROOT,R as LIMIT_R
from m19_g5_015_limit_context_128_emit import emit as context_emit
from test_m19_g5_015_limit_bob_128_cpu import invoke as set_limit
from test_m19_p0a_r88_get_gate_a import SCREEN_W,SCREEN_H
from m19_g5_015_bob_col_pair_chip_128_emit import emit as chip_emit, ENTRY as CHIP_ENTRY
from m19_g5_015_bob_col_pair_geometry_128_emit import emit as geometry_emit, ENTRY as GEOMETRY_ENTRY
from m19_g5_015_bob_col_wide_mask_128_emit import emit as kernel_emit, ENTRY as KERNEL_ENTRY
from m19_g5_015_bob_col_source_kernel_128_emit import emit,ENTRY
from m19_g5_015_bob_col_amos_abi_128_emit import (
    emit as emit_col_amos_abi, ENTRY as ABI_ENTRY,
)
from m19_g5_015_bob_flip_128_emit import emit as emit_flip_128, SET as FLIP_SET
from m19_g5_015_bob_flip_col_guard_128_emit import (
    emit as emit_flip_col_guard, ENTRY as FLIP_COL_ENTRY,
)
from test_m19_g5_015_bob_flip_128_cpu import invoke as set_flip
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from m19_p0a_multi_bob_abk import parse_payload,set_hotspot
from test_m5_generic import AMOS,DR,AR,STACK,STOP

SCREEN=0x58000
HOT=0x5E000
LIMITS=0x5F000
BOBS=((65,10,27,41),(128,11,33,43))
LIMIT_BYTES=129*16
MASK32=0xffffffff
ARGS=SCREEN+0x100


def prepare(layout):
    m,_=loaded(layout)
    callback=m.labels["p5i_b7_callback_entry"]
    explicit=m.labels["explicit_image_resolve_entry"]
    raw,labels,_=p5li_emit(m.bank_delta,m.guard_delta,
        callback-m.labels["registry_state"],
        callback-m.labels["registry_close_entry"])
    lim,ll,_=limit_emit(raw,labels,source_prefix=raw,with_dispatcher=False)
    ctx,cl,cm=context_emit(lim,labels,source_prefix=raw,limit_labels=ll,
                           guard_delta=m.guard_delta,with_dispatcher=False)
    pair,pi,_=pair_emit(ctx,labels,source_prefix=raw,with_dispatcher=False)
    wide,wi,_=kernel_emit(pair,source_prefix=raw,with_dispatcher=False)
    chip,ci,_=chip_emit(wide,labels,source_prefix=raw,
        pair_entry=pi[PAIR_ENTRY],resolver_delta=callback-explicit,
        with_dispatcher=False)
    geom,gi,_=geometry_emit(chip,source_prefix=raw,with_dispatcher=False)
    native,li,receipt=emit(geom,labels,source_prefix=raw,
        pair_entry=pi[PAIR_ENTRY],
        chip_entry=ci[CHIP_ENTRY]-0,
        geometry_entry=gi[GEOMETRY_ENTRY]-0,
        kernel_entry=wi[KERNEL_ENTRY]-0,context_entry=cm["entry"],
        with_dispatcher=False)
    assert native.startswith(geom) and receipt["capacity"]==128
    assert receipt["no_caller_descriptors"] is True
    assert receipt["source_hotspots"] and receipt["recheck_source_hotspots"]
    assert receipt["source_screen_limit"] and receipt["recheck_screen_limit"]
    flipped,flip_labels,flip_meta=emit_flip_128(
        native,labels,source_prefix=raw,with_dispatcher=False)
    assert flipped.startswith(native) and flip_meta["slots"]==128
    full,abi_labels,abi_meta=emit_col_amos_abi(
        flipped,source_prefix=raw,source_entry=receipt["entry"],
        with_dispatcher=False)
    assert full.startswith(flipped) and abi_meta["args_bytes"]==8
    guarded,guard_labels,guard_meta=emit_flip_col_guard(
        full,labels,source_prefix=raw,
        flip_root_entry=flip_meta["mode_root"],
        flip_table_entry=flip_meta["mode_table"],
        col_amos_entry=abi_meta["entry"],with_dispatcher=False)
    assert guarded.startswith(full) and guard_meta["arguments_popped"]==8
    assert abi_meta["public"].startswith("PENDING")
    native=guarded
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(ll)
    m.frame_labels.update(cl)
    m.frame_labels.update(pi)
    m.frame_labels.update(wi)
    m.frame_labels.update(ci)
    m.frame_labels.update(gi)
    m.frame_labels.update(li)
    m.frame_labels.update(flip_labels)
    m.frame_labels.update(abi_labels)
    m.frame_labels.update(guard_labels)
    # Expose ONLY the exact unrelocated source/Flip root to a separate
    # private source-integrated CPU fixture. No change to this test's
    # existing Col semantics or to the public candidate/AP20.
    m.col_source_unrelocated_native = native
    m.col_source_original_prefix = raw
    m.col_source_labels = labels
    m.col_flip_meta = flip_meta
    return m,receipt


def invoke(m,a,b,mode,hot,*,screen=(640,480),limits=None,owner=AMOS,
           hot_ptr=HOT,screen_ptr=SCREEN,limit_ptr=LIMITS,count=35000000):
    m.uc.mem_write(SCREEN,pack(">2I",*(v&MASK32 for v in screen)))
    m.uc.mem_write(HOT,pack(">4h",*hot))
    table=bytes(LIMIT_BYTES) if limits is None else bytes(limits)
    assert len(table)==LIMIT_BYTES
    m.uc.mem_write(LIMITS,table)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    for r,value in ((DR[0],a),(DR[1],b),(DR[4],mode),
                    (AR[0],screen_ptr),(AR[1],hot_ptr),(AR[4],limit_ptr)):
        m.uc.reg_write(r,value&MASK32)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7] if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 source collision native",
            a,b,mode,str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-16:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for r,value in before.items():
        assert m.uc.reg_read(r)==value,("AMOS ABI",r,hex(value),hex(m.uc.reg_read(r)),
            "D3",hex(m.d(3)),"PC",hex(m.uc.reg_read(UC_M68K_REG_PC)),
            "SP",hex(m.a(7)),"LAST_CALLS",m.calls[-8:])
    assert m.d(2)==0
    v=m.d(3)
    v=v-0x100000000 if v & 0x80000000 else v
    assert v in (-1,0,1)
    return v

def invoke_amos_col(m,a,b,mode,*,owner=AMOS,count=35000000):
    """Exact historical GETP: D3 mode, A3 -> [B,A], +8 unconditionally."""
    m.uc.mem_write(ARGS,pack(">II",b&MASK32,a&MASK32))
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[3],ARGS)
    m.uc.reg_write(DR[3],mode&MASK32)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]
            if r not in (DR[2],DR[3],AR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[FLIP_COL_ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 source Col AMOS GETP ABI",a,b,mode,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4 and m.a(3)==ARGS+8
    for reg,value in before.items():
        assert m.uc.reg_read(reg)==value,("G5 Col AMOS ABI",reg)
    assert m.d(2)==0
    value=m.d(3)
    return value-0x100000000 if value&0x80000000 else value


def expected(m,mode,hot,screen=(SCREEN_W,SCREEN_H),limits=None):
    records=[]
    for i,(ident,bank,x,y) in enumerate(BOBS):
        image=parse_payload(m.bank_payload(bank)).image(1)
        ox=x-hot[i*2];oy=y-hot[i*2+1]
        l,t=max(0,ox),max(0,oy)
        r,b=min(screen[0],ox+image.width),min(screen[1],oy+image.height)
        if limits is not None:
            for slot in (0,ident):
                rect=unpack(">4i",limits[slot*16:(slot+1)*16])
                if rect!=(0,0,0,0):
                    l,t=max(l,rect[0]),max(t,rect[1])
                    r,b=min(r,rect[2]),min(b,rect[3])
        records.append((image,ox,oy,l,t,r,b))
    a,b=records
    l,t=max(a[3],b[3]),max(a[4],b[4])
    r,bottom=min(a[5],b[5]),min(a[6],b[6])
    if r<=l or bottom<=t:
        return 0
    if mode==0:
        return 1
    for y in range(t,bottom):
        for x in range(l,r):
            if a[0].visible(x-a[1],y-a[2]) and b[0].visible(x-b[1],y-b[2]):
                return 1
    return 0


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        # Distinct signed hotspots in the two original banks; align
        # the two logical origins at (30,43). Modify source fixture
        # BEFORE object binding/staging via the format's host builder.
        for bank,hx,hy in ((10,-3,-2),(11,3,0)):
            new=set_hotspot(m.bank_payload(bank),1,hx,hy)
            assert len(new)==len(m.bank_payload(bank))
            m.uc.mem_write(m.find(bank)+24,new)
            assert m.bank_payload(bank)==new
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1
        for ident,bank,x,y in BOBS:
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1
        hot=tuple(v for _,bank,_,_ in BOBS
                  for v in (parse_payload(m.bank_payload(bank)).image(1).hotspot_x,
                            parse_payload(m.bank_payload(bank)).image(1).hotspot_y))
        assert invoke(m,65,128,0,hot)==-1 # no original Chip staging yet
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.chip_live
        checks+=8
        immutable=(bytes(m.bank_payload(10)),bytes(m.bank_payload(11)),
                   dict(m.chip_live),dict(m.metadata))
        for mode in (0,1):
            actual=invoke(m,65,128,mode,hot)
            calculated=expected(m,mode,hot)
            assert actual==calculated,(layout,mode,actual,calculated)
            checks+=2
        # Exercise the historical A3 GETP ABI with source-owned B7/Chip.
        for a,b,mode in ((65,128,0),(65,128,1),(65,128,2),
                         (65,128,-1),(65,65,0),(0,128,0)):
            assert invoke_amos_col(m,a,b,mode)==invoke(m,a,b,mode,hot)
            checks+=1
        # No configured rectangle yet: reject external attempts to
        # supply a different screen or global clipping rectangle.
        limits=bytearray(LIMIT_BYTES)
        limits[:16]=pack(">4i",0,0,1,1)
        for mode in (0,1):
            assert invoke(m,65,128,mode,hot,limits=limits)==expected(m,mode,hot)
            assert invoke(m,65,128,mode,hot,screen_ptr=0,limit_ptr=0)==expected(m,mode,hot)
        checks+=4

        # A current nonzero Flip must never return a false collision
        # on the old unmirrored Chip masks. B5 can be READY for Col:
        # only the current screen Flip mode table is examined.
        assert m.invoke_guard("swap")==1
        for ident,mode in ((65,1),(65,2),(128,3)):
            assert set_flip(m,FLIP_SET,ident,mode)==1
            for collision_mode in (0,1):
                assert invoke_amos_col(m,65,128,collision_mode)==-1
                checks+=1
            assert set_flip(m,FLIP_SET,ident,0)==1
            assert invoke_amos_col(m,65,128,0)==expected(m,0,hot)
            checks+=2
        # Original native Col remains read-only in READY after a draw.
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert invoke_amos_col(m,65,128,0)==expected(m,0,hot)
        assert m.invoke_guard("swap")==1
        checks+=3

        # Set real limits in IDLE through the native setter.
        assert m.invoke_guard("swap")==1
        assert set_limit(m,0,0,0,1,1)==1
        for mode in (0,1):
            assert invoke(m,65,128,mode,hot,limit_ptr=0)==0
        assert set_limit(m,0,0,0,SCREEN_W,SCREEN_H)==1
        assert set_limit(m,128,31,41,9,8)==1
        limits[:16]=pack(">4i",0,0,SCREEN_W,SCREEN_H)
        limits[128*16:129*16]=pack(">4i",31,41,40,49)
        for mode in (0,1):
            actual=invoke(m,65,128,mode,hot)
            assert actual==expected(m,mode,hot,limits=limits)
        checks+=8

        for mode in (0,1):
            assert invoke_amos_col(m,65,128,mode)==expected(m,mode,hot,limits=limits)
            checks+=1

        # Stale Limit configuration is ignored; stale live P5lb/B8
        # identity is refused, not mistaken for an unconfigured screen.
        lr=m.frame_base+m.frame_labels[LIMIT_ROOT]
        epoch=m.get(lr+LIMIT_R["epoch"])
        m.put(lr+LIMIT_R["epoch"],epoch+1)
        assert invoke(m,65,128,0,hot)==expected(m,0,hot)
        m.put(lr+LIMIT_R["epoch"],epoch)
        lb=m.p5lbroot()+4
        orig=m.get(lb);m.put(lb,orig+1)
        assert invoke(m,65,128,0,hot)==-1
        m.put(lb,orig)
        assert set_limit(m,0,0,0,0,0)==1
        assert set_limit(m,128,0,0,0,0)==1
        checks+=4
        for a,b,mode in ((0,128,0),(65,129,1),(65,65,1),
                         (65,128,2),(65,128,-1)):
            assert invoke(m,a,b,mode,hot)==-1,(layout,a,b,mode)
            checks+=1
        # Invalid caller screen is ignored, but actual logical width
        # must be positive and fit the bound physical BitMaps.
        assert invoke(m,65,128,0,hot,screen=(0,480))==expected(m,0,hot)
        sw=m.real_state+12;sh=m.real_state+16
        oldw=m.get(sw);oldh=m.get(sh)
        for invalid in (0,0xffffffff,0x7fffffff):
            m.put(sw,invalid)
            assert invoke(m,65,128,0,hot)==-1
            m.put(sw,oldw)
            checks+=1
        m.put(sh,43)
        assert invoke(m,65,128,0,hot)==0 # actual footprint starts at y=43
        m.put(sh,oldh)
        guard=m.entry+m.labels["frame_guard_state"]
        oldstatus=m.get(guard);m.put(guard,3)
        assert invoke(m,65,128,0,hot)==-1
        m.put(guard,oldstatus)
        checks+=3
        assert invoke(m,65,128,0,hot,owner=AMOS+0x2000)==-1
        # Independent caller hotspot storage is not a source of truth.
        forged=(30000,30000,-30000,-30000)
        assert expected(m,0,hot)==1 and expected(m,0,forged)==0
        for mode in (0,1):
            assert invoke(m,65,128,mode,forged)==expected(m,mode,hot)
            assert invoke(m,65,128,mode,forged,hot_ptr=0)==expected(m,mode,hot)
        # Reject malformed source directory size/offset, even when
        # the generation and already staged Chip identity still match.
        ptr=m.find(10)+24
        for off,wrong in ((10,pack(">H",38)),(12,pack(">I",34))):
            old=bytes(m.uc.mem_read(ptr+off,len(wrong)))
            m.uc.mem_write(ptr+off,wrong)
            assert invoke(m,65,128,0,hot)==-1
            m.uc.mem_write(ptr+off,old)
        checks+=8
        stamp=m.frame_base+m.frame_labels["identity_stamp_table"]+64*16+4
        orig=m.get(stamp);m.put(stamp,orig+1)
        assert invoke(m,65,128,1,hot)==-1
        m.put(stamp,orig)
        assert invoke(m,65,128,0,hot)==expected(m,0,hot)
        checks+=3
        assert (bytes(m.bank_payload(10)),bytes(m.bank_payload(11)),
                dict(m.chip_live),dict(m.metadata))==immutable
        checks+=1
    print("G5_015_P0F_P0J_P2A_SOURCE_COLLISION_128_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,source_Bob_IDs=(65,128),
               original_bank_mask=True,full_120B_to_80B_to_kernel=True,
               no_foreign_descriptors=True,exact_P0f_recheck=True,
               hotspot_source="P0f stamp + original AGBO directory + recheck",
               caller_hotspot_ignored=True,
               screen_and_Limit="source P5lb/B8 physical geometry and epoch; rechecked",
               caller_screen_limit_ignored=True,
               Flip="CHIP VARIANT PENDING",
               public_amos_abi="PRIVATE SOURCE ADAPTER, 8-byte A3 pop",
               flip_guard="MODE 1/2/3 REFUSED, READY mode0 READ-ONLY",
               public="PENDING",installable=False,
               B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks


if __name__=="__main__":
    check()
