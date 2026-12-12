#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 0.15 PRIVATE linked MC68020 source Flip collision pixel oracle.

The input comes from P5d/P0f/P0j real native bank/cache and P5lb/B8,
not a hand-built descriptor: native authenticated 120B Chip pair ->
native owner/epoch Flip LONG hotspot projection -> source-pinned P2a
LONG geometry (genuine screen and 129 native Limit slots) -> source-pinned
P2a original Chip mask with inverted X/Y source-bit addresses.
The standalone geometry/mask fragments are staged at isolated mapped
addresses to bypass the FULL AP20 group's 65534-byte capacity; they
are NOT a second candidate, a public route, or an installable Lib.
There is not yet a single atomic inter-call owner/epoch recheck.
AMOS/Exec/DMA are MODELED; two layouts do NOT qualify B or C.
"""
from __future__ import annotations

from struct import Struct,pack,unpack,unpack_from
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_015_bob_col_pair_geometry_128_emit import source_verified_variant
from m19_g5_015_col_flip_bit_kernel_128_emit import emit as emit_mask
from m19_g5_015_col_source_flip_pair_hotspots_128_emit import (
    emit as emit_projection, ENTRY as PROJECTION_ENTRY,
)
from m19_g5_015_bob_col_pair_chip_128_emit import ENTRY as CHIP_ENTRY
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET
from m19_g5_015_limit_bob_128_emit import TABLE as LIMIT_TABLE
from test_m19_g5_015_bob_col_source_kernel_128_cpu import (
    prepare,BOBS
)
from test_m19_g5_015_col_source_flip_hotspots_128_cpu import (
    invoke as invoke_projection, PAIR,HOT,OUT as PROJ_OUT
)
from test_m19_g5_015_bob_flip_128_cpu import invoke as set_flip
from test_m19_g5_015_limit_bob_128_cpu import invoke as set_limit
from m19_p0a_multi_bob_abk import parse_payload,set_hotspot
from test_m5_generic import AMOS,DR,AR,STACK,STOP

DESC=Struct(">6i4I")
# The Machine() source allocator starts at 0x200000; 0xC/D00000
# are DYNAMIC RAM and can be overwritten by original P0j allocations.
# This isolated fixture reserves four nonoverlapping addresses below it.
GEOM_CODE=0x190000
MASK_CODE=0x198000
SCREEN_PAIR=0x1C0000
GEOM_OUT=0x1D0000
MASK32=0xffffffff
SENTINEL=b"\xa5"*80
assert DESC.size==40


def native_call(m,addr,regs,*,count=6000000):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x151000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x42000+256*i)
    m.uc.reg_write(AR[5],AMOS)
    for reg,value in regs.items():
        m.uc.reg_write(reg,value&MASK32)
    saved={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]
           if reg not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(addr,STOP,count=count)
    except Exception as exc:
        from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
        pc=m.uc.reg_read(UC_M68K_REG_PC)
        decoded=tuple((hex(i.address),i.mnemonic,i.op_str,i.bytes.hex())
                      for i in Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020).disasm(
                          bytes(m.uc.mem_read(addr,0x100)),addr)
                      if pc-24<=i.address<=pc+12)
        raise AssertionError(("G5 source Flip LONG geometry+mask",
            hex(addr),str(exc),hex(pc),decoded,
            "D0_D1",hex(m.d(0)),hex(m.d(1)),
            "A0_A1",hex(m.a(0)),hex(m.a(1)),
            "CODE",bytes(m.uc.mem_read(pc,12)).hex(),
            "EXPECTED",m.g5_expected_geometry[pc-addr:pc-addr+16].hex(),
            "FRAME_BASE",hex(m.frame_base),
            m.calls[-8:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in saved.items():
        assert m.uc.reg_read(reg)==value,("AMOS ABI",hex(addr),reg)
    assert m.d(2)==0
    v=m.d(3)
    return v-0x100000000 if v&0x80000000 else v


def screen_size(m):
    return m.get(m.real_state+12),m.get(m.real_state+16)


def geometry(m,limit_ptr,*,hot_ptr=PROJ_OUT):
    live=bytes(m.uc.mem_read(GEOM_CODE,len(m.g5_expected_geometry)))
    if live!=m.g5_expected_geometry:
        bad=next(i for i,(a,b) in enumerate(zip(live,m.g5_expected_geometry)) if a!=b)
        raise AssertionError(('G5 GEOM CODE MUTATED BEFORE INVOCATION',hex(m.frame_base),bad,
                              live[max(0,bad-8):bad+16].hex(),
                              m.g5_expected_geometry[max(0,bad-8):bad+16].hex()))
    w,h=screen_size(m)
    m.uc.mem_write(SCREEN_PAIR,pack(">2I",w,h))
    m.uc.mem_write(GEOM_OUT,SENTINEL)
    status=native_call(m,GEOM_CODE,{
        DR[0]:65,DR[1]:128,AR[0]:PAIR,AR[1]:SCREEN_PAIR,
        AR[3]:hot_ptr,AR[4]:limit_ptr,AR[6]:GEOM_OUT})
    return status,bytes(m.uc.mem_read(GEOM_OUT,80))


def source_descriptors(m,modes,limits,screen):
    expected=[]
    imgs=[]
    for i,(ident,bank,x,y) in enumerate(BOBS):
        image=parse_payload(m.bank_payload(bank)).image(1)
        imgs.append(image)
        mode=modes[i]
        hx=image.width-1-image.hotspot_x if mode&1 else image.hotspot_x
        hy=image.height-1-image.hotspot_y if mode&2 else image.hotspot_y
        ox,oy=x-hx,y-hy
        left,top=max(0,ox),max(0,oy)
        right,bottom=min(screen[0],ox+image.width),min(screen[1],oy+image.height)
        if limits is not None:
            for slot in (0,ident):
                a,b,c,d=unpack_from(">4i",limits,16*slot)
                if (a,b,c,d)!=(0,0,0,0):
                    left=max(left,a);top=max(top,b)
                    right=min(right,c);bottom=min(bottom,d)
        if right<=left or bottom<=top:
            left=top=right=bottom=0
        # The mask pointer is part of the ORIGINAL P0j-checked pair
        # in engine Chip, not a second mirrored source allocation.
        pair=bytes(m.uc.mem_read(PAIR,120))
        obj=unpack_from(">6I",pair,60*i)
        pic=unpack_from(">9I",pair,60*i+24)
        assert obj[0]==bank and obj[1]==1 and obj[4]==1
        assert pic[2:5]==(image.width,image.height,image.stride)
        maskptr=pic[1]
        if maskptr:
            assert image.mask is not None
            assert bytes(m.uc.mem_read(maskptr,len(image.mask)))==image.mask
        else:
            assert image.mask is None
        expected.append((left,top,right,bottom,ox,oy,
                         image.width,image.height,image.stride,maskptr))
    return expected,imgs


def pixel_oracle(expected,imgs,modes,mode):
    a,b=expected
    l,t=max(a[0],b[0]),max(a[1],b[1])
    r,bottom=min(a[2],b[2]),min(a[3],b[3])
    if r<=l or bottom<=t:return 0
    if mode==0:return 1
    for y in range(t,bottom):
        for x in range(l,r):
            valid=True
            for desc,im,flip in zip(expected,imgs,modes):
                xx=x-desc[4];yy=y-desc[5]
                if flip&1:xx=im.width-1-xx
                if flip&2:yy=im.height-1-yy
                if not im.visible(xx,yy):
                    valid=False
                    break
            if valid:return 1
    return 0


def check():
    legacy=source_verified_variant()
    long=source_verified_variant(long_hotspots=True)
    mask,mask_labels,mask_meta=emit_mask()
    assert legacy!=long and len(legacy)>0 and len(long)>0
    assert len(long)<32766 and mask_meta["geometry_max_side"]==65535
    assert not mask_meta["installable"]
    checks=4

    for layout in ("interpreted","compiled"):
        m,_=prepare(layout)
        # Entire original P5d/P0f/P0j/B8 screen root, plus new
        # projected hotspot service. No modification to installed Lib.
        source,labels,projected=emit_projection(
            m.col_source_unrelocated_native,
            m.col_source_labels,
            source_prefix=m.col_source_original_prefix,
            flip_root_entry=m.col_flip_meta["mode_root"],
            flip_table_entry=m.col_flip_meta["mode_table"],
            with_dispatcher=False)
        assert projected["capacity"]==128
        m.uc.mem_write(m.frame_base,relocate(source,m.frame_base,{},m.uc))
        m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(source))
        m.frame_labels.update(labels)
        m.g5_expected_geometry=long
        print('G5_015_GEOM_CODE_FORENSIC',dict(layout=layout,
              frame_base=hex(m.frame_base),geom=hex(GEOM_CODE),
              original=long[0x30:0x60].hex()),flush=True)
        for addr,fragment in ((GEOM_CODE,long),(MASK_CODE,mask)):
            m.uc.mem_write(addr,fragment)
            m.uc.ctl_remove_cache(addr,addr+len(fragment))
        for bank,hx,hy in ((10,-3,-2),(11,3,0)):
            p=set_hotspot(m.bank_payload(bank),1,hx,hy)
            assert len(p)==len(m.bank_payload(bank))
            m.uc.mem_write(m.find(bank)+24,p)
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1
        for ident,bank,x,y in BOBS:
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1
        h=tuple(v for _,bank,_,_ in BOBS
                for v in (parse_payload(m.bank_payload(bank)).image(1).hotspot_x,
                          parse_payload(m.bank_payload(bank)).image(1).hotspot_y))
        m.uc.mem_write(HOT,pack(">4h",*h))
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert invoke_projection(m,CHIP_ENTRY)==1
        assert m.invoke_guard("swap")==1
        # P0j cached mask payload stays source-owned over the whole query.
        immutable_pair=bytes(m.uc.mem_read(PAIR,120))
        chips=dict(m.chip_live)
        count_masked=0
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
            limit_ptr=m.frame_base+m.frame_labels[LIMIT_TABLE]
            native_limits=bytes(m.uc.mem_read(limit_ptr,129*16))
            assert len(native_limits)==2064
            screen=screen_size(m)
            assert all(x>0 for x in screen)
            for fa in range(4):
                for fb in range(4):
                    assert set_flip(m,FLIP_SET,65,fa)==1
                    assert set_flip(m,FLIP_SET,128,fb)==1
                    assert invoke_projection(m,PROJECTION_ENTRY)==1
                    proj=unpack(">6i",bytes(m.uc.mem_read(PROJ_OUT,24)))
                    assert tuple(proj[4:])==(fa,fb)
                    status,geoms=geometry(m,limit_ptr)
                    assert status==1,(layout,cname,fa,fb,status)
                    exp,imgs=source_descriptors(m,(fa,fb),native_limits,screen)
                    for i in range(2):
                        desc=DESC.unpack_from(geoms,40*i)
                        assert desc==exp[i],(layout,cname,fa,fb,i,desc,exp[i])
                        if imgs[i].mask is not None:count_masked+=1
                    for mode in (0,1):
                        hit=native_call(m,MASK_CODE,{
                            DR[0]:mode,DR[1]:fa,DR[4]:fb,
                            AR[0]:GEOM_OUT,AR[1]:GEOM_OUT+40})
                        want=pixel_oracle(exp,imgs,(fa,fb),mode)
                        assert hit==want,(layout,cname,fa,fb,mode,hit,want)
                        checks+=1
                    checks+=4
            checks+=1
        # Signed LONG very wide projected hotspots cannot be rounded
        # or misread as signed WORD by native P2a geometry.
        before=bytes(m.uc.mem_read(PROJ_OUT,24))
        m.uc.mem_write(PROJ_OUT,pack(">i",-0x80000000))
        assert geometry(m,limit_ptr)==(0,SENTINEL)
        m.uc.mem_write(PROJ_OUT,before)
        assert bytes(m.uc.mem_read(PAIR,120))==immutable_pair
        assert dict(m.chip_live)==chips
        checks+=3
        # Source-only isolated pixels are not proof that the public
        # Col currently accepts Flip: it still MUST refuse nonzero.
        assert m.frame_labels[PROJECTION_ENTRY]>=0
        assert m.col_flip_meta["slots"]==128
        checks+=2
        print("G5_015_FLIP_GEOMETRY_MASK_LAYOUT_PASS",
              layout,dict(pixel_cases=3*16*2,masked_descriptors=count_masked,
                          screen=screen,source_pair_sha=immutable_pair[:8].hex()),
              flush=True)
    print("G5_015_COL_FLIP_LONG_GEOMETRY_SOURCE_MASK_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,flips=(0,1,2,3),
               P0f_P0j_chip="genuine original source",hotspots="source P5lb/B8 projected LONG",
               limits="genuine 129 native slots",image_dimensions="AGBO actual",
               mask_reads="original Chip P0j no copied mirrors",
               oracle="independent per-pixel, rectangle and bit mask",
               path="ISOLATED FRAGMENTS NOT PUBLIC AP20",installable=False,
               gates="MODELED MC68020, NOT B/C/D/DMA"),flush=True)
    return checks


if __name__=="__main__":
    check()
