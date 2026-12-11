#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One REAL P5I!/B7 BEGIN -> P0f/P2b -> ARM -> P0d -> CLEAR -> retire -> FINISH.

Run the actual native 68020 source group249 callback and group345
services in one serialized frame, NOT a host-painted image. The
Python fixture only sequences the independent validated native entries.
The final production priority-loop orchestration, real OS/Compiler/DMA
and public Flip/Col tokens remain UNCONNECTED/UNQUALIFIED.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET
from m19_p0j_swap_barrier_emit import STATE_A5
from m19_g5_015_flip_draw_read_128_emit import ENTRY as FLIP_DRAW_READ
from m19_g5_015_flip_source_to_chip_128_emit import ENTRY as CHAIN
from m19_g5_015_flip_chip_retire_128_emit import ENTRY as RETIRE
from test_m19_g5_015_limit_b7_linked_cpu import attach,OBJECTS
from test_m19_g5_015_flip_b7_scope_linked_cpu import (
    expected_pixels,scope_call)
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip_set
from test_m19_g5_015_flip_source_to_chip_128_cpu import (
    stage as source_to_chip,release as retire,OUT)
from test_m19_g5_015_priority_update_back_128_cpu import invoke as update
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY,DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP

BANK,X,Y=OBJECTS[65]


def p5i_b7(m,operation,*,bank=BANK,x=X,y=Y,count=24000000):
    """Call the REAL P5I! callback at its recorded G5 source address."""
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x331000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x44000+256*i)
    m.uc.reg_write(AR[5],AMOS)
    m.uc.reg_write(DR[3],bank)
    m.uc.reg_write(DR[0],1)
    m.uc.reg_write(DR[1],x&0xffffffff)
    m.uc.reg_write(DR[4],y&0xffffffff)
    m.uc.reg_write(DR[5],operation)
    saved={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]
           if reg not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.bridge_ptr,STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 real in-frame B7 callback",
            operation,str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,old in saved.items():
        assert m.uc.reg_read(reg)==old,("P5I! B7 ABI",operation,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def original_p0j_prepare(m,bank=BANK,*,owner=AMOS,count=40000000):
    """Call the pinned ORIGINAL P0j-b2 registry prepare, no P0d PAINT.

    Source contract: D3=AGBO bank number, A4=GfxBase, A5=AMOS owner.
    The prepared Chip cache stays original-B7-owned. No second Bob
    table/Chip variant, and no fabricated caller-side descriptor.
    """
    state=m.get(AMOS+STATE_A5)
    assert state!=0
    gfx=m.get(state+8)
    assert gfx!=0
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x331000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x44000+256*i)
    m.uc.reg_write(AR[4],gfx)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[3],bank)
    saved={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]
           if reg not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    target=m.entry+m.labels["explicit_registry_prepare_entry"]
    try:
        m.uc.emu_start(target,STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 source P0j cold-cache prepare",
            bank,str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
    for reg,val in saved.items():
        assert m.uc.reg_read(reg)==val,("P0j B7 prepare ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def cold_setup(layout,parts,meta,b7_source,flip):
    """One live AGBO Bob and NO preliminary Update/Swap/cache warmup."""
    m,_=attach(layout,parts,meta,b7_source)
    m.frame_labels[FLIP_SET]=meta["flip_128_private_source"]["entries"][FLIP_SET]
    m.frame_labels[FLIP_DRAW_READ]=meta["flip_draw_read_private_source"]["entry"]
    m.frame_labels[CHAIN]=meta["flip_source_to_chip_private_source"]["entry"]
    m.frame_labels[RETIRE]=meta["flip_chip_retire_private_source"]["entry"]
    assert m.public_compat("p5k_bob_off_entry",ident=1)==1
    assert m.public_compat("p5k_bob_off_entry",ident=128)==1
    assert m.status()==0
    assert flip_set(m,FLIP_SET,65,flip)==1
    return m


def setup(layout,parts,meta,b7_source,flip):
    m,_=attach(layout,parts,meta,b7_source)
    m.frame_labels[FLIP_SET]=meta["flip_128_private_source"]["entries"][FLIP_SET]
    m.frame_labels[FLIP_DRAW_READ]=meta["flip_draw_read_private_source"]["entry"]
    m.frame_labels[CHAIN]=meta["flip_source_to_chip_private_source"]["entry"]
    m.frame_labels[RETIRE]=meta["flip_chip_retire_private_source"]["entry"]
    assert m.public_compat("p5k_bob_off_entry",ident=1)==1
    assert m.public_compat("p5k_bob_off_entry",ident=128)==1
    # Stage original P0j cached-Chip via the normal ordered update;
    # then real B7 Swap returns the current page latch to IDLE.
    assert update(m,0)==1 and m.status()==READY
    assert m.invoke_guard("swap")==1 and m.status()==0
    assert flip_set(m,FLIP_SET,65,flip)==1
    return m


def check(parts,meta,b7_source):
    checks=0
    for layout in ("interpreted","compiled"):
        for flip in (1,2,3):
            m=setup(layout,parts,meta,b7_source,flip)
            chip_before=dict(m.chip_live)
            front=m.get(DB+8)
            front_bytes=m.bitmap_bytes(front)
            back=[p[:] for p in m.read_back()]
            expected=expected_pixels(m,back,flip)
            count_before=m.b7_paints
            assert p5i_b7(m,0)==1 and m.status()==DIRTY
            assert flip_set(m,FLIP_DRAW_READ,65)==flip
            yes,receipt=source_to_chip(m,65)
            assert yes==1 and len(receipt)==116
            assert m.chip_live!=chip_before
            assert scope_call(m,meta,"arm_offset",ident=65)==1
            assert p5i_b7(m,1)==1 and m.status()==DIRTY
            assert m.b7_paints==count_before+1
            assert m.read_back()==expected,(layout,flip,"real in-frame B7 P0d pixels")
            assert scope_call(m,meta,"clear_offset")==1
            retire(m,OUT+80)
            assert m.chip_live==chip_before
            assert p5i_b7(m,2)==1 and m.status()==READY
            assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_bytes
            assert m.invoke_guard("swap")==1 and m.status()==0
            checks+=13

        # Cold first draw: no prior Update/Swap and no original P0j
        # cached-Chip receipt. The source-owned P0j-b2 prepare must
        # establish the canonical original descriptor in the SAME frame.
        for flip in (1,2,3):
            m=cold_setup(layout,parts,meta,b7_source,flip)
            front=m.get(DB+8)
            front_bytes=m.bitmap_bytes(front)
            baseline=[p[:] for p in m.read_back()]
            expected=expected_pixels(m,baseline,flip)
            original_before=dict(m.chip_live)
            paints=m.b7_paints
            assert p5i_b7(m,0)==1 and m.status()==DIRTY
            assert flip_set(m,FLIP_DRAW_READ,65)==flip
            assert original_p0j_prepare(m)==1
            assert m.status()==DIRTY
            assert m.chip_live!=original_before
            cached_original=dict(m.chip_live)
            accepted,payload=source_to_chip(m,65)
            assert accepted==1 and len(payload)==116
            assert scope_call(m,meta,"arm_offset",ident=65)==1
            assert p5i_b7(m,1)==1 and m.status()==DIRTY
            assert m.b7_paints==paints+1
            assert m.read_back()==expected,(layout,flip,"cold first Flip")
            assert scope_call(m,meta,"clear_offset")==1
            retire(m,OUT+80)
            assert m.chip_live==cached_original
            assert p5i_b7(m,2)==1 and m.status()==READY
            assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_bytes
            assert m.invoke_guard("swap")==1 and m.status()==0
            checks+=17

        # Real P0d SafePort refusal after an authenticated B7 BEGIN:
        # the failed PAINT must NEVER become READY/presentable, but
        # its temporary P2b mirror must still be retired after WaitBlit.
        m=setup(layout,parts,meta,b7_source,2)
        chip_before=dict(m.chip_live)
        front=m.get(DB+8);front_bytes=m.bitmap_bytes(front)
        assert p5i_b7(m,0)==1 and m.status()==DIRTY
        yes,receipt=source_to_chip(m,65)
        assert yes==1
        assert scope_call(m,meta,"arm_offset",ident=65)==1
        m.safe=False;m.put(DB+20,3)
        assert p5i_b7(m,1)==0 and m.status()==DIRTY
        assert scope_call(m,meta,"clear_offset")==1
        retire(m,OUT+80)
        assert m.chip_live==chip_before
        assert m.invoke_guard("swap")==0 and m.status()==DIRTY
        assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_bytes
        checks+=8
    print("G5_015_FLIP_P2B_B7_INFRAME_ARM_PAINT_CLEAR_RETIRE_MC68020_CPU_PASS",
          checks,dict(layouts=2,flips=(1,2,3),bob_id=65,
            real_B7_BEGIN_PAINT_FINISH=True,cold_first_frame_P0j_prepare=True,
            same_frame_P0f_P2b=True,real_P0d_pixels_masks=True,
            front_never_written=True,DIRTY_refusal_blocks_swap=True,
            cleanup="WaitBlit BEFORE FreeMem",
            production="ORDERED LOOP NOT YET WIRED",
            gates="MC68020 OS modeled only; B/C/D/DMA NOT EXECUTED"),flush=True)
    return checks
