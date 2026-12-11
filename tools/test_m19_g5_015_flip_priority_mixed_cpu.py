#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Mixed Flip 1/2/3/0 in ONE 128-Bob P5d/B8 ordered native frame.

The actual source Priority painter must serialize THREE live Bobs (IDs
1,65,128), reusing one original P0j bank cache for IDs 1/128 with
DIFFERENT Flip modes while bank11 uses a distinct cache. No second
persistent table or mirrored variant cache. Both physical B8 pages are
checked against independent source-AGBO per-plane pixel oracle.
A separate after-BEGIN SafePort failure verifies B5 DIRTY, B7 Swap
refusal, scope cleanup and WaitBlit/FreeMem of the temporary Chip.
Tested under modeled OS/CPU only; no B/C/D/physical DMA claim.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET
from m19_g5_015_flip_b7_scope_emit import S as FLIP_SCOPE
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_g5_015_limit_b7_linked_cpu import attach,OBJECTS,HOT
from test_m19_g5_015_flip_b7_inframe_cpu import cold_setup
from test_m19_g5_015_priority_update_back_128_cpu import invoke as update
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip_set
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY,DB
from test_m19_p0a_r88_get_gate_a import SCREEN_W,SCREEN_H,STRIDE
from test_m5_generic import AMOS,EXEC


def oracle(m,original,flips,priority):
    out=[bytearray(p) for p in original]
    ids=(sorted(OBJECTS,reverse=(priority==2)) if priority in (0,2)
         else sorted(OBJECTS,key=lambda i:(OBJECTS[i][2],i),
                     reverse=(priority==3)))
    for ident in ids:
        bank,x,y=OBJECTS[ident];hx,hy=HOT[bank]
        mode=flips[ident]
        img=parse_payload(m.bank_payload(bank)).image(1)
        new_hx=img.width-1-hx if mode&1 else hx
        new_hy=img.height-1-hy if mode&2 else hy
        for dy in range(img.height):
            for dx in range(img.width):
                sx=img.width-1-dx if mode&1 else dx
                sy=img.height-1-dy if mode&2 else dy
                if not img.visible(sx,sy):continue
                px=x-new_hx+dx;py=y-new_hy+dy
                if not 0<=px<SCREEN_W or not 0<=py<SCREEN_H:continue
                color=img.colour(sx,sy)
                off=py*STRIDE+px//8;bit=0x80>>(px&7)
                for p in range(img.depth):
                    if color&(1<<p):out[p][off]|=bit
                    else:out[p][off]&=255^bit
    return out


def check(parts,meta,b7_source):
    checks=0
    for layout in ("interpreted","compiled"):
        m,_=attach(layout,parts,meta,b7_source)
        m.frame_labels[FLIP_SET]=meta["flip_128_private_source"]["entries"][FLIP_SET]
        flips={1:1,65:2,128:3}
        for ident,mode in flips.items():
            assert flip_set(m,FLIP_SET,ident,mode)==1
        assert m.status()==0
        scope=m.entry+meta["flip_b7_scope_source"]["scope_offset"]-len(DISPATCH_V2)
        limit=m.entry+meta["limit_b7_scope_source"]["scope_offset"]-len(DISPATCH_V2)
        front=m.get(DB+8);front_image=m.bitmap_bytes(front)
        before=[p[:] for p in m.read_back()]
        expected=oracle(m,before,flips,0)
        free=m.chip_frees;paint=m.b7_paints
        assert update(m,0)==1,(layout,"mixed cold",m.calls[-12:],m.status())
        assert m.status()==READY and m.read_back()==expected
        assert m.chip_frees==free+3 and m.b7_paints==paint+3
        assert m.get(scope+FLIP_SCOPE["owner"])==0 and m.get(limit+4)==0
        assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_image
        assert m.invoke_guard("swap")==1 and m.status()==0
        checks+=10

        # Two Bobs share source bank10 but keep independent modes.
        flips={1:0,65:1,128:2}
        for ident,mode in flips.items():
            assert flip_set(m,FLIP_SET,ident,mode)==1
        front=m.get(DB+8);front_image=m.bitmap_bytes(front)
        before=[p[:] for p in m.read_back()]
        expected=oracle(m,before,flips,2)
        free=m.chip_frees;paint=m.b7_paints
        assert update(m,2)==1,(layout,"mixed reversed",m.calls[-12:],m.status())
        assert m.status()==READY and m.read_back()==expected
        assert m.chip_frees==free+2 and m.b7_paints==paint+3
        assert m.get(scope+FLIP_SCOPE["owner"])==0 and m.get(limit+4)==0
        assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_image
        assert m.invoke_guard("swap")==1 and m.status()==0
        checks+=10

        # Inject invalid SafePort only at the ORIGINAL P0d descriptor
        # join (after B8 captured BACK and after real P5I! BEGIN).
        m=cold_setup(layout,parts,meta,b7_source,2)
        scope=m.entry+meta["flip_b7_scope_source"]["scope_offset"]-len(DISPATCH_V2)
        p0d=m.entry+meta["flip_b7_scope_source"]["hook_offset"]-len(DISPATCH_V2)
        front=m.get(DB+8);front_image=m.bitmap_bytes(front)
        frees=m.chip_frees
        hits=[]
        def refuse_p0d(uc,address,size,user):
            hits.append(m.status())
            m.safe=False
            m.put(DB+20,3)
        hook=m.uc.hook_add(UC_HOOK_CODE,refuse_p0d,begin=p0d,end=p0d)
        try:
            rc=update(m,0)
        finally:
            m.uc.hook_del(hook)
        assert rc==0 and m.status()==DIRTY,(layout,rc,hits,m.calls[-12:])
        assert hits==[DIRTY] and m.get(scope+FLIP_SCOPE["owner"])==0
        assert m.chip_frees==frees+1
        assert m.invoke_guard("swap")==0 and m.status()==DIRTY
        assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_image
        checks+=7

    print("G5_015_MIXED_128_BOB_FLIP_PRIORITY_P0D_MC68020_CPU_PASS",
          checks,dict(layouts=2,IDs=(1,65,128),flips=(0,1,2,3),
            same_original_bank10_two_modes=True,
            priority_modes=(0,2),both_back_pages=True,
            real_128_B7=True,first_frame=True,
            cleanup="scope disarm, WaitBlit -> FreeMem",
            P0d_safe_refusal="B5 DIRTY/Swap refused/front unchanged",
            no_second_cache=True,public="PENDING",installable=False,
            gates="MC68020 CPU modeled; B/C/D/DMA NOT EXECUTED"),flush=True)
    return checks
