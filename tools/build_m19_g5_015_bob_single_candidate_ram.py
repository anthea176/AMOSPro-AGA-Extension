#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Single 0.15 128-Bob integration builder, RAM ONLY and fail closed.

Keep ONE evolving candidate on top of the exact source-built G5-P5aj
parent. Reuse its native P5ah Open/End transaction and P5d/P5k/B8 owner;
never rebuild another object table or increase the agreed 128 limit.

Integrated source stage: PUBLIC Open to P5ah, X/Y/I getters via P5d/P0f,
Del/Ins Bob via the source-verified 128 P5li B7 WaitBlit/AGBO
transaction, Bank Free via P5d 128 + original B7 per-bank cache release,
and Get/Make/No Mask via P5lc/B8 guard + unchanged B7 image commands.
Original AGA Open remains available to P5af.
This is intentionally NOT a complete release: unqualified routes remain
fail-closed in the common closure inventory. No .Lib/ASC/ABK is written.

The non-executed P5ah Rjsr marker remains unqualified by true AMOS
Runtime/Compiler. This builder tests source/AP20, not the OS lifecycle.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import GETP, RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5aj_update_128_route_in_memory import stage as stage_p5aj
from m19_g5_p5ah_rjsr_witness_b7_getter_emit import RJSR, ENTRY as P5AH_ENTRY
from m19_g5_015_bob_public_closure import inspect_closure, LIMIT, TABLE_BYTES
from m19_g5_015_bob_getters_128_emit import (
    emit as emit_getters, FIELDS as GETTER_FIELDS,
)
from m19_g5_015_bob_image_edit_128_emit import (
    emit as emit_image_edit, API as EDIT_API,
)
from m19_g5_015_bob_bank_free_128_emit import (
    emit as emit_bank_free, ENTRY as FREE_ENTRY,
)
from m19_g5_015_bob_agbo_b8_128_emit import (
    emit as emit_agbo_guard, API as AGBO_API,
)
from m19_g5_015_bob_blit_128_emit import (
    emit as emit_blit, NAME as BLIT_NAME, SIGNATURE as BLIT_SIGNATURE,
)
from m19_g5_015_priority_plan_128_emit import (
    emit as emit_priority_plan, BUFFER_BYTES as PRIORITY_BUFFER_BYTES,
)
from m19_g5_015_priority_paint_128_emit import (
    emit as emit_priority_paint, LOCAL as PRIORITY_PAINT_STACK,
)
from m19_g5_015_priority_update_back_128_emit import (
    emit as emit_priority_update,
)
from m19_g5_015_priority_update_swap_128_emit import (
    emit as emit_priority_swap,
)
from m19_g5_015_priority_mode_128_emit import (
    emit as emit_priority_mode, SET as PRIORITY_SET,
)
from m19_g5_015_priority_mode_dispatch_128_emit import (
    emit as emit_priority_dispatch, DRAW as PRIORITY_DRAW,
    UPDATE as PRIORITY_UPDATE, EXPLICIT_SWAP as PRIORITY_EXPLICIT_SWAP,
)
from m19_g5_015_p5x_priority_swap_link import link as link_source_p5x_swap
from m19_g5_015_p5x_b7_delta_link import link as link_source_p5x_b7_deltas
from m19_g5_015_p5tb_chip_scope_end_guard_link import (
    link as link_source_p5tb_chip_guard,
)
from m19_g5_p5x_auto_update_swap_128_emit import (
    emit as emit_source_p5x, MODE as SOURCE_AUTO_MODE, SWAP as SOURCE_SWAP,
)
from m19_g5_015_auto_mode_128_emit import (
    emit as emit_auto_mode_128,
    SET as AUTO_MODE_SET, READ as AUTO_MODE_READ,
)
from m19_g5_015_limit_bob_128_emit import (
    emit as emit_limit_bob, TABLE_BYTES as LIMIT_RECT_TABLE_BYTES,
    ENTRY as LIMIT_SET,
)
from m19_g5_015_limit_intersection_128_emit import (
    emit as emit_limit_intersection,
)
from m19_g5_015_limit_context_128_emit import emit as emit_limit_context
from m19_g5_015_limit_b7_scope_emit import emit as emit_b7_limit_scope
from m19_g5_015_flip_b7_scope_emit import emit as emit_b7_flip_scope
from m19_g5_015_bob_planes_128_emit import (
    emit as emit_planes_128, SET as PLANES_SET,
)
from m19_g5_015_bob_col_pair_128_emit import (
    emit as emit_col_pair_128,
)
from m19_g5_015_bob_flip_128_emit import (
    emit as emit_flip_128, READ as FLIP_READ, SET as FLIP_SET,
)
from m19_g5_015_flip_draw_read_128_emit import emit as emit_flip_draw_read_128
from m19_g5_015_flip_b7_serial_paint_emit import emit as emit_flip_b7_serial_paint
from m19_g5_015_flip_p0j_chip_128_emit import emit as emit_flip_p0j_chip_128
from m19_g5_015_flip_chip_retire_128_emit import emit as emit_flip_chip_retire_128
from m19_g5_015_flip_source_origin_128_emit import emit as emit_flip_source_origin_128
from m19_g5_015_flip_source_readonly_128_emit import (
    emit as emit_flip_source_readonly_128,
)
from m19_g5_015_flip_source_to_chip_128_emit import emit as emit_flip_source_to_chip_128
from m19_g5_015_bob_flip_hotspot_128_emit import (
    emit as emit_flip_hotspot_128,
)
from m19_g5_015_flip_pixels_128_emit import emit as emit_flip_pixels_128
from m19_g5_015_bob_col_wide_mask_128_emit import (
    emit as emit_col_wide_mask_128,
)
from m19_g5_015_bob_col_pair_wide_128_emit import (
    emit as emit_col_pair_wide_128,
)
from m19_g5_015_bob_col_pair_chip_128_emit import (
    emit as emit_col_pair_chip_128,
)
from m19_g5_015_bob_col_pair_geometry_128_emit import (
    emit as emit_col_pair_geometry_128,
)
from m19_g5_015_bob_col_source_kernel_128_emit import (
    emit as emit_col_source_kernel_128,
)
from m19_g5_015_bob_col_amos_abi_128_emit import (
    emit as emit_col_amos_abi_128,
)
from m19_g5_015_bob_flip_b7_guard_128_emit import (
    emit as emit_flip_b7_guard_128,
    DRAW as FLIP_DRAW, UPDATE as FLIP_UPDATE,
)
from m19_g5_015_bob_flip_col_guard_128_emit import (
    emit as emit_flip_col_guard_128,
)
from m19_g5_015_bob_col_pair_geometry_128_emit import (
    source_verified_variant as emit_col_geometry_variant,
)
from m19_g5_015_col_source_flip_pair_hotspots_128_emit import (
    emit as emit_col_flip_projection_128,
)
from m19_g5_015_col_flip_bit_kernel_128_emit import (
    emit as emit_col_flip_mask_128, ENTRY as COL_FLIP_MASK_ENTRY,
)
from m19_g5_015_col_flip_compact_128_emit import (
    emit as emit_col_flip_compact_128, ENTRY as COL_COMPACT_ENTRY,
)
from build_m19_g5_p5aa_colocated_open_128_in_memory import stage as stage_p5aa
from m19_g5_p5aa_colocated_open_128_emit import source_parts

PARENT_SHA256 = "6833d3c3a9edfae1aca6e2fce1b478a3898a641b1df7dd6e4b2892a0c64d5efd"
PARENT_BYTES = 273928
PARENT_SECTIONS = 318
P5AH_PRIVATE_STUB = 314
OLD_NATIVE_GROUP = 317
OPEN_GETP = OLD_NATIVE_GROUP
OPEN_STUB = OPEN_GETP + 1
GETTER_GETP = tuple(OPEN_STUB + 1 + 2*i for i in range(3))
GETTER_STUBS = tuple(i+1 for i in GETTER_GETP)
EDIT_GETP = tuple(GETTER_STUBS[-1] + 1 + 2*i for i in range(2))
EDIT_STUBS = tuple(i+1 for i in EDIT_GETP)
FREE_GETP = EDIT_STUBS[-1] + 1
FREE_STUB = FREE_GETP + 1
AGBO_GETP=tuple(FREE_STUB+1+2*i for i in range(3))
AGBO_STUBS=tuple(i+1 for i in AGBO_GETP)
BLIT_GETP = AGBO_STUBS[-1] + 1
BLIT_STUB = BLIT_GETP + 1
PLANES_GETP = BLIT_STUB + 1
PLANES_STUB = PLANES_GETP + 1
LIMIT_GETP = PLANES_STUB + 1
LIMIT_STUB = LIMIT_GETP + 1
PRIORITY_GETP = LIMIT_STUB + 1
PRIORITY_STUB = PRIORITY_GETP + 1
FLIP_GETP = PRIORITY_STUB + 1
FLIP_STUB = FLIP_GETP + 1
COL_GETP = FLIP_STUB + 1
COL_STUB = COL_GETP + 1
NATIVE_GROUP = COL_STUB + 1
RTS = bytes.fromhex("4e75")
OPEN_PROLOGUE = bytes.fromhex("2f0348e7efee")
TITLE = (b"AMOSPro AGA 0.15 one 128-Bob RAM integration candidate\0"
         b"$VER: 128 Bob hard limit; auxiliary 64 public paths NOT READY; B/C/D/DMA NOT QUALIFIED\0")
TITLE += bytes(len(TITLE) & 1)
assert (P5AH_PRIVATE_STUB,OPEN_GETP,OPEN_STUB,GETTER_GETP,GETTER_STUBS,
        EDIT_GETP,EDIT_STUBS,FREE_GETP,FREE_STUB,AGBO_GETP,AGBO_STUBS,BLIT_GETP,BLIT_STUB,PLANES_GETP,PLANES_STUB,LIMIT_GETP,LIMIT_STUB,PRIORITY_GETP,PRIORITY_STUB,FLIP_GETP,FLIP_STUB,COL_GETP,COL_STUB,NATIVE_GROUP) == (
        314,317,318,(319,321,323),(320,322,324),(325,327),(326,328),
        329,330,(331,333,335),(332,334,336),337,338,339,340,341,342,343,344,345,346,347,348,349)
assert LIMIT == 128 and TABLE_BYTES == 3072


def stage(parent: bytes, report: dict) -> tuple[bytes, dict]:
    previous, meta = stage_p5aj(parent, report)
    if (len(previous) != PARENT_BYTES or sha256(previous).hexdigest() != PARENT_SHA256 or
            meta["installable"] is not False):
        raise ValueError("G5-015 exact G5-P5aj source/HUNK parent changed")
    tokens, parts, _ = unpack_ap20(previous)
    if (len(parts) != PARENT_SECTIONS or
            not parts[OLD_NATIVE_GROUP].startswith(DISPATCH_V2)):
        raise ValueError("G5-015 unexpected parent AP20 shape")
    old_native = parts[OLD_NATIVE_GROUP]
    _, provenance = stage_p5aa(parent, report)
    p5s, source_labels, p5z, p5z_labels, _, _ = source_parts(provenance["source_p5s_args"])
    native, getter_labels, getter_meta = emit_getters(
        old_native, source_labels, source_prefix=p5s)
    if (native[:len(old_native)] != old_native or
            getter_meta["limit"] != LIMIT or len(GETTER_FIELDS) != 3):
        raise ValueError("G5-015 getter native source must append to ONE shared root")
    getter_native=native
    native, edit_labels, edit_meta = emit_image_edit(
        getter_native, source_labels, source_prefix=p5s)
    if (native[:len(getter_native)] != getter_native
            or edit_meta["signatures"] != {name:signature
                 for name,_label,signature in EDIT_API}
            or len(EDIT_API) != 2):
        raise ValueError("G5-015 image edit must use the SAME P5li native root")
    edited_native=native
    # Qualified B7 source delta from the same P4b Bob249 labels that
    # P5s/P5k already used. No new B7 registry or absolute address.
    b7=report["bob_geometry_source"]["symbols"]
    bd,gd,rd,*_=provenance["source_p5s_args"]
    if (bd!=provenance["source_p5s_args"][0]
            or rd != bd+b7["bank_active_state"]-b7["registry_state"]):
        raise ValueError("G5-015 B7 registry delta not source-proven")
    fd=bd+b7["bank_active_state"]-b7["registry_free_entry"]
    native, bank_free_labels, bank_free_meta=emit_bank_free(
        edited_native,source_labels,source_prefix=p5s,
        bank_delta=bd,registry_delta=rd,free_delta=fd)
    if (native[:len(edited_native)]!=edited_native
            or bank_free_meta["limit"]!=LIMIT):
        raise ValueError("G5-015 BankFree is not append-only to P5d")
    bankfree_native=native
    # The geometry report records B7 historical symbols only. P5i's
    # callback was APPENDED later, so reconstruct its B7-group offset
    # from the P5k/P5aa source-proven bank_delta (callback - bank_state).
    # Never substitute a guessed absolute runtime/Compiler address.
    b7_p5i=dict(b7)
    b7_p5i["p5i_b7_callback_entry"]=bd+b7["bank_active_state"]
    if (b7_p5i["p5i_b7_callback_entry"]-b7["registry_state"]!=rd
            or b7_p5i["p5i_b7_callback_entry"]&1):
        raise ValueError("G5-015 P5i B7 callback provenance mismatch")
    native,agbo_labels,agbo_meta=emit_agbo_guard(
        bankfree_native,source_labels,source_prefix=p5s,b7_labels=b7_p5i,
        rjsr_at=len(old_native)-len(RJSR))
    if (native[:len(bankfree_native)]!=bankfree_native
        or agbo_meta["capacity"]!=LIMIT
        or agbo_meta["signatures"] != {name:signature
                for name,_label,signature,_b7,_n in AGBO_API}):
        raise ValueError("G5-015 original B7 guarded AGBO source drift")
    agbo_native = native
    native, blit_labels, blit_meta = emit_blit(
        agbo_native, source_labels, source_prefix=p5s)
    if (not native.startswith(agbo_native)
            or blit_meta["bob_capacity"] != LIMIT
            or blit_meta["signatures"] != {BLIT_NAME: BLIT_SIGNATURE}):
        raise ValueError("G5-015 Bob Blit must use ONE P5d/B8/B7 native owner")
    # The private 128-ID priority planner is read-only and lives in
    # this SAME native root; the public Priority token stays PENDING.
    blit_native=native
    native,priority_labels,priority_meta=emit_priority_plan(
        blit_native,source_labels,source_prefix=p5s)
    if (not native.startswith(blit_native)
            or priority_meta["capacity"]!=LIMIT
            or priority_meta["buffer_bytes"]!=PRIORITY_BUFFER_BYTES
            or priority_meta["installable"] is not False):
        raise ValueError("G5-015 priority planner changed the common owner")
    # Build the single canonical 129-rectangle table and its live context
    # BEFORE the priority painter that now consumes them.
    before_limits=native
    native,limit_bob_labels,limit_bob_meta=emit_limit_bob(
        before_limits,source_labels,source_prefix=p5s)
    if (not native.startswith(before_limits)
            or limit_bob_meta["max_id"]!=LIMIT
            or limit_bob_meta["table_bytes"]!=LIMIT_RECT_TABLE_BYTES
            or limit_bob_meta["installable"] is not False):
        raise ValueError("G5-015 Limit Bob setter must keep one P5d owner")
    # The read-only signed global/per-Bob rectangle intersection is
    # appended to the same G5 native owner; actual B7 pixel clipping
    # is NOT claimed until the original Safe painter consumes this result.
    limit_native=native
    # This read-only intersection entry has NO LIVE CALLER in the
    # single G5 RAM candidate. Audit the original source/bytes on a
    # temporary copy, but reclaim the complete private 604B fragment.
    # Limit clipping remains enforced by native B7 and P2a geometry;
    # all 129 Limit slots stay in the same source-owned live table.
    limit_probe, _, historical_limit_intersection = emit_limit_intersection(
        limit_native,source_labels,source_prefix=p5s,
        limit_labels=limit_bob_labels)
    if (not limit_probe.startswith(limit_native)
            or historical_limit_intersection["max_id"]!=LIMIT
            or historical_limit_intersection["added_bytes"]!=604
            or historical_limit_intersection["installable"] is not False):
        raise ValueError("G5 retired Limit intersection source/bytes drift")
    limit_intersection_meta={
        k:v for k,v in historical_limit_intersection.items()
        if k not in ("entry","native_sha256")}
    limit_intersection_meta.update(
        added_bytes=0,omitted_bytes=604,included_in_candidate=False,
        historical_sha256=historical_limit_intersection["native_sha256"])
    # Authenticate the real P5lb/B8 physical screen and current Limit epoch.
    clipped_native=native
    native,limit_context_labels,limit_context_meta=emit_limit_context(
        clipped_native,source_labels,source_prefix=p5s,
        limit_labels=limit_bob_labels,guard_delta=gd)
    if (not native.startswith(clipped_native)
            or limit_context_meta["capacity"]!=LIMIT
            or limit_context_meta["owner_epoch"] is not True
            or limit_context_meta["installable"] is not False):
        raise ValueError("G5-015 live Limit context source owner drift")
    # Emit one P5d/B8 per-Bob Planes settings table BEFORE the actual
    # ordered painter, so each frame can source-borrow its owner/epoch.
    clipped_native=native
    native,planes_128_labels,planes_128_meta=emit_planes_128(
        clipped_native,source_labels,source_prefix=p5s)
    if (not native.startswith(clipped_native)
            or planes_128_meta["slots"]!=LIMIT
            or planes_128_meta["installable"] is not False):
        raise ValueError("G5-015 Planes must be one source P5d/B8 owner")
    # Exact B7 source hook: no replacement of its existing Blitter or
    # bank registry. Only one proven P1d head plus a temporary scope.
    scoped_b7,b7_scope_meta=emit_b7_limit_scope(parts[249],b7_p5i)
    # Source-checked B7/P0d join borrows one P0f-authenticated mirrored
    # Chip descriptor and signed AGBO origin. ARM/CLEAR remain private;
    # public 128 painter is NOT routed through them until cleanup is linked.
    original_scoped_b7=scoped_b7
    scoped_b7,flip_b7_scope_meta=emit_b7_flip_scope(
        original_scoped_b7,b7_p5i,limit_scope_meta=b7_scope_meta)
    if (flip_b7_scope_meta["original_sha256"]!=b7_scope_meta["native_sha256"]
            or flip_b7_scope_meta["capacity"]!=LIMIT
            or flip_b7_scope_meta["patch_bytes"]!=10
            or flip_b7_scope_meta["entry_join_p0d"] is not True
            or flip_b7_scope_meta["installable"] is not False):
        raise ValueError("G5 B7 P0d Flip scope must preserve Limit/Planes")
    # The private ordered painter consumes the sorted plan through the
    # ACTUAL P5i/B7 Safe callback, but public Draw/Update are still bound
    # to their historical source route pending ALL mode/auto-update hooks.
    planned_native=native
    native,priority_paint_labels,priority_paint_meta=emit_priority_paint(
        planned_native,source_labels,source_prefix=p5s,
        planner_entry=priority_meta["entry"],
        limit_context_entry=limit_context_meta["entry"],
        limit_scope_delta=b7_scope_meta["scope_delta"],
        planes_root_entry=planes_128_meta["mode_root"],
        planes_table_entry=planes_128_meta["mask_table"],
        flip_scope_delta=flip_b7_scope_meta["scope_offset"]-b7_p5i["p5i_b7_callback_entry"])
    if (not native.startswith(planned_native)
            or priority_paint_meta["capacity"]!=LIMIT
            or priority_paint_meta["stack_bytes"]!=PRIORITY_PAINT_STACK
            or priority_paint_meta["source_limit_scope"] is not True
            or priority_paint_meta["source_planes_scope"] is not True
            or priority_paint_meta["private_flip_hook"] is not True
            or priority_paint_meta["flip_hook_site"] is None
            or priority_paint_meta["installable"] is not False):
        raise ValueError("G5-015 ordered painter must use ONE original B7 owner")
    # The private two-physical-page Update uses the same source B8
    # capture/restore and the ordered REAL P5i/B7 painter. Public
    # Update/Draw/AutoUpdate/Swap tokens are deliberately NOT changed.
    painted_native=native
    native,priority_update_labels,priority_update_meta=emit_priority_update(
        painted_native,source_labels,source_prefix=p5s,
        painter_entry=priority_paint_meta["entry"])
    if (not native.startswith(painted_native)
            or priority_update_meta["capacity"]!=LIMIT
            or priority_update_meta["physical_pages"]!=2
            or priority_update_meta["installable"] is not False):
        raise ValueError("G5-015 ordered Update must keep single B8 ownership")
    # Optional PRIVATE transactional Update+guarded Swap: no public
    # AutoUpdate/End token is touched. Guarded B7 Swap delta is from
    # the exact P4b B7 labels shared with P5s/P5k (never absolute).
    update_native=native
    swap_delta=b7_p5i["p5i_b7_callback_entry"]-b7["guarded_swap_entry"]
    native,priority_swap_labels,priority_swap_meta=emit_priority_swap(
        update_native,source_labels,source_prefix=p5s,
        update_entry=priority_update_meta["entry"],swap_delta=swap_delta)
    if (not native.startswith(update_native)
            or priority_swap_meta["capacity"]!=LIMIT
            or priority_swap_meta["physical_pages"]!=2
            or priority_swap_meta["original_B7"] is not True):
        raise ValueError("G5-015 Priority Swap source-proven B7 owner drift")
    # The private screen-owned priority mode does not modify any public
    # Draw/Update/P5x token. Epoch mismatch on P5lb/B8 defaults to zero.
    swapped_native=native
    native,priority_mode_labels,priority_mode_meta=emit_priority_mode(
        swapped_native,source_labels,source_prefix=p5s)
    if (not native.startswith(swapped_native)
            or priority_mode_meta["capacity"]!=LIMIT
            or priority_mode_meta["mode_count"]!=4
            or priority_mode_meta["installable"] is not False):
        raise ValueError("G5-015 Priority mode diverged from one P5lb epoch")
    # The private no-argument Draw/Update/explicit-UpdateSwap routines
    # now READ source-epoch mode rather than receiving a synthetic mode
    # from the CPU fixture. Public tokens and P5x AutoUpdate stay
    # source-unchanged until true End/epoch transaction is integrated.
    mode_native=native
    native,priority_dispatch_labels,priority_dispatch_meta=emit_priority_dispatch(
        mode_native,source_prefix=p5s,
        mode_read_entry=priority_mode_meta["entries"]["g5_015_priority_mode_read_128_private_entry"],
        painter_entry=priority_paint_meta["entry"],
        update_entry=priority_update_meta["entry"],
        swap_entry=priority_swap_meta["entry"])
    if (not native.startswith(mode_native)
            or priority_dispatch_meta["slots"]!=LIMIT
            or priority_dispatch_meta["installable"] is not False):
        raise ValueError("G5-015 mode-aware Draw/Update must preserve one P5d/B8 owner")
    # The source P0f pair check reads the same 128-P5d objects
    # atomically into caller-owned scratch; no real collision claim
    # until hotspot/mask/Flip/Limit are wired.
    planes_native=native
    native,col_pair_labels,col_pair_meta=emit_col_pair_128(
        planes_native,source_labels,source_prefix=p5s)
    if (not native.startswith(planes_native)
            or col_pair_meta["slots"]!=LIMIT
            or col_pair_meta["pair_bytes"]!=48
            or col_pair_meta["installable"] is not False):
        raise ValueError("G5-015 Col private source pair diverged P5d/P0f")
    # The per-screen Flip orientation is source-validated for each
    # active Bob but no P2b Chip variant, hotspot or collision consumer
    # has been installed. The original B7 painter stays byte-identical.
    pair_native=native
    native,flip_128_labels,flip_128_meta=emit_flip_128(
        pair_native,source_labels,source_prefix=p5s)
    if (not native.startswith(pair_native)
            or flip_128_meta["slots"]!=LIMIT
            or flip_128_meta["installable"] is not False):
        raise ValueError("G5-015 Flip orientation must share P5d/B8 owner")
    # Separate private READ for the serialized B7 DIRTY frame. The
    # historical Flip READ/SET stays source-identical and IDLE-only.
    # This still uses the SAME original P5d 128 mode table and B8 root.
    plain_flip_native=native
    native,flip_draw_read_meta=emit_flip_draw_read_128(
        plain_flip_native,source_labels,source_prefix=p5s,
        idle_read_entry=flip_128_meta["entries"][FLIP_READ],
        flip_root_entry=flip_128_meta["mode_root"],
        flip_table_entry=flip_128_meta["mode_table"])
    if (not native.startswith(plain_flip_native)
            or flip_draw_read_meta["capacity"]!=LIMIT
            or flip_draw_read_meta["ready"]!="REFUSE"
            or flip_draw_read_meta["installable"] is not False):
        raise ValueError("G5 in-B7 Flip READ must preserve IDLE-only settings")
    # Source-audit the legacy P5d-only P2b hotspot stage, but do NOT
    # embed this redundant 512B entry in the RAM candidate. The later
    # authenticated P0f/P0j/AGBO source-origin stage supplies the SAME
    # mirrored hotspot to the real P2b/P0d chain. Retain the standalone
    # emitter and its original CPU tests unchanged for regression.
    standalone_flip,_,legacy_flip_meta=emit_flip_hotspot_128(
        native,source_labels,source_prefix=p5s,flip_labels=flip_128_labels)
    if (not standalone_flip.startswith(native)
            or legacy_flip_meta["added_bytes"]!=512
            or legacy_flip_meta["slots"]!=LIMIT
            or legacy_flip_meta["no_chip_or_dma"] is not True
            or legacy_flip_meta["installable"] is not False):
        raise ValueError("G5 retired Flip hotspot stand-alone source drift")
    flip_hotspot_meta=dict(
        (key,val) for key,val in legacy_flip_meta.items()
        if key not in ("native_sha256","added_bytes","bytes","entries"))
    flip_hotspot_meta.update(
        added_bytes=0,omitted_bytes=512,included_in_candidate=False,
        audit_native_sha256=legacy_flip_meta["native_sha256"],
        superseded_by="one source-checked P0f/P0j/AGBO Flip origin")
    # Preserve the exact historical P2b native pixel/mask mirror source
    # in the SAME 128-Bob RAM root, without cache, caller activation or
    # B7/Col/public-token handoff until Chip ownership is qualified.
    hotspot_native=native
    native,flip_pixels_labels,flip_pixels_meta=emit_flip_pixels_128(
        hotspot_native,source_labels,source_prefix=p5s)
    if (not native.startswith(hotspot_native)
            or flip_pixels_meta["max_side"]!=32767
            or flip_pixels_meta["plane_count_max"]!=9
            or flip_pixels_meta["mask_mirror"] is not True
            or flip_pixels_meta["installable"] is not False):
        raise ValueError("G5-015 P2b pixel/mask source drift")
    # TRUE original P0f/P0j checked Chip descriptor -> P2b color/mask
    # mirror, privately prepared, NEVER installed as a B7/Col cache.
    pixels_native=native
    native,flip_p0j_chip_labels,flip_p0j_chip_meta=emit_flip_p0j_chip_128(
        pixels_native,source_labels,source_prefix=p5s,
        flip_read_entry=flip_draw_read_meta["entry"],
        chip_entry=flip_pixels_meta["chip_entry"])
    if (not native.startswith(pixels_native)
            or flip_p0j_chip_meta["capacity"]!=LIMIT
            or flip_p0j_chip_meta["descriptor_bytes"]!=36
            or flip_p0j_chip_meta["rollback_on_recheck"] is not True
            or flip_p0j_chip_meta["installable"] is not False):
        raise ValueError("G5-015 source P0j mirrored Chip descriptor drift")
    # The private, caller-owned mirrored P2b buffer may ONLY be retired
    # after graphics.library WaitBlit, with the original P5lb/B8 owner
    # and the trusted 36B P0j stage result. No B7/Col consumer yet.
    p0j_chip_native=native
    native,flip_chip_retire_labels,flip_chip_retire_meta=emit_flip_chip_retire_128(
        p0j_chip_native,source_labels,source_prefix=p5s)
    if (not native.startswith(p0j_chip_native)
            or flip_chip_retire_meta["capacity"] != LIMIT
            or flip_chip_retire_meta["descriptor_bytes"] != 36
            or not flip_chip_retire_meta["release"].startswith("graphics.library WaitBlit")
            or flip_chip_retire_meta["installable"] is not False):
        raise ValueError("G5-015 P2b Chip retirement WaitBlit provenance drift")
    # Retain strict IDLE/DIRTY Flip mode read for B7 painting, while the
    # already source-checked single-Bob Flip-origin service is shared by
    # read-only Col queries in READY/IDLE/DIRTY. P5lb/B8/Limit context
    # authenticates owner, epoch and physical screen before ANY mode read.
    before_source_ro = native
    native, flip_ro_labels, flip_ro_meta = emit_flip_source_readonly_128(
        before_source_ro, source_labels, source_prefix=p5s,
        context_entry=limit_context_meta["entry"],
        flip_root_entry=flip_128_meta["mode_root"],
        flip_table_entry=flip_128_meta["mode_table"])
    if (not native.startswith(before_source_ro)
            or flip_ro_meta["capacity"]!=LIMIT
            or flip_ro_meta["ready_read_only"] is not True
            or flip_ro_meta["dirty_read_only"] is not True
            or flip_ro_meta["no_extra_cache"] is not True
            or flip_ro_meta["installable"] is not False):
        raise ValueError("G5 Col Flip source mode READY/epoch reader drift")
    # SINGLE P5d Bob original P0f/P0j Chip + canonical AGBO mirrored
    # hotspot and P5d logical origin. This output is private and is
    # rechecked before publication; only later can P0d B7 borrow it.
    chip_retire_native=native
    resolver_name="explicit_image_resolve_entry"
    if resolver_name not in b7:
        raise ValueError("G5-015 source P0j resolver absent for single Bob origin")
    flip_source_resolver_delta=(
        b7_p5i["p5i_b7_callback_entry"]-b7[resolver_name])
    native,flip_origin_labels,flip_origin_meta=emit_flip_source_origin_128(
        chip_retire_native,source_labels,source_prefix=p5s,
        flip_read_entry=flip_draw_read_meta["entry"],
        resolver_delta=flip_source_resolver_delta)
    if (not native.startswith(chip_retire_native)
            or flip_origin_meta["capacity"]!=LIMIT
            or flip_origin_meta["output_bytes"]!=80
            or flip_origin_meta["no_second_bob"] is not True
            or flip_origin_meta["no_caller_geometry"] is not True
            or flip_origin_meta["installable"] is not False):
        raise ValueError("G5-015 single source P0f/P0j Flip AGBO origin drift")
    # A SECOND read-only *routine*, not a second cache/table, borrows
    # the exact same verified original P0f/P0j/AGBO source emitter.
    # The B7 painter MUST continue using the original strict reader.
    # Col uses the READY/DIRTY-capable reader only in its own entry.
    col_origin_parent=native
    native, col_origin_labels, col_origin_meta = emit_flip_source_origin_128(
        col_origin_parent,source_labels,source_prefix=p5s,
        flip_read_entry=flip_ro_meta["entry"],
        resolver_delta=flip_source_resolver_delta)
    if (not native.startswith(col_origin_parent)
            or col_origin_meta["capacity"]!=LIMIT
            or col_origin_meta["output_bytes"]!=80
            or col_origin_meta["no_second_bob"] is not True
            or col_origin_meta["added_bytes"]!=flip_origin_meta["added_bytes"]
            or col_origin_meta["installable"] is not False):
        raise ValueError("G5 Col dedicated original source-origin mirror drift")
    # Real SINGLE Bob P5d/P0f/P0j/AGBO source origin -> original P2b
    # Chip mirror in the SAME private RAM root. Publish only one 116B
    # receipt after both authentic stages succeed, no B7/Col activation.
    flip_origin_native=native
    native,flip_chain_labels,flip_chain_meta=emit_flip_source_to_chip_128(
        flip_origin_native,source_labels,source_prefix=p5s,
        origin_entry=flip_origin_meta["entry"],
        chip_entry=flip_p0j_chip_meta["entry"])
    if (not native.startswith(flip_origin_native)
            or flip_chain_meta["capacity"]!=LIMIT
            or flip_chain_meta["origin_bytes"]!=80
            or flip_chain_meta["output_bytes"]!=116
            or flip_chain_meta["no_second_bob"] is not True
            or flip_chain_meta["output_atomic_on_failure"] is not True
            or flip_chain_meta["installable"] is not False):
        raise ValueError("G5 single source/Chip mirror pipeline provenance drift")
    # Retired unflipped Col routines are SOURCE-AUDITED but NOT linked.
    # Preserve their exact emitters and historical tests as read-only.
    temporary_wide, _, legacy_wide_meta = emit_col_wide_mask_128(
        native, source_prefix=p5s)
    if (not temporary_wide.startswith(native)
            or legacy_wide_meta["geometry_max_side"] != 65535
            or legacy_wide_meta["installable"] is not False):
        raise ValueError("G5 retired Col wide source oracle changed")
    temporary_col, _, legacy_col_meta = emit_col_pair_wide_128(
        temporary_wide, source_prefix=p5s,
        pair_entry=col_pair_meta["entry"],
        kernel_entry=legacy_wide_meta["entry"])
    if (not temporary_col.startswith(temporary_wide)
            or legacy_col_meta["added_bytes"] != 202
            or legacy_col_meta["installable"] is not False):
        raise ValueError("G5 retired Col pair-wide oracle changed")
    col_wide_meta = dict(legacy_wide_meta)
    col_wide_meta.update(added_bytes=0, included_in_candidate=False,
                         omitted_bytes=legacy_wide_meta["added_bytes"],
                         historical_sha256=legacy_wide_meta["sha256"])
    col_pair_wide_meta = dict(legacy_col_meta)
    col_pair_wide_meta.update(added_bytes=0, included_in_candidate=False,
                              omitted_bytes=202,
                              historical_sha256=legacy_col_meta["native_sha256"])

    # Retain exact ORIGINAL P0j pair and 24B Flip-projection emitters
    # as source oracles, but DO NOT append them: the already-linked
    # single-Bob Flip-origin service validates both Bobs for Col now.
    # Their standalone CPU tests continue to exercise historical paths.
    chip_probe, _, chip_probe_meta = emit_col_pair_chip_128(
        native, source_labels, source_prefix=p5s,
        pair_entry=col_pair_meta["entry"],
        resolver_delta=b7_p5i["p5i_b7_callback_entry"]-
                       b7["explicit_image_resolve_entry"])
    if (not chip_probe.startswith(native)
            or chip_probe_meta["output_bytes"]!=120
            or chip_probe_meta["original_p0j"] is not True
            or chip_probe_meta["installable"] is not False):
        raise ValueError("G5 retired Col pair-Chip source oracle drift")
    projection_probe, _, projection_probe_meta = emit_col_flip_projection_128(
        chip_probe, source_labels, source_prefix=p5s,
        flip_root_entry=flip_128_meta["mode_root"],
        flip_table_entry=flip_128_meta["mode_table"])
    if (not projection_probe.startswith(chip_probe)
            or projection_probe_meta["bytes"]!=24
            or projection_probe_meta["installable"] is not False):
        raise ValueError("G5 retired Col projection source oracle drift")
    col_pair_chip_meta = {
        key:value for key,value in chip_probe_meta.items()
        if key not in ("entry","native_sha256")}
    col_pair_chip_meta.update(
        added_bytes=0,omitted_bytes=chip_probe_meta["added_bytes"],
        included_in_candidate=False,
        historical_sha256=chip_probe_meta["native_sha256"])
    col_projection_meta = {
        key:value for key,value in projection_probe_meta.items()
        if key not in ("entry","native_sha256")}
    col_projection_meta.update(
        added_bytes=0,omitted_bytes=projection_probe_meta["added_bytes"],
        included_in_candidate=False,
        historical_sha256=projection_probe_meta["native_sha256"])

    # Geometry and pixel kernel from pinned P2a source transforms only.
    geom = emit_col_geometry_variant(long_hotspots=True)
    geometry_entry = len(native) - len(DISPATCH_V2)
    if (len(geom) & 1 or len(native)+len(geom)>=65534):
        raise ValueError("G5 Col LONG geometry AP20 capacity exceeded")
    native += geom
    col_geometry_meta = dict(
        entry=geometry_entry, added_bytes=len(geom), max_id=LIMIT,
        output_bytes=80, source_pair_bytes=120, limit_slots=129,
        signed_long_hotspots=True, native_sha256=sha256(geom).hexdigest(),
        public="PENDING Runtime/Compiler; LONG hotspot CPU staging",
        installable=False)
    mask, mask_labels, mask_info = emit_col_flip_mask_128()
    kernel_entry = len(native)-len(DISPATCH_V2)
    if (len(mask) & 1 or len(native)+len(mask)>=65534
            or mask_labels[COL_FLIP_MASK_ENTRY] != 0
            or mask_info["original_mask_addressing"] is not True
            or mask_info["installable"] is not False):
        raise ValueError("G5 Col original AGBO Flip pixel mask source drift")
    native += mask
    col_mask_meta = dict(mask_info)
    col_mask_meta.update(entry=kernel_entry, added_bytes=len(mask),
                         native_fragment_sha256=sha256(mask).hexdigest())

    # Deduplicate Col provenance using the existing SINGLE-Bob
    # 80-byte Flip-origin service (P0f/P0j/AGBO/Flip authenticated).
    # Read A and B, run the exact P2a geometry/mask, then read BOTH
    # source receipts and their original 16B bank-generation stamps
    # again. Also recheck P5lb/B8 and all three Limit rectangles.
    # No extra Chip allocation or mirrored mask cache.
    atomic_parent = native
    native, col_atomic_labels, col_atomic_meta = emit_col_flip_compact_128(
        atomic_parent, source_labels, source_prefix=p5s,
        origin_entry=col_origin_meta["entry"],
        geometry_entry=geometry_entry, kernel_entry=kernel_entry,
        context_entry=limit_context_meta["entry"])
    if (not native.startswith(atomic_parent)
            or col_atomic_labels[COL_COMPACT_ENTRY]!=len(atomic_parent)
            or col_atomic_meta["source_chip_rechecked"] is not True
            or col_atomic_meta["flip_modes_rechecked"] is not True
            or col_atomic_meta["original_bank_stamps_rechecked"] is not True
            or col_atomic_meta["limit_three_slots_rechecked"] is not True
            or col_atomic_meta["installable"] is not False):
        raise ValueError("G5 compact source-origin Col atomic provenance drift")

    # Historical GETP: Bob B then Bob A, A3 += 8, D2 = 0 on all exits.
    source_col_native = native
    native, col_amos_abi_labels, col_amos_abi_meta = emit_col_amos_abi_128(
        source_col_native, source_prefix=p5s,
        source_entry=col_atomic_meta["entry"])
    if (not native.startswith(source_col_native)
            or col_amos_abi_meta["capacity"] != LIMIT
            or col_amos_abi_meta["args_bytes"] != 8
            or col_amos_abi_meta["source_entry"] != col_atomic_meta["entry"]
            or col_amos_abi_meta["installable"] is not False):
        raise ValueError("G5 Col AMOS public GETP/atomic ABI drift")
    # Keep the existing B7 Draw/Update source witness for regression.
    staged_native = native
    native, flip_b7_guard_labels, flip_b7_guard_meta = emit_flip_b7_guard_128(
        staged_native, source_labels, source_prefix=p5s,
        flip_root_entry=flip_128_meta["mode_root"],
        flip_table_entry=flip_128_meta["mode_table"],
        draw_entry=priority_dispatch_meta["entries"][PRIORITY_DRAW],
        update_entry=priority_dispatch_meta["entries"][PRIORITY_UPDATE])
    if (not native.startswith(staged_native)
            or flip_b7_guard_meta["capacity"] != LIMIT
            or flip_b7_guard_meta["no_extra_cache"] is not True
            or flip_b7_guard_meta["installable"] is not False):
        raise ValueError("G5 B7 Flip source guard audit drift")
    # The compact private ONE-Bob transaction now owns its full
    # B7-DIRTY lifetime inside one native entry: original P0j-b2
    # cache prime (including first frame), P0f/P2b mirror, P0d
    # ARM/PAINT/CLEAR and WaitBlit/FreeMem before caller FINISH.
    # This is NOT routed from the Priority 128-Bob loop yet.
    post_col_guard_native=native
    prepare_name="explicit_registry_prepare_entry"
    if prepare_name not in b7:
        raise ValueError("G5 first-frame P0j-b2 source prepare label missing")
    native,flip_serial_labels,flip_serial_meta=emit_flip_b7_serial_paint(
        post_col_guard_native,source_labels,source_prefix=p5s,
        draw_read_entry=flip_draw_read_meta["entry"],
        chain_entry=flip_chain_meta["entry"],
        retire_entry=flip_chip_retire_meta["entry"],
        b7_prepare_delta=b7_p5i["p5i_b7_callback_entry"]-b7[prepare_name],
        b7_arm_delta=flip_b7_scope_meta["arm_offset"]-b7_p5i["p5i_b7_callback_entry"],
        b7_clear_delta=flip_b7_scope_meta["clear_offset"]-b7_p5i["p5i_b7_callback_entry"])
    if (not native.startswith(post_col_guard_native)
            or flip_serial_meta["capacity"]!=LIMIT
            or flip_serial_meta["engine_buffers"]!=(116,116)
            or flip_serial_meta["mode0"].startswith("2") is not True
            or flip_serial_meta["installable"] is not False):
        raise ValueError("G5 single-Bob in-B7 serial paint owner/source drift")
    # Resolve the source-issued eight-byte PC32 call site of the EARLIER
    # priority painter to this LATER 68020 native one-Bob transaction.
    # This is the ONLY non-append changed window, in fresh candidate
    # source (never in protected P5d/P0f/P5k/parent or installed Lib).
    # All other native bytes are still from the pinned single builder.
    call_at=len(DISPATCH_V2)+priority_paint_meta["flip_hook_site"]
    call_dst=len(DISPATCH_V2)+flip_serial_meta["entry"]
    call_original=bytes.fromhex("4ebb017000000000")
    call_delta=call_dst-(call_at+2)
    if (call_dst<=call_at or call_at&1 or call_dst&1
            or not -(1<<31)<=call_delta<(1<<31)
            or native[call_at:call_at+8]!=call_original):
        raise ValueError("G5 one-slot priority Flip PC32 patch window drift")
    call_patched=bytes.fromhex("4ebb0170")+pack(">i",call_delta)
    assert len(call_patched)==8 and call_patched!=call_original
    native=native[:call_at]+call_patched+native[call_at+8:]
    flip_priority_link_meta=dict(
        source_patch_site=call_at-len(DISPATCH_V2),
        source_glue_target=flip_serial_meta["entry"],
        patch_bytes=8,ap20_delta=call_delta,
        original_8B_sha256=sha256(call_original).hexdigest(),
        actual_8B_sha256=sha256(call_patched).hexdigest(),
        priority_loop=True,one_source_B7_owner=True,
        installable=False)
    # Remove the superseded PRIVATE 250-byte AutoUpdate 0/1 register
    # from the single RAM candidate: public P5x now owns the actual
    # mode, guarded Swap and End callbacks. Keep the old source emitter
    # and its original native build SHA audit, but do NOT carry a second
    # live Auto mode state in the final unit. Free this AP20 space for
    # source-checked B7 Chip recovery. No Bob/Chip table is changed.
    auto_parent=native
    audited_auto,auto_mode_labels,legacy_auto_meta=emit_auto_mode_128(
        auto_parent,source_prefix=p5s,
        priority_live_entry=priority_mode_labels["priority_mode_live"]-
                            len(DISPATCH_V2),
        context_entry=limit_context_meta["entry"])
    if (not audited_auto.startswith(auto_parent)
            or auto_mode_labels[AUTO_MODE_SET]!=len(auto_parent)
            or legacy_auto_meta["capacity"]!=LIMIT
            or legacy_auto_meta["set_requires_idle"] is not True
            or legacy_auto_meta["read_allows_ready"] is not True
            or legacy_auto_meta["dirty_refuses"] is not True
            or legacy_auto_meta["no_public_token"] is not True
            or legacy_auto_meta["installable"] is not False
            or legacy_auto_meta["added_bytes"]!=250):
        raise ValueError("G5 retired private AutoUpdate source drift")
    auto_mode_meta=dict(legacy_auto_meta)
    auto_mode_meta.update(
        added_bytes=0,omitted_bytes=250,included_in_candidate=False,
        audit_native_sha256=legacy_auto_meta["native_sha256"],
        superseded_by="one public P5x AutoUpdate mode and guarded Swap")

    # The P5x AutoUpdate mode and guarded Swap already ARE the public
    # source-P5aa routes, but legacy P5x auto mode1 still called P5lj,
    # omitting Priority/Flip/Limit of this same G5 native owner.
    # Preserve the frozen P5x/P5tb/P5y source and its End/Swap logic;
    # change ONLY the authenticated old P5lj delta pair to address our
    # source-proven Priority/Flip Update+Swap dispatcher. The source
    # 6+6 byte windows are reversible and never modify installed Lib.
    original_p5x,p5x_src_labels,p5x_source_meta=emit_source_p5x()
    if (p5z[:len(original_p5x)]!=original_p5x
            or p5z_labels[SOURCE_AUTO_MODE]!=p5x_src_labels[SOURCE_AUTO_MODE]
            or p5z_labels[SOURCE_SWAP]!=p5x_src_labels[SOURCE_SWAP]):
        raise ValueError("G5 single source P5aa/P5x original mode/Swap drift")
    unlinked_native=native
    native,p5x_priority_swap_meta=link_source_p5x_swap(
        unlinked_native,p5s=p5s,p5s_labels=source_labels,
        p5z=p5z,p5z_labels=p5z_labels,
        target_entry=priority_dispatch_meta["entries"][PRIORITY_EXPLICIT_SWAP],
        source_p5x_delta=p5x_source_meta["p5lj_callback_delta"])
    if (len(native)!=len(unlinked_native)
            or p5x_priority_swap_meta["patch_bytes"]!=12
            or not p5x_priority_swap_meta["exact_b7_end_pair_unchanged"]
            or p5x_priority_swap_meta["installable"] is not False):
        raise ValueError("G5 single source AutoSwap route identity drift")
    # The co-located historical P5z embeds source P5t-a/P5tb/P5x
    # immediates for standalone B7 (shorter by one common callback delta).
    # P5s uses the actual P4b B7; make P5t-b End/Close and P5x plain Swap
    # authenticate that SAME owner. Source-verify and reverse all eight
    # existing 6-byte CMPI/SUBI operands, without changing code size.
    prior_b7=native
    native,p5x_b7_delta_meta=link_source_p5x_b7_deltas(
        prior_b7,p5s=p5s,p5z=p5z,p5z_labels=p5z_labels,
        p5s_args=tuple(provenance["source_p5s_args"]),
        b7_labels=b7_p5i,p5x_source_meta=p5x_source_meta,
        prior_priority_patch=p5x_priority_swap_meta)
    if (len(native)!=len(prior_b7)
            or p5x_b7_delta_meta["patch_bytes"]!=48
            or p5x_b7_delta_meta["patch_count"]!=8
            or not p5x_b7_delta_meta["source_p5tb_end_unchanged"]
            or not p5x_b7_delta_meta["source_b7_guard_active"]
            or p5x_b7_delta_meta["installable"] is not False):
        raise ValueError("G5 single source P5tb/P5x B7 delta identity drift")
    # A refused P0d Flip CLEAR retains an active Chip DMA borrower.
    # Before ANY P5tb End/Close may tear down P5lb/B8, verify that
    # B7's single G5 Flip scope (all 25 payload LONGs) is fully IDLE.
    # Preserve the original P5tb End/Close MOVEM signatures and all
    # pinned B7/P0c/Safe paths. One guarded source, same AP20 group.
    pre_chip_guard=native
    native,p5tb_chip_guard_meta=link_source_p5tb_chip_guard(
        pre_chip_guard,p5s=p5s,p5s_labels=source_labels,
        p5z=p5z,p5z_labels=p5z_labels,
        b7_callback_offset=b7_p5i["p5i_b7_callback_entry"],
        b7_scope_offset=flip_b7_scope_meta["scope_offset"],
        retire_entry=flip_chip_retire_meta["entry"],
        prior_b7_delta_patch=p5x_b7_delta_meta)
    if (len(native)<=len(pre_chip_guard)
            or p5tb_chip_guard_meta["patch_bytes"]!=8
            or not p5tb_chip_guard_meta["public_callback_prologues_unchanged"]
            or not p5tb_chip_guard_meta["end_refuses_with_live_chip"]
            or not p5tb_chip_guard_meta["close_refuses_with_live_chip"]
            or not p5tb_chip_guard_meta["recovery_uses_original_p2b_retire"]
            or not p5tb_chip_guard_meta["recovery_waitblit_before_freemem"]
            or not p5tb_chip_guard_meta["recovery_keeps_chip_on_failure"]
            or p5tb_chip_guard_meta["installable"] is not False):
        raise ValueError("G5 single P5tb End/Close retained-Chip guard failed")
    # Group314 has been SOURCE-bound since P5ah, rebased through P5ai/P5aj.
    # This proves native provenance without re-emitting a second P5ah owner.
    old_hook = parts[P5AH_PRIVATE_STUB]
    if (not old_hook.startswith(RBSR) or len(old_hook) != 8 or
            old_hook[6:] != RTS or
            unpack_from(">H", old_hook, 2)[0] != OLD_NATIVE_GROUP):
        raise ValueError("G5-015 original private P5ah Open relay was lost")
    open_offset = unpack_from(">H", old_hook, 4)[0]
    entry = len(DISPATCH_V2) + open_offset
    if (entry & 1 or entry + len(OPEN_PROLOGUE) > len(native) or
            old_native[entry:entry + len(OPEN_PROLOGUE)] != OPEN_PROLOGUE or
            not old_native.endswith(RJSR) or
            P5AH_ENTRY != "p5ah_private_relocated_amos13_b7_getter_open_entry"):
        raise ValueError("G5-015 source-pinned P5ah wrapper/relocation marker drift")

    old = inspect(parse(previous))
    if old["issues"] or token_role_issues(old["tokens"]):
        raise ValueError("G5-015 original AMOS tokens are malformed")
    rows = [r for r in walk_tokens(tokens) if r["name"] == "aga screen open"]
    if (len(rows) != 1 or rows[0]["signature"] != "00,0,0,0" or
            rows[0]["instruction"] != 1 or rows[0]["function"] != 12 or
            unpack_from(">HH", parts[12], 2) != (145, 62656)):
        raise ValueError("G5-015 exact original Open 4-argument ABI changed")

    # All ten existing RBSR references are rebuilt as a set; unknown
    # references cannot be silently lost (6 original public +2 private +
    # Clear + Update). The source native prefix itself is untouched.
    refs = set(meta["rebased_owner_refs"]) | {OLD_NATIVE_GROUP - 1}
    if (len(refs) != 10 or P5AH_PRIVATE_STUB not in refs or
            all(index < OLD_NATIVE_GROUP for index in refs) is False):
        raise ValueError("G5-015 reference ownership count/drift")
    found = set()
    changed = list(parts)
    for i, part in enumerate(parts):
        if not part.startswith(RBSR):
            continue
        if len(part) not in (8, 12) or part[6:8] != RTS:
            raise ValueError(f"G5-015 unrecognized RBSR at {i}")
        group, offset = unpack_from(">HH", part, 2)
        if group == OLD_NATIVE_GROUP:
            if i not in refs:
                raise ValueError(f"G5-015 foreign RBSR references group317: {i}")
            changed[i] = RBSR + pack(">HH", NATIVE_GROUP, offset) + part[6:]
            found.add(i)
    if found != refs:
        raise ValueError("G5-015 incomplete old route relocation")

    # The source-checked B7 Priority/Update painter now handles real Flip
    # color/mask/hotspot on IDs 1..128. Route the existing Draw/Update
    # stubs DIRECTLY to it; keep the older fail-closed guard code as
    # read-only regression witness. P5x AutoUpdate/End remain unconnected.
    # No extra AP20 sections or installed binary are created.
    painter_routes={}
    for name,target in (("aga bob draw",PRIORITY_DRAW),
                        ("aga bob update",PRIORITY_UPDATE)):
        matches=[r for r in walk_tokens(tokens) if r["name"]==name]
        if (len(matches)!=1 or matches[0]["signature"]!="0"
                or matches[0]["instruction"]!=1
                or matches[0]["function"] not in refs):
            raise ValueError("G5-015 source public painter role/ABI drift "+name)
        index=matches[0]["function"]
        previous_stub=parts[index]
        if (len(previous_stub)!=8 or previous_stub[:2]!=RBSR
                or previous_stub[6:]!=RTS
                or unpack_from(">H",previous_stub,2)[0]!=OLD_NATIVE_GROUP):
            raise ValueError("G5-015 source public painter stub provenance drift "+name)
        new_offset=priority_dispatch_meta["entries"][target]
        changed[index]=RBSR+pack(">HH",NATIVE_GROUP,new_offset)+RTS
        painter_routes[name]=dict(index=index,
                                  old_offset=unpack_from(">H",previous_stub,4)[0],
                                  new_offset=new_offset,source_entry=target)

    changed.insert(OPEN_GETP, GETP)
    changed.insert(OPEN_STUB, RBSR + pack(">HH", NATIVE_GROUP, open_offset) + RTS)
    for (name, label, _), marker, index in zip(GETTER_FIELDS, GETTER_GETP, GETTER_STUBS):
        changed.insert(marker, GETP)
        changed.insert(index, RBSR + pack(">HH", NATIVE_GROUP,
                            getter_meta["entries"][name]) + RTS)
    for (name, label, signature), marker, index in zip(EDIT_API, EDIT_GETP, EDIT_STUBS):
        changed.insert(marker, GETP)
        changed.insert(index, RBSR + pack(">HH", NATIVE_GROUP,
                            edit_meta["entries"][name]) + RTS)
    changed.insert(FREE_GETP,GETP)
    changed.insert(FREE_STUB,RBSR + pack(">HH",NATIVE_GROUP,
                          bank_free_meta["entry"]) + RTS)
    for (name,_label,_sig,_b7,_n),marker,index in zip(
            AGBO_API,AGBO_GETP,AGBO_STUBS):
        changed.insert(marker,GETP)
        changed.insert(index,RBSR+pack(">HH",NATIVE_GROUP,
                            agbo_meta["entries"][name])+RTS)
    changed.insert(BLIT_GETP, GETP)
    changed.insert(BLIT_STUB, RBSR + pack(">HH",NATIVE_GROUP,
                      blit_meta["entries"][BLIT_NAME]) + RTS)
    # Real P5d/B8 Planes setter and B7 RastPort.Mask: RAM candidate only.
    changed.insert(PLANES_GETP,GETP)
    changed.insert(PLANES_STUB,RBSR + pack(">HH",NATIVE_GROUP,
                           planes_128_meta["entries"][PLANES_SET]) + RTS)
    # 128 Limit setter from source P5lb/B8, B7-scoped renderer and Col context.
    changed.insert(LIMIT_GETP,GETP)
    changed.insert(LIMIT_STUB,RBSR + pack(">HH",NATIVE_GROUP,
                          limit_bob_meta["entry"]) + RTS)
    # P5lb/B8 screen-epoch Priority setter and source P5i/B7 sorted painter.
    # This is only public SET routing, not Draw/Update/AutoUpdate handoff.
    changed.insert(PRIORITY_GETP,GETP)
    changed.insert(PRIORITY_STUB,RBSR + pack(">HH",NATIVE_GROUP,
                             priority_mode_meta["entries"][PRIORITY_SET]) + RTS)
    # Flip setter shares the exact 128-P5d/B8 owner. Its source is already
    # CPU-tested; the candidate remains RAM-only until Col/AutoUpdate/End.
    changed.insert(FLIP_GETP,GETP)
    changed.insert(FLIP_STUB,RBSR + pack(">HH",NATIVE_GROUP,
                         flip_128_meta["entries"][FLIP_SET]) + RTS)
    # Public Col GETP uses one compact source-origin atomic Flip path
    # in RAM only; real Runtime/Compiler/DMA remain unqualified.
    changed.insert(COL_GETP,GETP)
    changed.insert(COL_STUB,RBSR + pack(">HH",NATIVE_GROUP,
                        col_amos_abi_meta["entry"]) + RTS)
    changed[NATIVE_GROUP] = native
    changed[249]=scoped_b7
    if (len(changed) != PARENT_SECTIONS + 2 + len(GETTER_STUBS)*2 + len(EDIT_STUBS)*2 + 2 + 2*len(AGBO_STUBS) + 2 + 2 + 2 + 2 + 2 + 2 or
            changed[NATIVE_GROUP] != native or
            any(changed[i] != part for i, part in enumerate(parts[:OPEN_GETP])
                if i not in refs and i!=249) or
            changed[145] != parts[145] or changed[249] != scoped_b7):
        raise ValueError("G5-015 protected AP20 source units modified")

    edited = bytearray(tokens)
    pack_into(">H", edited, rows[0]["offset"] + 2, OPEN_STUB)
    for (name, _, _), index in zip(GETTER_FIELDS, GETTER_STUBS):
        getters = [r for r in walk_tokens(tokens) if r["name"] == name]
        if (len(getters) != 1 or getters[0]["signature"] != "00"
                or getters[0]["instruction"] != 1
                or getters[0]["function"] >= OPEN_GETP):
            raise ValueError("G5-015 unchanged getter public AMOS ABI drift " + name)
        pack_into(">H", edited, getters[0]["offset"] + 2, index)
    for (name, _label, signature), index in zip(EDIT_API, EDIT_STUBS):
        edits=[r for r in walk_tokens(tokens) if r["name"]==name]
        if (len(edits)!=1 or edits[0]["signature"]!=signature
                or edits[0]["instruction"]!=1
                or edits[0]["function"]>=OPEN_GETP):
            raise ValueError("G5-015 image edit public AMOS ABI drift " + name)
        pack_into(">H", edited, edits[0]["offset"] + 2, index)
    bankfree=[r for r in walk_tokens(tokens) if r["name"]=="aga bob bank free"]
    if (len(bankfree)!=1 or bankfree[0]["signature"]!="I0"
            or bankfree[0]["instruction"]>=OPEN_GETP
            or bankfree[0]["function"]!=1):
        raise ValueError("G5-015 BankFree public instruction ABI drift")
    pack_into(">H", edited, bankfree[0]["offset"], FREE_STUB)
    for name,_label,signature,_b7,_n in AGBO_API:
        indexes=[row for row in walk_tokens(tokens) if row["name"]==name]
        if (len(indexes)!=1 or indexes[0]["signature"]!=signature
            or indexes[0]["function"]!=1
            or indexes[0]["instruction"]>=OPEN_GETP):
            raise ValueError("G5-015 source B7 image command role/signature drift "+name)
        route_index=dict(zip((a[0] for a in AGBO_API),AGBO_STUBS))[name]
        pack_into(">H",edited,indexes[0]["offset"],route_index)
    blit_rows=[r for r in walk_tokens(tokens) if r["name"]==BLIT_NAME]
    if (len(blit_rows)!=1 or blit_rows[0]["signature"]!=BLIT_SIGNATURE
            or blit_rows[0]["instruction"]!=1
            or blit_rows[0]["function"]>=OPEN_GETP):
        raise ValueError("G5-015 original Bob Blit public function ABI drift")
    pack_into(">H",edited,blit_rows[0]["offset"]+2,BLIT_STUB)
    planes_rows=[r for r in walk_tokens(tokens) if r["name"]=="aga bob planes"]
    if (len(planes_rows)!=1 or planes_rows[0]["signature"]!="00,0"
            or planes_rows[0]["instruction"]!=1
            or planes_rows[0]["function"]>=OPEN_GETP):
        raise ValueError("G5-015 Bob Planes public function ABI drift")
    pack_into(">H",edited,planes_rows[0]["offset"]+2,PLANES_STUB)
    limit_rows=[r for r in walk_tokens(tokens) if r["name"]=="aga limit bob"]
    if (len(limit_rows)!=1 or limit_rows[0]["signature"]!="00,0,0,0,0"
            or limit_rows[0]["instruction"]!=1
            or limit_rows[0]["function"]>=OPEN_GETP):
        raise ValueError("G5-015 Limit Bob public function ABI drift")
    pack_into(">H",edited,limit_rows[0]["offset"]+2,LIMIT_STUB)
    priority_rows=[r for r in walk_tokens(tokens) if r["name"]=="aga bob priority"]
    if (len(priority_rows)!=1 or priority_rows[0]["signature"]!="00"
            or priority_rows[0]["instruction"]!=1
            or priority_rows[0]["function"]>=OPEN_GETP):
        raise ValueError("G5-015 Priority public function ABI drift")
    pack_into(">H",edited,priority_rows[0]["offset"]+2,PRIORITY_STUB)
    flip_rows=[r for r in walk_tokens(tokens) if r["name"]=="aga bob flip"]
    if (len(flip_rows)!=1 or flip_rows[0]["signature"]!="00,0"
            or flip_rows[0]["instruction"]!=1
            or flip_rows[0]["function"]>=OPEN_GETP):
        raise ValueError("G5-015 Flip public function role/signature drift")
    pack_into(">H",edited,flip_rows[0]["offset"]+2,FLIP_STUB)
    col_rows=[r for r in walk_tokens(tokens) if r["name"]=="aga bob col"]
    if (len(col_rows)!=1 or col_rows[0]["signature"]!="00,0,0"
            or col_rows[0]["instruction"]!=1
            or col_rows[0]["function"]>=OPEN_GETP):
        raise ValueError("G5-015 Col function role/signature drift")
    pack_into(">H",edited,col_rows[0]["offset"]+2,COL_STUB)
    old_pc = pc16_displacements(parts)
    new_pc = pc16_displacements(changed)
    for i, value in old_pc.items():
        if new_pc[i] != value + (len(GETP) + 8 + 12 * (len(GETTER_STUBS) + len(EDIT_STUBS) + 1 + len(AGBO_STUBS) + 1 + 1 + 1 + 1 + 1 + 1) if i in refs else 0):
            raise ValueError(f"G5-015 unexpected signed PC16 drift at {i}")
    if (new_pc[OPEN_STUB] != 6 + 12 * (len(GETTER_STUBS)+len(EDIT_STUBS)+1+len(AGBO_STUBS)+1+1+1+1+1+1) or
            [new_pc[i] for i in GETTER_STUBS] != [174,162,150] or
            [new_pc[i] for i in EDIT_STUBS] != [138,126] or
            new_pc[FREE_STUB] != 114 or
            [new_pc[i] for i in AGBO_STUBS] != [102,90,78] or
            new_pc[BLIT_STUB] != 66 or new_pc[PLANES_STUB] != 54 or
             new_pc[LIMIT_STUB] != 42 or new_pc[PRIORITY_STUB] != 30 or
            new_pc[FLIP_STUB] != 18 or new_pc[COL_STUB] != 6 or
            max(map(abs, new_pc.values())) >= 32766):
        raise ValueError("G5-015 Open/old route PC16 displacement invalid")

    result = repack_ap20(previous, bytes(edited), changed, TITLE)
    tk, ps, title = unpack_ap20(result)
    if (tk, ps, title) != (bytes(edited), changed, TITLE):
        raise ValueError("G5-015 HUNK/AP20 roundtrip mismatch")
    closure = inspect_closure(previous, result,
                              native_group=NATIVE_GROUP, open_stub=OPEN_STUB,
                              planes_stub=PLANES_STUB, limit_stub=LIMIT_STUB,
                              priority_stub=PRIORITY_STUB,flip_stub=FLIP_STUB,col_stub=COL_STUB,
                              painter_routes={name:(r["index"],r["new_offset"])
                                              for name,r in painter_routes.items()},
                              b7_source=b7_p5i)
    if (closure["installable"] is not False or
            closure["pending_count"] != 0 or closure["staged_count"] != 24 or
            closure["compatible_count"] != 1):
        raise ValueError("G5-015 incomplete public closure became installable")
    return result, dict(
        status="RAM_SINGLE_015_128_BOB_INTEGRATION_INCOMPLETE",
        sha256=sha256(result).hexdigest(), bytes=len(result),
        sections=len(ps), parent_sha256=PARENT_SHA256,
        native_sha256=sha256(native).hexdigest(),
        source_p5ah_private_stub=P5AH_PRIVATE_STUB,
        source_original_open=(145, 62656),
        open_new_getp=OPEN_GETP, open_new_stub=OPEN_STUB,
        open_new_group=NATIVE_GROUP, open_source_offset=open_offset,
        original_native_sha256=sha256(old_native).hexdigest(),
        open_witness_offset=len(old_native)-len(RJSR),
        getters_source=getter_meta,
        getter_getp=dict(zip((name for name,_,_ in GETTER_FIELDS),GETTER_GETP)),
        getter_stubs=dict(zip((name for name,_,_ in GETTER_FIELDS),GETTER_STUBS)),
        image_edit_source=edit_meta,
        image_edit_getp=dict(zip((name for name,_,_ in EDIT_API),EDIT_GETP)),
        image_edit_stubs=dict(zip((name for name,_,_ in EDIT_API),EDIT_STUBS)),
        bank_free_source=bank_free_meta,
        bank_free_getp=FREE_GETP, bank_free_stub=FREE_STUB,
        agbo_guard_source=agbo_meta,
        agbo_guard_getp={name:i for (name,*_rest),i in zip(AGBO_API,AGBO_GETP)},
        agbo_guard_stubs={name:i for (name,*_rest),i in zip(AGBO_API,AGBO_STUBS)},
        blit_source=blit_meta, blit_getp=BLIT_GETP, blit_stub=BLIT_STUB,
        planes_public_getp=PLANES_GETP, planes_public_stub=PLANES_STUB,
        limit_public_getp=LIMIT_GETP, limit_public_stub=LIMIT_STUB,
        priority_public_getp=PRIORITY_GETP, priority_public_stub=PRIORITY_STUB,
        flip_public_getp=FLIP_GETP, flip_public_stub=FLIP_STUB,
        col_public_getp=COL_GETP, col_public_stub=COL_STUB,
        col_public_mode123="SOURCE_MIRRORED_CPU_STAGED; GATES_B_C_PENDING",
        priority_private_source=priority_meta,
        priority_private_paint=priority_paint_meta,
        priority_private_update=priority_update_meta,
        priority_private_swap=priority_swap_meta,
        priority_private_mode=priority_mode_meta,
        priority_private_dispatch=priority_dispatch_meta,
        auto_mode_private_source=auto_mode_meta,
        p5x_priority_swap_source_patch=p5x_priority_swap_meta,
        p5x_b7_delta_source_patch=p5x_b7_delta_meta,
        p5tb_chip_scope_end_guard_source=p5tb_chip_guard_meta,
        public_painter_routes=painter_routes,
        limit_bob_private_source=limit_bob_meta,
        limit_intersection_private_source=limit_intersection_meta,
        limit_context_private_source=limit_context_meta,
        limit_b7_scope_source=b7_scope_meta,
        flip_b7_scope_source=flip_b7_scope_meta,
        source_p5s_args=provenance["source_p5s_args"],
        planes_128_private_source=planes_128_meta,
        col_pair_128_private_source=col_pair_meta,
        flip_128_private_source=flip_128_meta,
        flip_draw_read_private_source=flip_draw_read_meta,
        flip_b7_serial_private_source=flip_serial_meta,
        flip_priority_link=flip_priority_link_meta,
        flip_hotspot_128_private_source=flip_hotspot_meta,
        flip_pixels_128_private_source=flip_pixels_meta,
        flip_p0j_chip_private_source=flip_p0j_chip_meta,
        flip_chip_retire_private_source=flip_chip_retire_meta,
        flip_source_readonly_private_source=flip_ro_meta,
        flip_source_origin_private_source=flip_origin_meta,
        col_source_origin_private_source=col_origin_meta,
        flip_source_to_chip_private_source=flip_chain_meta,
        col_wide_mask_128_private_source=col_wide_meta,
        col_pair_wide_128_private_source=col_pair_wide_meta,
        col_pair_chip_128_private_source=col_pair_chip_meta,
        col_pair_geometry_128_private_source=col_geometry_meta,
        col_flip_projection_private_source=col_projection_meta,
        col_flip_kernel_private_source=col_mask_meta,
        col_flip_atomic_private_source=col_atomic_meta,
        col_amos_abi_128_private_source=col_amos_abi_meta,
        flip_b7_guard_source=flip_b7_guard_meta,
        rebased_owner_refs=sorted(refs),
        signed_pc16_max=max(map(abs, new_pc.values())),
        bob_limit=LIMIT, owner_allocation_bytes=TABLE_BYTES,
        signatures=119, closure=closure, installable=False,
        gates="RAM source/HUNK/CPU-dispatch only; no real B/C/D/DMA",
    )


def build(vasm: Path, reference_alpha14: Path, *, return_image: bool = False):
    parent, report = build_p4b(vasm, reference_alpha14, return_image=True)
    image, meta = stage(parent, report)
    return (image, meta) if return_image else meta


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--reference-alpha14", type=Path, required=True)
    args = parser.parse_args()
    print("G5_015_SINGLE_128_BOB_RAM_CANDIDATE_UNQUALIFIED",
          build(args.vasm, args.reference_alpha14), flush=True)
