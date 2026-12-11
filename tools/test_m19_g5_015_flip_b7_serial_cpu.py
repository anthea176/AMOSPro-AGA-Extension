#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Real native ONE-entry 68020 Flip paint transaction on the single G5 RAM group.

Unlike the older CPU fixture orchestrating P0j/P2b/ARM/P0d/CLEAR/free
from Python, this calls exactly ONE new native entry AFTER real P5I!
BEGIN. B7's original Chip preparation, mirrored P0d Safe pixels/masks,
scope disarm and WaitBlit/FreeMem all happen inside that entry.
The original P5i FINISH and Swap remain controlled by the outer frame.
The ordered 128-Bob Priority painter does NOT yet use the entry.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from compiler_bridge_v2_probe import DISPATCH_V2

from m19_g5_015_flip_b7_serial_paint_emit import ENTRY as SERIAL
from m19_g5_015_flip_b7_scope_emit import S as FLIP_SCOPE
from test_m19_g5_015_flip_b7_inframe_cpu import (
    cold_setup,p5i_b7,expected_pixels)
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY,DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP


def serial(m,ident=65,*,owner=AMOS,count=80000000):
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x331000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x44000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],m.bridge_ptr)
    m.uc.reg_write(DR[3],ident&0xffffffff)
    saved={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]
           if reg not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[SERIAL],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 real one-entry B7 Flip",ident,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
    for reg,val in saved.items():
        assert m.uc.reg_read(reg)==val,("G5 one-entry Flip AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1,2)
    return m.d(3)


def check(parts,meta,b7_source):
    checks=0
    assert meta["flip_b7_serial_private_source"]["installable"] is False
    assert meta["flip_b7_serial_private_source"]["engine_buffers"]==(116,116)
    for layout in ("interpreted","compiled"):
        for flip in (1,2,3):
            m=cold_setup(layout,parts,meta,b7_source,flip)
            m.frame_labels[SERIAL]=meta["flip_b7_serial_private_source"]["entry"]
            before_chip=dict(m.chip_live)
            before_frees=m.chip_frees
            before_paints=m.b7_paints
            front=m.get(DB+8)
            front_bytes=m.bitmap_bytes(front)
            back=[p[:] for p in m.read_back()]
            expected=expected_pixels(m,back,flip)
            scope=m.entry+meta["flip_b7_scope_source"]["scope_offset"]-len(DISPATCH_V2)
            assert m.get(scope+FLIP_SCOPE["owner"])==0
            assert p5i_b7(m,0)==1 and m.status()==DIRTY
            assert serial(m)==1
            assert m.status()==DIRTY and m.b7_paints==before_paints+1
            assert m.read_back()==expected,(layout,flip,"in-native cold-frame P0d")
            assert m.chip_frees==before_frees+1
            assert m.chip_live!=before_chip # original P0j cache remains B7-owned
            assert m.get(scope+FLIP_SCOPE["owner"])==0
            assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_bytes
            assert p5i_b7(m,2)==1 and m.status()==READY
            assert m.invoke_guard("swap")==1 and m.status()==0
            checks+=11

        # No source Flip: the native helper must delegate, not paint,
        # stage a Chip variant or silently finish the frame.
        m=cold_setup(layout,parts,meta,b7_source,0)
        m.frame_labels[SERIAL]=meta["flip_b7_serial_private_source"]["entry"]
        before_allocs=m.chip_allocs
        before_paints=m.b7_paints
        assert p5i_b7(m,0)==1 and m.status()==DIRTY
        assert serial(m)==2 and m.b7_paints==before_paints
        assert m.chip_allocs==before_allocs
        assert p5i_b7(m,1)==1 and m.status()==DIRTY
        assert p5i_b7(m,2)==1 and m.status()==READY
        assert m.invoke_guard("swap")==1 and m.status()==0
        checks+=5

        # Authentic B7 BEGIN but invalid Bob/foreign owner: refuse
        # without an original P0j cache allocation or any P0d paint.
        m=cold_setup(layout,parts,meta,b7_source,3)
        m.frame_labels[SERIAL]=meta["flip_b7_serial_private_source"]["entry"]
        assert p5i_b7(m,0)==1 and m.status()==DIRTY
        before_chip=dict(m.chip_live)
        assert serial(m,ident=0)==0
        assert serial(m,ident=129)==0
        assert serial(m,ident=65,owner=AMOS+0x1000)==0
        assert m.status()==DIRTY and m.chip_live==before_chip
        assert m.invoke_guard("swap")==0
        checks+=5

    print("G5_015_FLIP_P0J_P2B_B7_ONE_NATIVE_SERIAL_MC68020_CPU_PASS",
          checks,dict(layouts=2,flips=(1,2,3),id=65,
            first_frame=True,source_P0j_chip_cache=True,
            same_native_entry=True,real_P0d_safe_mask=True,
            cleanup="scope clear + WaitBlit before FreeMem",
            mode0="delegate, no stage/paint",failure="B5 DIRTY, Swap refused",
            priority_loop="PENDING",public="PENDING",installable=False,
            B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks
