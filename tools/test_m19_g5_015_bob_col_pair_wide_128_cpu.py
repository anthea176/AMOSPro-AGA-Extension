#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 private 128 P0f checked pair and ORIGINAL P2a 68020 mask collision.

Both CPU placements execute genuine same-G5-native source P0f+P2a.
Prepared descriptors/visibility are TRUSTED TEST FIXTURES; this test
cannot claim P0j source bank->descriptor integration or Gates B/C/D.
"""
from __future__ import annotations
from struct import Struct
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_col_pair_128_emit import emit as pair_emit,ENTRY as PAIR
from m19_g5_015_bob_col_wide_mask_128_emit import emit as wide_emit,ENTRY as WIDE
from m19_g5_015_bob_col_pair_wide_128_emit import emit,ENTRY
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

DESC=Struct(">iiiiiiIIII")
DESCS=0x5D000
MASK_A=0x62000
MASK_B=0x72000
MASK=(1<<32)-1

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],cb-m.labels["registry_close_entry"])
    pair,pi,_=pair_emit(raw,labels,source_prefix=raw,with_dispatcher=False)
    wide,wi,_=wide_emit(pair,source_prefix=raw,with_dispatcher=False)
    native,li,meta=emit(
        wide,source_prefix=raw,pair_entry=pi[PAIR],
        kernel_entry=wi[WIDE],with_dispatcher=False)
    assert native.startswith(wide) and meta["capacity"]==128
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(li)
    return m,meta

def invoke(m,a,b,mode,da,db,mask_a=b"",mask_b=b"",*,owner=AMOS,
           count=10000000):
    m.uc.mem_write(DESCS,da+db)
    for at,mask in ((MASK_A,mask_a),(MASK_B,mask_b)):
        m.uc.mem_write(at,mask if mask else b"\x00\x00")
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[1],DESCS)
    m.uc.reg_write(DR[0],a&MASK)
    m.uc.reg_write(DR[1],b&MASK)
    m.uc.reg_write(DR[4],mode&MASK)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]
            if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 P0f->P2a source",a,b,mode,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        assert m.uc.reg_read(reg)==val,("AMOS ABI",reg)
    assert m.d(2)==0
    v=m.d(3)
    return v-0x100000000 if v&0x80000000 else v

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        source=parse_payload(m.bank_payload(10)).image(1)
        w,h=source.width,source.height
        assert 1<=w<=4096 and 1<=h<=4096
        x,y=10,12
        for ident in (65,128):
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1
        checks+=5
        ox=x-source.hotspot_x
        oy=y-source.hotspot_y
        assert -2147483648<=ox<=2147483647
        assert -2147483648<=oy<=2147483647
        stride=2*((w+15)//16)
        d=DESC.pack(ox,oy,ox+w,oy+h,ox,oy,w,h,stride,MASK_A)
        e=DESC.pack(ox,oy,ox+w,oy+h,ox,oy,w,h,stride,MASK_B)
        mask_bytes=stride*h
        one=bytearray(mask_bytes)
        one[0]=0x80
        zero=bytes(mask_bytes)
        assert invoke(m,65,128,1,d,e,bytes(one),bytes(one))==1
        assert invoke(m,65,128,1,d,e,bytes(one),zero)==0
        assert invoke(m,65,128,0,d,e,bytes(one),zero)==1
        checks+=3

        for first,second,mode in ((0,128,1),(129,128,0),
                                  (65,65,0),(65,66,1),
                                  (65,128,-1),(65,128,2)):
            assert invoke(m,first,second,mode,d,e,bytes(one),bytes(one))==-1
            checks+=1
        assert invoke(m,65,128,1,d,e,bytes(one),bytes(one),
                      owner=AMOS+0x2000)==-1
        checks+=1

        # A stale P0f generation invalidates this exact pair BEFORE
        # either mask descriptor can cause a pixel walk.
        stamp=m.frame_base+m.frame_labels["identity_stamp_table"]+64*16+4
        orig=m.get(stamp);m.put(stamp,orig+1)
        assert invoke(m,65,128,1,d,e,bytes(one),bytes(one))==-1
        m.put(stamp,orig)
        assert invoke(m,65,128,1,d,e,bytes(one),bytes(one))==1
        checks+=3

        # Native read-only Col works without altering a pending B5 frame.
        guard=m.entry+m.labels["frame_guard_state"]
        for status in (READY,DIRTY):
            m.put(guard,status)
            assert invoke(m,65,128,1,d,e,bytes(one),bytes(one))==1
            assert m.get(guard)==status
            m.put(guard,0)
            checks+=2
        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        assert invoke(m,65,128,1,d,e,bytes(one),bytes(one))==-1
        assert not m.chip_live and not m.snap_allocs  # read-only Col, no B8 capture
        checks+=3
    print("G5_015_COL_P0F_PAIR_TO_REAL_P2A_PIXEL_MASK_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,Bob_IDs=(65,128),
               kernel="source P2a native bit collision",
               source_P0f_checked_before_pixels=True,
               pending_B5_readonly=True,
               descriptor_geometry="TRUSTED FIXTURE NOT P0j-BOUND",
               public="PENDING",installable=False,
               Gate_B_C_D="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
