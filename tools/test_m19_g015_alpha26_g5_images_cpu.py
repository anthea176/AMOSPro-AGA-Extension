#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 AGAPIC public routes, palette metadata, Batch and CBlock.

AGAPIC runs the real AP20 stubs and linked groups under Musashi MC68020.
CBlock authenticates the three source-emitted bodies against CORE145,
then calls the exact active relays in the qualified R68 OS/AMOS model.
No engine/source changes and no real OS, Runtime, Compiler or DMA claim.
"""
from __future__ import annotations

import argparse
import gc
from itertools import product
from unittest.mock import patch

from test_m19_g015_alpha26_g12_cpu import (
    active, install, call, route, generic, UC_CPU_M68K_M68020,
    front_guard, guard_ok, BITMAP, DB,
)
from test_m5_generic import SB
from compiler_bridge_v2_probe import DISPATCH_V2
import test_m19_g5_agapic_public_cpu as public
import test_m19_g5_agapic_palette_cpu as palette
import test_m19_g5_agapic_batch_cpu as batch


def cblock_tests(raw,parts,rows):
    import test_m18_r68_cblock_gate_a as old
    from m19_g5_cblock_geometry_source import pairs
    from m18_cblock_copy_model import Surface, copy_pixel_oracle

    bodies={}
    for name,_before,body,_labels in pairs():
        entry,group,offset=route(parts,rows,name)
        assert group==145 and entry in (128,130,132)
        at=offset+len(DISPATCH_V2)
        assert parts[group][at:at+len(body)]==body,(name,"source drift")
        bodies[name]=body
    assert len(bodies)==3
    print("G5_ALPHA26_CBLOCK_SOURCE_IDENTITY_PASS",
          {name:len(body) for name,body in bodies.items()},flush=True)
    historical,_=old.build()
    counts=dict(capture=0,recapture=0,draw=0,restore=0,refusal=0)
    # 1..8 planes on a nonaligned logical screen, and the historical
    # 4096/4097+ width regression with actual physical backing.
    geometries=[(65,45,d,10,16,3) for d in range(1,9)]
    geometries.append((4144,17,4,518,4112,1))
    for layout,(width,height,depth,rowbytes,w,h),method in product(
            ("runtime","direct"),geometries,(0,1,2)):
        with patch.multiple(old,WIDTH=width,HEIGHT=height,DEPTH=depth,RBYTES=rowbytes):
            def new(**kw):
                m=old.CBlockMachine(historical,
                      "interpreted" if layout=="runtime" else "compiled",**kw)
                # A separate physical front page, never the default alias.
                m.uc.mem_write(BITMAP+0x100,bytes(m.uc.mem_read(BITMAP,40)))
                m.put(SB+0x100,BITMAP+0x100)
                m.put(DB,SB);m.put(DB+4,SB+0x100);m.put(DB+8,1)
                ptrs=front_guard(m,1)
                return m,ptrs
            def invoke(m,action,*args):
                name="aga c block "+action
                m.current_index=route(parts,rows,name)[0]
                pc=install(m,parts,rows,name,layout,source_body=bodies[name])
                return call(m,pc,args)
            m,ptrs=new()
            src,pointers=old.norm_surface(m.uc,BITMAP)
            assert src.depth==depth and src.stride==rowbytes+8
            x,y=16,4
            assert invoke(m,"capture",11,x,y,w,h,method)==1
            counts["capture"]+=1
            assert m.reserved==1 and not m.freed
            payload=bytes(m.uc.mem_read(old.NEW,m.new_total))
            assert payload==old.valid_payload(w,h,depth,x,y,src,src)
            assert old.norm_surface(m.uc,BITMAP)[0].signature()==src.signature()
            assert invoke(m,"capture",11,x,y,w,h,method)==1
            counts["recapture"]+=1
            assert m.reserved==1 and not m.freed
            assert bytes(m.uc.mem_read(old.NEW,m.new_total))==payload
            stride=((w+15)//16)*2
            size=stride*h
            block=Surface(stride*8,h,depth,stride,
                [bytearray(payload[40+i*size:40+(i+1)*size]) for i in range(depth)])
            desired=src.clone()
            dx,dy=(32,8) if width==65 else (16,7)
            copy_pixel_oracle(block,desired,0,0,dx,dy,w,h)
            assert invoke(m,"draw",11,dx,dy,method)==1
            counts["draw"]+=1
            assert [bytes(m.uc.mem_read(p,m.plane_size)) for p in pointers]==list(desired.signature())
            copy_pixel_oracle(block,desired,0,0,x,y,w,h)
            assert invoke(m,"restore",11,method)==1
            counts["restore"]+=1
            assert [bytes(m.uc.mem_read(p,m.plane_size)) for p in pointers]==list(desired.signature())
            assert bytes(m.uc.mem_read(old.NEW+m.new_total,len(old.GUARD)))==old.GUARD
            assert bytes(m.uc.mem_read(old.OLD,25))==b"DO-NOT-OVERWRITE-OLD-BANK"
            assert m.reserved==1 and not m.freed
            guard_ok(m,ptrs,1)
            del m;gc.collect()
            m,ptrs=new()
            before=old.norm_surface(m.uc,BITMAP)[0].signature()
            assert invoke(m,"capture",11,x,y,w-1,h,method)==0
            assert not m.reserved and 11 not in m.banks
            assert old.norm_surface(m.uc,BITMAP)[0].signature()==before
            guard_ok(m,ptrs,1)
            counts["refusal"]+=1
            del m;gc.collect()
    assert counts==dict(capture=54,recapture=54,draw=54,restore=54,refusal=54)
    print("G5_ALPHA26_CBLOCK_EXACT_CPU_PASS",counts,sum(counts.values()),
          "1..8 planes, three copy methods, >4096, ABI and FRONT guard",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite",choices=("images","palette","batch","cblock"),required=True)
    args=parser.parse_args()
    raw,parts,rows=active()
    if args.suite=="cblock":
        with patch.object(generic,"UC_CPU_M68K_M68000",UC_CPU_M68K_M68020):
            cblock_tests(raw,parts,rows)
    else:
        count={"images":public.run,"palette":palette.run,"batch":batch.run}[args.suite](raw)
        assert count>0
        print("G5_ALPHA26_AGAPIC_EXACT_CPU_PASS",args.suite,count,flush=True)
    assert active()[0]==raw
    print("G5_ALPHA26_IMAGES_TARGETED_PASS",args.suite,flush=True)


if __name__=="__main__":
    main()
