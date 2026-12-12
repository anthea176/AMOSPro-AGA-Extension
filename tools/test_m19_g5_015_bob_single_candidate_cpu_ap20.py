#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15 single-candidate AP20/MC68020 source closure and Open routing checks.

Exhaustive 22 Bob public commands + Screen Open/Close/Swap. Actual
MC68020 RBSR dispatch under two memory layouts for ALL staged
routes. No actual source Open OS call, Compiler relocation or DMA.
"""
from __future__ import annotations

from hashlib import sha256
from m19_g5_015_p5x_priority_swap_link import undo as undo_p5x_priority_swap
from m19_g5_015_p5x_b7_delta_link import undo as undo_p5x_b7_deltas
from m19_g5_015_p5tb_chip_scope_end_guard_link import (
    undo as undo_p5tb_scope_guard,
)
from test_m19_g5_015_p5x_priority_autoswap_linked_cpu import (
    check as exercise_p5x_priority_autoswap,
)
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect, parse, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import GETP, RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5aj_update_128_route_in_memory import stage as stage_p5aj
from build_m19_g5_015_bob_single_candidate_ram import (
    stage, PARENT_SHA256, PARENT_SECTIONS,
    OPEN_GETP, OPEN_STUB, GETTER_GETP, GETTER_STUBS, EDIT_GETP, EDIT_STUBS,
    FREE_GETP, FREE_STUB, AGBO_GETP, AGBO_STUBS,
    BLIT_GETP, BLIT_STUB, PLANES_GETP, PLANES_STUB,
    LIMIT_GETP, LIMIT_STUB, PRIORITY_GETP, PRIORITY_STUB,
    FLIP_GETP, FLIP_STUB, COL_GETP, COL_STUB,
    NATIVE_GROUP, OLD_NATIVE_GROUP,
    P5AH_PRIVATE_STUB, OPEN_PROLOGUE,
)
from m19_g5_015_bob_getters_128_emit import FIELDS as GETTER_FIELDS
from m19_g5_015_bob_image_edit_128_emit import API as EDIT_API
from m19_g5_015_bob_bank_free_128_emit import ENTRY as BANKFREE_ENTRY
from m19_g5_015_bob_agbo_b8_128_emit import API as AGBO_API
from m19_g5_015_bob_blit_128_emit import NAME as BLIT_NAME, SIGNATURE as BLIT_SIGNATURE
from m19_g5_015_bob_planes_128_emit import SET as PLANES_SET
from m19_g5_015_limit_bob_128_emit import ENTRY as LIMIT_SET
from m19_g5_015_priority_mode_128_emit import SET as PRIORITY_SET
from m19_g5_015_auto_mode_128_emit import (
    SET as AUTO_MODE_SET, READ as AUTO_MODE_READ,
    ROOT as AUTO_MODE_ROOT, R as AUTO_R,
)
from m19_b8_page_manager_emit import R as B8
from test_m5_generic import AMOS
from m19_g5_015_priority_mode_dispatch_128_emit import (
    DRAW as PRIORITY_DRAW, UPDATE as PRIORITY_UPDATE,
)
from m19_g5_015_priority_plan_128_emit import BUFFER_BYTES as PRIORITY_BUFFER_BYTES
from m19_g5_015_priority_paint_128_emit import LOCAL as PRIORITY_PAINT_STACK
from m19_g5_015_bob_public_closure import (
    inspect_closure, BOB_COMMANDS, SCREEN_COMMANDS, STAGED_ROUTE_NAMES,
    PENDING_NAMES, COMPATIBLE_NAMES, LIMIT, TABLE_BYTES,
)
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_015_limit_b7_scope_emit import emit as emit_b7_scope
from m19_g5_015_flip_b7_scope_emit import emit as emit_flip_b7_scope
from test_m19_g5_015_flip_b7_scope_linked_cpu import check as exercise_flip_p0d
from test_m19_g5_015_flip_b7_inframe_cpu import check as exercise_flip_inframe
from test_m19_g5_015_flip_b7_serial_cpu import check as exercise_flip_serial
from test_m19_g5_015_flip_priority_auto_cpu import check as exercise_flip_auto
from test_m19_g5_015_flip_priority_mixed_cpu import (
    check as exercise_flip_mixed, oracle as mixed_flip_oracle,
)
from test_m19_g5_015_limit_b7_linked_cpu import (
    exercise as exercise_limit_b7, attach as attach_b7, pixels as priority_pixels,
)
from test_m19_g5_015_priority_mode_128_cpu import invoke as invoke_priority_set
from test_m19_g5_015_priority_mode_dispatch_128_cpu import invoke as invoke_priority_update
from test_m19_p0j_swap_barrier_gate_a import DB, READY, DIRTY
from test_m19_g5_015_planes_b7_linked_cpu import exercise as exercise_planes_b7
from m19_g5_015_flip_pixels_128_emit import source_verified_variant
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET,ROOT as FLIP_ROOT,TABLE as FLIP_TABLE
from m19_g5_015_bob_flip_b7_guard_128_emit import (
    CHECK as FLIP_CHECK,DRAW as FLIP_DRAW,UPDATE as FLIP_UPDATE,
)
from test_m19_g5_015_bob_flip_128_cpu import invoke as set_flip
from test_m19_g5_015_bob_col_source_kernel_128_cpu import invoke_amos_col
from m19_g5_015_bob_flip_col_guard_128_emit import ENTRY as COL_GUARD
from test_m19_g5_015_limit_b7_linked_cpu import OBJECTS as COL_OBJECTS
from test_m19_p0a_r88_get_gate_a import SCREEN_W, SCREEN_H


def exercise_priority_source_b7(parts, meta, b7_source):
    """Real current AP20 P5d/B8 source, priority setter and sorted B7 pixels."""
    checks=0
    for layout in ("interpreted","compiled"):
        for mode in range(4):
            m,scope=attach_b7(layout,parts,meta,b7_source)
            m.frame_labels[PRIORITY_SET]=meta["priority_private_mode"]["entries"][PRIORITY_SET]
            m.frame_labels[PRIORITY_DRAW]=meta["priority_private_dispatch"]["entries"][PRIORITY_DRAW]
            m.frame_labels[PRIORITY_UPDATE]=meta["priority_private_dispatch"]["entries"][PRIORITY_UPDATE]
            front=m.get(DB+8)
            shown_before=m.bitmap_bytes(front)
            expected=priority_pixels(m,m.read_back(),mode,{})
            assert invoke_priority_set(m,PRIORITY_SET,mode)==1
            command=PRIORITY_DRAW if mode in (0,2) else PRIORITY_UPDATE
            assert invoke_priority_update(m,command)==1
            assert m.read_back()==expected,(layout,mode,"priority B7 pixels")
            assert m.bitmap_bytes(front)==shown_before and m.get(DB+8)==front
            assert m.status()==READY
            assert not any(m.uc.mem_read(scope+4,16))
            assert m.invoke_guard("swap")==1
            checks+=7
    print("G5_015_PRIORITY_SET_P5LB_B8_SORTED_B7_SOURCE_LINKED_MC68020_CPU_PASS",
          checks,dict(layouts=2,modes=(0,1,2,3),source_root=meta["open_new_group"],
                      source_b7=249,public_set="STAGED",
                      public_draw_update="STAGED; AUTOUPDATE STILL LEGACY",
                      gates="MODELED CPU; NOT B/C/D/REAL DMA"),flush=True)
    return checks

def exercise_auto_mode_private(parts,meta,b7_source):
    """Test the SAME RAM AP20 private AutoUpdate owner/epoch, not public Swap."""
    checks=0
    receipt=meta["auto_mode_private_source"]
    assert receipt["capacity"]==128 and receipt["modes"]==(0,1)
    assert receipt["set_requires_idle"] and receipt["read_allows_ready"]
    assert receipt["dirty_refuses"] and receipt["no_public_token"]
    assert receipt["no_end_hook"] and receipt["installable"] is False
    for layout in ("interpreted","compiled"):
        m,_=attach_b7(layout,parts,meta,b7_source)
        m.frame_labels[AUTO_MODE_SET]=receipt["entry_set"]
        m.frame_labels[AUTO_MODE_READ]=receipt["entry_read"]
        m.frame_labels[AUTO_MODE_ROOT]=receipt["mode_root"]
        root=m.frame_base+m.frame_labels[AUTO_MODE_ROOT]
        epoch=m.get(m.b8root()+B8["epoch"])
        assert epoch!=0 and invoke_priority_set(m,AUTO_MODE_READ)==0
        assert bytes(m.uc.mem_read(root,12))==bytes(12)
        checks+=3
        for bad in (-1,2,0x7fffffff):
            assert invoke_priority_set(m,AUTO_MODE_SET,bad)==0
            assert bytes(m.uc.mem_read(root,12))==bytes(12)
            checks+=2
        chip=(m.chip_allocs,m.chip_frees)
        assert invoke_priority_set(m,AUTO_MODE_SET,1)==1
        assert invoke_priority_set(m,AUTO_MODE_READ)==1
        assert m.get(root+AUTO_R["owner"])==AMOS
        assert m.get(root+AUTO_R["epoch"])==epoch
        assert m.get(root+AUTO_R["enabled"])==1
        assert (m.chip_allocs,m.chip_frees)==chip
        snapshot=bytes(m.uc.mem_read(root,12))
        checks+=6
        assert invoke_priority_set(m,AUTO_MODE_SET,0,owner=AMOS+0x2000)==0
        assert invoke_priority_set(m,AUTO_MODE_READ,owner=AMOS+0x2000)==0xffffffff
        assert bytes(m.uc.mem_read(root,12))==snapshot
        checks+=3
        front=m.get(DB+8)
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY and m.get(DB+8)==front
        assert invoke_priority_set(m,AUTO_MODE_READ)==1
        assert invoke_priority_set(m,AUTO_MODE_SET,0)==0
        assert bytes(m.uc.mem_read(root,12))==snapshot
        assert m.invoke_guard("swap")==1 and m.status()==0
        checks+=6
        m.put(root+AUTO_R["epoch"],epoch+1)
        assert invoke_priority_set(m,AUTO_MODE_READ)==0
        assert invoke_priority_set(m,AUTO_MODE_SET,0)==1
        assert invoke_priority_set(m,AUTO_MODE_READ)==0
        checks+=3
        m.put(root+AUTO_R["enabled"],2)
        assert invoke_priority_set(m,AUTO_MODE_READ)==0xffffffff
        assert invoke_priority_set(m,AUTO_MODE_SET,1)==1
        checks+=2
        m.put(m.entry+m.labels["frame_guard_state"],DIRTY)
        assert invoke_priority_set(m,AUTO_MODE_READ)==0xffffffff
        assert invoke_priority_set(m,AUTO_MODE_SET,0)==0
        assert m.get(DB+8)==1-front
        checks+=3
        m.put(m.entry+m.labels["frame_guard_state"],0)
        m.put(m.b8root()+B8["epoch"],epoch+1)
        unchanged=bytes(m.uc.mem_read(root,12))
        assert invoke_priority_set(m,AUTO_MODE_READ)==0xffffffff
        assert invoke_priority_set(m,AUTO_MODE_SET,1)==0
        assert bytes(m.uc.mem_read(root,12))==unchanged
        checks+=3
    print("G5_015_PRIVATE_AUTO_MODE_OWNER_EPOCH_MC68020_CPU_PASS",checks,
          dict(layouts=2,auto_modes=(0,1),READY_read_only=True,
               DIRTY_refusal=True,stale_epoch_disabled=True,
               no_Chip_mutation=True,public_AutoUpdate_Swap="NOT ROUTED",
               End_Close="NOT LINKED",installable=False,
               gates="MODELED CPU; B/C/D/REAL DMA NOT EXECUTED"),flush=True)
    return checks


def exercise_flip_guard_b7(parts,meta,b7_source):
    """Preserved private historical fail-closed guard, now off public routes."""
    count=0
    for layout in ("interpreted","compiled"):
        m,scope=attach_b7(layout,parts,meta,b7_source)
        m.frame_labels[FLIP_SET]=meta["flip_128_private_source"]["entries"][FLIP_SET]
        m.frame_labels[FLIP_DRAW]=meta["flip_b7_guard_source"]["entries"][FLIP_DRAW]
        m.frame_labels[FLIP_UPDATE]=meta["flip_b7_guard_source"]["entries"][FLIP_UPDATE]
        back=[p[:] for p in m.read_back()]
        front=m.get(DB+8)
        front_bytes=m.bitmap_bytes(front)
        assert m.status()==0 and not any(m.uc.mem_read(scope+4,16))
        count+=2
        for mode in (1,2,3):
            assert set_flip(m,FLIP_SET,65,mode)==1
            for command in (FLIP_DRAW,FLIP_UPDATE):
                assert invoke_priority_update(m,command)==0,(layout,mode,command)
                assert m.read_back()==back and m.bitmap_bytes(front)==front_bytes
                assert m.get(DB+8)==front and m.status()==0
                assert not any(m.uc.mem_read(scope+4,16))
                count+=4
        # A corrupt source mode must also refuse before touching either page.
        table=m.frame_base+meta["flip_128_private_source"]["mode_table"]
        m.put(table+(65-1)*4,4)
        assert invoke_priority_update(m,FLIP_DRAW)==0
        assert m.read_back()==back and m.get(DB+8)==front
        count+=2
        # Explicit source setting back to zero restores ordinary B7 paint.
        assert set_flip(m,FLIP_SET,65,0)==1
        expected=priority_pixels(m,back,0,{})
        assert invoke_priority_update(m,FLIP_DRAW)==1
        assert m.read_back()==expected
        assert m.bitmap_bytes(front)==front_bytes
        assert m.status()==READY
        assert m.invoke_guard("swap")==1
        count+=5
        # A stale Flip mode epoch cannot apply to the current screen.
        assert set_flip(m,FLIP_SET,65,3)==1
        root=m.frame_base+meta["flip_128_private_source"]["mode_root"]
        m.put(root+4,m.get(root+4)+1)
        front=m.get(DB+8)
        front_bytes=m.bitmap_bytes(front)
        back=[p[:] for p in m.read_back()]
        expected=priority_pixels(m,back,0,{})
        assert invoke_priority_update(m,FLIP_UPDATE)==1
        assert m.read_back()==expected and m.bitmap_bytes(front)==front_bytes
        assert m.get(DB+8)==front and m.status()==READY
        assert m.invoke_guard("swap")==1
        count+=4
    print("G5_015_FLIP_NONZERO_SOURCE_B7_PUBLIC_DRAW_UPDATE_FAIL_CLOSED_MC68020_CPU_PASS",
          count,dict(layouts=2,source_root=meta["open_new_group"],
                     source_b7=249,modes_refused=(1,2,3,4),
                     mode0="actual original B7 pixels",stale_epoch="mode0",
                     front_unchanged=True,source_scope_cleared=True,
                     chip_mirror="NOT YET ROUTED",public_flip="PENDING",
                     gates="MODELED CPU; NOT B/C/D/REAL DMA"),flush=True)
    return count



def exercise_flip_public_sorted_b7(parts,meta,b7_source):
    """Staged public Draw/Update entries reach REAL flipped 128-Bob pixels.

    Original B8 BACK, P5i BEGIN/FINISH, source P0j/P2b mirror and P0d
    all run natively in two MC68020 model layouts. No auto-swap and
    no real WinUAE Runtime/Compiler/DMA claim.
    """
    checks=0
    for layout in ("interpreted","compiled"):
        m,scope=attach_b7(layout,parts,meta,b7_source)
        m.frame_labels[FLIP_SET]=meta["flip_128_private_source"]["entries"][FLIP_SET]
        m.frame_labels[PRIORITY_SET]=meta["priority_private_mode"]["entries"][PRIORITY_SET]
        for label in (PRIORITY_DRAW,PRIORITY_UPDATE):
            m.frame_labels[label]=meta["priority_private_dispatch"]["entries"][label]
        for flips,priority,command in (
                ({1:0,65:1,128:0},0,PRIORITY_DRAW),
                ({1:3,65:2,128:1},2,PRIORITY_UPDATE)):
            for ident,mode in flips.items():
                assert set_flip(m,FLIP_SET,ident,mode)==1
            assert invoke_priority_set(m,PRIORITY_SET,priority)==1
            front=m.get(DB+8)
            front_image=m.bitmap_bytes(front)
            back=[p[:] for p in m.read_back()]
            expected=mixed_flip_oracle(m,back,flips,priority)
            freed=m.chip_frees
            assert invoke_priority_update(m,command)==1
            assert m.read_back()==expected,(layout,command,flips)
            assert m.status()==READY
            assert m.chip_frees==freed+sum(mode!=0 for mode in flips.values())
            assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_image
            assert not any(m.uc.mem_read(scope+4,16))
            assert m.invoke_guard("swap")==1 and m.status()==0
            checks+=11

        # A corrupt source Flip mode MUST fail after BEGIN, leaving the
        # active front untouched and B5 DIRTY (Swap prohibited). Partial
        # BACK writes are not published as a successful frame.
        table=m.frame_base+meta["flip_128_private_source"]["mode_table"]
        m.put(table+(65-1)*4,4)
        front=m.get(DB+8);front_image=m.bitmap_bytes(front)
        assert invoke_priority_update(m,PRIORITY_DRAW)==0
        assert m.status()==DIRTY and m.invoke_guard("swap")==0
        assert m.get(DB+8)==front and m.bitmap_bytes(front)==front_image
        checks+=4
    print("G5_015_PUBLIC_DRAW_UPDATE_SOURCE_FLIP_128_MC68020_CPU_PASS",
          checks,dict(layouts=2,commands=("aga bob draw","aga bob update"),
                      bob_ids=(1,65,128),flips=(0,1,2,3),
                      priority_modes=(0,2),source_b7=True,
                      both_physical_pages=True,real_mask_pixels=True,
                      bad_mode="B5 DIRTY, no Swap",public_col="PENDING",
                      gate_b_c_d_dma="NOT EXECUTED"),flush=True)
    return checks


def col_expected_unflipped(m,a,b,mode):
    """Independent AGBO mask oracle, actual P5d anchors and screen bounds."""
    from m19_p0a_multi_bob_abk import parse_payload
    if mode not in (0,1) or a==b or a not in COL_OBJECTS or b not in COL_OBJECTS:
        return -1
    shapes=[]
    for ident in (a,b):
        bank,x,y=COL_OBJECTS[ident]
        im=parse_payload(m.bank_payload(bank)).image(1)
        shapes.append((im,x-im.hotspot_x,y-im.hotspot_y))
    ia,xa,ya=shapes[0];ib,xb,yb=shapes[1]
    left=max(0,xa,xb)
    top=max(0,ya,yb)
    right=min(SCREEN_W,xa+ia.width,xb+ib.width)
    bottom=min(SCREEN_H,ya+ia.height,yb+ib.height)
    if right<=left or bottom<=top:
        return 0
    if mode==0:
        return 1
    for y in range(top,bottom):
        for x in range(left,right):
            if ia.visible(x-xa,y-ya) and ib.visible(x-xb,y-yb):
                return 1
    return 0


def col_expected_mirrored(m,a,b,mode,flips):
    """Independent source AGBO pen/mask oracle, mirrored origin and pixels."""
    from m19_p0a_multi_bob_abk import parse_payload
    if mode not in (0,1) or a == b or a not in COL_OBJECTS or b not in COL_OBJECTS:
        return -1
    shaped = []
    for ident in (a,b):
        bank,x,y = COL_OBJECTS[ident]
        im = parse_payload(m.bank_payload(bank)).image(1)
        orient = flips.get(ident,0)
        if orient not in (0,1,2,3):
            return -1
        hx = im.width-1-im.hotspot_x if orient & 1 else im.hotspot_x
        hy = im.height-1-im.hotspot_y if orient & 2 else im.hotspot_y
        shaped.append((im,x-hx,y-hy,orient))
    (ia,xa,ya,fa),(ib,xb,yb,fb) = shaped
    left = max(0,xa,xb)
    top = max(0,ya,yb)
    right = min(SCREEN_W,xa+ia.width,xb+ib.width)
    bottom = min(SCREEN_H,ya+ia.height,yb+ib.height)
    if right <= left or bottom <= top:
        return 0
    if mode == 0:
        return 1
    for y in range(top,bottom):
        for x in range(left,right):
            ax = x-xa
            ay = y-ya
            bx = x-xb
            by = y-yb
            if fa & 1: ax = ia.width-1-ax
            if fa & 2: ay = ia.height-1-ay
            if fb & 1: bx = ib.width-1-bx
            if fb & 2: by = ib.height-1-by
            if ia.visible(ax,ay) and ib.visible(bx,by):
                return 1
    return 0


def exercise_col_public_mirrored(parts,meta,b7_source):
    """CPU-model the staged public Col GETP against original mirrored AGBO."""
    checks=0
    for layout in ("interpreted","compiled"):
        m,_=attach_b7(layout,parts,meta,b7_source)
        m.frame_labels[COL_GUARD]=meta["col_amos_abi_128_private_source"]["entry"]
        m.frame_labels[FLIP_SET]=meta["flip_128_private_source"]["entries"][FLIP_SET]
        assert invoke_amos_col(m,65,128,0)==-1  # original P0j Chip not primed
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY
        front=m.get(DB+8);image=m.bitmap_bytes(front)
        allocations=m.chip_allocs;frees=m.chip_frees
        checks+=3
        for a,b,mode in (
                (1,65,0),(1,128,0),(65,128,0),
                (1,65,1),(65,128,1),(128,1,1)):
            actual=invoke_amos_col(m,a,b,mode)
            expected=col_expected_unflipped(m,a,b,mode)
            assert actual==expected,(layout,a,b,mode,actual,expected)
            assert m.status()==READY
            checks+=2
        for a,b,mode in ((65,65,0),(0,128,0),(65,129,1),
                         (65,128,-1),(65,128,2)):
            assert invoke_amos_col(m,a,b,mode)==-1
            checks+=1
        assert m.chip_allocs==allocations and m.chip_frees==frees
        assert m.bitmap_bytes(front)==image and m.get(DB+8)==front
        assert m.invoke_guard("swap")==1 and m.status()==0
        checks+=3
        for ident,flip in ((65,1),(128,2),(65,3)):
            assert set_flip(m,FLIP_SET,ident,flip)==1
            for mode in (0,1):
                assert invoke_amos_col(m,65,128,mode)==col_expected_mirrored(
                    m,65,128,mode,{ident:flip})
                checks+=1
            assert set_flip(m,FLIP_SET,ident,0)==1
            for mode in (0,1):
                assert invoke_amos_col(m,65,128,mode)==col_expected_unflipped(
                    m,65,128,mode)
                checks+=1
            checks+=2
        assert m.chip_allocs==allocations and m.chip_frees==frees
        checks+=1
    print("G5_015_RAM_PUBLIC_COL_MIRRORED_128_MC68020_CPU_PASS",checks,
          dict(layouts=2,source_p0f_p0j_p2a=True,
               compact_reuses_original_flip_origin=True,
               bobs=(1,65,128),collision_modes=(0,1),
               original_hotspots=True,real_mask_oracle=True,
               flip_123="MIRRORED ORIGINAL AGBO SOURCE",
               reads_in_READY=True,zero_chip_mutation=True,
               amos_getp_a3_pop=8,installable=False,
               gates="MODELED CPU, NOT B/C/D/REAL DMA"),flush=True)
    return checks

def check(vasm: Path, reference: Path) -> int:
    parent, source = build_p4b(vasm, reference, return_image=True)
    before, base = stage_p5aj(parent, source)
    assert sha256(before).hexdigest() == PARENT_SHA256
    image, meta = stage(parent, source)
    assert image != before and sha256(image).hexdigest() == meta["sha256"]
    assert meta["installable"] is False
    assert meta["bob_limit"] == LIMIT == 128 and meta["owner_allocation_bytes"] == TABLE_BYTES
    old_tk, old_parts, _ = unpack_ap20(before)
    tokens, parts, _ = unpack_ap20(image)
    assert len(old_parts) == PARENT_SECTIONS and len(parts) == PARENT_SECTIONS + 2 + (len(GETTER_STUBS)+len(EDIT_STUBS)+1+len(AGBO_STUBS)+1+1+1+1+1+1)*2
    assert parts[OPEN_GETP] == GETP and parts[OPEN_STUB][:2] == RBSR
    original_native=undo_p5x_priority_swap(
        undo_p5x_b7_deltas(
            undo_p5tb_scope_guard(parts[NATIVE_GROUP],
                meta["p5tb_chip_scope_end_guard_source"]),
            meta["p5x_b7_delta_source_patch"]),
        meta["p5x_priority_swap_source_patch"])
    assert original_native.startswith(old_parts[OLD_NATIVE_GROUP])
    assert meta["getters_source"]["limit"] == 128
    assert len(parts[NATIVE_GROUP]) - len(old_parts[OLD_NATIVE_GROUP]) == (meta["getters_source"]["added_bytes"]+meta["image_edit_source"]["added_bytes"]+meta["bank_free_source"]["added_bytes"]+meta["agbo_guard_source"]["added_bytes"]+meta["blit_source"]["added_bytes"]+meta["priority_private_source"]["added_bytes"]+meta["priority_private_paint"]["added_bytes"]+meta["priority_private_update"]["added_bytes"]+meta["priority_private_swap"]["added_bytes"]+meta["priority_private_mode"]["added_bytes"]+meta["priority_private_dispatch"]["added_bytes"]+meta["auto_mode_private_source"]["added_bytes"]+meta["limit_bob_private_source"]["added_bytes"]+meta["limit_intersection_private_source"]["added_bytes"]+meta["limit_context_private_source"]["added_bytes"]+meta["planes_128_private_source"]["added_bytes"]+meta["col_pair_128_private_source"]["added_bytes"]+meta["flip_128_private_source"]["added_bytes"]+meta["flip_draw_read_private_source"]["added_bytes"]+meta["flip_hotspot_128_private_source"]["added_bytes"]+meta["flip_pixels_128_private_source"]["added_bytes"]+meta["flip_p0j_chip_private_source"]["added_bytes"]+meta["flip_chip_retire_private_source"]["added_bytes"]+meta["flip_source_readonly_private_source"]["added_bytes"]+meta["flip_source_origin_private_source"]["added_bytes"]+meta["col_source_origin_private_source"]["added_bytes"]+meta["flip_source_to_chip_private_source"]["added_bytes"]+meta["col_wide_mask_128_private_source"]["added_bytes"]+meta["col_pair_wide_128_private_source"]["added_bytes"]+meta["col_pair_chip_128_private_source"]["added_bytes"]+meta["col_pair_geometry_128_private_source"]["added_bytes"]+meta["col_flip_projection_private_source"]["added_bytes"]+meta["col_flip_kernel_private_source"]["added_bytes"]+meta["col_flip_atomic_private_source"]["added_bytes"]+meta["col_amos_abi_128_private_source"]["added_bytes"]+meta["flip_b7_guard_source"]["added_bytes"]+meta["flip_b7_serial_private_source"]["added_bytes"]+
            meta["p5tb_chip_scope_end_guard_source"]["added_bytes"])
    assert meta["priority_private_source"]["buffer_bytes"] == PRIORITY_BUFFER_BYTES
    assert meta["priority_private_source"]["capacity"] == 128
    assert meta["priority_private_source"]["public"].startswith("PENDING")
    assert meta["priority_private_paint"]["stack_bytes"] == PRIORITY_PAINT_STACK
    assert meta["priority_private_paint"]["capacity"] == 128
    assert meta["priority_private_paint"]["original_B7"] is True
    assert meta["priority_private_paint"]["public"].startswith("PENDING")
    assert meta["priority_private_update"]["capacity"] == 128
    assert meta["priority_private_update"]["physical_pages"] == 2
    assert meta["priority_private_update"]["implicit_swap"] is False
    assert meta["priority_private_update"]["public"].startswith("PENDING")
    assert meta["priority_private_swap"]["capacity"] == 128
    assert meta["priority_private_swap"]["original_B7"] is True
    assert meta["auto_mode_private_source"]["capacity"] == 128
    assert meta["auto_mode_private_source"]["no_public_token"] is True
    assert meta["auto_mode_private_source"]["no_end_hook"] is True
    assert meta["auto_mode_private_source"]["included_in_candidate"] is False
    assert meta["auto_mode_private_source"]["omitted_bytes"]==250
    assert meta["auto_mode_private_source"]["added_bytes"]==0
    swap_link=meta["p5x_priority_swap_source_patch"]
    assert swap_link["patch_bytes"]==12
    b7_link=meta["p5x_b7_delta_source_patch"]
    assert b7_link["patch_bytes"]==48 and b7_link["patch_count"]==8
    assert b7_link["b7_uniform_delta"]==34422
    assert b7_link["source_p4b_args"]==meta["source_p5s_args"]
    assert b7_link["source_p5tb_end_unchanged"] is True
    assert b7_link["open_end_same_owner"] is True
    chip_guard=meta["p5tb_chip_scope_end_guard_source"]
    assert chip_guard["patch_bytes"]==8
    assert chip_guard["p5tb_guard_zero_payload_longs"]==25
    assert chip_guard["end_refuses_with_live_chip"] is True
    assert chip_guard["close_refuses_with_live_chip"] is True
    assert chip_guard["no_chip_mutation_or_free"] is False
    assert chip_guard["recovery_uses_original_p2b_retire"] is True
    assert chip_guard["recovery_waitblit_before_freemem"] is True
    assert chip_guard["recovery_disarm_owner_before_dma_wait"] is True
    assert chip_guard["recovery_keeps_chip_on_failure"] is True
    assert chip_guard["retire_entry"] == meta["flip_chip_retire_private_source"]["entry"]
    assert chip_guard["installable"] is False
    assert swap_link["exact_b7_end_pair_unchanged"] is True
    assert swap_link["fail_closed_carry"] is True
    assert swap_link["priority_swap_target"]==meta["priority_private_dispatch"]["entries"][
        __import__("m19_g5_015_priority_mode_dispatch_128_emit").EXPLICIT_SWAP]
    assert len(swap_link["windows"])==2 and all(
        len(bytes.fromhex(oldhex))==len(bytes.fromhex(newhex))==6
        for _at,oldhex,newhex in swap_link["windows"])
    assert meta["priority_private_swap"]["public"].startswith("PENDING")
    assert meta["priority_private_mode"]["capacity"] == 128
    assert meta["priority_private_mode"]["mode_count"] == 4
    assert meta["priority_private_mode"]["public"].startswith("PENDING")
    assert meta["priority_private_dispatch"]["slots"] == 128
    assert meta["priority_private_dispatch"]["public"].startswith("PENDING")
    assert meta["priority_private_dispatch"]["installable"] is False
    assert meta["limit_bob_private_source"]["max_id"] == 128
    assert meta["limit_bob_private_source"]["screen_slots"] == 129
    assert meta["limit_bob_private_source"]["public"].startswith("PENDING")
    assert meta["limit_intersection_private_source"]["max_id"] == 128
    assert meta["limit_intersection_private_source"]["global_and_local"] is True
    assert meta["limit_intersection_private_source"]["added_bytes"] == 0
    assert meta["limit_intersection_private_source"]["omitted_bytes"] == 604
    assert meta["limit_intersection_private_source"]["included_in_candidate"] is False
    assert meta["limit_intersection_private_source"]["public"].startswith("PENDING")
    assert meta["planes_128_private_source"]["slots"] == 128
    assert meta["planes_128_private_source"]["table_bytes"] == 512
    assert meta["planes_128_private_source"]["public"].startswith("PENDING")
    assert meta["col_pair_128_private_source"]["slots"] == 128
    assert meta["col_pair_128_private_source"]["pair_bytes"] == 48
    assert meta["col_pair_128_private_source"]["public"].startswith("PENDING")
    assert meta["flip_b7_serial_private_source"]["capacity"] == 128
    assert meta["flip_b7_serial_private_source"]["engine_buffers"] == (116,116)
    assert meta["priority_private_paint"]["private_flip_hook"] is True
    assert meta["priority_private_paint"]["flip_hook_site"] is not None
    assert meta["flip_priority_link"]["priority_loop"] is True
    assert meta["flip_priority_link"]["source_glue_target"] == meta["flip_b7_serial_private_source"]["entry"]
    assert meta["flip_b7_serial_private_source"]["installable"] is False
    assert meta["flip_draw_read_private_source"]["capacity"] == 128
    assert meta["flip_draw_read_private_source"]["ready"] == "REFUSE"
    assert meta["flip_draw_read_private_source"]["installable"] is False
    assert meta["flip_128_private_source"]["slots"] == 128
    assert meta["flip_128_private_source"]["orientation"].startswith("0 normal")
    assert meta["flip_128_private_source"]["public"].startswith("PENDING")
    assert meta["flip_source_to_chip_private_source"]["capacity"] == 128
    assert meta["flip_source_to_chip_private_source"]["origin_bytes"] == 80
    assert meta["flip_source_to_chip_private_source"]["output_bytes"] == 116
    assert meta["flip_source_to_chip_private_source"]["no_second_bob"] is True
    assert meta["flip_source_to_chip_private_source"]["output_atomic_on_failure"] is True
    assert meta["flip_source_to_chip_private_source"]["installable"] is False
    assert meta["flip_hotspot_128_private_source"]["slots"] == 128
    assert meta["flip_hotspot_128_private_source"]["no_chip_or_dma"] is True
    assert meta["flip_hotspot_128_private_source"]["included_in_candidate"] is False
    assert meta["flip_hotspot_128_private_source"]["omitted_bytes"] == 512
    assert meta["flip_hotspot_128_private_source"]["added_bytes"] == 0
    assert meta["flip_hotspot_128_private_source"]["public"].startswith("PENDING")
    # Retired source kernels are audited as source but NOT linked.
    assert meta["col_wide_mask_128_private_source"]["included_in_candidate"] is False
    assert meta["col_wide_mask_128_private_source"]["added_bytes"] == 0
    assert meta["col_pair_wide_128_private_source"]["included_in_candidate"] is False
    assert meta["col_pair_wide_128_private_source"]["omitted_bytes"] == 202
    assert meta["col_pair_chip_128_private_source"]["output_bytes"] == 120
    assert meta["col_pair_chip_128_private_source"]["original_p0j"] is True
    assert meta["col_pair_chip_128_private_source"]["added_bytes"] == 0
    assert meta["col_pair_chip_128_private_source"]["included_in_candidate"] is False
    assert meta["col_flip_projection_private_source"]["added_bytes"] == 0
    assert meta["col_flip_projection_private_source"]["included_in_candidate"] is False
    assert meta["col_pair_geometry_128_private_source"]["signed_long_hotspots"] is True
    assert meta["col_pair_geometry_128_private_source"]["limit_slots"] == 129
    assert meta["col_flip_projection_private_source"]["bytes"] == 24
    assert meta["col_flip_kernel_private_source"]["original_mask_addressing"] is True
    atomic = meta["col_flip_atomic_private_source"]
    assert atomic["capacity"] == 128 and atomic["atomic_single_native_entry"] is True
    assert atomic["source_chip_rechecked"] and atomic["flip_modes_rechecked"]
    assert atomic["limit_three_slots_rechecked"]
    assert atomic["original_bank_stamps_rechecked"] is True
    assert atomic["checked_origin_calls"] == 4
    assert atomic["checked_origin_bytes"] == 80
    assert atomic["installable"] is False
    assert meta["limit_context_private_source"]["owner_epoch"] is True
    assert meta["limit_context_private_source"]["actual_screen_geometry"] is True
    from m19_g5_015_bob_col_pair_geometry_128_emit import source_verified_variant as col_geom
    from m19_g5_015_col_flip_bit_kernel_128_emit import emit as col_mask
    geo = col_geom(long_hotspots=True)
    mask,_,_ = col_mask()
    at = len(DISPATCH_V2) + meta["col_pair_geometry_128_private_source"]["entry"]
    assert parts[NATIVE_GROUP][at:at+len(geo)] == geo
    at = len(DISPATCH_V2) + meta["col_flip_kernel_private_source"]["entry"]
    assert parts[NATIVE_GROUP][at:at+len(mask)] == mask
    assert meta["image_edit_source"]["source_p5li_offset"] > 0
    assert parts[NATIVE_GROUP].startswith(DISPATCH_V2)
    hook=meta["flip_priority_link"]
    hook_at=len(DISPATCH_V2)+hook["source_patch_site"]
    assert parts[NATIVE_GROUP][hook_at:hook_at+4]==bytes.fromhex("4ebb0170")
    assert unpack_from(">i",parts[NATIVE_GROUP],hook_at+4)[0]==hook["ap20_delta"]
    assert hook_at+2+hook["ap20_delta"]==len(DISPATCH_V2)+hook["source_glue_target"]
    assert sha256(parts[NATIVE_GROUP][hook_at:hook_at+8]).hexdigest()==hook["actual_8B_sha256"]
    assert sha256(parts[NATIVE_GROUP]).hexdigest() == meta["native_sha256"]
    assert meta["original_native_sha256"] == sha256(old_parts[OLD_NATIVE_GROUP]).hexdigest()
    b7_source=dict(source["bob_geometry_source"]["symbols"])
    b7_source["p5i_b7_callback_entry"]=meta["limit_b7_scope_source"]["callback_offset"]
    # Run the new source P5x/P5tb integration FIRST after cheap AP20
    # provenance: diagnose native Open/End/AutoSwap without waiting for
    # unrelated lengthy Flip and Col pixel regressions on each retry.
    autoswap_checks=exercise_p5x_priority_autoswap(parts,meta,b7_source)
    limit_scoped_b7,scope=emit_b7_scope(old_parts[249],b7_source)
    expected_b7,flip_b7=emit_flip_b7_scope(
        limit_scoped_b7,b7_source,limit_scope_meta=scope)
    assert parts[145]==old_parts[145] and parts[249]==expected_b7
    assert scope==meta["limit_b7_scope_source"]
    assert flip_b7==meta["flip_b7_scope_source"]
    assert meta["priority_private_paint"]["source_limit_scope"] is True
    assert meta["priority_private_paint"]["source_planes_scope"] is True
    assert meta["limit_b7_scope_source"]["real_rastport_mask"] is True
    assert meta["priority_private_paint"]["scope_cleared_after_paint"] is True
    assert unpack_from(">HH", parts[12], 2) == (145, 62656)
    old_priv = unpack_from(">HH", old_parts[P5AH_PRIVATE_STUB], 2)
    new_priv = unpack_from(">HH", parts[P5AH_PRIVATE_STUB], 2)
    new_open = unpack_from(">HH", parts[OPEN_STUB], 2)
    assert old_priv[0] == OLD_NATIVE_GROUP
    assert (new_priv, new_open) == ((NATIVE_GROUP,old_priv[1]),)*2
    assert (FREE_GETP,FREE_STUB,BLIT_GETP,BLIT_STUB,PLANES_GETP,PLANES_STUB,LIMIT_GETP,LIMIT_STUB,PRIORITY_GETP,PRIORITY_STUB,FLIP_GETP,FLIP_STUB,COL_GETP,COL_STUB,NATIVE_GROUP)==(329,330,337,338,339,340,341,342,343,344,345,346,347,348,349)
    assert tuple(AGBO_GETP)==(331,333,335)
    assert tuple(AGBO_STUBS)==(332,334,336)
    assert parts[FREE_GETP] == GETP and meta["bank_free_getp"]==FREE_GETP
    assert unpack_from(">HH",parts[FREE_STUB],2) == (
        NATIVE_GROUP,meta["bank_free_source"]["entry"])
    assert meta["bank_free_stub"]==FREE_STUB and meta["bank_free_source"]["limit"]==128
    assert tuple(GETTER_GETP)==(319,321,323)
    assert tuple(GETTER_STUBS) == (320,322,324)
    assert tuple(EDIT_GETP) == (325,327) and tuple(EDIT_STUBS) == (326,328)
    assert NATIVE_GROUP == COL_STUB + 1 == 349
    for (name, entry, _), marker, index in zip(GETTER_FIELDS, GETTER_GETP, GETTER_STUBS):
        assert parts[marker] == GETP and meta["getter_getp"][name] == marker
        assert meta["getter_stubs"][name] == index
        assert unpack_from(">HH",parts[index],2) == (
            NATIVE_GROUP,meta["getters_source"]["entries"][name])
    for (name, entry, signature), marker, index in zip(EDIT_API, EDIT_GETP, EDIT_STUBS):
        assert parts[marker] == GETP and meta["image_edit_getp"][name] == marker
        assert meta["image_edit_stubs"][name] == index
        assert meta["image_edit_source"]["signatures"][name] == signature
        assert unpack_from(">HH",parts[index],2) == (
            NATIVE_GROUP,meta["image_edit_source"]["entries"][name])
    for (name,_label,signature,_b7,_n),marker,index in zip(
            AGBO_API,AGBO_GETP,AGBO_STUBS):
        assert parts[marker] == GETP and meta["agbo_guard_getp"][name]==marker
        assert meta["agbo_guard_stubs"][name]==index
        assert meta["agbo_guard_source"]["signatures"][name]==signature
        assert unpack_from(">HH",parts[index],2) == (
            NATIVE_GROUP,meta["agbo_guard_source"]["entries"][name])
    assert parts[BLIT_GETP] == GETP and meta["blit_getp"] == BLIT_GETP
    assert meta["blit_stub"] == BLIT_STUB
    assert meta["blit_source"]["signatures"] == {BLIT_NAME: BLIT_SIGNATURE}
    assert unpack_from(">HH",parts[BLIT_STUB],2) == (
        NATIVE_GROUP, meta["blit_source"]["entries"][BLIT_NAME])
    assert (PLANES_GETP,PLANES_STUB)==(meta["planes_public_getp"],meta["planes_public_stub"])
    assert parts[PLANES_GETP]==GETP
    assert unpack_from(">HH",parts[PLANES_STUB],2)==(
        NATIVE_GROUP,meta["planes_128_private_source"]["entries"][PLANES_SET])
    assert (LIMIT_GETP,LIMIT_STUB)==(meta["limit_public_getp"],meta["limit_public_stub"])
    assert parts[LIMIT_GETP]==GETP
    assert unpack_from(">HH",parts[LIMIT_STUB],2)==(
        NATIVE_GROUP,meta["limit_bob_private_source"]["entry"])
    assert (PRIORITY_GETP,PRIORITY_STUB)==(
        meta["priority_public_getp"],meta["priority_public_stub"])
    assert parts[PRIORITY_GETP]==GETP
    assert unpack_from(">HH",parts[PRIORITY_STUB],2)==(
        NATIVE_GROUP,meta["priority_private_mode"]["entries"][PRIORITY_SET])
    assert (FLIP_GETP,FLIP_STUB)==(meta["flip_public_getp"],meta["flip_public_stub"])
    assert parts[FLIP_GETP]==GETP
    assert unpack_from(">HH",parts[FLIP_STUB],2)==(
        NATIVE_GROUP,meta["flip_128_private_source"]["entries"][FLIP_SET])
    assert (COL_GETP,COL_STUB)==(meta["col_public_getp"],meta["col_public_stub"])
    assert parts[COL_GETP]==GETP
    assert unpack_from(">HH",parts[COL_STUB],2)==(
        NATIVE_GROUP,meta["col_amos_abi_128_private_source"]["entry"])
    at = len(DISPATCH_V2) + old_priv[1]
    assert parts[NATIVE_GROUP][at:at+len(OPEN_PROLOGUE)] == OPEN_PROLOGUE
    assert old_parts[OLD_NATIVE_GROUP][-6:] == bytes.fromhex("fe11f70d00f9")

    old_open = [row for row in walk_tokens(old_tk)
                if row["name"] == "aga screen open"]
    now_open = [row for row in walk_tokens(tokens)
                if row["name"] == "aga screen open"]
    assert len(old_open) == len(now_open) == 1
    assert (old_open[0]["function"], now_open[0]["function"],
            now_open[0]["signature"]) == (12, OPEN_STUB, "00,0,0,0")
    assert old_open[0]["instruction"] == now_open[0]["instruction"] == 1
    assert [(r["name"], r["signature"]) for r in inspect(parse(before))["tokens"]] == [
        (r["name"], r["signature"]) for r in inspect(parse(image))["tokens"]]
    for (name, _, _), index in zip(GETTER_FIELDS, GETTER_STUBS):
        orig = [r for r in walk_tokens(old_tk) if r["name"] == name]
        now = [r for r in walk_tokens(tokens) if r["name"] == name]
        assert len(orig) == len(now) == 1
        assert now[0]["function"] == index and now[0]["instruction"] == 1
        assert now[0]["signature"] == orig[0]["signature"] == "00"
    for (name, _, signature), index in zip(EDIT_API, EDIT_STUBS):
        orig = [r for r in walk_tokens(old_tk) if r["name"] == name]
        now = [r for r in walk_tokens(tokens) if r["name"] == name]
        assert len(orig) == len(now) == 1
        assert now[0]["function"] == index and now[0]["instruction"] == 1
        assert now[0]["signature"] == orig[0]["signature"] == signature
    original_free=[r for r in walk_tokens(old_tk) if r["name"]=="aga bob bank free"]
    staged_free=[r for r in walk_tokens(tokens) if r["name"]=="aga bob bank free"]
    assert len(original_free)==len(staged_free)==1
    assert staged_free[0]["instruction"]==FREE_STUB
    assert staged_free[0]["function"]==original_free[0]["function"]==1
    assert staged_free[0]["signature"]==original_free[0]["signature"]=="I0"
    for (name,_label,signature,_b7,_n),index in zip(AGBO_API,AGBO_STUBS):
        orig=[r for r in walk_tokens(old_tk) if r["name"]==name]
        now=[r for r in walk_tokens(tokens) if r["name"]==name]
        assert len(orig)==len(now)==1
        assert now[0]["instruction"]==index and now[0]["function"]==1
        assert now[0]["signature"]==orig[0]["signature"]==signature
    blit_old=[r for r in walk_tokens(old_tk) if r["name"]==BLIT_NAME]
    blit_new=[r for r in walk_tokens(tokens) if r["name"]==BLIT_NAME]
    assert len(blit_old)==len(blit_new)==1
    assert blit_new[0]["function"]==BLIT_STUB
    assert blit_old[0]["signature"]==blit_new[0]["signature"]==BLIT_SIGNATURE
    assert blit_new[0]["instruction"]==1
    old_planes=[r for r in walk_tokens(old_tk) if r["name"]=="aga bob planes"]
    now_planes=[r for r in walk_tokens(tokens) if r["name"]=="aga bob planes"]
    assert len(old_planes)==len(now_planes)==1
    assert now_planes[0]["function"]==PLANES_STUB
    assert old_planes[0]["signature"]==now_planes[0]["signature"]=="00,0"
    assert old_planes[0]["instruction"]==now_planes[0]["instruction"]==1
    old_limit=[r for r in walk_tokens(old_tk) if r["name"]=="aga limit bob"]
    now_limit=[r for r in walk_tokens(tokens) if r["name"]=="aga limit bob"]
    assert len(old_limit)==len(now_limit)==1
    assert now_limit[0]["function"]==LIMIT_STUB
    assert old_limit[0]["signature"]==now_limit[0]["signature"]=="00,0,0,0,0"
    assert old_limit[0]["instruction"]==now_limit[0]["instruction"]==1
    old_flip=[r for r in walk_tokens(old_tk) if r["name"]=="aga bob flip"]
    new_flip=[r for r in walk_tokens(tokens) if r["name"]=="aga bob flip"]
    assert len(old_flip)==len(new_flip)==1
    assert old_flip[0]["signature"]==new_flip[0]["signature"]=="00,0"
    assert old_flip[0]["instruction"]==new_flip[0]["instruction"]==1
    assert new_flip[0]["function"]==FLIP_STUB
    old_col=[r for r in walk_tokens(old_tk) if r["name"]=="aga bob col"]
    new_col=[r for r in walk_tokens(tokens) if r["name"]=="aga bob col"]
    assert len(old_col)==len(new_col)==1
    assert old_col[0]["signature"]==new_col[0]["signature"]=="00,0,0"
    assert old_col[0]["instruction"]==new_col[0]["instruction"]==1
    assert new_col[0]["function"]==COL_STUB
    old_priority=[r for r in walk_tokens(old_tk) if r["name"]=="aga bob priority"]
    now_priority=[r for r in walk_tokens(tokens) if r["name"]=="aga bob priority"]
    assert len(old_priority)==len(now_priority)==1
    assert now_priority[0]["function"]==PRIORITY_STUB
    assert old_priority[0]["signature"]==now_priority[0]["signature"]=="00"
    # Public P5x AutoUpdate and Swap were already source-routed to the
    # one group; patch exactly their authenticated mode1 painter target.
    for name,sig,target in (
            ("aga bob auto update","00",swap_link["p5x_mode_entry"]),
            ("aga swap","0",swap_link["p5x_swap_entry"])):
        old_rows=[r for r in walk_tokens(old_tk) if r["name"]==name]
        new_rows=[r for r in walk_tokens(tokens) if r["name"]==name]
        assert len(old_rows)==len(new_rows)==1
        a,b=old_rows[0],new_rows[0]
        assert a["signature"]==b["signature"]==sig
        assert a["function"]==b["function"] and a["instruction"]==b["instruction"]==1
        assert unpack_from(">HH",parts[b["function"]],2)==(NATIVE_GROUP,target)
    assert old_priority[0]["instruction"]==now_priority[0]["instruction"]==1
    assert meta["col_amos_abi_128_private_source"]["capacity"] == 128
    assert meta["col_amos_abi_128_private_source"]["args_bytes"] == 8
    assert (meta["col_amos_abi_128_private_source"]["source_entry"] ==
            meta["col_flip_atomic_private_source"]["entry"])
    assert meta["flip_source_readonly_private_source"]["capacity"] == 128
    assert meta["flip_source_readonly_private_source"]["ready_read_only"] is True
    assert meta["flip_source_readonly_private_source"]["dirty_read_only"] is True
    assert meta["flip_source_origin_private_source"]["capacity"] == 128
    assert meta["col_source_origin_private_source"]["output_bytes"] == 80
    assert meta["col_source_origin_private_source"]["added_bytes"] == meta["flip_source_origin_private_source"]["added_bytes"]
    assert meta["col_source_origin_private_source"]["entry"] != meta["flip_source_origin_private_source"]["entry"]
    assert meta["flip_source_origin_private_source"]["output_bytes"] == 80
    assert meta["flip_source_origin_private_source"]["no_second_bob"] is True
    assert meta["flip_source_origin_private_source"]["no_caller_geometry"] is True
    assert meta["flip_source_origin_private_source"]["installable"] is False
    assert meta["flip_chip_retire_private_source"]["capacity"] == 128
    assert meta["flip_chip_retire_private_source"]["descriptor_bytes"] == 36
    assert meta["flip_chip_retire_private_source"]["no_second_cache"] is True
    assert meta["flip_chip_retire_private_source"]["installable"] is False
    assert meta["flip_p0j_chip_private_source"]["capacity"] == 128
    assert meta["flip_p0j_chip_private_source"]["descriptor_bytes"] == 36
    assert meta["flip_p0j_chip_private_source"]["rollback_on_recheck"] is True
    assert meta["flip_p0j_chip_private_source"]["installable"] is False
    assert meta["flip_b7_guard_source"]["capacity"] == 128
    assert meta["flip_b7_guard_source"]["no_extra_cache"] is True
    assert meta["flip_b7_guard_source"]["mode123"].startswith("refuse before B7")
    assert meta["signatures"] == 119

    refs = set(base["rebased_owner_refs"]) | {OLD_NATIVE_GROUP-1}
    assert sorted(refs) == meta["rebased_owner_refs"] and len(refs) == 10
    painter_by_index={}
    for name,target in (("aga bob draw",PRIORITY_DRAW),
                        ("aga bob update",PRIORITY_UPDATE)):
        route=meta["public_painter_routes"][name]
        old_row=[r for r in walk_tokens(old_tk) if r["name"]==name]
        current_row=[r for r in walk_tokens(tokens) if r["name"]==name]
        assert len(old_row)==len(current_row)==1
        assert old_row[0]["function"]==current_row[0]["function"]==route["index"]
        assert current_row[0]["signature"]=="0" and current_row[0]["instruction"]==1
        assert route["new_offset"]==meta["priority_private_dispatch"]["entries"][target]
        assert route["source_entry"]==target
        assert route["index"] in refs
        painter_by_index[route["index"]]=route["new_offset"]
    assert len(painter_by_index)==2
    for i, old in enumerate(old_parts):
        if i in refs:
            og, oo = unpack_from(">HH", old, 2)
            ng, no = unpack_from(">HH", parts[i], 2)
            assert (og,ng,oo,no) == (
                OLD_NATIVE_GROUP,NATIVE_GROUP,oo,painter_by_index.get(i,oo))
            assert parts[i][6:] == old[6:]
        elif i == OLD_NATIVE_GROUP:
            assert original_native.startswith(old)
        elif i==249:
            assert parts[i]==expected_b7
        else:
            assert parts[i] == old
    old_pc = pc16_displacements(old_parts)
    new_pc = pc16_displacements(parts)
    assert all(new_pc[i] == dist + (192 if i in refs else 0)
               for i, dist in old_pc.items())
    assert new_pc[OPEN_STUB] == 186
    assert [new_pc[i] for i in GETTER_STUBS] == [174,162,150]
    assert [new_pc[i] for i in EDIT_STUBS] == [138,126]
    assert new_pc[FREE_STUB] == 114
    assert [new_pc[i] for i in AGBO_STUBS] == [102,90,78] and new_pc[BLIT_STUB]==66
    assert new_pc[PLANES_STUB]==54 and new_pc[LIMIT_STUB]==42
    assert new_pc[PRIORITY_STUB]==30 and new_pc[FLIP_STUB]==18 and new_pc[COL_STUB]==6
    assert max(map(abs,new_pc.values())) == meta["signed_pc16_max"] < 32766

    closure = inspect_closure(before, image,
                              native_group=NATIVE_GROUP, open_stub=OPEN_STUB,
                              planes_stub=PLANES_STUB,limit_stub=LIMIT_STUB,
                               priority_stub=PRIORITY_STUB,flip_stub=FLIP_STUB,col_stub=COL_STUB,
                               painter_routes={name:(r["index"],r["new_offset"])
                                               for name,r in meta["public_painter_routes"].items()},
                               b7_source=b7_source)
    assert closure == meta["closure"]
    assert closure["public_sorted_draw_update"] is True
    assert len(BOB_COMMANDS) == 22 and len(SCREEN_COMMANDS) == 3
    assert len(STAGED_ROUTE_NAMES) == 24 and len(COMPATIBLE_NAMES) == 1 and len(PENDING_NAMES) == 0
    assert closure["staged_count"] == 24 and closure["compatible_count"] == 1 and closure["pending_count"] == 0
    assert closure["source_64_family_count"] == 10
    assert closure["compatible"]["aga bob bank"]["b7_native_group"] == 249
    assert parts[249]==expected_b7
    assert closure["installable"] is False and not closure["compiler_gate_c"]
    dispatches = 0
    for name in STAGED_ROUTE_NAMES:
        route = closure["staged"][name]
        stub = route["new_index"]
        group, offset = unpack_from(">HH", parts[stub], 2)
        assert group == NATIVE_GROUP
        dispatches += dispatch_models(parts, group, offset, stub)
    assert dispatches == 48

    limit_checks=exercise_limit_b7(parts,meta,b7_source)
    planes_checks=exercise_planes_b7(parts,meta,b7_source)
    flip_p0d_checks=exercise_flip_p0d(parts,meta,b7_source)
    flip_inframe_checks=exercise_flip_inframe(parts,meta,b7_source)
    flip_serial_checks=exercise_flip_serial(parts,meta,b7_source)
    flip_auto_checks=exercise_flip_auto(parts,meta,b7_source)
    flip_mixed_checks=exercise_flip_mixed(parts,meta,b7_source)
    flip_guard_checks=exercise_flip_guard_b7(parts,meta,b7_source)
    flip_public_checks=exercise_flip_public_sorted_b7(parts,meta,b7_source)
    col_public_checks=exercise_col_public_mirrored(parts,meta,b7_source)
    priority_checks=exercise_priority_source_b7(parts,meta,b7_source)
    # Superseded private 250B AutoUpdate is not in this candidate.
    # Its historical 70-CHECK test belongs to the source audit, not a
    # fictitious RAM entry. Actual P5x public Auto0/1 is tested below.
    auto_mode_checks=0
    checks = len(old_parts) + len(old_pc) + len(BOB_COMMANDS) + 99 + dispatches
    print("G5_015_SINGLE_128_BOB_PUBLIC_CLOSURE_MC68020_AP20_PASS", checks,
          dict(sha256=meta["sha256"], bytes=meta["bytes"],
               sections=meta["sections"], capacity=128, native_group=NATIVE_GROUP,
               all_public_commands=len(BOB_COMMANDS)+len(SCREEN_COMMANDS),
               staged_count=closure["staged_count"],
               compatible_unchanged=closure["compatible_count"],
               still_unrouted=closure["pending_count"],
               historical_64_source_files=closure["source_64_family_count"],
               dispatch_models=dispatches,limit_linked_cpu_checks=limit_checks,
               planes_linked_cpu_checks=planes_checks,
               flip_p0d_safe_cpu_checks=flip_p0d_checks,
               flip_inframe_cpu_checks=flip_inframe_checks,
               flip_serial_one_native_cpu_checks=flip_serial_checks,
               flip_priority_auto_cpu_checks=flip_auto_checks,
               flip_priority_mixed_cpu_checks=flip_mixed_checks,
                priority_linked_cpu_checks=priority_checks,
                private_auto_mode_cpu_checks=auto_mode_checks,
                private_auto_mode_source_audited_not_linked=True,
                source_p5x_auto_swap_cpu_checks=autoswap_checks,
                flip_b7_guard_linked_cpu_checks=flip_guard_checks,
                flip_public_painter_cpu_checks=flip_public_checks,
                col_public_mirrored_cpu_checks=col_public_checks,
                public_sorted_draw_update=True,
               source_open_untouched=True, signatures=119,
               installable=False, gates="TARGETED AP20/MC68020, NOT TRUE B/C/D/DMA"),
          flush=True)
    return checks


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--reference-alpha14", type=Path, required=True)
    args = parser.parse_args()
    check(args.vasm, args.reference_alpha14)
