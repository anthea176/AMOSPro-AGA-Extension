#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 G1 Circle, Hotspot Hit and Rect Overlap CPU oracles."""
from __future__ import annotations

import random
from unittest.mock import patch
from test_m19_g015_alpha26_g12_cpu import (
    active, install, call, front_guard, guard_ok, generic, AMOS, DB,
    UC_CPU_M68K_M68020,
)
from test_m15_circle_r43 import CircleMachine, reference_circle
from test_m15_box_r42 import verify_bitmap
from test_m9_hotspot_hit_r24 import reference as hit
from test_m10_rect_overlap_r25 import reference as overlap


def circle_tests(raw,parts,rows):
    n=0
    for layout in ("runtime","direct"):
        for depth in range(1,9):
            w,h=((65,43),(320,200),(320,256),(352,288))[(depth-1)%4]
            for front in (0,1):
                for i,(cx,cy,radius) in enumerate((
                        (w//2,h//2,0),(w//2,h//2,17),
                        (0,0,15),(w-1,h-1,18),(-12,h//2,22),
                        (w//2,-15,21),(w+12,h//2,22),
                        (w//2,h//2,max(w,h)*2))):
                    pen=0 if i%2==0 else (1<<depth)-1
                    m=CircleMachine(raw,width=w,height=h,depth=depth,front=front,
                                    pending=3,safe_ready=True)
                    ptrs=front_guard(m,front)
                    before=m.snapshot()
                    want=reference_circle(cx,cy,radius,w,h)
                    m.pen=pen
                    pc=install(m,parts,rows,"aga circle",layout)
                    assert call(m,pc,(cx,cy,radius,pen))==int(bool(want))
                    assert set(m.pixels)==want and not m.lines and not m.moves
                    assert m.waits==int(bool(want))
                    verify_bitmap(before,m.snapshot(),want,pen,depth,m.stride)
                    guard_ok(m,ptrs,front)
                    n+=1
                for cx,cy,radius,pen,ready in (
                        (w//2,h//2,17,0,False),
                        (32768,0,17,0,True),(0,-32769,17,0,True),
                        (0,0,-1,0,True),(0,0,32768,0,True),
                        (0,0,2,1<<depth,True)):
                    m=CircleMachine(raw,width=w,height=h,depth=depth,front=front,
                                    pending=3,safe_ready=ready)
                    ptrs=front_guard(m,front)
                    before=m.snapshot()
                    m.pen=pen
                    assert call(m,install(m,parts,rows,"aga circle",layout),
                                (cx,cy,radius,pen))==0
                    assert m.snapshot()==before and not m.waits and not m.pixels
                    assert m.get(DB+20)==3
                    guard_ok(m,ptrs,front)
                    n+=1
    assert n==448
    print("G1_ALPHA26_CIRCLE_EXACT_CPU_PASS",n,
          "8 depths, clipped contour, FRONT canaries, ABI and Safe",flush=True)


def hit_overlap_tests(raw,parts,rows):
    lo,hi=-(1<<31),(1<<31)-1
    edges=(lo,lo+1,-32768,-1,0,1,2,10,319,320,32767,hi-1,hi)
    dims=(lo,-1,0,1,2,20,256,hi)
    counts={"hotspot":0,"overlap":0}
    for layout in ("runtime","direct"):
        rng=random.Random(0x2614)
        m=generic.Machine(raw,None)
        # Both operations are pure integer geometry even without a screen.
        m.put(AMOS+456,0)
        ph=install(m,parts,rows,"aga hotspot hit",layout)
        pr=install(m,parts,rows,"aga rect overlap",layout)
        for x,y,w,h in ((0,0,1,1),(10,20,50,30),(-10,-20,11,21),
                         (hi,hi,2,2),(lo,lo,hi,hi),(0,0,hi,hi)):
            for dx,dy in ((0,0),(w-1,h-1),(w,0),(0,h),(-1,0),(0,-1)):
                px=max(lo,min(hi,x+dx));py=max(lo,min(hi,y+dy))
                a=(px,py,x,y,w,h)
                assert call(m,ph,a)==hit(a),a
                counts["hotspot"]+=1
        for i in range(256):
            x,y=rng.choice(edges),rng.choice(edges)
            w,h=rng.choice(dims),rng.choice(dims)
            px=max(lo,min(hi,x+rng.choice((-1,0,1,20,256))))
            py=max(lo,min(hi,y+rng.choice((-1,0,1,20,256))))
            a=(px,py,x,y,w,h)
            assert call(m,ph,a)==hit(a),a
            counts["hotspot"]+=1
            a=(x,y,w,h,px,py,rng.choice(dims),rng.choice(dims))
            want=overlap(a)
            for args in (a,a[4:]+a[:4]):
                assert call(m,pr,args)==want,args
                counts["overlap"]+=1
        assert not m.owned and m.open_files==0 and m.open_libraries==0
    assert counts==dict(hotspot=584,overlap=1024)
    print("G1_ALPHA26_STATELESS_GEOMETRY_EXACT_CPU_PASS",counts,
          "signed LONG, inclusive/exclusive edges, symmetry, no screen",flush=True)


if __name__=="__main__":
    raw,parts,rows=active()
    with patch.object(generic,"UC_CPU_M68K_M68000",UC_CPU_M68K_M68020):
        circle_tests(raw,parts,rows)
        hit_overlap_tests(raw,parts,rows)
    assert active()[0]==raw
    print("G1_ALPHA26_GEOMETRY_TARGETED_PASS",2056,flush=True)
