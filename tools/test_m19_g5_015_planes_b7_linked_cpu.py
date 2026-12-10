#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Same G5 single AP20 candidate: 128 Bob Planes in REAL B7 RastPort.Mask.

One P5d/B8 source owner, group249 and current root from builder metadata; original P2c InitRastPort
and Blitter. Both physical pages, the 8 destination bitplanes and the
row padding are checked pixel-exact in Unicorn MC68020. No real DMA/B/C.
"""
from __future__ import annotations

from m19_g5_015_bob_planes_128_emit import SET,ROOT,R,TABLE
from test_m19_g5_015_bob_planes_128_cpu import invoke as set_planes
from test_m19_g5_015_limit_b7_linked_cpu import attach,pixels
from test_m19_g5_015_priority_update_back_128_cpu import invoke as update
from test_m19_p0j_swap_barrier_gate_a import DB,READY,DIRTY

PLANES=(1,65,128)

def exercise(parts,meta,b7_source):
    checks=0
    for layout in ("interpreted","compiled"):
        m,scope=attach(layout,parts,meta,b7_source)
        plane_meta=meta["planes_128_private_source"]
        assert plane_meta["slots"]==128 and plane_meta["table_bytes"]==512
        m.frame_labels[SET]=plane_meta["entries"][SET]
        m.frame_labels[ROOT]=plane_meta["mode_root"]
        m.frame_labels[TABLE]=plane_meta["mask_table"]
        root=m.frame_base+m.frame_labels[ROOT]
        table=m.frame_base+m.frame_labels[TABLE]
        assert set_planes(m,SET,1,0)==1
        assert set_planes(m,SET,65,0x55)==1
        assert set_planes(m,SET,128,0x81)==1
        assert (m.get(table),m.get(table+64*4),m.get(table+127*4))==(
            255,0xaa,0x7e)
        checks+=5

        originals={}
        for mode in (0,1,2,3):
            front=m.get(DB+8);back=1-front
            originals.setdefault(back,[p[:] for p in m.read_back()])
            front_before=m.bitmap_bytes(front)
            if mode<=1:
                mask={1:0,65:0x55,128:0x81}
            elif mode==2:
                # A stale epoch MUST disable the old settings, not leak
                # masks from an unrelated screen.
                epoch=m.get(root+R["epoch"]);m.put(root+R["epoch"],epoch+1)
                mask={}
                assert m.get(table)==255
            else:
                # First new-epoch setter reinitializes all 128 mask slots.
                assert set_planes(m,SET,128,0xf0)==1
                assert (m.get(table),m.get(table+64*4),m.get(table+127*4))==(
                    0,0,0x0f)
                mask={128:0xf0}
            expected=pixels(m,originals[back],mode,{},mask)
            assert update(m,mode)==1,(layout,mode,m.calls[-12:],m.status())
            assert m.read_back()==expected,(layout,mode,"RastPort.Mask pixels")
            assert m.bitmap_bytes(front)==front_before and m.get(DB+8)==front
            assert m.status()==READY
            assert not any(m.uc.mem_read(scope+4,16))
            assert m.invoke_guard("swap")==1
            checks+=7

        # A corrupt saved mask must FAIL CLOSED after BEGIN. No Swap,
        # no leaked scope and no mutation of the displayed physical page.
        bad,scope_bad=attach(layout,parts,meta,b7_source)
        bad.frame_labels[SET]=plane_meta["entries"][SET]
        assert set_planes(bad,SET,128,0x55)==1
        bad.put(bad.frame_base+plane_meta["mask_table"]+127*4,256)
        front=bad.get(DB+8);before=bad.bitmap_bytes(front)
        assert update(bad,0)==0
        assert bad.status()==DIRTY and bad.invoke_guard("swap")==0
        assert bad.get(DB+8)==front and bad.bitmap_bytes(front)==before
        assert not any(bad.uc.mem_read(scope_bad+4,16))
        checks+=5

    print("G5_015_PLANES_B7_SOURCE_LINKED_128_MC68020_CPU_PASS",checks,
          dict(layouts=2,physical_pages=2,source_groups=(249,meta["open_new_group"]),
               real_P2c_RastPort_mask=True,mask_values=(0,0x55,0x81,0xf0,255),
               current_epoch_only=True,stale_mask_default_255=True,
               corrupt_mask_DIRTY=True,priority_modes=4,all_planes_checked=True,
               public="PENDING",installable=False,B_C_D_DMA="NOT EXECUTED"),
          flush=True)
    return checks
