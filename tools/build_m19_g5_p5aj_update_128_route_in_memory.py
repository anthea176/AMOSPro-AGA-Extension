#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5aj: eighth staged public route, Bob Update -> source P5ld 128.

RAM only, NOT INSTALLABLE. Source exact P5ai parent: no new native
machine code and no changes to installed Lib, test ASC/ABK or archived
files. Update operates on the physical BACK only: NO implicit Swap.
The real public Open/End, Compiler relocation and OS/DMA lifecycle are
still unqualified. This module does not claim Gate A integral/B/C/D.
"""
from __future__ import annotations

from hashlib import sha1, sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ai_clear_128_route_in_memory import (
    stage as stage_p5ai, NEW_CLEAR_STUB,
    NEW_NATIVE_GROUP as P5AI_NATIVE_GROUP,
)
from build_m19_g5_p5aa_colocated_open_128_in_memory import stage as stage_p5aa
from m19_g5_p5aa_colocated_open_128_emit import source_parts
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

PARENT_SHA256 = "e4fc3b60165a3344275f386b0e7728cbcb3f7009f17e52c7f01053f5d8e518d1"
PARENT_BYTES = 273924
PARENT_SECTIONS = 317
P5LD_GIT_BLOB = "da9b814bcdaa43f7864bc591ca0c9208233e7fa3"
UPDATE_ENTRY = "p5ld_p2d_update_back_128_entry"
NEW_UPDATE_STUB = P5AI_NATIVE_GROUP
NEW_NATIVE_GROUP = NEW_UPDATE_STUB + 1
RTS = bytes.fromhex("4e75")
UPDATE_PROLOGUE = bytes.fromhex("48e7fffe4fefffc0")
TITLE = (b"AMOSPro AGA G5 P5aj Bob Update 128 eighth route RAM ONLY\0"
         b"$VER: P5aj Open/End/Compiler/DMA UNQUALIFIED, NOT INSTALLABLE\0")
TITLE += bytes(len(TITLE) & 1)
assert (NEW_CLEAR_STUB, NEW_UPDATE_STUB, NEW_NATIVE_GROUP) == (315, 316, 317)


def stage(parent: bytes, report: dict) -> tuple[bytes, dict]:
    previous, meta = stage_p5ai(parent, report)
    if (len(previous) != PARENT_BYTES or sha256(previous).hexdigest() != PARENT_SHA256
            or meta["installable"] is not False):
        raise ValueError("G5-P5aj exact source-built G5-P5ai HUNK drift")
    tokens, parts, _ = unpack_ap20(previous)
    if (len(parts) != PARENT_SECTIONS or
            not parts[P5AI_NATIVE_GROUP].startswith(DISPATCH_V2)):
        raise ValueError("G5-P5aj parent AP20 shape drift")

    path = Path(__file__).with_name("m19_g5_p5ld_back_update_128_emit.py")
    # The source resides in tools/ in the repository, not in this candidate.
    raw = path.read_bytes()
    blob = sha1(b"blob " + str(len(raw)).encode() + b"\x00" + raw).hexdigest()
    if blob != P5LD_GIT_BLOB:
        raise ValueError("G5-P5aj P5ld source Git blob changed")
    _, provenance = stage_p5aa(parent, report)
    p5s, labels, _, _, _, _ = source_parts(provenance["source_p5s_args"])
    if UPDATE_ENTRY not in labels:
        raise ValueError("G5-P5aj 128-back Update native source label absent")
    native = parts[P5AI_NATIVE_GROUP]
    offset = len(DISPATCH_V2) + labels[UPDATE_ENTRY]
    if (native[:len(DISPATCH_V2) + len(p5s)] != DISPATCH_V2 + p5s or
            offset & 1 or offset < len(DISPATCH_V2) or
            offset + len(UPDATE_PROLOGUE) > len(native) or offset > 65535 or
            native[offset:offset + len(UPDATE_PROLOGUE)] != UPDATE_PROLOGUE):
        raise ValueError("G5-P5aj P5ld prologue/native offset not source-exact")

    before = inspect(parse(previous))
    if before["issues"] or token_role_issues(before["tokens"]):
        raise ValueError("G5-P5aj original AMOS tokens invalid")
    rows = [r for r in walk_tokens(tokens) if r["name"] == "aga bob update"]
    if (len(rows) != 1 or rows[0]["signature"] != "0" or
            rows[0]["instruction"] != 1 or
            not 1 < rows[0]["function"] < NEW_CLEAR_STUB):
        raise ValueError("G5-P5aj Update public numeric no-arg ABI mismatch")
    update = rows[0]
    old_update = update["function"]
    clears = [r for r in walk_tokens(tokens) if r["name"] == "aga bob clear"]
    if (len(clears) != 1 or clears[0]["function"] != NEW_CLEAR_STUB or
            clears[0]["signature"] != "0"):
        raise ValueError("G5-P5aj previous P5ai Clear token lost")

    # Six previously staged public routes and two original private stubs
    # plus the new P5ai Clear public stub: exactly NINE existing owners.
    refs = set(meta["rebased_owner_refs"]) | {NEW_CLEAR_STUB}
    if len(refs) != 9 or not all(0 <= i < NEW_UPDATE_STUB for i in refs):
        raise ValueError("G5-P5aj expected 9 old AP20 native references")
    found = set()
    changed = list(parts)
    for i, part in enumerate(parts):
        if not part.startswith(RBSR):
            continue
        if len(part) not in (8, 12) or part[6:8] != RTS:
            raise ValueError(f"G5-P5aj unexpected RBSR layout at {i}")
        group, at = unpack_from(">HH", part, 2)
        if group == P5AI_NATIVE_GROUP:
            if i not in refs:
                raise ValueError(f"G5-P5aj unrecognized old native owner at {i}")
            changed[i] = RBSR + pack(">HH", NEW_NATIVE_GROUP, at) + part[6:]
            found.add(i)
    if found != refs:
        raise ValueError("G5-P5aj missing AP20 reference(s) to group316")
    changed.insert(NEW_UPDATE_STUB,
                   RBSR + pack(">HH", NEW_NATIVE_GROUP, offset) + RTS)
    if (len(changed) != PARENT_SECTIONS + 1 or
            changed[NEW_NATIVE_GROUP] != native or
            any(changed[i] != part for i, part in enumerate(parts[:NEW_UPDATE_STUB])
                if i not in refs)):
        raise ValueError("G5-P5aj older AP20 units changed unexpectedly")

    edited = bytearray(tokens)
    pack_into(">H", edited, update["offset"] + 2, NEW_UPDATE_STUB)
    old_pc = pc16_displacements(parts)
    new_pc = pc16_displacements(changed)
    for i, value in old_pc.items():
        if new_pc[i] != value + (8 if i in refs else 0):
            raise ValueError(f"G5-P5aj Compiler PC16 displacement changed at {i}")
    if (new_pc[NEW_UPDATE_STUB] != 6 or
            max(map(abs, new_pc.values())) >= 32766):
        raise ValueError("G5-P5aj new AP20 dispatch PC16 limit exceeded")

    image = repack_ap20(previous, bytes(edited), changed, TITLE)
    tk, ps, ttl = unpack_ap20(image)
    if (tk, ps, ttl) != (bytes(edited), changed, TITLE):
        raise ValueError("G5-P5aj AP20/HUNK deterministic roundtrip drift")
    after = inspect(parse(image))
    if (after["issues"] or token_role_issues(after["tokens"]) or
            sum(bool(r["signature"]) for r in walk_tokens(tk)) != 119):
        raise ValueError("G5-P5aj AMOS public signature/token drift")
    for old, new in zip(before["tokens"], after["tokens"]):
        if (old["name"], old["signature"]) != (new["name"], new["signature"]):
            raise ValueError("G5-P5aj AMOS name/signature changed")
        for role in ("function", "instruction"):
            expected = (NEW_UPDATE_STUB if old["name"] == "aga bob update"
                        and role == "function" else old[role])
            if new[role] != expected:
                raise ValueError(f"G5-P5aj unexpected public role change: {old['name']}")
    if (unpack_from(">HH", changed[12], 2) != (145, 62656) or
            unpack_from(">HH", changed[NEW_CLEAR_STUB], 2)[0] != NEW_NATIVE_GROUP or
            dependency_audit()["blocker_count"] != 10):
        raise ValueError("G5-P5aj Open, Clear or legacy blockers altered")
    return image, dict(
        status="RAM_EIGHTH_PUBLIC_UPDATE_128_ROUTE_UNQUALIFIED",
        sha256=sha256(image).hexdigest(), bytes=len(image), sections=len(ps),
        parent_sha256=PARENT_SHA256, native_sha256=sha256(native).hexdigest(),
        p5ld_source_git_blob=blob, p5ld_label=UPDATE_ENTRY,
        update_function_old_index=old_update,
        update_function_new_index=NEW_UPDATE_STUB,
        update_group=NEW_NATIVE_GROUP, update_native_offset=offset,
        clear_function_index=NEW_CLEAR_STUB,
        clear_native_offset=meta["clear_native_offset"],
        rebased_owner_refs=sorted(refs), signed_pc16_max=max(map(abs, new_pc.values())),
        original_open_function12=(145, 62656),
        signatures=119, legacy_64_blockers=10, installable=False,
        gates="TARGETED HUNK/MC68020 only; no real Open, A-integral/B/C/D/DMA",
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
    print("G5_P5AJ_PUBLIC_UPDATE_128_RAM_ONLY", build(a.vasm, a.reference_alpha14), flush=True)
