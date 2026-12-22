#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact linked private AGBO painter under MC68020, with modeled OS services."""
from build_primitives_in_memory import alpha30_reference
from struct import pack
from random import Random
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR
from test_m19_p0d_private_blit_native import (
    DR, AR, EXEC, GFX, STOP, STACK, SRC, MASK, BITMAP, PLANES, FRONT,
    W,H,DS,DPS,GUARD,planar,mask_bits,u32)
from mixed_depth_bob_in_memory import ROOT, build, GROUP, P2D_BASE, source_native_probe
from m19_p2c_bob_planes_emit import PLANE_SELECTION
from compiler_relocation import unpack_ap20


def run(unit, labels, base, srcdepth, dstdepth, x,y, masked, selection, *, corrupt=False):
    width,height=33,11
    rng=Random(0x6465+srcdepth*17+dstdepth)
    pixels=[rng.randrange(1<<srcdepth) for _ in range(width*height)]
    bg=[rng.randrange(1<<dstdepth) for _ in range(W*H)]
    raw,stride,one=planar(pixels,width,height,srcdepth)
    mask=mask_bits(pixels,width,height,stride,0) if masked else None
    initial=planar(bg,W,H,dstdepth)[0]
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    uc.ctl_set_cpu_model(UC_CPU_M68K_M68020); uc.mem_map(0,0x1000000)
    uc.mem_write(base,unit)
    def symbol(name): return base+P2D_BASE+labels[name]
    uc.mem_write(symbol('p2b_owner'),pack('>I',0x90308))
    uc.mem_write(symbol('p1d_drawing_id'),pack('>I',1))
    uc.mem_write(symbol('p2b_slots')+PLANE_SELECTION,pack('>I',selection^255))
    uc.mem_write(STOP,b'\x4e\x71'); uc.mem_write(4,pack('>I',EXEC))
    uc.mem_write(0x90304,pack('>II',W,H))
    # A5 need not point to actual AMOS state in the private painter.
    uc.mem_write(EXEC+0x128,pack('>H',2))
    for address in (EXEC-534,GFX-198,GFX-606,GFX-636,GFX-228):
        uc.mem_write(address,b'\x4e\x75')
    uc.mem_write(SRC,raw+GUARD)
    if mask: uc.mem_write(MASK,mask+GUARD)
    pointers=list(PLANES)
    if corrupt: pointers[dstdepth-1]=0
    uc.mem_write(BITMAP,pack('>HHBBH',DS,H,0,dstdepth,0)+
                 b''.join(pack('>I',p) for p in pointers)+GUARD)
    for p in range(dstdepth):
        uc.mem_write(PLANES[p],initial[p*DPS:(p+1)*DPS]+GUARD)
        uc.mem_write(FRONT[p],bytes([0x33])*DPS+GUARD)
    calls=[]
    def ret(result=0):
        sp=uc.reg_read(AR[7]); uc.reg_write(DR[0],result)
        uc.reg_write(UC_M68K_REG_PC,u32(uc,sp)); uc.reg_write(AR[7],sp+4)
        uc.reg_write(DR[1],0xdeadbabe); uc.reg_write(AR[0],0xfeedbeee)
        uc.reg_write(AR[1],0xfeedbef0)
    def chip(p):
        return (SRC<=p<SRC+len(raw) or
                (mask is not None and MASK<=p<MASK+len(mask)) or
                any(q<=p<q+DPS for q in PLANES[:dstdepth]))
    def expected_pixels():
        out=bg.copy()
        for sy in range(height):
            for sx in range(width):
                tx,ty=x+sx,y+sy
                v=pixels[sy*width+sx]
                if 0<=tx<W and 0<=ty<H and (not masked or v):
                    pos=ty*W+tx
                    out[pos]=(out[pos]&~selection)|(v&selection)
        return planar(out,W,H,dstdepth)[0]
    want=expected_pixels() if srcdepth<=dstdepth and not corrupt else initial
    def hook(uc,at,size,user):
        if at==EXEC-534:
            p=uc.reg_read(AR[1]); ret(3 if chip(p) else 1); return
        if at==GFX-198:
            rp=uc.reg_read(AR[1]); uc.mem_write(rp,bytes(128))
            uc.mem_write(rp+24,b'\xff'); calls.append('Init'); ret(); return
        if at in (GFX-606,GFX-636):
            assert srcdepth==dstdepth and not corrupt
            assert selection==255  # equal-depth masked OS mask is legacy
            calls.append('Blit')
            for p in range(dstdepth):
                uc.mem_write(PLANES[p],want[p*DPS:(p+1)*DPS])
            ret(); return
        if at==GFX-228:
            calls.append('Wait'); ret(); return
        raise AssertionError(hex(at))
    uc.hook_add(UC_HOOK_CODE,hook,begin=GFX-1024,end=EXEC)
    args=(x&0xffffffff,y&0xffffffff,0x7788,stride,width,height,srcdepth,one)
    av=(SRC,MASK if masked else 0,BITMAP,0x90304,0x90306,0x90308,GFX)
    before=dict(zip(DR+AR[:7],args+av))
    for reg,value in before.items(): uc.reg_write(reg,value)
    uc.reg_write(UC_M68K_REG_SR,0x2000); uc.reg_write(AR[7],STACK)
    uc.mem_write(STACK,pack('>I',STOP))
    uc.emu_start(symbol('private_bob_blit_entry'),STOP,count=1000000)
    assert uc.reg_read(UC_M68K_REG_PC)==STOP
    assert uc.reg_read(AR[7])==STACK+4 and uc.reg_read(DR[2])==0
    assert all(uc.reg_read(r)==v for r,v in before.items() if r not in (DR[2],DR[3]))
    assert uc.reg_read(DR[3])==int(srcdepth<=dstdepth and not corrupt)
    after=b''.join(bytes(uc.mem_read(p,DPS)) for p in PLANES[:dstdepth])
    assert after==want, (srcdepth,dstdepth,x,y,masked,selection,
                         next((i for i,(a,b) in enumerate(zip(after,want)) if a!=b),None))
    assert bytes(uc.mem_read(SRC,len(raw)+len(GUARD)))==raw+GUARD
    if mask: assert bytes(uc.mem_read(MASK,len(mask)+len(GUARD)))==mask+GUARD
    for p in range(dstdepth):
        assert bytes(uc.mem_read(PLANES[p]+DPS,len(GUARD)))==GUARD
        assert bytes(uc.mem_read(FRONT[p],DPS+len(GUARD)))==bytes([0x33])*DPS+GUARD
    visible=(-width<x<W and -height<y<H)
    expected=(['Init','Blit','Wait'] if srcdepth==dstdepth else ['Wait']) if visible and srcdepth<=dstdepth and not corrupt else []
    assert calls==expected,(calls,expected)


def main():
    parent=alpha30_reference()
    image,receipt=build(parent)
    assert build(parent)==(image,receipt)
    _,parts,_=unpack_ap20(image)
    _,labels,*_=source_native_probe()
    cases=0
    for base in (0x10000,0x21000):
        for src in range(1,9):
            for dst in range(1,9):
                for masked in (False,True):
                    for case,(x,y) in enumerate(((3,4),(-5,-3),(57,44),(-50,2))):
                        selection=255 if src>=dst else (255,0,0b10110101,0b01011010)[(case+int(masked))%4]
                        run(parts[GROUP],labels,base,src,dst,x,y,masked,selection)
                        cases+=1
                if src<dst:
                    run(parts[GROUP],labels,base,src,dst,4,4,False,255,corrupt=True)
                    cases+=1
    print('MIXED_AGBO_PRIVATE_CPU_PASS',cases,receipt,flush=True)

if __name__=='__main__': main()
