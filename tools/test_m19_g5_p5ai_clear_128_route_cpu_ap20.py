#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ai source HUNK and MC68020 AP20 dispatch for 128 Bob Clear.

This tests the source-correct P5lo entry address and dispatcher under two
relocations. It does NOT run the actual graphics Clear or AMOS Compiler.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect, parse, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ah_rjsr_witness_b7_in_memory import stage as stage_p5ah
from build_m19_g5_p5ai_clear_128_route_in_memory import (
    stage, PARENT_SHA256, PARENT_SECTIONS, NEW_CLEAR_STUB,
    NEW_NATIVE_GROUP, PRIVATE_STUB, OLD_PRIVATE_STUB,
)
from m19_g5_b7_128_dependency_audit import audit as dependency_audit
from test_m19_p0j_public_draw_gate_a import dispatch_models


def check(vasm: Path, reference: Path) -> int:
    parent, source = build_p4b(vasm, reference, return_image=True)
    before, base = stage_p5ah(parent, source)
    assert sha256(before).hexdigest() == PARENT_SHA256
    image, meta = stage(parent, source)
    assert sha256(image).hexdigest() == meta["sha256"]
    assert image == stage(parent, source)[0]
    assert meta["installable"] is False and meta["legacy_64_blockers"] == 10
    assert meta["signatures"] == 119 and meta["sections"] == PARENT_SECTIONS + 1
    old_tokens, old_parts, _ = unpack_ap20(before)
    new_tokens, new_parts, _ = unpack_ap20(image)
    assert new_parts[NEW_NATIVE_GROUP] == old_parts[NEW_CLEAR_STUB]
    assert new_parts[NEW_NATIVE_GROUP].startswith(DISPATCH_V2)
    assert len(new_parts) == PARENT_SECTIONS + 1
    assert sha256(new_parts[NEW_NATIVE_GROUP]).hexdigest() == meta["native_sha256"]
    old_rows = inspect(parse(before))["tokens"]
    new_rows = inspect(parse(image))["tokens"]
    assert len(old_rows) == len(new_rows)
    assert [(r["name"], r["signature"]) for r in old_rows] == [
        (r["name"], r["signature"]) for r in new_rows]
    assert sum(bool(r["signature"]) for r in walk_tokens(new_tokens)) == 119
    old_clear = [r for r in walk_tokens(old_tokens) if r["name"] == "aga bob clear"]
    new_clear = [r for r in walk_tokens(new_tokens) if r["name"] == "aga bob clear"]
    assert len(old_clear) == len(new_clear) == 1
    assert (old_clear[0]["signature"], old_clear[0]["instruction"]) == ("0", 1)
    assert new_clear[0]["function"] == NEW_CLEAR_STUB
    assert old_clear[0]["function"] == meta["clear_function_old_index"]
    assert new_clear[0]["instruction"] == old_clear[0]["instruction"]
    assert new_parts[old_clear[0]["function"]] == old_parts[old_clear[0]["function"]]
    assert (unpack_from(">HH", new_parts[NEW_CLEAR_STUB], 2) ==
            (NEW_NATIVE_GROUP, meta["clear_native_offset"]))
    assert new_parts[NEW_CLEAR_STUB][:2] == RBSR
    assert new_parts[NEW_NATIVE_GROUP][meta["clear_native_offset"]:
           meta["clear_native_offset"] + 4] == bytes.fromhex("48e7fffe")
    assert dispatch_models(new_parts, NEW_NATIVE_GROUP,
                           meta["clear_native_offset"], NEW_CLEAR_STUB) == 2

    refs = {OLD_PRIVATE_STUB, PRIVATE_STUB, *base["public_routes"].values()}
    assert sorted(refs) == meta["rebased_owner_refs"]
    for i, old in enumerate(old_parts):
        if i in refs:
            og, oo = unpack_from(">HH", old, 2)
            ng, no = unpack_from(">HH", new_parts[i], 2)
            assert (og, ng, oo, no) == (NEW_CLEAR_STUB, NEW_NATIVE_GROUP, oo, oo)
            assert new_parts[i][6:] == old[6:]
        elif i == NEW_CLEAR_STUB:
            # The source-native group315 moved byte-exact to group316.
            assert new_parts[NEW_NATIVE_GROUP] == old
        else:
            assert new_parts[i] == old
    old_pc = pc16_displacements(old_parts)
    new_pc = pc16_displacements(new_parts)
    assert all(new_pc[i] == d + (8 if i in refs else 0)
               for i, d in old_pc.items())
    assert new_pc[NEW_CLEAR_STUB] == 6
    assert max(map(abs, new_pc.values())) == meta["signed_pc16_max"] < 32766
    assert unpack_from(">HH", new_parts[12], 2) == (145, 62656)
    assert dependency_audit()["blocker_count"] == 10
    checks = len(old_parts) + len(old_pc) + 52 + 2
    print("G5_P5AI_SEVENTH_CLEAR_128_ROUTE_SOURCE_AP20_PASS", checks,
          dict(sha256=meta["sha256"], bytes=meta["bytes"],
               sections=meta["sections"], route="aga bob clear",
               public_routes_staged=7, dispatch_cpu_models=2,
               native_group=NEW_NATIVE_GROUP,
               original_open_unchanged=True, signatures=119,
               legacy_64_blockers=10, installable=False,
               gates="TARGETED SOURCE/AP20/MC68020; B/C/D/DMA NOT EXECUTED"),
          flush=True)
    return checks


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--vasm", type=Path, required=True)
    p.add_argument("--reference-alpha14", type=Path, required=True)
    a = p.parse_args()
    check(a.vasm, a.reference_alpha14)
