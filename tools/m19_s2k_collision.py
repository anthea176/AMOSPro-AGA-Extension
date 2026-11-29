#!/usr/bin/env python3
"""S2k independent host oracle, not an AMOS API or an ownership proof.

Images use original AGSP planar bytes (2/4 planes) or one AGBO mask
(1 plane), or an opaque AGBO (0 planes). World rectangles are half-open.
No native raster algorithm is used by this oracle.
"""
from dataclasses import dataclass

MIN, MAX = -(1 << 31), (1 << 31) - 1
SCREEN = (0, 0, 320, 256)
EMPTY = (0, 0, 0, 0)


def integer(v, lo=MIN, hi=MAX):
    if type(v) is not int or not lo <= v <= hi:
        raise ValueError('integer out of range')
    return v


def intersection(a, b):
    r = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    return r if r[0] < r[2] and r[1] < r[3] else EMPTY


def checked_clip(rect):
    l,t,r,b = rect
    integer(l,0,320); integer(r,l,320)
    integer(t,0,256); integer(b,t,256)
    return rect


@dataclass(frozen=True)
class Image:
    w: int
    h: int
    n: int
    data: bytes

    def __post_init__(self):
        integer(self.w,1,4096); integer(self.h,1,4096)
        if type(self.n) is not int or self.n not in (0,1,2,4):
            raise ValueError('plane count')
        if self.n >= 2 and (self.w not in (16,32,64) or self.h>256):
            raise ValueError('Sprite dimensions')
        if type(self.data) is not bytes or len(self.data)!=self.n*self.plane:
            raise ValueError('extent')

    @property
    def stride(self):
        return 2*((self.w+15)//16)

    @property
    def plane(self):
        return self.stride*self.h

    def opaque(self, x, y):
        assert 0 <= x < self.w and 0 <= y < self.h
        if not self.n:
            return True
        offset=y*self.stride+x//8
        bit=1 << (7-x%8)
        return any(self.data[i*self.plane+offset]&bit for i in range(self.n))


@dataclass(frozen=True)
class View:
    image: Image
    origin: tuple
    mode: int
    rect: tuple

    def __post_init__(self):
        ox,oy=self.origin
        integer(ox); integer(oy); integer(self.mode,0,3)
        l,t,r,b=checked_clip(self.rect)
        if self.rect==EMPTY:
            return
        if not (l<r and t<b and 0<=l-ox<r-ox<=self.image.w
                and 0<=t-oy<b-oy<=self.image.h):
            raise ValueError('visible rect outside source')

    def opaque(self,x,y):
        l,t,r,b=self.rect
        if not (l<=x<r and t<=y<b):
            return False
        sx,sy=x-self.origin[0],y-self.origin[1]
        if self.mode&1:
            sx=self.image.w-1-sx
        if self.mode&2:
            sy=self.image.h-1-sy
        return self.image.opaque(sx,sy)


def view(image, anchor, hotspot, mode, clip=SCREEN):
    """Original hotspot is signed16; transformed hotspot is signed32.
    Classify off-screen geometry without wrapping origin+size.
    This clip denotes the effective published clip for a Sprite;
    a future public adapter must reconstruct it from the current receipt.
    """
    x,y=anchor; hx,hy=hotspot
    integer(x); integer(y); integer(hx,-32768,32767); integer(hy,-32768,32767)
    integer(mode,0,3); checked_clip(clip)
    if mode&1:
        hx=image.w-1-hx
    if mode&2:
        hy=image.h-1-hy
    ox,oy=integer(x-hx),integer(y-hy)
    rect=intersection((ox,oy,ox+image.w,oy+image.h),clip)
    return View(image,(ox,oy),mode,rect)


def at(image, origin, mode, clip=SCREEN, hotspot=(0,0)):
    """Test convenience: set the intended origin via the logical anchor."""
    ox,oy=origin; hx,hy=hotspot
    return view(image,(ox+(image.w-1-hx if mode&1 else hx),
                       oy+(image.h-1-hy if mode&2 else hy)),hotspot,mode,clip)


def collision(a,b,mode):
    integer(mode,0,1)
    l,t,r,d=intersection(a.rect,b.rect)
    if l==r:
        return 0
    if mode==0:
        return 1
    return int(any(a.opaque(x,y) and b.opaque(x,y)
                   for y in range(t,d) for x in range(l,r)))
