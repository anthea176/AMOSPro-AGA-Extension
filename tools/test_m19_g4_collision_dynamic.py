#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 private collision core source regression (real MC68020 opcodes in Unicorn).

Reuse the proven S2k CPU machine and historical collision oracle for old
320x256 cases; separately compare extended real-screen geometry to an
independent per-pixel Python oracle. No Intuition/DMA, WinUAE Runtime B,
actual AMOS Compiler C or physical hardware claim.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from hashlib import sha256
from itertools import islice
from pathlib import Path
from test_m19_s2k_native_collision_gate_a import Machine
from test_m19_s2k_collision import cases as legacy_cases
from m19_s2k_collision import collision as legacy_collision

SCREEN=(0,0,32767,32767)
EMPTY=(0,0,0,0)

@dataclass(frozen=True)
class Mask:
    w:int
    h:int
    n:int
    data:bytes

    @property
    def stride(self):
        return 2*((self.w+15)//16)

    @property
    def plane(self):
        return self.stride*self.h

    def opaque(self,x,y):
        if not self.n:
            return True
        i=y*self.stride+(x>>3)
        bit=128>>(x&7)
        return any(self.data[p*self.plane+i]&bit for p in range(self.n))


@dataclass(frozen=True)
class World:
    image:Mask
    origin:tuple[int,int]
    mode:int
    rect:tuple[int,int,int,int]

    def opaque(self,x,y):
        l,t,r,b=self.rect
        if not (l<=x<r and t<=y<b):
            return False
        sx=x-self.origin[0]
        sy=y-self.origin[1]
        if self.mode&1:sx=self.image.w-1-sx
        if self.mode&2:sy=self.image.h-1-sy
        return self.image.opaque(sx,sy)


def mask(w,h,n,points):
    size=2*((w+15)//16)*h
    data=bytearray(size*n)
    for plane,x,y in points:
        assert 0<=plane<n and 0<=x<w and 0<=y<h
        data[plane*size+y*2*((w+15)//16)+(x>>3)]|=128>>(x&7)
    return Mask(w,h,n,bytes(data))


def world(im,ox,oy,flip=0,clip=SCREEN):
    l,t,r,b=clip
    left=max(ox,l)
    top=max(oy,t)
    right=min(ox+im.w,r)
    bottom=min(oy+im.h,b)
    rect=(left,top,right,bottom) if left<right and top<bottom else EMPTY
    return World(im,(ox,oy),flip,rect)


def oracle(a,b,pixel):
    l=max(a.rect[0],b.rect[0])
    t=max(a.rect[1],b.rect[1])
    r=min(a.rect[2],b.rect[2])
    d=min(a.rect[3],b.rect[3])
    if not (l<r and t<d):
        return 0
    if not pixel:
        return 1
    return int(any(a.opaque(x,y) and b.opaque(x,y)
                   for y in range(t,d) for x in range(l,r)))


def extended(m):
    count=0
    sp=mask(16,7,2,[(1,7,2)])
    bob=mask(17,7,1,[(0,8,2)])
    for ox,oy,clip in ((500,300,(0,0,640,480)),
                       (5000,4096,(0,0,8192,8192)),
                       (32735,32740,(0,0,32767,32767))):
        for flip in range(4):
            a=world(sp,ox,oy,flip,clip)
            b=world(bob,ox-1,oy,flip,clip)
            for pixel in (0,1):
                want=oracle(a,b,pixel)
                assert m.call(a,b,pixel)==want,("large-screen hit",ox,oy,flip)
                assert m.call(b,a,pixel)==want,("large-screen reversed",ox,oy)
                count+=2
    # Mixed source width >4096, clipped at right edge 32767.
    broad=mask(5001,7,1,[(0,4740,2)])
    spr=mask(16,7,4,[(3,7,1)])
    a=world(broad,28000,100,0,(0,0,32767,600))
    b=world(spr,32733,101,0,(0,0,32767,600))
    for mode in (0,1):
        want=oracle(a,b,mode)
        assert want==1 and m.call(a,b,mode)==want
        assert m.call(b,a,mode)==want
        count+=2
    # Tall source >4096 with a single sparse pixel near the 5000th row.
    tall=mask(17,5001,1,[(0,7,4999)])
    b=world(tall,300,30,0,(0,0,640,7000))
    a=world(sp,300,5027,0,(0,0,640,7000))
    for mode in (0,1):
        want=oracle(a,b,mode)
        assert m.call(a,b,mode)==want
        count+=1
    # Boundary rejections: the old 320x256 limits are now 32767,
    # but invalid large dimensions/rectangles still fail closed.
    ref=world(sp,100,120)
    other=world(bob,99,120)
    for idx,value in ((6,32768),(7,32768),
                      (2,32768),(3,32768),(6,0),(7,0),
                      (9,999),(11,3)):
        for whose in (0,1):
            assert m.call(ref,other,1,bad=(whose,idx,value),
                          allow_pixels=False)==-1,(idx,value,whose)
            count+=1
    # Fixed physical sprite width and frame-height limits remain.
    for field,value in ((6,128),(7,257),(11,1)):
        assert m.call(ref,other,1,bad=(0,field,value),
                      allow_pixels=False)==-1
        count+=1
    return count


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--binary",required=True,type=Path)
    opt=parser.parse_args()
    native=opt.binary.read_bytes()
    total=0
    for base in (0x10000,0x18000):
        m=Machine(native,base)
        for a,b in islice(legacy_cases(),96):
            for mode in (0,1):
                want=legacy_collision(a,b,mode)
                assert m.call(a,b,mode)==want,(base,mode,a.rect,b.rect)
                total+=1
        total+=extended(m)
    print("G4 COLLISION 68020 DYNAMIC SCREEN GATE A PASS",
          total,"CPU/ABI/pixel/refusal cases, two relocations; nativeSHA",
          sha256(native).hexdigest())
    print("G4 collision source ONLY; linked Sprite public and OS/DMA B/C/D NOT RUN")


if __name__=="__main__":
    main()
