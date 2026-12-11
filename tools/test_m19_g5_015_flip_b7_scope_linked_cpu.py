#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 real B7/P0d checked private mirror descriptor on 2 CPU layouts.

The single 116B source record is produced by the actual private P0f/
P0j/AGBO->P2b MC68020 chain, and the independent source-authenticated
B7 native ARM/CLEAR operations borrow it. The ORIGINAL P5i B7 BEGIN,
P0d Safe painter/Blitter, FINISH and full-width pixel oracle execute.
The fixture orchestrates ARM/PAINT/CLEAR/retire (public 128 paint does
NOT do it yet). Exec/OS/Chip/DMA are modeled, no real B/C/D claim.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from m19_p0d_safe_bank_blit_emit import F as P0D
from m19_p0j_swap_barrier_emit import STATE_A5,G as B5

from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET
from m19_g5_015_flip_draw_read_128_emit import ENTRY as FLIP_DRAW_READ
from m19_g5_015_flip_source_to_chip_128_emit import ENTRY as CHAIN
from m19_g5_015_flip_chip_retire_128_emit import ENTRY as RETIRE
from m19_g5_015_flip_b7_scope_emit import MAGIC,SOURCE_BYTES,S
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_g5_015_limit_b7_linked_cpu import attach,OBJECTS,HOT
from test_m19_g5_015_priority_update_back_128_cpu import invoke as update
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip_set
from test_m19_g5_015_flip_source_to_chip_128_cpu import (
    stage as source_to_chip,release as retire,OUT)
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY,DB
from test_m19_p0a_r88_get_gate_a import SCREEN_W,SCREEN_H,STRIDE
from test_m5_generic import AMOS,DR,AR,STACK,STOP,EXEC

ZERO=bytes(100)


def scope_call(m,receipt,op,ident=65,*,owner=AMOS,where=OUT,
               count=15000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],where)
    m.uc.reg_write(DR[3],ident)
    saved={r:m.uc.reg_read(r) for r in DR+AR[:7]
           if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    target=m.entry+receipt["flip_b7_scope_source"][op]-len(DISPATCH_V2)
    try:
        m.uc.emu_start(target,STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 real B7 scoped Flip",op,ident,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
    for reg,val in saved.items():
        assert m.uc.reg_read(reg)==val,("G5 B7 scope ABI",op,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def expected_pixels(m,base,mode):
    result=[bytearray(p) for p in base]
    bank,x,y=OBJECTS[65]
    hx,hy=HOT[bank]
    src=parse_payload(m.bank_payload(bank)).image(1)
    mirrored_hx=src.width-1-hx if mode&1 else hx
    mirrored_hy=src.height-1-hy if mode&2 else hy
    for dy in range(src.height):
        for dx in range(src.width):
            sx=src.width-1-dx if mode&1 else dx
            sy=src.height-1-dy if mode&2 else dy
            if not src.visible(sx,sy):continue
            px,py=x-mirrored_hx+dx,y-mirrored_hy+dy
            if not 0<=px<SCREEN_W or not 0<=py<SCREEN_H:continue
            color=src.colour(sx,sy)
            offset=py*STRIDE+px//8
            bit=0x80>>(px&7)
            for p in range(src.depth):
                if color&(1<<p):
                    result[p][offset]|=bit
                else:
                    result[p][offset]&=255^bit
    return result


def prepared(layout,parts,meta,b7_source,mode):
    m,_=attach(layout,parts,meta,b7_source)
    m.frame_labels[FLIP_SET]=meta["flip_128_private_source"]["entries"][FLIP_SET]
    m.frame_labels[FLIP_DRAW_READ]=meta["flip_draw_read_private_source"]["entry"]
    m.frame_labels[CHAIN]=meta["flip_source_to_chip_private_source"]["entry"]
    m.frame_labels[RETIRE]=meta["flip_chip_retire_private_source"]["entry"]
    # One live Bob. The original source Chip cache must exist BEFORE
    # authenticated source P0j origin resolution. A real P5i/B7 frame
    # stages this cache, then a guarded Swap returns B5 to IDLE.
    assert m.public_compat("p5k_bob_off_entry",ident=1)==1
    assert m.public_compat("p5k_bob_off_entry",ident=128)==1
    assert update(m,0)==1 and m.status()==READY
    assert m.invoke_guard("swap")==1 and m.status()==0
    chip_before=dict(m.chip_live)
    assert flip_set(m,FLIP_SET,65,mode)==1
    success,payload=source_to_chip(m,65)
    assert success==1 and len(payload)==SOURCE_BYTES
    assert m.chip_live!=chip_before
    scope=m.entry+meta["flip_b7_scope_source"]["scope_offset"]-len(DISPATCH_V2)
    assert m.get(scope)==MAGIC and not any(m.uc.mem_read(scope+4,100))
    return m,scope,chip_before,payload


def check(parts,meta,b7_source):
    checks=0
    fl=meta["flip_b7_scope_source"]
    assert fl["entry_join_p0d"] is True
    assert fl["original_36B_rechecked"] is True
    assert fl["mirror_36B_p0d"] is True and fl["scope_bytes"]==104
    for layout in ("interpreted","compiled"):
        for mode in (1,2,3):
            m,scope,chip_before,payload=prepared(
                layout,parts,meta,b7_source,mode)
            assert scope_call(m,meta,"arm_offset",ident=0)==0
            assert m.get(scope+S["owner"])==0
            # Prove the private pre-paint owner-latched DIRTY path.
            # The CPU fixture writes an authentic B5 state/owner
            # directly; the later full P5i PAINT performs real BEGIN.
            guard=m.entry+b7_source["frame_guard_state"]-len(DISPATCH_V2)
            old_guard=bytes(m.uc.mem_read(guard,24))
            m.put(guard+B5["status"],DIRTY)
            m.put(guard+B5["owner"],AMOS)
            m.put(guard+B5["state"],m.get(AMOS+STATE_A5))
            assert flip_set(m,FLIP_DRAW_READ,65)==mode
            # The actual P0f/P0j->P2b native chain must also work
            # while B5 DIRTY. Use separate engine-only buffers, so
            # the already prepared mirror stays owned and untouched.
            chip_saved=dict(m.chip_live)
            extra_out,extra_tmp=0x77000,0x78000
            extra_ok,extra_payload=source_to_chip(
                m,65,out=extra_out,tmp=extra_tmp)
            assert extra_ok==1 and len(extra_payload)==SOURCE_BYTES
            assert m.chip_live!=chip_saved
            retire(m,extra_out+80)
            assert m.chip_live==chip_saved
            assert scope_call(m,meta,"arm_offset",ident=65)==1
            assert scope_call(m,meta,"clear_offset")==1
            m.put(guard+B5["owner"],AMOS+0x1000)
            assert flip_set(m,FLIP_DRAW_READ,65)==-1
            assert scope_call(m,meta,"arm_offset",ident=65)==0
            m.put(guard+B5["owner"],AMOS)
            m.put(guard+B5["state"],m.get(AMOS+STATE_A5)+4)
            assert flip_set(m,FLIP_DRAW_READ,65)==-1
            assert scope_call(m,meta,"arm_offset",ident=65)==0
            m.put(guard+B5["state"],m.get(AMOS+STATE_A5))
            m.put(guard+B5["status"],READY)
            assert flip_set(m,FLIP_DRAW_READ,65)==-1
            assert scope_call(m,meta,"arm_offset",ident=65)==0
            m.uc.mem_write(guard,old_guard)
            assert flip_set(m,FLIP_DRAW_READ,65)==mode
            assert scope_call(m,meta,"arm_offset",ident=65)==1
            assert m.get(scope+S["owner"])==AMOS
            assert m.get(scope+S["state"])==m.get(AMOS+STATE_A5)!=0
            assert scope_call(m,meta,"arm_offset",ident=65)==0
            assert bytes(m.uc.mem_read(scope+S["original"],36))==payload[24:60]
            assert bytes(m.uc.mem_read(scope+S["mirror"],36))==payload[80:116]
            assert m.get(scope+S["bank"])==OBJECTS[65][0]
            assert m.get(scope+S["image"])==1
            front=m.get(DB+8);front_before=m.bitmap_bytes(front)
            back=[p[:] for p in m.read_back()]
            expected=expected_pixels(m,back,mode)
            # Instrument only the source-labelled native join/reject.
            # No manufactured P0d frame, source buffer or new oracle.
            hook=m.entry+fl["hook_offset"]-len(DISPATCH_V2)
            bad=m.entry+fl["bad_offset"]-len(DISPATCH_V2)
            trace=[]
            def snap(uc,address,size,user):
                a4=m.a(4)
                row=dict(where="BAD" if address==bad else "HOOK",
                         status=m.status(),frame_addr=hex(a4),
                         frame_p0j=[hex(m.get(a4+i)) for i in range(0,36,4)],
                         saved_p0j=[hex(m.get(scope+S["original"]+i))
                                    for i in range(0,36,4)],
                         bank=m.get(a4+P0D["bank"]),
                         image=m.get(a4+P0D["image"]),
                         expected_bank=m.get(scope+S["bank"]),
                         expected_image=m.get(scope+S["image"]),
                         state=hex(m.get(a4+P0D["state"])),
                         scope_state=hex(m.get(scope+S["state"])))
                trace.append(row)
            hooks=[m.uc.hook_add(UC_HOOK_CODE,snap,begin=a,end=a)
                   for a in (hook,bad)]
            try:
                status=update(m,0)
            finally:
                for h in hooks:m.uc.hook_del(h)
            assert status==1,(layout,mode,"P0d join audit",trace[-4:],
                              "calls",m.calls[-12:],"B5",m.status())
            assert m.read_back()==expected,(layout,mode,"actual P0d Flip pixels")
            assert m.bitmap_bytes(front)==front_before
            assert m.status()==READY and m.get(DB+8)==front
            assert scope_call(m,meta,"clear_offset",owner=AMOS+0x1000)==0
            assert m.get(scope+S["owner"])==AMOS
            assert scope_call(m,meta,"clear_offset")==1
            assert m.get(scope)==MAGIC and not any(m.uc.mem_read(scope+4,100))
            assert scope_call(m,meta,"clear_offset")==0
            retire(m)
            assert m.chip_live==chip_before
            assert m.invoke_guard("swap")==1 and m.status()==0
            checks+=30

        # Exact pre-DMA descriptor mismatch must leave the visible
        # front unchanged, B5 DIRTY (Swap refused), and allow CLEANUP.
        m,scope,chip_before,payload=prepared(
            layout,parts,meta,b7_source,3)
        assert scope_call(m,meta,"arm_offset")==1
        old=m.get(scope+S["original"])
        m.put(scope+S["original"],old+2)
        front=m.get(DB+8);front_before=m.bitmap_bytes(front)
        assert update(m,0)==0
        assert m.status()==DIRTY and m.invoke_guard("swap")==0
        assert m.bitmap_bytes(front)==front_before
        assert scope_call(m,meta,"clear_offset")==1
        retire(m)
        assert m.chip_live==chip_before
        checks+=8

        # P0d's genuine SafePort refusal after successful native
        # scope binding must NOT free a still-referenced Chip block.
        m,scope,chip_before,payload=prepared(
            layout,parts,meta,b7_source,2)
        assert scope_call(m,meta,"arm_offset")==1
        # Preserve the real B8 capture/restore: injecting a missing
        # SafePort before Update can make B8 refuse while B5 is IDLE.
        # Fail only at the ORIGINAL P0d join, AFTER the genuine B7 BEGIN
        # latched DIRTY, as in the historical P0j-b5 SafePort regression.
        front=m.get(DB+8);front_before=m.bitmap_bytes(front)
        safe_calls=[]
        p0d_hits=[]
        def saw_getmsg(uc,address,size,user):
            safe_calls.append(hex(address))
        def refuse_at_real_p0d(uc,address,size,user):
            p0d_hits.append((m.status(),m.get(DB+20)))
            m.safe=False
            m.put(DB+20,3)  # pending Safe + Disp, GetMsg must refuse
        p0d_join=m.entry+fl["hook_offset"]-len(DISPATCH_V2)
        hk=m.uc.hook_add(UC_HOOK_CODE,saw_getmsg,
                         begin=EXEC-372,end=EXEC-372)
        hp=m.uc.hook_add(UC_HOOK_CODE,refuse_at_real_p0d,
                         begin=p0d_join,end=p0d_join)
        try:
            status=update(m,0)
        finally:
            m.uc.hook_del(hp)
            m.uc.hook_del(hk)
        assert status==0 and m.status()==DIRTY,(
            "P0d SafePort refusal",layout,"rc",status,"B5",m.status(),
            "P0d hits",p0d_hits,"GetMsg",safe_calls,
            "DB_safe",m.get(DB+20),"calls",m.calls[-12:])
        assert len(p0d_hits)==1 and p0d_hits[0][0]==DIRTY
        assert safe_calls  # the real Exec GetMsg SafePort path executed
        assert m.invoke_guard("swap")==0
        assert m.bitmap_bytes(front)==front_before
        assert scope_call(m,meta,"clear_offset")==1
        retire(m)
        assert m.chip_live==chip_before
        checks+=8

    print("G5_015_FLIP_P0F_P2B_REAL_B7_P0D_SAFE_PIXELS_MC68020_CPU_PASS",
          checks,dict(layouts=2,modes=(1,2,3),bob_id=65,
            original_P0j_36B_rechecked=True,source_to_chip_native=True,
            actual_B7_P0d_Safe_Blitter=True,pixels_and_masks_exact=True,
            source_owner="P5d/P0f/P5lb/B8",no_second_cache=True,
            P0d_scope="native ARM/CLEAR, owner last/first",
            front_unchanged=True,failed_paint_DIRTY=True,
            cleanup="WaitBlit BEFORE FreeMem",
            public="PENDING; fixture-ordered ARM/PAINT/CLEAR/RETIRE",
            gates="MODELED MC68020, NOT TRUE B/C/D/REAL DMA"),flush=True)
    return checks
