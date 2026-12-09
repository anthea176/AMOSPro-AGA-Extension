#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5v: CPU dispatcher verification of exact G5-P5u AP20 RAM candidate.

Exercise staged Bob/Off/Draw and retained End ARM/Close/Recovery RBSR
from their actual AP20 indices in a modeled interpreter and detached
Compiler dispatcher. This is NOT actual AMOS Runtime or Compiler.
Original native, public and historic resource files remain protected.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect, parse, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import GETP, RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from m19_g5_p5u_p5tb_staged_bob_routes import stage, PUBLIC_STUB_COUNT
from build_m19_g5_p5tb_dirty_ready_end_128_in_memory import (
    link as link_p5tb, STUBS, NEW_GROUP,
)
from m19_g5_public_128_staged_bob_routes import ROUTES
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

EXPECTED_PARENT = "94b55af2897cd25b7045ffef59a75e8a0ac1cec68e332de653b4401e72b512eb"
SHIFT = 5
NATIVE_SOURCE = 263
OLD_PRIVATE_END_GROUP = NEW_GROUP
NEW_PRIVATE_END_GROUP = OLD_PRIVATE_END_GROUP + SHIFT
STAGED_BOB_GROUP = NATIVE_SOURCE + SHIFT
STAGED = {"aga bob": 264, "aga bob off": 266, "aga bob draw": 267}


def verify(parent: bytes, report: dict) -> int:
    candidate, meta = stage(parent, report)
    assert meta["sha256"] == EXPECTED_PARENT
    assert sha256(candidate).hexdigest() == EXPECTED_PARENT
    assert meta["installable"] is False
    old_image, old_meta = link_p5tb(parent, report)
    old_tokens, old_parts, _ = unpack_ap20(old_image)
    tokens, parts, _ = unpack_ap20(candidate)
    assert len(parts) == len(old_parts) + SHIFT == 298
    assert parts[:PUBLIC_STUB_COUNT] == old_parts[:PUBLIC_STUB_COUNT]
    assert parts[STAGED_BOB_GROUP] == old_parts[NATIVE_SOURCE]
    assert parts[NEW_PRIVATE_END_GROUP] == old_parts[OLD_PRIVATE_END_GROUP]
    assert parts[STAGED_BOB_GROUP].startswith(DISPATCH_V2)
    assert parts[NEW_PRIVATE_END_GROUP].startswith(DISPATCH_V2)
    assert inspect(parse(old_image))["issues"] == []
    assert inspect(parse(candidate))["issues"] == []
    assert len([r for r in walk_tokens(tokens) if r["signature"]]) == 119
    displacement = pc16_displacements(parts)
    assert displacement and max(map(abs, displacement.values())) == 32416
    checks = 12

    # Every old non-public RBSR still dispatches to the same native
    # bytes after section renumbering. This covers all private helpers,
    # not just the three End-related stubs.
    legacy_private = 0
    for old_idx in range(PUBLIC_STUB_COUNT, len(old_parts)):
        original = old_parts[old_idx]
        new_idx = old_idx + (SHIFT if old_idx >= NATIVE_SOURCE else 0)
        mapped = parts[new_idx]
        if original.startswith(RBSR):
            old_group, old_offset = unpack_from(">HH", original, 2)
            group, offset = unpack_from(">HH", mapped, 2)
            assert group == old_group + (SHIFT if old_group >= NATIVE_SOURCE else 0)
            assert offset == old_offset
            assert 0 <= offset < len(parts[group]) - len(DISPATCH_V2)
            assert abs(displacement[new_idx]) < 32766
            legacy_private += 1
        else:
            assert mapped == original
        checks += 1

    # Execute the actual final candidate's AP20 interpreter BSR.W and
    # Compiler-style detached dispatch for the public three routes.
    bob_models = 0
    for name, signature, role, _ in ROUTES:
        index = STAGED[name]
        rows = [r for r in walk_tokens(tokens)
                if r["name"] == name and r["signature"] == signature]
        assert len(rows) == 1 and rows[0][role] == index
        assert rows[0]["function" if role == "instruction" else "instruction"] == 1
        assert parts[index].startswith(RBSR)
        group, offset = unpack_from(">HH", parts[index], 2)
        assert group == STAGED_BOB_GROUP
        assert parts[group] == old_parts[NATIVE_SOURCE]
        if signature[1:]:
            assert parts[index - 1] == GETP
        bob_models += dispatch_models(parts, group, offset, index)
        checks += 5

    # End ARM, explicit Close, and post-End recovery must still jump
    # into the exact third source-native group after index translation.
    end_models = 0
    for label, old_idx in STUBS:
        idx = old_idx + SHIFT
        assert parts[idx].startswith(RBSR)
        group, offset = unpack_from(">HH", parts[idx], 2)
        assert group == NEW_PRIVATE_END_GROUP
        assert offset == old_meta["entry_offsets"][label]
        end_models += dispatch_models(parts, group, offset, idx)
        checks += 5

    # A deliberately partial public 128 binding is never authorized for
    # delivery, even when both CPU dispatch layouts succeed.
    blockers = dependency_audit()
    assert blockers["blocker_count"] == 10
    assert blockers["decision"] == "BLOCKED_PUBLIC_128"
    assert tokens != old_tokens  # exactly the three staged tokens only
    assert legacy_private >= 6
    checks += 5

    print("G5_P5V_P5U_INTERPRETER_COMPILER_DISPATCH_MODELS_PASS",
          checks, dict(
              candidate_sha256=meta["sha256"], bytes=len(candidate),
              sections=len(parts), signatures=119,
              staged_bob_indices=STAGED,
              tested_private_end_stubs=[i+SHIFT for _, i in STUBS],
              legacy_private_relocations=legacy_private,
              cpu_dispatch_models=bob_models+end_models,
              max_pc16=max(map(abs, displacement.values())),
              blockers=10, installable=False,
              Gate_A="TARGETED AP20/CPU ONLY",
              Gate_B_C_D="NOT EXECUTED", hardware_DMA="NOT EXECUTED"),
          flush=True)
    return checks


def check(vasm: Path, reference: Path) -> int:
    parent, report = build_p4b(vasm, reference, return_image=True)
    return verify(parent, report)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--vasm", type=Path, required=True)
    p.add_argument("--reference-alpha14", type=Path, required=True)
    args = p.parse_args()
    check(args.vasm, args.reference_alpha14)
