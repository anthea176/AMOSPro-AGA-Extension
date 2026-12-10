#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 pure P2b-derived pixel+mask Flip MC68020 source oracle.

Uses exactly the emitter bytes appended to one native candidate.
Two actual Unicorn M68020 placements, 1..8 colour planes, optional
9th mask plane, signed-independent pixel mirror and padding, widths
not multiples of 16, exact stride, guarded no-mutation refusals.
NO B7/Chip alloc/Runtime/Compiler/DMA claim.
"""
from __future__ import annotations
from struct import pack
from unicorn.m68k_const import (
    UC_M68K_REG_PC,UC_M68K_REG_SR,UC_M68K_REG_A0,UC_M68K_REG_A1,
    UC_M68K_REG_A7,UC_M68K_REG_D0,UC_M68K_REG_D1,
    UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,
    UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
from test_ap20_v2_island_dispatch import cpu
from m19_g5_015_flip_pixels_128_emit import (
    source_verified_variant,emit,ENTRY,CHIP_ENTRY,MAX_SIDE)

SRC=0x510000
DST=0x710000
SP=0xA08000
STOP=0xA00100
GUARD=bytes.fromhex("DEADBEEF")*4
REGS=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D4,
      UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,
      UC_M68K_REG_A0,UC_M68K_REG_A1)

def image(w,h,depth,mask):
    stride=2*((w+15)//16);plane_bytes=stride*h
    planes=depth+int(mask)
    out=bytearray(planes*plane_bytes)
    for p in range(planes):
        for y in range(h):
            for x in range(w):
                bit=(((x*13+y*7+p*19)%11)<5 if p<depth
                     else (x+2*y)%4<3)
                if bit:
                    off=p*plane_bytes+y*stride+2*(x//16)
                    val=int.from_bytes(out[off:off+2],"big")
                    out[off:off+2]=(val|(0x8000>>(x&15))).to_bytes(2,"big")
    return bytes(out),stride,planes

def mirror(raw,w,h,stride,planes,mode):
    planeb=stride*h
    dest=bytearray(len(raw))
    for p in range(planes):
        for y in range(h):
            for x in range(w):
                sx=w-1-x if mode&1 else x
                sy=h-1-y if mode&2 else y
                so=p*planeb+sy*stride+2*(sx//16)
                val=int.from_bytes(raw[so:so+2],"big")
                if val&(0x8000>>(sx&15)):
                    at=p*planeb+y*stride+2*(x//16)
                    v=int.from_bytes(dest[at:at+2],"big")
                    dest[at:at+2]=(v|(0x8000>>(x&15))).to_bytes(2,"big")
    return bytes(dest)

def invoke(u,entry,raw,w,h,planes,mode,*,src=SRC,dst=DST,cap=None):
    cap=len(raw) if cap is None else cap
    for p in (src,dst):
        assert p>=0x500000 and p+len(raw)+16<0x800000
    u.mem_write(src-16,GUARD)
    u.mem_write(src,raw)
    u.mem_write(src+len(raw),GUARD)
    u.mem_write(dst-16,GUARD)
    u.mem_write(dst,bytes([0xa5])*len(raw))
    u.mem_write(dst+len(raw),GUARD)
    for reg,val in ((UC_M68K_REG_A0,src),(UC_M68K_REG_A1,dst),
                    (UC_M68K_REG_D0,w),(UC_M68K_REG_D1,h),
                    (UC_M68K_REG_D4,planes),(UC_M68K_REG_D5,mode),
                    (UC_M68K_REG_D6,cap),(UC_M68K_REG_D7,cap)):
        u.reg_write(reg,val&0xffffffff)
    saved={reg:u.reg_read(reg) for reg in REGS}
    u.reg_write(UC_M68K_REG_SR,0x2000)
    u.reg_write(UC_M68K_REG_A7,SP)
    u.mem_write(SP,pack(">I",STOP))
    try:
        u.emu_start(entry,STOP,count=15000000)
    except Exception as exc:
        raise AssertionError(("G5 pure Flip MC68020",
             str(exc),hex(u.reg_read(UC_M68K_REG_PC)),
             w,h,planes,mode)) from exc
    assert u.reg_read(UC_M68K_REG_PC)==STOP
    assert u.reg_read(UC_M68K_REG_A7)==SP+4
    for reg,value in saved.items():
        assert u.reg_read(reg)==value,("G5 Flip ABI",reg)
    assert u.reg_read(UC_M68K_REG_D2)==0
    assert bytes(u.mem_read(src-16,16))==GUARD
    assert bytes(u.mem_read(src,len(raw)))==raw
    assert bytes(u.mem_read(src+len(raw),16))==GUARD
    assert bytes(u.mem_read(dst-16,16))==GUARD
    assert bytes(u.mem_read(dst+len(raw),16))==GUARD
    return (u.reg_read(UC_M68K_REG_D3),
            bytes(u.mem_read(dst,len(raw))))

def check():
    provider,labels,proof=source_verified_variant()
    assert proof["original_cmp_changes"]==2
    assert proof["max_side"]==32767==MAX_SIDE
    native,entries,meta=emit(b"",{},source_prefix=b"",with_dispatcher=False)
    assert native==provider and entries[ENTRY]==labels["p2b_planar_orientation_entry"]
    assert entries[CHIP_ENTRY]==labels["p2b_planar_chip_prepare_entry"]
    assert meta["mask_mirror"] and not meta["installable"]
    checks=6
    for addr in (0x100000,0x300000):
        u=cpu()
        u.mem_write(addr,native)
        entry=addr+entries[ENTRY]
        for w,h,depth,mask in ((19,7,3,True),(16,5,8,True),
                               (1,3,1,False),(32,6,2,False),
                               (65,4,4,True),(8193,1,1,True)):
            raw,stride,planes=image(w,h,depth,mask)
            for mode in range(4):
                status,result=invoke(u,entry,raw,w,h,planes,mode)
                assert status==1,(addr,w,h,depth,mask,mode)
                assert result==mirror(raw,w,h,stride,planes,mode),(
                    "pixel mask or row padding",addr,w,h,depth,mode)
                checks+=3
        raw,stride,planes=image(19,7,3,True)
        for kwargs in (
            dict(w=0,h=7,planes=planes,mode=1),
            dict(w=19,h=0,planes=planes,mode=1),
            dict(w=19,h=7,planes=10,mode=1),
            dict(w=19,h=7,planes=planes,mode=4),
            dict(w=19,h=7,planes=planes,mode=1,cap=len(raw)-1),
        ):
            status,result=invoke(u,entry,raw,**kwargs)
            assert status==0 and result==bytes([0xa5])*len(raw),kwargs
            checks+=2
    print("G5_015_FLIP_P2B_SOURCE_PLANAR_MASK_MC68020_CPU_PASS",checks,dict(
          layouts=2,dimensions=((19,7),(16,5),(1,3),(32,6),(65,4),(8193,1)),
          modes=4,depths=(1,2,3,4,8),mask_as_ninth_plane=True,
          source_verified_sha=proof["source_file_sha256"],
          source_guard_4096_removed=True,
          same_native_source=True,no_chip_allocation=True,
          no_b7_callback_yet=True,public="PENDING",
          real_B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
