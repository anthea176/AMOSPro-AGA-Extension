#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2G exact candidate: F integration regression + independent quad oracle.
Count MC68020 instructions and modeled plane read/write bytes, NOT real cycles.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from build_hwarf_dpf2g_in_memory import build
from test_primitive_quad_cpu import Test, assemble, suite, coverage
from test_primitive_p2_cpu import edge_cases, surfaces
import test_hwarf_dpf2f_cpu as f

def profile(code, faces):
    m=Test(code,0x40000)
    counts=[0,0,0]
    def visit(*args): counts[0]+=1
    def mem(index):
        def hook(u,access,addr,size,value,user):
            if any(p<=addr<p+m.size for p in m.planes):counts[index]+=size
        return hook
    m.u.hook_add(UC_HOOK_CODE,visit,begin=m.pc,end=m.pc+len(code)-1)
    m.u.hook_add(UC_HOOK_MEM_READ,mem(1))
    m.u.hook_add(UC_HOOK_MEM_WRITE,mem(2))
    for face,pen in faces:
        assert m.run(face,w=320,h=256,depth=4,pen=pen)
        assert m.waits==1
    return counts

def wide_public(image):
    for layout in ('runtime','direct'):
        for depth in range(1,5):
            q=f.Machine(image,layout,depth,4,319,201)
            q.invoke('aga double buffer')
            # PF1 and PF2: compare the complete physical page, including
            # untouched padding planes and logical right edge.
            for pf in (1,2):
                q.invoke('aga playfield select',(pf,))
                bm=q.c(108 if pf==1 else 144)
                stride,rows,physical=q.spec[bm]
                for x in (0,1,7,8,15,16,31,109,245):
                    face=[(x-3,10),(x+70,12),(x+65,43),(x+1,39)]
                    pen=(1<<depth)-1 if pf==1 else 12
                    before=q.page(bm)
                    q.invoke('aga blit quad',tuple(v for xy in face for v in xy)+(pen,))
                    ref=[bytearray(p) for p in before]
                    for xx,yy in coverage(face,q.w,q.h):
                        mask=128>>(xx%8);pos=yy*stride+xx//8
                        for i,p in enumerate(ref):
                            p[pos]=(p[pos]&~mask)|(mask if pen&(1<<i) else 0)
                    assert q.page(bm)==tuple(bytes(p) for p in ref), (layout,depth,pf,x)
            q.invoke('aga playfield select',(1,));q.invoke('aga swap')
            q.invoke('aga screen close');assert q.context_freed
    print('DPF2G public wide quad PASS 144 draws, both PF, 2 layouts, 4 logical depths')

def main(vasm):
    old=assemble(vasm,'-DPRIM_P2=1')
    fast=assemble(vasm,'-DPRIM_P2=1','-DHWARF_DPF2G=1')
    m=Test(fast,0x81002)
    for x in range(16):
        for width in (1,15,16,31,32,47,48,49,63,64,65,79,80,81,95,96,97,129):
            for pen in (0,5,10,15):
                m.run([(x,0),(x+width,0),(x+width,3),(x,3)],w=161,h=3,pen=pen)
    for pen in range(16):
        m.run([(7,0),(144,0),(144,3),(7,3)],w=145,h=3,pen=pen)
    print('DPF2G span boundary oracle PASS',m.n,'cases')
    edge_cases(fast,Test)
    surfaces(fast)
    suite(fast)
    faces=[([(x,12),(x+130,40),(x+115,142),(x+8,112)],12) for x in range(8,108,5)]
    a=profile(old,faces);b=profile(fast,faces)
    print('DPF2G modeled instructions / plane read bytes / plane write bytes',a,b)
    assert b[0]<a[0] and b[1]<a[1] and b[2]<=a[2]
    image=build(vasm)
    print('DPF2G exact AP20 SHA256',sha256(image).hexdigest())
    wide_public(image)
    # Reuse the full DPF2F integration regression without altering its source
    # or the frozen parent SHA; substitute only the candidate image.
    with patch.object(f,'build',lambda _vasm:image):f.main(vasm)
    print('HWARF_DPF2G_PASS exact F regression and independent wide quad oracle')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
