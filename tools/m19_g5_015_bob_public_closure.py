#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One fail-closed public-command closure inventory for G5 / version 0.15.

The 128-Bob limit is a FINAL USER-APPROVED functional limit, NOT a
placeholder for 256 or a dynamically sized replacement. This inventory
covers ALL 22 Bob commands (manual 062..083), Screen Open/Close and Swap.

An old 64-source file existing in the repo is not itself proof that an
obsolete route remains live. Conversely, routing six Bob entries to P5d
does NOT prove the other sixteen entries are integrated: none may be
silently omitted or counted as ready. This is a RAM source/AP20 inspection,
NOT a Runtime/Compiler/OS/DMA certification.
"""
from __future__ import annotations

from struct import unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_relocation import RBSR, unpack_ap20
from m19_g5_b7_128_dependency_audit import audit as historical_audit

LIMIT = 128
SLOT_BYTES = 24
TABLE_BYTES = 3072
assert LIMIT * SLOT_BYTES == TABLE_BYTES

# Exact public API names, numbered 062..083 in the alpha.14 FR manual.
BOB_COMMANDS = (
    "aga bob bank",
    "aga bob bank free",
    "get aga bob",
    "make aga bob mask",
    "no aga bob mask",
    "aga bob blit",
    "aga bob",
    "aga bob off",
    "aga bob draw",
    "aga bob clear",
    "aga bob update",
    "aga bob priority",
    "aga limit bob",
    "aga del bob",
    "aga ins bob",
    "aga bob col",
    "aga bob flip",
    "aga bob planes",
    "aga bob auto update",
    "aga x bob",
    "aga y bob",
    "aga i bob",
)
SCREEN_COMMANDS = ("aga screen open", "aga screen close", "aga swap")
PUBLIC_COMMANDS = BOB_COMMANDS + SCREEN_COMMANDS

# These routes are ONLY source-staged to the common P5 owner; they are
# NOT an authorization to expose a partial 128-object public library.
STAGED_ROUTE_NAMES = (
    "aga bob", "aga bob off", "aga bob draw", "aga bob clear",
    "aga bob update", "aga bob auto update",
    "aga screen open", "aga screen close", "aga swap",
    "aga x bob", "aga y bob", "aga i bob",
    "aga del bob", "aga ins bob",
    "aga bob bank free",
    "get aga bob", "make aga bob mask", "no aga bob mask",
    "aga bob blit",
    "aga bob planes",
    "aga limit bob",
    "aga bob priority",
    "aga bob flip",
    "aga bob col",
)
# The original P0a Bank selector touches AMOS AGBO and the SOURCE B7
# bank_active_state, not a 64-object table. P5k reads EXACTLY that B7
# state, source-verified and MC68020-tested in test_m19_g5_p5k_ap20_private_cpu.py.
# A compatible original route does NOT become an extra P5 native route.
COMPATIBLE_NAMES = ("aga bob bank",)
PENDING_NAMES = tuple(n for n in PUBLIC_COMMANDS
                      if n not in STAGED_ROUTE_NAMES + COMPATIBLE_NAMES)

def _role(row: dict) -> tuple[str, int]:
    instruction, function = row["instruction"], row["function"]
    if instruction != 1 and function == 1:
        return "instruction", instruction
    if function != 1 and instruction == 1:
        return "function", function
    raise ValueError(f"G5-015 ambiguous AMOS public token role: {row['name']}")

def inspect_closure(prior: bytes, candidate: bytes, *,
                    native_group: int, open_stub: int, planes_stub: int, limit_stub: int,
                    priority_stub: int, flip_stub: int, col_stub: int,
                    painter_routes:dict[str,tuple[int,int]]|None=None,
                    b7_source:dict[str,int]|None=None) -> dict:
    old_tokens, old_parts, _ = unpack_ap20(prior)
    tokens, parts, _ = unpack_ap20(candidate)
    old = inspect(parse(prior))
    current = inspect(parse(candidate))
    for result in (old, current):
        if result["issues"] or token_role_issues(result["tokens"]):
            raise ValueError("G5-015 invalid AMOS public token metadata")
    prior_rows = list(walk_tokens(old_tokens))
    new_rows = list(walk_tokens(tokens))
    if (len(prior_rows) != len(new_rows) or
            [(r["name"], r["signature"]) for r in prior_rows] !=
            [(r["name"], r["signature"]) for r in new_rows] or
            sum(bool(r["signature"]) for r in new_rows) != 119):
        raise ValueError("G5-015 changed AMOS names, signatures, or count")

    if (len(BOB_COMMANDS) != 22 or len(PUBLIC_COMMANDS) != 25 or
            len(STAGED_ROUTE_NAMES) != 24 or len(COMPATIBLE_NAMES) != 1 or
            len(PENDING_NAMES) != 0 or
            len(set(PUBLIC_COMMANDS)) != 25):
        raise ValueError("G5-015 manual command closure drift")

    old_by_name = {}
    new_by_name = {}
    for row in prior_rows:
        old_by_name.setdefault(row["name"], []).append(row)
    for row in new_rows:
        new_by_name.setdefault(row["name"], []).append(row)
    # Accept no omitted/renamed public Bob token. Do not infer completion
    # from the historical 10-source list or from token counts alone.
    if any(len(old_by_name.get(name, [])) != 1 or
           len(new_by_name.get(name, [])) != 1 for name in PUBLIC_COMMANDS):
        raise ValueError("G5-015 public Bob/Screen/Swap token missing or overloaded")

    # Original Bank selector remains unchanged; a B7 change is allowed
    # ONLY when independently re-emitted from the exact source clip hook.
    if parts[249]!=old_parts[249]:
        if b7_source is None:
            raise ValueError("G5-015 missing B7 source proof")
        from m19_g5_015_limit_b7_scope_emit import emit as emit_scope
        from m19_g5_015_flip_b7_scope_emit import emit as emit_flip_scope
        limit_only,scope=emit_scope(old_parts[249],b7_source)
        expected,flip_scope=emit_flip_scope(
            limit_only,b7_source,limit_scope_meta=scope)
        if (parts[249]!=expected
                or not scope["original_blitter"]
                or not flip_scope["entry_join_p0d"]
                or not flip_scope["original_36B_rechecked"]
                or flip_scope["patch_bytes"]!=10
                or flip_scope["installable"] is not False):
            raise ValueError("G5-015 B7 Limit/P0d Flip dual source proof mismatch")
    routes, compatible, pending = {}, {}, {}
    for name in PUBLIC_COMMANDS:
        prev, cur = old_by_name[name][0], new_by_name[name][0]
        old_role, old_index = _role(prev)
        role, index = _role(cur)
        if role != old_role:
            raise ValueError("G5-015 public function/instruction ABI drift " + name)
        if name in STAGED_ROUTE_NAMES:
            if (index >= len(parts) or
                    not parts[index].startswith(RBSR) or
                    unpack_from(">H", parts[index], 2)[0] != native_group):
                raise ValueError("G5-015 staged 128 route has foreign root " + name)
            if name == "aga screen open" and index != open_stub:
                raise ValueError("G5-015 Open did not bind exact shared-owner stub")
            if name == "aga bob planes" and (index != planes_stub or
                    role != "function" or cur["signature"] != "00,0"):
                raise ValueError("G5-015 Planes must bind source P5d/B8 public function")
            if name == "aga limit bob" and (index != limit_stub or
                    role != "function" or cur["signature"] != "00,0,0,0,0"):
                raise ValueError("G5-015 Limit must bind source P5lb/B8 public function")
            if name == "aga bob priority" and (index != priority_stub or
                    role != "function" or cur["signature"] != "00"):
                raise ValueError("G5-015 Priority must bind P5lb/B8 mode setter")
            if name == "aga bob flip" and (index != flip_stub or
                    role != "function" or cur["signature"] != "00,0"):
                raise ValueError("G5-015 Flip must bind source P5d/B8 128 setter")
            if name == "aga bob col" and (index != col_stub or
                    role != "function" or cur["signature"] != "00,0,0"):
                raise ValueError("G5-015 Col must bind guarded P0f/P0j/P2a function")
            if name in ("aga bob draw","aga bob update"):
                expected=(painter_routes or {}).get(name)
                if (expected is None or cur["signature"]!="0" or
                        role!="function" or
                        (index,unpack_from(">H",parts[index],4)[0])!=expected):
                    raise ValueError("G5-015 public Draw/Update not using source sorted B7 "+name)
            routes[name] = dict(role=role, old_index=old_index, new_index=index)
        elif name in COMPATIBLE_NAMES:
            if (cur != prev or index >= len(parts)
                    or index >= len(old_parts) or
                    parts[index] != old_parts[index]):
                raise ValueError("G5-015 original P0a bank selector or B7 source changed")
            if not parts[index].startswith(RBSR):
                raise ValueError("G5-015 original P0a bank selector RBSR missing")
            bank_group,bank_offset=unpack_from(">HH",parts[index],2)
            if bank_group != 249:
                raise ValueError("G5-015 Bank selector no longer points at B7 group249")
            compatible[name] = dict(
                role=role, original_index=index,
                b7_native_group=bank_group, b7_native_offset=bank_offset,
                proof="Unchanged P0a Bank selector, source B7 state used by P5k; linked MC68020 test",
            )
        else:
            if cur != prev or index >= len(parts):
                raise ValueError("G5-015 legacy auxiliary API unexpectedly changed " + name)
            pending[name] = dict(role=role, still_legacy_index=index)
    if (len(routes) != 24 or len(compatible) != 1 or len(pending) != 0 or
            len(routes) + len(compatible) + len(pending) != len(PUBLIC_COMMANDS)):
        raise ValueError("G5-015 no untracked Bob API is permitted")
    if len(old_parts) >= len(parts):
        raise ValueError("G5-015 AP20 candidate did not extend source parent")

    historical = historical_audit()
    if (historical["decision"] != "BLOCKED_PUBLIC_128" or
            historical["blocker_count"] != 10):
        raise ValueError("G5-015 historical 64-source audit must not disappear")
    return dict(
        status="PARTIAL_PUBLIC_ROUTE_STAGING_NOT_INSTALLABLE",
        capacity=LIMIT, allocation_bytes=TABLE_BYTES,
        bob_commands=len(BOB_COMMANDS), related_screen_commands=len(SCREEN_COMMANDS),
        staged_count=len(routes), compatible_count=len(compatible),
        pending_count=len(pending),
        staged=routes, compatible=compatible, pending=pending,
        public_sorted_draw_update=True,
        public_col_flip_modes_123="REFUSED (-1) rather than false unmirrored hit",
        all_25_ap20_routes_present=True,
        source_64_family_count=historical["blocker_count"],
        open_end_real=False, compiler_relocation_real=False,
        integrated_gate_a=False, runtime_gate_b=False,
        compiler_gate_c=False, amiga_gate_d=False, physical_dma_proven=False,
        installable=False,
        reason="All 25 AMOS routes source-staged but Col still refuses Flip 1..3; mirrored collision, P5x AutoUpdate/End, B/C/D/DMA remain unqualified",
    )
