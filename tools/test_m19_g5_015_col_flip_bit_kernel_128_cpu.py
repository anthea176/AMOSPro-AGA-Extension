#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""MC68020 pixel oracle for the private G5 source-mask Flip collision kernel.

The 40-byte geometry is source-shaped and independently clipped. The
source descriptors and raw masks use AGBO 16-pixel-word stride, NOT the
8-bit-rounded host visibility model. Raw AGBO mask bytes are NEVER mirrored;
only the real
native X/Y pixel sampler sees orientation flags. This is a pure CPU
test, not the public 128-Bob source/owner/epoch/End handoff, nor B/C/D.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from random import Random
from struct import pack

from unicorn.m68k_const import (
    UC_M68K_REG_PC,UC_M68K_REG_SR,UC_M68K_REG_A7,
    UC_M68K_REG_A0,UC_M68K_REG_A1,
    UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,
    UC_M68K_REG_D3,UC_M68K_REG_D4,
)
from m19_p2a_bob_collision_model import Rect,visible_footprint
from m19_p2a_agbo_bridge import host_image
from m19_g5_015_col_flip_bit_kernel_128_emit import emit
from test_m19_p2a_collision020_gate_a import (
    NativePair,REG_D,REG_A,ADDR_A,ADDR_B,MASK_A,MASK_B,
    STOP,STACK,CANARY,SCREEN,image,descriptor,
)

MASK32=0xffffffff


class NativeFlipPair(NativePair):
    def run(self,desc_a,desc_b,mask_a,mask_b,mode,flip_a,flip_b):
        uc=self.uc
        blocks=((ADDR_A,desc_a),(ADDR_B,desc_b),
                (MASK_A,mask_a or b"\0\0"),
                (MASK_B,mask_b or b"\0\0"))
        for where,raw in blocks:
            uc.mem_write(where-8,CANARY)
            uc.mem_write(where,raw)
            uc.mem_write(where+len(raw),CANARY)
        uc.mem_write(STACK,pack(">I",STOP))
        for i,reg in enumerate(REG_D):
            uc.reg_write(reg,0x12340000+i)
        for i,reg in enumerate(REG_A[:7]):
            uc.reg_write(reg,0x710000+i*0x100)
        uc.reg_write(UC_M68K_REG_D0,mode&MASK32)
        uc.reg_write(UC_M68K_REG_D1,flip_a&MASK32)
        uc.reg_write(UC_M68K_REG_D4,flip_b&MASK32)
        uc.reg_write(UC_M68K_REG_A0,ADDR_A)
        uc.reg_write(UC_M68K_REG_A1,ADDR_B)
        uc.reg_write(UC_M68K_REG_SR,0x2000)
        uc.reg_write(UC_M68K_REG_A7,STACK)
        before={r:uc.reg_read(r) for r in REG_D+REG_A[:7]
                if r not in (UC_M68K_REG_D2,UC_M68K_REG_D3)}
        try:
            uc.emu_start(self.base,STOP,count=3000000)
        except Exception as exc:
            raise AssertionError(("G5 Flip collision native CPU",
                                  mode,flip_a,flip_b,str(exc))) from exc
        assert uc.reg_read(UC_M68K_REG_PC)==STOP
        assert uc.reg_read(UC_M68K_REG_A7)==STACK+4
        assert uc.reg_read(UC_M68K_REG_D2)==0
        for reg,value in before.items():
            assert uc.reg_read(reg)==value,("AMOS ABI",reg,hex(value))
        for where,raw in blocks:
            assert bytes(uc.mem_read(where-8,8))==CANARY
            assert bytes(uc.mem_read(where,len(raw)))==raw
            assert bytes(uc.mem_read(where+len(raw),8))==CANARY
        v=uc.reg_read(UC_M68K_REG_D3)
        return v-0x100000000 if v&0x80000000 else v


@dataclass(frozen=True)
class Bob128:
    """The original host oracle has a 64-ID guard; never modify it.

    This independent 128-ID fixture implements only the duck-typed fields
    used by descriptor() and visible_footprint(), with the G5 limit.
    """
    bob_id: int
    bank_id: int
    image_id: int
    x: int
    y: int
    image: object
    hotspot_x: int = 0
    hotspot_y: int = 0
    active: bool = True

    def __post_init__(self):
        if not 1 <= self.bob_id <= 128:
            raise ValueError("G5 test Bob ID out of 1..128")

    @property
    def origin_x(self):
        return self.x-self.hotspot_x

    @property
    def origin_y(self):
        return self.y-self.hotspot_y

    @property
    def footprint(self):
        return Rect(self.origin_x,self.origin_y,
                    self.image.width,self.image.height)


def bob(img,ident,x,y,flip):
    hx=img.width-1-img.hotspot_x if flip&1 else img.hotspot_x
    hy=img.height-1-img.hotspot_y if flip&2 else img.hotspot_y
    return Bob128(ident,ident+20,img.image_id,x,y,host_image(img),hx,hy)


def expected(a,ia,b,ib,fa,fb,mode,screen,gl,limits):
    if mode not in (0,1) or not 0<=fa<=3 or not 0<=fb<=3:
        return -1
    ra=visible_footprint(a,screen,gl,limits)
    rb=visible_footprint(b,screen,gl,limits)
    if ra is None or rb is None:
        return 0
    left,top=max(ra.x,rb.x),max(ra.y,rb.y)
    right,bottom=min(ra.right,rb.right),min(ra.bottom,rb.bottom)
    if right<=left or bottom<=top:
        return 0
    if mode==0:
        return 1
    for y in range(top,bottom):
        for x in range(left,right):
            xa,ya=x-a.origin_x,y-a.origin_y
            xb,yb=x-b.origin_x,y-b.origin_y
            if fa&1:xa=ia.width-1-xa
            if fa&2:ya=ia.height-1-ya
            if fb&1:xb=ib.width-1-xb
            if fb&2:yb=ib.height-1-yb
            if ia.visible(xa,ya) and ib.visible(xb,yb):
                return 1
    return 0


def check():
    raw,labels,meta=emit()
    assert labels["g5_015_col_flip_bit_kernel_128_private_entry"]==0
    assert raw==emit()[0] and meta["geometry_max_side"]==65535
    assert meta["original_mask_addressing"] is True
    assert meta["installable"] is False
    machines=[NativeFlipPair(addr,raw) for addr in (0x10000,0x25000)]
    checks=4
    rng=Random(0x015020)
    for w in (1,8,9,15,16,17,31,33):
        h=rng.randint(1,6)
        va=[rng.randrange(2) for _ in range(w*h)]
        vb=[rng.randrange(2) for _ in range(w*h)]
        ia=image(w,h,va,hot=(rng.randint(-5,5),rng.randint(-5,5)))
        ib=image(w,h,vb,hot=(rng.randint(-5,5),rng.randint(-5,5)))
        for fa,fb in product(range(4),repeat=2):
            for mode in (0,1):
                a=bob(ia,65,21,30,fa)
                b=bob(ib,128,21+rng.randint(-3,3),30+rng.randint(-2,2),fb)
                srca,srcb=ia,ib
                da=descriptor(a,srca,MASK_A,SCREEN,None,{})
                db=descriptor(b,srcb,MASK_B,SCREEN,None,{})
                result=expected(a,ia,b,ib,fa,fb,mode,SCREEN,None,{})
                for cpu in machines:
                    actual=cpu.run(da,db,srca.mask,srcb.mask,mode,fa,fb)
                    assert actual==result,(w,h,mode,fa,fb,actual,result)
                    checks+=1

    # Signed logical anchors, two distinct hotspots, explicit global and
    # local clipping and absent mask (opaque pen zero) are not assumed away.
    ia=image(17,5,[1 if i%7 else 0 for i in range(85)],hot=(-3,2))
    ib=image(9,7,None,hot=(3,-2))
    sa,sb=ia,ib
    for fa,fb in product(range(4),repeat=2):
        a=bob(ia,1,-1,4,fa)
        b=bob(ib,128,2,6,fb)
        for mode,gl,local in (
                (0,None,{}),(1,None,{}),
                (1,Rect(0,0,16,12),{}),
                (1,None,{1:Rect(0,2,5,12)}),
                (1,Rect(25,0,5,12),{})):
            da=descriptor(a,sa,MASK_A,SCREEN,gl,local)
            db=descriptor(b,sb,MASK_B,SCREEN,gl,local)
            want=expected(a,ia,b,ib,fa,fb,mode,SCREEN,gl,local)
            for cpu in machines:
                assert cpu.run(da,db,sa.mask,sb.mask,mode,fa,fb)==want
                checks+=1

    # Source contract: reject invalid modes, no writes, no truncated
    # signature and no accidental acceptance of a negative orientation.
    ia=image(8,3,[1]*24)
    a=bob(ia,65,7,9,0);b=bob(ia,128,9,9,0)
    src=ia
    da=descriptor(a,src,MASK_A,SCREEN,None,{})
    db=descriptor(b,src,MASK_B,SCREEN,None,{})
    for cpu in machines:
        for mode,fa,fb in ((2,0,0),(-1,0,0),(1,4,0),
                           (0,0,4),(1,0,-1),(0,-1,0)):
            assert cpu.run(da,db,src.mask,src.mask,mode,fa,fb)==-1
            checks+=1
    print("G5_015_COL_FLIP_SOURCE_MASK_BITS_MC68020_CPU_PASS",checks,
          dict(layouts=2,flips=(0,1,2,3),modes=(0,1),
               exact_original_agbo_masks=True,
               corrected_mirrored_origins=True,
               independent_pixel_oracle=True,
               unaligned_widths=(1,8,9,15,16,17,31,33),
               clipping=True,source_owner="NOT YET CONNECTED",
               public_route="NOT MODIFIED",installable=False,
               gates="MODELED MC68020, NOT TRUE B/C/D/REAL DMA"),
          flush=True)
    return checks


if __name__=="__main__":
    check()
