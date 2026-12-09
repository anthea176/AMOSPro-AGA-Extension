#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ai: stage the existing P5lo 128-object Clear as a seventh AP20 route.

RAM ONLY / NOT INSTALLABLE. Work from exact G5-P5ah HUNK, never a Lib
extracted/disassembled into new source. Rebase the six existing public
routes and one private Open relay to the identical co-located group.
Do not change public Open/End, old B8 Clear, any binary on disk, or tests.
Gates B/C and physical DMA remain unqualified; P5lo still requires a
properly completed 128-object Open, not the existing public Open.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ah_rjsr_witness_b7_in_memory import (
    stage as stage_p5ah, PRIVATE_STUB, NEW_P5AA_GROUP,
)
from build_m19_g5_p5aa_colocated_open_128_in_memory import stage as stage_p5aa
from m19_g5_p5aa_colocated_open_128_emit import source_parts
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import ENTRY as CLEAR_ENTRY
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

PARENT_SHA256 = "1132fdf22f5bbebd6c35ac781576c1f99b25f3ef7ff7f211618bd511133e8470"
PARENT_BYTES = 273920
PARENT_SECTIONS = 316
OLD_PRIVATE_STUB = 304  # former P5aa private relay, shifted by P5ad B7 island
NEW_CLEAR_STUB = NEW_P5AA_GROUP
NEW_NATIVE_GROUP = NEW_CLEAR_STUB + 1
RTS = bytes.fromhex("4e75")
TITLE = (b"AMOSPro AGA G5 P5ai seventh Clear route 128 RAM ONLY\0"
         b"$VER: P5ai public Open/End/other 64 consumers unqualified; NOT INSTALLABLE\0")
TITLE += bytes(len(TITLE) & 1)
assert (PRIVATE_STUB, NEW_CLEAR_STUB, NEW_NATIVE_GROUP) == (314, 315, 316)


def stage(parent: bytes, report: dict) -> tuple[bytes, dict]:
    previous, meta = stage_p5ah(parent, report)
    if (len(previous) != PARENT_BYTES or sha256(previous).hexdigest() != PARENT_SHA256
            or meta["installable"] is not False):
        raise ValueError("G5-P5ai exact P5ah parent HUNK changed")
    tokens, parts, _ = unpack_ap20(previous)
    if (len(parts) != PARENT_SECTIONS or
            not parts[NEW_P5AA_GROUP].startswith(DISPATCH_V2)):
        raise ValueError("G5-P5ai parent AP20 shape changed")

    # Re-emit the genuine parameterized P5s source to locate P5lo. The
    # derived target is within the EXISTING native P5ah prefix, not an
    # address calculated from installed memory or an inferred disassembly.
    _, source = stage_p5aa(parent, report)
    p5s, labels, _, _, _, _ = source_parts(source["source_p5s_args"])
    if CLEAR_ENTRY not in labels:
        raise ValueError("G5-P5ai source P5lo Clear 128 absent")
    native_offset = len(DISPATCH_V2) + labels[CLEAR_ENTRY]
    native = parts[NEW_P5AA_GROUP]
    if (native[:len(DISPATCH_V2) + len(p5s)] != DISPATCH_V2 + p5s or
            native_offset & 1 or native_offset >= 65536 or
            native_offset + 8 > len(native)):
        raise ValueError("G5-P5ai Clear source provenance/offset drift")
    # P5lo begins with MOVEM.L, then allocates its private stack frame.
    if native[native_offset:native_offset + 4] != bytes.fromhex("48e7fffe"):
        raise ValueError("G5-P5ai Clear native prologue not expected")

    before = inspect(parse(previous))
    if before["issues"] or token_role_issues(before["tokens"]):
        raise ValueError("G5-P5ai existing API tokens invalid")
    rows = [r for r in walk_tokens(tokens) if r["name"] == "aga bob clear"]
    if (len(rows) != 1 or rows[0]["signature"] != "0" or
            rows[0]["instruction"] != 1 or
            not 1 < rows[0]["function"] < PRIVATE_STUB):
        raise ValueError("G5-P5ai Clear exact public function ABI not verified")
    clear = rows[0]
    old_clear = clear["function"]

    # Eight existing references to group315 are rebased: six public,
    # plus private304 (P5aa) and private314 (P5ae/P5ah). An
    # unrecognized reference is a STOP, not a silently patched call.
    references = {OLD_PRIVATE_STUB, PRIVATE_STUB, *meta["public_routes"].values()}
    if len(references) != 8:
        raise ValueError("G5-P5ai unexpected private/public owner count")
    found = set()
    changed = list(parts)
    for i, part in enumerate(parts):
        if not part.startswith(RBSR):
            continue
        if len(part) not in (8, 12) or part[6:8] != RTS:
            raise ValueError(f"G5-P5ai unexpected RBSR layout at {i}")
        group, offset = unpack_from(">HH", part, 2)
        if group == NEW_P5AA_GROUP:
            if i not in references:
                raise ValueError(f"G5-P5ai undeclared group315 reference {i}")
            changed[i] = RBSR + pack(">HH", NEW_NATIVE_GROUP, offset) + part[6:]
            found.add(i)
    if found != references:
        raise ValueError("G5-P5ai public/private P5ah ownership drift")
    changed.insert(NEW_CLEAR_STUB, RBSR + pack(">HH", NEW_NATIVE_GROUP, native_offset) + RTS)
    if (len(changed) != PARENT_SECTIONS + 1 or
            changed[NEW_NATIVE_GROUP] != native or
            any(changed[i] != part for i, part in enumerate(parts[:PRIVATE_STUB])
                if i not in references)):
        raise ValueError("G5-P5ai existing native/AP20 units changed")

    edited = bytearray(tokens)
    pack_into(">H", edited, clear["offset"] + 2, NEW_CLEAR_STUB)
    old_pc = pc16_displacements(parts)
    new_pc = pc16_displacements(changed)
    for i, dist in old_pc.items():
        if new_pc[i] != dist + (8 if i in references else 0):
            raise ValueError(f"G5-P5ai AP20 PC16 drift at {i}")
    if (new_pc[NEW_CLEAR_STUB] != 6 or
            max(map(abs, new_pc.values())) >= 32766):
        raise ValueError("G5-P5ai signed PC16 out of range")

    image = repack_ap20(previous, bytes(edited), changed, TITLE)
    tk, ps, ttl = unpack_ap20(image)
    if (tk, ps, ttl) != (bytes(edited), changed, TITLE):
        raise ValueError("G5-P5ai HUNK byte roundtrip mismatch")
    after = inspect(parse(image))
    if (after["issues"] or token_role_issues(after["tokens"]) or
            sum(bool(r["signature"]) for r in walk_tokens(tk)) != 119):
        raise ValueError("G5-P5ai AMOS token integrity failure")
    for old, new in zip(before["tokens"], after["tokens"]):
        if (old["name"], old["signature"]) != (new["name"], new["signature"]):
            raise ValueError("G5-P5ai public API name/signature changed")
        for role in ("function", "instruction"):
            expected = (NEW_CLEAR_STUB if old["name"] == "aga bob clear" and
                        role == "function" else old[role])
            if new[role] != expected:
                raise ValueError(f"G5-P5ai unexpected {role} token edit: {old['name']}")
    if unpack_from(">HH", changed[12], 2) != (145, 62656):
        raise ValueError("G5-P5ai original public Open modified")
    if dependency_audit()["blocker_count"] != 10:
        raise ValueError("G5-P5ai historical 64-source blockers missing")
    return image, dict(
        status="RAM_SEVENTH_PUBLIC_CLEAR_128_ROUTE_UNQUALIFIED",
        sha256=sha256(image).hexdigest(), bytes=len(image), sections=len(ps),
        parent_sha256=PARENT_SHA256, native_sha256=sha256(native).hexdigest(),
        clear_function_old_index=old_clear, clear_function_new_index=NEW_CLEAR_STUB,
        clear_group=NEW_NATIVE_GROUP, clear_native_offset=native_offset,
        p5lo_label=CLEAR_ENTRY, rebased_owner_refs=sorted(references),
        signed_pc16_max=max(map(abs, new_pc.values())),
        original_open_function12=(145, 62656),
        previously_staged_routes=meta["public_routes"],
        signatures=119, legacy_64_blockers=10, installable=False,
        gates="Targeted AP20/CPU dispatch only; real Open/B/C/D/DMA NOT EXECUTED",
    )


def build(vasm: Path, reference_alpha14: Path, *, return_image: bool = False):
    parent, report = build_p4b(vasm, reference_alpha14, return_image=True)
    image, meta = stage(parent, report)
    return (image, meta) if return_image else meta


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--vasm", type=Path, required=True)
    p.add_argument("--reference-alpha14", type=Path, required=True)
    a = p.parse_args()
    print("G5_P5AI_PUBLIC_CLEAR_128_RAM_ONLY", build(a.vasm, a.reference_alpha14), flush=True)
