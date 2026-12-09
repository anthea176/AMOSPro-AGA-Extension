#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ab: source-exact six-token AP20 routing to ONE P5aa owner.

Native CPU dispatch is modeled in two placements, not AMOS Runtime or
a real AMOS Compiler executable. This RAM image stays NON INSTALLABLE.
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
from build_m19_g5_p5aa_colocated_open_128_in_memory import (
    stage as stage_p5aa,
)
from build_m19_g5_p5ab_six_public_routes_one_root_in_memory import (
    stage, ROUTES, P5AA_SHA256, P5AA_SECTIONS,
    INSERT_AT, ISLAND_SIZE, PRIVATE_STUB, NEW_NATIVE_GROUP,
)
from m19_g5_p5aa_colocated_open_128_emit import emit, ENTRY
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit


def check(vasm: Path, reference: Path) -> int:
    parent, report = build_p4b(vasm, reference, return_image=True)
    before, prior = stage_p5aa(parent, report)
    assert len(unpack_ap20(before)[1]) == P5AA_SECTIONS
    assert sha256(before).hexdigest() == P5AA_SHA256
    image, meta = stage(parent, report)
    assert image == stage(parent, report)[0]
    assert sha256(image).hexdigest() == meta["sha256"]
    assert meta["installable"] is False and meta["legacy_64_blockers"] == 10
    assert meta["co_located_group"] == NEW_NATIVE_GROUP == 313
    assert meta["signatures"] == 119
    assert len(meta["routes"]) == len(ROUTES) == 6
    checks = 13

    old_tk, old_parts, _ = unpack_ap20(before)
    tk, parts, _ = unpack_ap20(image)
    assert len(parts) == P5AA_SECTIONS + ISLAND_SIZE == 314
    assert parts[:PRIVATE_STUB] == old_parts[:PRIVATE_STUB]
    assert parts[NEW_NATIVE_GROUP] == old_parts[INSERT_AT]
    assert all(parts[i] == old_parts[i] for i in range(PRIVATE_STUB))
    assert parts[NEW_NATIVE_GROUP].startswith(DISPATCH_V2)
    native, labels, source = emit(prior["source_p5s_args"])
    assert parts[NEW_NATIVE_GROUP] == DISPATCH_V2 + native
    assert sha256(native).hexdigest() == meta["co_located_native_sha256"]
    assert unpack_from(">HH", parts[PRIVATE_STUB], 2) == (
        NEW_NATIVE_GROUP, labels[ENTRY])
    checks += PRIVATE_STUB + 8

    old_rows = inspect(parse(before))["tokens"]
    new_rows = inspect(parse(image))["tokens"]
    assert len(old_rows) == len(new_rows)
    assert len([r for r in walk_tokens(tk) if r["signature"]]) == 119
    assert [(r["name"], r["signature"]) for r in old_rows] == [
        (r["name"], r["signature"]) for r in new_rows]
    assert [r["name"] for r in old_rows] == [r["name"] for r in new_rows]
    old_open = [r for r in walk_tokens(old_tk) if r["name"] == "aga screen open"]
    new_open = [r for r in walk_tokens(tk) if r["name"] == "aga screen open"]
    assert old_open == new_open and len(new_open) == 1
    assert new_open[0]["function"] == 12
    assert unpack_from(">HH", parts[12], 2) == (145, 62656)
    checks += 9

    targets = set()
    direct_cpu_dispatches = 0
    for name, signature, role, label, old_index in ROUTES:
        mapped = meta["routes"][name]
        assert mapped["old"] == old_index
        assert mapped["signature"] == signature and mapped["role"] == role
        assert mapped["label"] == label and mapped["native_offset"] == labels[label]
        index = mapped["new"]
        assert INSERT_AT <= index < NEW_NATIVE_GROUP
        assert parts[index][:2] == RBSR
        group, offset = unpack_from(">HH", parts[index], 2)
        assert (group, offset) == (NEW_NATIVE_GROUP, labels[label])
        targets.add(group)
        if signature[1:]:
            assert parts[index - 1] == GETP
        old = [r for r in walk_tokens(old_tk)
               if r["name"] == name and r["signature"] == signature]
        new = [r for r in walk_tokens(tk)
               if r["name"] == name and r["signature"] == signature]
        assert len(old) == len(new) == 1
        assert old[0][role] == old_index and new[0][role] == index
        inverse = "instruction" if role == "function" else "function"
        assert old[0][inverse] == new[0][inverse] == 1
        assert parts[old_index] == old_parts[old_index]
        # Real MC68020 dispatcher model in two relocations. The
        # 32K+ offsets of P5z must be interpreted as UWORD.
        count = dispatch_models(parts, group, offset, index)
        assert count == 2
        direct_cpu_dispatches += count
        checks += 12 + count
    assert targets == {NEW_NATIVE_GROUP} and direct_cpu_dispatches == 12
    assert all(mapped["new"] != mapped["old"] for mapped in meta["routes"].values())

    before_pc = pc16_displacements(old_parts)
    after_pc = pc16_displacements(parts)
    assert all(after_pc[i] == v for i, v in before_pc.items()
               if i != PRIVATE_STUB)
    assert after_pc[PRIVATE_STUB] == (
        before_pc[PRIVATE_STUB] +
        sum(len(parts[i]) for i in range(INSERT_AT, NEW_NATIVE_GROUP)))
    assert max(map(abs, after_pc.values())) == meta["signed_pc16_max"] < 32766
    assert dependency_audit()["blocker_count"] == 10
    checks += len(before_pc) + 5

    print("G5_P5AB_SIX_PUBLIC_ROUTES_ONE_OWNER_AP20_RAM_PASS",
          checks, dict(
              sha256=meta["sha256"], bytes=meta["bytes"],
              sections=meta["sections"], native_sha256=source["sha256"],
              native_group=NEW_NATIVE_GROUP, route_count=6,
              dispatch_models=direct_cpu_dispatches,
              old_open=dict(index=12, group=145, offset=62656),
              original_native_units_preserved=True,
              signatures=119, legacy_64_blockers=10,
              gates="TARGETED AP20/MC68020 ONLY; B/C/D/DMA NOT EXECUTED",
              installable=False,
          ), flush=True)
    return checks


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--vasm", type=Path, required=True)
    p.add_argument("--reference-alpha14", type=Path, required=True)
    a = p.parse_args()
    check(a.vasm, a.reference_alpha14)
