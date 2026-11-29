#!/usr/bin/env python3
"""Independent S2k oracle tests plus cross-check against S2j raster."""
import random
import unittest
from itertools import product
from m19_s2k_collision import Image, View, at, view, collision, SCREEN, EMPTY, MIN, MAX
from m19_s2j_geometry import geometry as sprite_geometry, plane as sprite_plane


def image(w,h,n,seed,fill=None):
    length=2*((w+15)//16)*h*n
    raw=random.Random(seed).randbytes(length) if fill is None else bytes([fill])*length
    return Image(w,h,n,raw)


def sparse(w,h,n,points):
    stride=2*((w+15)//16)
    size=stride*h
    raw=bytearray(n*size)
    for p,x,y in points:
        raw[p*size+y*stride+x//8]|=128>>(x%8)
    return Image(w,h,n,bytes(raw))


def cases():
    """All orientations, aligned/unaligned masks, Sprite/Sprite and mixed."""
    for w,n,ma,mb in product((16,32,64),(2,4),range(4),range(4)):
        a=image(w,7,n,0x6200+w+n+ma)
        for wb,nb in ((w,4 if n==2 else 2),(17,1),(9,0)):
            b=image(wb,7,nb,0x7200+wb+mb)
            for ox,oy,clip in ((31,17,SCREEN),(38,19,(33,18,71,23)),
                              (31+w,17,SCREEN),(-10,-2,SCREEN)):
                av=at(a,(31,17),ma,SCREEN,(-32768,32767))
                bv=at(b,(ox,oy),mb,clip,(3,-5))
                yield av,bv
    for w,h,n,mode in product((16,32,64),(1,256),(2,4),range(4)):
        a=image(w,h,n,0,0)
        b=image(33,256,1,0,255)
        for ox,oy,clip in ((-3,-2,SCREEN),(319,255,SCREEN),
                          (15,0,(17,1,24,256)),(0,0,EMPTY)):
            yield at(a,(ox,oy),mode,clip),at(b,(15,0),mode^3)
    # Sparse, asymmetric endpoint bits, including upper attached planes.
    for w,wb,n,ma,mb in product((16,64),(1,7,9,17,33,65),(1,2,4),range(4),range(4)):
        # Mixed widths; n selects which attached Sprite plane is opaque.
        a=sparse(w,3,4,[(n-1,w-1,2)])
        b=sparse(wb,3,1,[(0,wb-1,2)])
        ax=(0 if ma&1 else w-1); ay=(0 if ma&2 else 2)
        bx=(0 if mb&1 else wb-1); by=(0 if mb&2 else 2)
        av=at(a,(80-ax,80-ay),ma)
        for dx in (0,1):
            yield av,at(b,(80-bx+dx,80-by),mb)
    a=sparse(16,1,2,[(1,0,0)])
    # Large Bob mask, only final useful pixel opaque, far-off origin.
    b=sparse(4096,4096,1,[(0,4095,4095)])
    yield at(a,(0,0),0),at(b,(-4095,-4095),0)
    yield at(a,(0,0),0),at(b,(0,0),3)
    yield at(a,(0,0),0),at(image(4096,4096,0,0),(0,0),3)


class Host(unittest.TestCase):
    def test_hand(self):
        a=sparse(16,1,4,[(3,0,0)])
        b=sparse(16,1,2,[(0,15,0)])
        av=at(a,(0,0),0); bv=at(b,(0,0),0)
        self.assertEqual((collision(av,bv,0),collision(av,bv,1)),(1,0))
        self.assertEqual(collision(av,at(b,(0,0),1),1),1)
        self.assertEqual(collision(av,at(b,(16,0),1),0),0)
        self.assertEqual(collision(av,at(b,(0,0),1,(1,0,16,1)),1),0)
        self.assertEqual(collision(av,at(image(1,1,0,0),(0,0),0),1),1)
        # AGBO padding bits never collide: width 1, only padding set.
        padding=Image(1,1,1,b'\x7f\xff')
        self.assertEqual(collision(av,at(padding,(0,0),1),1),0)
        self.assertEqual(collision(av,at(b,(0,0),1,EMPTY),0),0)

    def test_signed(self):
        im=image(64,256,2,1)
        for x,hx,mode in ((MIN,1,0),(MAX,-1,0),(MIN,-32768,1)):
            with self.assertRaises(ValueError):
                view(im,(x,0),(hx,0),mode)
        self.assertEqual(view(im,(MAX,0),(0,0),0).rect,EMPTY)
        for mode in (-1,2):
            with self.assertRaises(ValueError):
                collision(at(im,(0,0),0),at(im,(0,0),0),mode)

    def test_s2j_raster(self):
        count=0
        for w,h,n,mode,origin in product((16,32,64),(1,7),(2,4),range(4),
                                          ((-3,-2),(0,0),(25,31),(319,255))):
            im=image(w,h,n,0x852)
            for clip in (SCREEN,(28,32,36,36),EMPTY):
                v=at(im,origin,mode,clip,(32767,-32768))
                hx,hy=32767,-32768
                x=origin[0]+(w-1-hx if mode&1 else hx)
                y=origin[1]+(h-1-hy if mode&2 else hy)
                p=sprite_geometry(x,y,hx,hy,w,h,mode,clip)
                rect=EMPTY if p.status==3 else (
                    p.x+p.clip[0],p.y+p.clip[1],p.x+p.clip[2],p.y+p.clip[3])
                self.assertEqual(v.rect,rect)
                if p.status!=3:
                    self.assertEqual(v.origin,(p.x+p.dx,p.y+p.dy))
                planes=[sprite_plane(im.data[i*im.plane:(i+1)*im.plane],
                                     w,h,mode,p.dx,p.dy,p.clip) for i in range(n)]
                for yy,xx in product(range(h),range(w)):
                    bit=128>>(xx%8)
                    opaque=any(raw[yy*im.stride+xx//8]&bit for raw in planes)
                    self.assertEqual(v.opaque(p.x+xx,p.y+yy),opaque)
                count+=1
        print('S2K_ORACLE_S2J_RASTER_PASS',count,flush=True)

    def test_symmetry(self):
        count=0
        for a,b in cases():
            for mode in (0,1):
                self.assertEqual(collision(a,b,mode),collision(b,a,mode))
            self.assertLessEqual(collision(a,b,1),collision(a,b,0))
            count+=1
        print('S2K_HOST_PAIR_PASS',count,flush=True)


if __name__=='__main__':
    unittest.main()
