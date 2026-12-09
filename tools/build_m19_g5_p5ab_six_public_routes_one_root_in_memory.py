#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ab: route SIX already-staged public APIs to ONE P5aa native root.

RAM ONLY / NOT INSTALLABLE. The original Open (function12/group145) and
the ten historical 64-slot consumer families are NOT generalized.
A new near-native GetP/RBSR island is inserted BEFORE the immutable
P5aa co-located group. This avoids signed PC16 reach from early public
stubs and preserves each AMOS instruction/function signature.
No native emitter bytes, original public stubs, dist/ or tests/current/
are modified. P5aa's private stub is rebased to the relocated group.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import GETP, RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5aa_colocated_open_128_in_memory import (
    stage as stage_p5aa, PRIVATE_STUB, NATIVE_GROUP,
    SOURCE_P5S_GROUP, SOURCE_P5Z_GROUP,
)
from m19_g5_p5aa_colocated_open_128_emit import emit, source_parts, ENTRY
from m19_g5_public_128_staged_bob_routes import ROUTES as BOB_ROUTES
from m19_g5_p5x_auto_update_swap_128_emit import MODE, SWAP
from m19_g5_p5y_public_close_128_emit import ENTRY as CLOSE
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5AA_SHA256 = "9e771709cfb701282ab176c900d478f23b663c71a4392b7c0b2ba265e9164936"
P5AA_BYTES = 272688
P5AA_SECTIONS = 305
RTS = bytes.fromhex("4e75")
# name, exact AMOS signature, role, co-located SOURCE label, pinned P5z stage
ROUTES = tuple(
    (name, signature, role, "p5s_" + label, old)
    for (name, signature, role, label), old in
    zip(BOB_ROUTES, (264, 266, 267))
) + (
    ("aga bob auto update", "00", "function", "p5z_" + MODE, 299),
    ("aga swap", "0", "function", "p5z_" + SWAP, 300),
    ("aga screen close", "I", "instruction", "p5z_" + CLOSE, 301),
)
ROUTE_COUNT = 6
INSERT_AT = NATIVE_GROUP
ISLAND_SIZE = len(ROUTES) + sum(bool(sig[1:]) for _, sig, _, _, _ in ROUTES)
NEW_NATIVE_GROUP = INSERT_AT + ISLAND_SIZE
TITLE = (b"AMOSPro AGA G5 P5ab SIX ROUTES ONE SOURCE ROOT RAM ONLY\0"
         b"$VER: P5ab public Open/End NOT unified; NOT INSTALLABLE\0")
TITLE += bytes(len(TITLE) & 1)
assert len(ROUTES) == ROUTE_COUNT and ISLAND_SIZE == 9
assert (PRIVATE_STUB, INSERT_AT, NEW_NATIVE_GROUP) == (303, 304, 313)


def stage(parent: bytes, report: dict) -> tuple[bytes, dict]:
    base, previous = stage_p5aa(parent, report)
    if (len(base) != P5AA_BYTES or sha256(base).hexdigest() != P5AA_SHA256
            or previous["installable"] is not False):
        raise ValueError("G5-P5ab pinned P5aa source HUNK parent drift")
    tokens, parts, _ = unpack_ap20(base)
    if (len(parts) != P5AA_SECTIONS or
            not parts[INSERT_AT].startswith(DISPATCH_V2) or
            not parts[PRIVATE_STUB].startswith(RBSR)):
        raise ValueError("G5-P5ab pinned co-located AP20 layout drift")

    native, labels, meta = emit(previous["source_p5s_args"])
    p5s, _, p5z, _, _, _ = source_parts(previous["source_p5s_args"])
    if (parts[INSERT_AT] != DISPATCH_V2 + native or
            not native.startswith(p5s + p5z) or
            len(parts[INSERT_AT]) >= MAX_UNIT_BYTES or
            labels[ENTRY] != previous["entry"]):
        raise ValueError("G5-P5ab native P5aa bytes/labels not source exact")

    old_stub = parts[PRIVATE_STUB]
    if (len(old_stub) != 8 or old_stub[6:8] != RTS or
            unpack_from(">HH", old_stub, 2) != (INSERT_AT, labels[ENTRY])):
        raise ValueError("G5-P5ab original private Open relay drift")
    # No other original RBSR may refer to the group being relocated.
    for i, part in enumerate(parts[:PRIVATE_STUB]):
        if part.startswith(RBSR) and unpack_from(">H", part, 2)[0] == INSERT_AT:
            raise ValueError(f"G5-P5ab unexpected owner of old group304: {i}")

    original = inspect(parse(base))
    if original["issues"] or token_role_issues(original["tokens"]):
        raise ValueError("G5-P5ab parent AMOS token metadata invalid")
    edited = bytearray(tokens)
    island: list[bytes] = []
    binding: dict[str, dict] = {}
    for name, signature, role, label, old_index in ROUTES:
        matches = [row for row in walk_tokens(tokens)
                   if row["name"] == name and row["signature"] == signature]
        if len(matches) != 1:
            raise ValueError(f"G5-P5ab ambiguous AMOS token {name}/{signature}")
        row = matches[0]
        other = "function" if role == "instruction" else "instruction"
        if row[other] != 1 or row[role] != old_index:
            raise ValueError(f"G5-P5ab unexpected staged token role {name}")
        if (label not in labels or labels[label] & 1 or
                labels[label] < 0 or labels[label] > 65535):
            raise ValueError(f"G5-P5ab missing/unaligned native source label {label}")
        old_part = parts[old_index]
        if (not old_part.startswith(RBSR) or
                len(old_part) not in (8, 12) or old_part[6:8] != RTS):
            raise ValueError(f"G5-P5ab former public RBSR unverified {name}")
        src_group = SOURCE_P5S_GROUP if label.startswith("p5s_") else SOURCE_P5Z_GROUP
        src_offset = labels[label] if src_group == SOURCE_P5S_GROUP else labels[label] - len(p5s)
        if unpack_from(">HH", old_part, 2) != (src_group, src_offset):
            raise ValueError(f"G5-P5ab native provenance mismatch for {name}")

        # Match the existing proven GetP convention: this entry has
        # arguments when the signature carries more than its role char.
        if signature[1:]:
            island.append(GETP)
        new_index = INSERT_AT + len(island)
        island.append(RBSR + pack(">HH", NEW_NATIVE_GROUP, labels[label]) + RTS)
        pack_into(">H", edited, row["offset"] + (2 if role == "function" else 0),
                  new_index)
        binding[name] = dict(
            role=role, signature=signature, old=old_index, new=new_index,
            label=label, native_offset=labels[label],
            old_group=src_group, old_offset=src_offset,
        )
    if len(island) != ISLAND_SIZE or len(binding) != ROUTE_COUNT:
        raise ValueError("G5-P5ab GetP/RBSR island shape changed")

    rebased_private = RBSR + pack(">HH", NEW_NATIVE_GROUP, labels[ENTRY]) + RTS
    changed = [*parts[:PRIVATE_STUB], rebased_private, *island,
               parts[INSERT_AT]]
    if (len(changed) != P5AA_SECTIONS + ISLAND_SIZE or
            changed[:PRIVATE_STUB] != parts[:PRIVATE_STUB] or
            changed[NEW_NATIVE_GROUP] != parts[INSERT_AT]):
        raise ValueError("G5-P5ab changed protected older AP20 units")

    image = repack_ap20(base, bytes(edited), changed, TITLE)
    tk, ps, title = unpack_ap20(image)
    if ((tk, ps, title) != (bytes(edited), changed, TITLE) or
            image != repack_ap20(base, bytes(edited), changed, TITLE)):
        raise ValueError("G5-P5ab AP20 deterministic roundtrip failure")
    after = inspect(parse(image))
    if (after["issues"] or token_role_issues(after["tokens"]) or
            len(original["tokens"]) != len(after["tokens"])):
        raise ValueError("G5-P5ab resulting public AMOS ABI invalid")
    for old, new in zip(original["tokens"], after["tokens"]):
        if (old["name"], old["signature"]) != (new["name"], new["signature"]):
            raise ValueError("G5-P5ab changed AMOS name/signature")
        route = binding.get(old["name"]) if old["signature"] else None
        for role in ("instruction", "function"):
            want = route["new"] if route and route["role"] == role else old[role]
            if new[role] != want:
                raise ValueError(f"G5-P5ab changed unexpected AMOS API {old['name']}")
    if sum(bool(row["signature"]) for row in walk_tokens(tk)) != 119:
        raise ValueError("G5-P5ab historical 119 AMOS signatures changed")

    oldpc = pc16_displacements(parts)
    newpc = pc16_displacements(changed)
    for i, value in oldpc.items():
        expected = value + sum(map(len, island)) if i == PRIVATE_STUB else value
        if newpc[i] != expected:
            raise ValueError(f"G5-P5ab historical PC16 changed at {i}")
    if (not newpc or max(map(abs, newpc.values())) >= 32766 or
            any(newpc[x["new"]] == 0 for x in binding.values())):
        raise ValueError("G5-P5ab signed Compiler PC16 overflow")
    if unpack_from(">HH", changed[PRIVATE_STUB], 2) != (
            NEW_NATIVE_GROUP, labels[ENTRY]):
        raise ValueError("G5-P5ab private completion no longer uses co-located roots")
    for name, route in binding.items():
        if changed[route["new"]] != (
                RBSR + pack(">HH", NEW_NATIVE_GROUP,
                            route["native_offset"]) + RTS):
            raise ValueError(f"G5-P5ab public route not bound to common owner: {name}")
    public_open = [r for r in walk_tokens(tk) if r["name"] == "aga screen open"]
    if len(public_open) != 1 or public_open[0]["function"] != 12:
        raise ValueError("G5-P5ab historical Open token unexpectedly changed")
    if unpack_from(">HH", changed[12], 2) != (145, 62656):
        raise ValueError("G5-P5ab original Screen Open source unexpectedly touched")

    blockers = dependency_audit()
    if blockers["decision"] != "BLOCKED_PUBLIC_128" or blockers["blocker_count"] != 10:
        raise ValueError("G5-P5ab historical 64-slot consumers not resolved")
    return image, dict(
        status="RAM_ONLY_SIX_PUBLIC_ROUTES_ONE_ROOT_NOT_INSTALLABLE",
        sha256=sha256(image).hexdigest(), bytes=len(image),
        sections=len(changed), parent_sha256=P5AA_SHA256,
        co_located_group=NEW_NATIVE_GROUP,
        co_located_native_sha256=meta["sha256"],
        original_open_function12=(145, 62656),
        private_open_stub=PRIVATE_STUB,
        routes=binding, signed_pc16_max=max(map(abs, newpc.values())),
        signatures=119, legacy_64_blockers=10, installable=False,
        still_missing=("public original Screen Open -> P5aa completion",
                       "public End and ten historical 64-slot consumers",
                       "Gate A integral, B/C/D, real DMA"),
        gates="Targeted MC68020/AP20/CPU models only; NOT B/C/D",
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
    print("G5_P5AB_SIX_PUBLIC_ROUTES_ONE_ROOT_RAM_ONLY",
          build(args.vasm, args.reference_alpha14), flush=True)
