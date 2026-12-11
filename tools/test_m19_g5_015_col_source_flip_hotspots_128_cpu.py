#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""True P5d/P5lb/B8 owner/epoch CPU proof of Col Flip hotspot projection.

The source P0f/P0j pair is obtained by CALLING the genuine verified
native Chip resolver, not by manufacturing 120B host descriptors.
Test both source layouts and modes 0..3, including B5 READY read-only,
corrupt mode, stale owner/epoch, invalid IDs and no partial writes.
The pair projector alone does not authenticate caller-supplied hotspot
bytes: the future Col chain must pass only P0f-stamped AGBO values.
The existing public guarded Col remains unchanged and refuses Flip 1..3.
Not real AMOS Runtime/Compiler, OS/DMA or physical Amiga qualification.
"""
from __future__ import annotations

from struct import pack,unpack
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_015_col_source_flip_pair_hotspots_128_emit import (
    emit, ENTRY, OUTPUT_BYTES,
)
from m19_g5_015_bob_col_pair_chip_128_emit import ENTRY as CHIP_ENTRY
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET, ROOT as FLIP_ROOT, TABLE as FLIP_TABLE
from test_m19_g5_015_bob_col_source_kernel_128_cpu import (
    prepare,BOBS,SCREEN_W,SCREEN_H,
)
from test_m19_g5_015_bob_flip_128_cpu import invoke as set_flip
from m19_p0a_multi_bob_abk import parse_payload,set_hotspot
from test_m5_generic import AMOS,DR,AR,STACK,STOP

PAIR=0x5a000
OUT=0x5b000
HOT=0x5e000
MASK32=0xffffffff
SENTINEL=b"\xa5"*OUTPUT_BYTES


def invoke(m,name,a=65,b=128,*,pair=PAIR,hot=HOT,out=OUT,owner=AMOS,
           count=30000000):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x151000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[0],a&MASK32)
    m.uc.reg_write(DR[1],b&MASK32)
    m.uc.reg_write(AR[0],pair)
    m.uc.reg_write(AR[1],pair if name==CHIP_ENTRY else hot)
    m.uc.reg_write(AR[6],out)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7] if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[name],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 source Flip Col projection MC68020",
            name,a,b,str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in before.items():
        assert m.uc.reg_read(reg)==value,("AMOS ABI",name,reg)
    assert m.d(2)==0
    assert m.d(3) in (0,1)
    return m.d(3)


def expected(m,mode_a,mode_b):
    values=[]
    for (_,bank,_,_),mode in zip(BOBS,(mode_a,mode_b)):
        im=parse_payload(m.bank_payload(bank)).image(1)
        values.extend((
            im.width-1-im.hotspot_x if mode&1 else im.hotspot_x,
            im.height-1-im.hotspot_y if mode&2 else im.hotspot_y))
    return tuple(values)+(mode_a,mode_b)


def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,_=prepare(layout)
        # Reconstruct the unrelocated source root that the existing
        # fixture actually used; NEVER patch the installed Lib.
        base=m.col_source_unrelocated_native
        raw=m.col_source_original_prefix
        labels=m.col_source_labels
        flip=m.col_flip_meta
        assert flip["slots"]==128
        native,proj_labels,meta=emit(
            base,labels,source_prefix=raw,
            flip_root_entry=flip["mode_root"],
            flip_table_entry=flip["mode_table"],with_dispatcher=False)
        assert meta["capacity"]==128 and meta["bytes"]==24
        assert not meta["installable"]
        m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
        m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
        m.frame_labels.update(proj_labels)
        # Exact AGBO bank payloads/stamps before binding the objects.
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
        # Require the TRUE source P0j cached-Chip identity, not a fake
        # host pair. It is not prepared before the first B7 draw.
        m.uc.mem_write(PAIR,b"\0"*120)
        assert invoke(m,CHIP_ENTRY)==0
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert invoke(m,CHIP_ENTRY)==1
        snapshot=bytes(m.uc.mem_read(PAIR,120))
        assert snapshot[:4]==pack(">I",10)
        assert snapshot[60:64]==pack(">I",11)
        h=tuple(v for _,bank,_,_ in BOBS
                for v in (parse_payload(m.bank_payload(bank)).image(1).hotspot_x,
                          parse_payload(m.bank_payload(bank)).image(1).hotspot_y))
        m.uc.mem_write(HOT,pack(">4h",*h))
        count+=12
        # B5 READY collision is read-only. No mode mutation allowed.
        m.uc.mem_write(OUT,SENTINEL)
        assert invoke(m,ENTRY)==1
        assert unpack(">6i",bytes(m.uc.mem_read(OUT,24)))==expected(m,0,0)
        assert m.status()==2
        assert set_flip(m,FLIP_SET,65,1)==0
        assert m.invoke_guard("swap")==1
        count+=5
        for ma,mb in ((0,0),(1,0),(0,2),(1,3),(3,3),(2,1),(0,3),(3,0)):
            assert set_flip(m,FLIP_SET,65,ma)==1
            assert set_flip(m,FLIP_SET,128,mb)==1
            m.uc.mem_write(OUT,SENTINEL)
            assert invoke(m,ENTRY)==1
            assert unpack(">6i",bytes(m.uc.mem_read(OUT,24)))==expected(m,ma,mb)
            # READY remains readable, with source B5/P5lb/B8 unchanged.
            assert m.public_compat("p5k_bob_draw_entry")==1
            m.uc.mem_write(OUT,SENTINEL)
            assert invoke(m,ENTRY)==1
            assert unpack(">6i",bytes(m.uc.mem_read(OUT,24)))==expected(m,ma,mb)
            assert m.status()==2
            assert m.invoke_guard("swap")==1
            count+=8

        # No partial writes: corrupt Flip table data, identities and
        # current source screen epoch always reject while preserving 24B.
        table=m.frame_base+m.frame_labels[FLIP_TABLE]
        root=m.frame_base+m.frame_labels[FLIP_ROOT]
        old=m.get(table+64*4);m.put(table+64*4,4)
        m.uc.mem_write(OUT,SENTINEL)
        assert invoke(m,ENTRY)==0
        assert bytes(m.uc.mem_read(OUT,OUTPUT_BYTES))==SENTINEL
        m.put(table+64*4,old)
        count+=2
        old_epoch=m.get(root+4);m.put(root+4,old_epoch+1)
        assert invoke(m,ENTRY)==1
        assert unpack(">6i",bytes(m.uc.mem_read(OUT,24)))==expected(m,0,0)
        m.put(root+4,old_epoch)
        count+=2
        p5lb=m.p5lbroot()
        old_lb=m.get(p5lb+4);m.put(p5lb+4,old_lb+1)
        m.uc.mem_write(OUT,SENTINEL)
        assert invoke(m,ENTRY)==0
        assert bytes(m.uc.mem_read(OUT,24))==SENTINEL
        m.put(p5lb+4,old_lb)
        count+=2
        for a,b in ((0,128),(65,129),(65,65)):
            m.uc.mem_write(OUT,SENTINEL)
            assert invoke(m,ENTRY,a,b)==0
            assert bytes(m.uc.mem_read(OUT,24))==SENTINEL
            count+=2
        # A caller corrupting the supposedly source-verified P0j
        # descriptor is refused before result publication.
        prev=m.get(PAIR+32)
        m.put(PAIR+32,65536)
        m.uc.mem_write(OUT,SENTINEL)
        assert invoke(m,ENTRY)==0
        assert bytes(m.uc.mem_read(OUT,24))==SENTINEL
        m.put(PAIR+32,prev)
        count+=2
        # Test deliberately uses the same original Chip P0j descriptors
        # and a single real source owner on two address placements.
        assert bytes(m.uc.mem_read(PAIR,120))==snapshot
        count+=1
    print("G5_015_COL_SOURCE_FLIP_HOTSPOTS_128_MC68020_CPU_PASS",count,
          dict(layouts=2,capacity=128,source_p0f_p0j_pair=True,
               original_agbo_signed_words=True,mirrored_long_hotspots=True,
               modes=(0,1,2,3),ready_read_only=True,
               owner_epoch_recheck=True,output_atomic=True,
               no_cache=True,one_source_flip_table=True,
               public_col="UNCHANGED FAIL-CLOSED",installable=False,
               gates="MODELED 68020, NOT B/C/D/REAL DMA"),flush=True)
    return count


if __name__=="__main__":
    check()
