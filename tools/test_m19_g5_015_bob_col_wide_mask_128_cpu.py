#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 0.15 appended original P2a MC68020 pixel collision at wide AGBO W/H.

Two actual Unicorn 68020 memory placements using the existing P5d/P0f
source native group; descriptors deliberately come from trusted FIXTURES,
not yet a complete public Bob Col source/Runtime/Compiler test.
"""
from __future__ import annotations

from hashlib import sha256
from struct import Struct,pack
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_col_wide_mask_128_emit import (
    emit,ENTRY,HISTORICAL_SHA256,HISTORICAL_BYTES,
    HISTORICAL_EMITTER_SHA256, AGBO_FIELD_SIDE_MAX,
    source_verified_wide_variant)
from m19_p2a_collision020_emit import (
    emit_collision020,MAX_SIDE)
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m5_generic import AMOS,DR,AR,STACK,STOP

DESC=Struct(">iiiiiiIIII")
A=0x5C000
B=0x5D000
MASK_A=0x62000
MASK_B=0x72000
CANARY=b"\xA5"*8
assert DESC.size==40

def desc(left,top,right,bottom,x,y,w,h,*,ptr=0):
    stride=2*((w+15)//16)
    return DESC.pack(left,top,right,bottom,x,y,w,h,stride,ptr)

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    code,all_labels,meta=emit(raw,source_prefix=raw,with_dispatcher=False)
    assert code.startswith(raw) and meta["max_id"]==128
    assert meta["geometry_max_side"]==0xFFFF
    assert meta["added_bytes"]>HISTORICAL_BYTES
    m.uc.mem_write(m.frame_base,relocate(code,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(code))
    m.frame_labels.update(all_labels)
    return m,meta

def invoke(m,a,b,ma=b"",mb=b"",mode=1,*,count=2500000):
    for where,data in ((A,a),(B,b),(MASK_A,ma or b"\x00\x00"),
                       (MASK_B,mb or b"\x00\x00")):
        m.uc.mem_write(where-8,CANARY)
        m.uc.mem_write(where,data)
        m.uc.mem_write(where+len(data),CANARY)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],AMOS)
    m.uc.reg_write(AR[0],A)
    m.uc.reg_write(AR[1],B)
    m.uc.reg_write(DR[0],mode&0xffffffff)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]
            if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 P2a wide MC68020",mode,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-8:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
    for reg,val in before.items():
        assert m.uc.reg_read(reg)==val,("AMOS ABI",reg)
    assert m.d(2)==0
    for where,data in ((A,a),(B,b),(MASK_A,ma or b"\x00\x00"),
                       (MASK_B,mb or b"\x00\x00")):
        assert bytes(m.uc.mem_read(where-8,8))==CANARY
        assert bytes(m.uc.mem_read(where,len(data)))==data
        assert bytes(m.uc.mem_read(where+len(data),8))==CANARY
    v=m.d(3)
    return v-0x100000000 if v & 0x80000000 else v

def check():
    original,_=emit_collision020()
    assert len(original)==HISTORICAL_BYTES
    assert sha256(original).hexdigest()==HISTORICAL_SHA256
    assert MAX_SIDE==4096 and AGBO_FIELD_SIDE_MAX==65535
    assert len(source_verified_wide_variant()[0])>HISTORICAL_BYTES
    assert len(HISTORICAL_EMITTER_SHA256)==64
    checks=3
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        for ident in (65,128):
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=8192,y=5)==1
        checks+=5

        w,h=8193,6
        stride=2*((w+15)//16)
        mask=bytearray(stride*h)
        off=5*stride+2*(8192//16)
        mask[off]=0x80  # bit15 of aligned 16px AGBO word
        aa=desc(8192,5,8193,6,0,0,w,h,ptr=MASK_A)
        bb=desc(8192,5,8193,6,0,0,w,h,ptr=MASK_B)
        assert invoke(m,aa,bb,bytes(mask),bytes(mask))==1
        assert invoke(m,aa,bb,bytes(mask),bytes(len(mask)))==0
        assert invoke(m,aa,bb,bytes(mask),bytes(len(mask)),mode=0)==1
        transparent=desc(8192,5,8193,6,0,0,w,h,ptr=0)
        assert invoke(m,aa,transparent,bytes(mask),mode=1)==1
        assert invoke(m,transparent,transparent,mode=1)==1
        checks+=5

        # Exact AGBO unsigned-WORD maximum: no artificial 4096 ceiling,
        # no 320x256x8 assumptions; only one pixel overlaps.
        large=desc(65534,0,65535,1,0,0,65535,1,ptr=0)
        assert invoke(m,large,large,mode=0)==1
        assert invoke(m,large,large,mode=1)==1
        bad=bytearray(large)
        bad[24:28]=pack(">I",65536)
        assert invoke(m,bytes(bad),large,mode=1)==-1
        bad[:]=large
        bad[32:36]=pack(">I",2)
        assert invoke(m,bytes(bad),large,mode=1)==-1
        checks+=4

        # Long signed arithmetic: negative origins remain valid, but
        # 32-bit positive origin+width overflow is explicitly REFUSED.
        neg=desc(-2147483600,0,-2147483599,1,
                 -2147483600,0,w,1,ptr=0)
        assert invoke(m,neg,neg,mode=0)==1
        overflow=desc(2147483640,0,2147483647,1,
                      2147483640,0,w,1,ptr=0)
        assert invoke(m,overflow,overflow,mode=1)==-1
        checks+=2

        # Nonoverlapping right-exclusive edges do not collide.
        left=desc(100,5,110,6,100,5,11,1,ptr=0)
        right=desc(110,5,120,6,110,5,11,1,ptr=0)
        assert invoke(m,left,right,mode=0)==0
        assert invoke(m,left,right,mode=1)==0
        checks+=2

        for mode in (-1,2,255):
            assert invoke(m,large,large,mode=mode)==-1
            checks+=1
        assert not m.chip_live and not m.snap_allocs  # read-only Col, no B8 capture
        checks+=2
    print("G5_015_BOB_COL_WIDE_REAL_MASK_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,mode0_rectangle=True,
               mode1_pixel_mask=True,AGBO_u16_width=65535,
               historical_P2a_SHA_unchanged=True,
               original_P2a_emitter=True,signed_overflow_rejected=True,
               source_P0f_pair_to_descriptor="STILL PENDING",
               installed_lib_untouched=True,OS_DMA="MODELED",
               gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
