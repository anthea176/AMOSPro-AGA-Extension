#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Real G5 128-ordered Priority/Update auto-Flip B7/P0d first frame CPU oracle.

ONE source-authenticated P5d/B8 painter loop now calls ONE native Flip
transaction for each live oriented Bob, not a Python fixture bridge.
P5i BEGIN/FINISH are owned by the original painter, physical BACK
capture and Swap still use original B8/B7. Public Flip/Col remain blocked.
The actual MSK/planes/pixels are checked on both CPU layouts with OS
models; WinUAE Runtime B, Compiler C and physical DMA NOT EXECUTED.
"""
from __future__ import annotations

from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET
from m19_g5_015_flip_b7_scope_emit import S as FLIP_SCOPE
from test_m19_g5_015_flip_b7_inframe_cpu import cold_setup,expected_pixels
from test_m19_g5_015_priority_update_back_128_cpu import invoke as update
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip_set
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY,DB
from test_m5_generic import AMOS


def check(parts,meta,b7_source):
    checks=0
    link=meta["flip_priority_link"]
    assert link["priority_loop"] is True and link["one_source_B7_owner"] is True
    assert link["patch_bytes"]==8 and link["installable"] is False
    for layout in ("interpreted","compiled"):
        for flip in (1,2,3):
            m=cold_setup(layout,parts,meta,b7_source,flip)
            front=m.get(DB+8)
            front_bytes=m.bitmap_bytes(front)
            baseline=[p[:] for p in m.read_back()]
            expected=expected_pixels(m,baseline,flip)
            frees=m.chip_frees
            paints=m.b7_paints
            flip_scope=m.entry+meta["flip_b7_scope_source"]["scope_offset"]-len(DISPATCH_V2)
            limit_scope=m.entry+meta["limit_b7_scope_source"]["scope_offset"]-len(DISPATCH_V2)
            assert m.get(flip_scope+FLIP_SCOPE["owner"])==0
            assert m.get(limit_scope+4)==0
            # This is the actual source 128-Bob B8 Update -> Priority
            # plan -> P5I! BEGIN -> one native Flip glue -> P0d -> FINISH.
            # NO prior frame, cache priming, or Python-mediated P2b.
            assert update(m,0)==1,(layout,flip,m.calls[-12:],m.status())
            assert m.status()==READY
            assert m.read_back()==expected,(layout,flip,"ordered auto-Flip")
            assert m.chip_frees==frees+1
            assert m.b7_paints==paints+1
            assert m.get(flip_scope+FLIP_SCOPE["owner"])==0
            assert m.get(limit_scope+4)==0
            assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_bytes
            assert m.invoke_guard("swap")==1 and m.status()==0
            checks+=11

            # Reuse the same source P0j Chip cache and screen epoch,
            # change orientation ONLY in B5 IDLE, render other physical
            # BACK and verify no temporary P2b mirror remains.
            next_flip=(flip%3)+1
            assert flip_set(m,FLIP_SET,65,next_flip)==1
            before=[p[:] for p in m.read_back()]
            expected2=expected_pixels(m,before,next_flip)
            frees2=m.chip_frees;paint2=m.b7_paints
            assert update(m,0)==1
            assert m.status()==READY and m.read_back()==expected2
            assert m.chip_frees==frees2+1 and m.b7_paints==paint2+1
            assert m.get(flip_scope+FLIP_SCOPE["owner"])==0
            assert m.invoke_guard("swap")==1 and m.status()==0
            checks+=6

        # No Flip setting: original single-128 Bob ordered rendering
        # and B7 P0d path must still paint normally without a variant.
        m=cold_setup(layout,parts,meta,b7_source,0)
        before=[p[:] for p in m.read_back()]
        expected=expected_pixels(m,before,0)
        frees=m.chip_frees
        assert update(m,0)==1 and m.read_back()==expected
        assert m.status()==READY and m.chip_frees==frees
        assert m.invoke_guard("swap")==1 and m.status()==0
        checks+=4

    print("G5_015_FLIP_P2B_P0D_PRIORITY_ORDERED_AUTOPAINT_MC68020_CPU_PASS",
          checks,dict(layouts=2,flips=(1,2,3),capacity=128,
             single_128_source=True,cold_first_frame=True,
             priority_plan=True,one_native_transaction=True,
             both_physical_pages=True,real_P0d_safe_blitter=True,
             B5_DIRTY_READY=True,scope_no_leak=True,
             original_mode0_path=True,
             public_Flip_Col="PENDING",installable=False,
             B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks
