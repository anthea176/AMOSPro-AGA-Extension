#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5u: RAM-only P5t-b plus staged Bob/Off/Draw AP20 routes.

Never install this partially bound HUNK. Reuse the qualified P5p
near-native GetP/RBSR island and P5t-b's source-built image. Correct
all private RBSR unit indices after inserting the five-unit island,
while preserving the original 0..256 public stubs and 119 signatures.
All ten historic public-64 consumers remain blocking.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from build_m19_g5_p5tb_dirty_ready_end_128_in_memory import link as link_p5tb
from m19_g5_public_128_staged_bob_routes import stage as stage_p5p, ROUTES
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

INSERT_AT = 263
ISLAND_SIZE = 5
PUBLIC_STUB_COUNT = 257
TITLE = (b"AMOSPro AGA P5u P5tb+Bob128 STAGED RAM ONLY\0"
         b"$VER: P5u partial routes - NON INSTALLABLE\0")
TITLE += bytes(len(TITLE) & 1)


def _rebase_private_stub(part: bytes) -> bytes:
    if not part.startswith(RBSR):
        return part
    if len(part) not in (8, 12) or part[6:8] != bytes.fromhex("4e75"):
        raise ValueError("G5-P5u unfamiliar private RBSR encoding")
    index, offset = unpack_from(">HH", part, 2)
    if index >= INSERT_AT:
        index += ISLAND_SIZE
    if index > 65535:
        raise ValueError("G5-P5u AP20 index overflow")
    return RBSR + pack(">HH", index, offset) + part[6:]


def stage(parent: bytes, report: dict) -> tuple[bytes, dict]:
    staged_p5p, p5p_info = stage_p5p(parent, report)
    base_p5tb, p5tb_info = link_p5tb(parent, report)
    p5p_tokens, p5p_parts, _ = unpack_ap20(staged_p5p)
    old_tokens, old_parts, _ = unpack_ap20(base_p5tb)
    if (len(old_parts) != 293 or len(p5p_parts) != 288
            or p5p_info["staged_group"] != INSERT_AT + ISLAND_SIZE
            or p5tb_info["sections"] != 293):
        raise ValueError("G5-P5u exact source-built parent structure drift")
    if p5p_parts[INSERT_AT + ISLAND_SIZE] != old_parts[INSERT_AT][:len(p5p_parts[INSERT_AT + ISLAND_SIZE])]:
        raise ValueError("G5-P5u P5lo native source prefix not identical in P5t-b")
    island = p5p_parts[INSERT_AT:INSERT_AT + ISLAND_SIZE]
    if len(island) != ISLAND_SIZE:
        raise ValueError("G5-P5u missing P5p GetP/RBSR island")
    # Never edit public sections (even though selected token indices
    # are deliberately redirected inside the disposable RAM HUNK).
    changed = [
        *old_parts[:PUBLIC_STUB_COUNT],
        *(_rebase_private_stub(x)
          for x in old_parts[PUBLIC_STUB_COUNT:INSERT_AT]),
        *island,
        *(_rebase_private_stub(x) for x in old_parts[INSERT_AT:]),
    ]
    if len(changed) != 298 or changed[:PUBLIC_STUB_COUNT] != old_parts[:PUBLIC_STUB_COUNT]:
        raise ValueError("G5-P5u public stub / section count drift")
    for idx, part in enumerate(old_parts[PUBLIC_STUB_COUNT:], PUBLIC_STUB_COUNT):
        new_idx = idx if idx < INSERT_AT else idx + ISLAND_SIZE
        if changed[new_idx] != _rebase_private_stub(part):
            raise ValueError("G5-P5u private RBSR remapping mismatch")
    if changed[INSERT_AT + ISLAND_SIZE] != old_parts[INSERT_AT]:
        raise ValueError("G5-P5u P5t-b original native group changed")
    old_api = inspect(parse(base_p5tb))
    image = repack_ap20(base_p5tb, p5p_tokens, changed, TITLE)
    if image != repack_ap20(base_p5tb, p5p_tokens, changed, TITLE):
        raise ValueError("G5-P5u HUNK not deterministic")
    tk, parts, title = unpack_ap20(image)
    if (tk, parts, title) != (p5p_tokens, changed, TITLE):
        raise ValueError("G5-P5u HUNK roundtrip drift")
    api = inspect(parse(image))
    if (api["issues"] or old_api["issues"] or token_role_issues(api["tokens"])
            or len(api["tokens"]) != len(old_api["tokens"])):
        raise ValueError("G5-P5u public token metadata invalid")
    expected = p5p_info["routes"]
    for old, new in zip(old_api["tokens"], api["tokens"]):
        if (old["name"], old["signature"]) != (new["name"], new["signature"]):
            raise ValueError("G5-P5u public signature/name drift")
        route = expected.get(old["name"]) if old["signature"] else None
        for role in ("instruction", "function"):
            want = route["new"] if route and route["role"] == role else old[role]
            if new[role] != want:
                raise ValueError("G5-P5u unexpected token binding")
    if sum(bool(r["signature"]) for r in walk_tokens(tk)) != 119:
        raise ValueError("G5-P5u expected 119 public signatures")
    pc16 = pc16_displacements(changed)
    if not pc16 or max(map(abs, pc16.values())) >= 32766:
        raise ValueError("G5-P5u V2 PC16 overflow")
    blockers = dependency_audit()
    if blockers["decision"] != "BLOCKED_PUBLIC_128" or blockers["blocker_count"] != 10:
        raise ValueError("G5-P5u public consumer blockers unexpectedly changed")
    return image, dict(
        status="RAM_ONLY_PARTIAL_ROUTES_NON_INSTALLABLE",
        sha256=sha256(image).hexdigest(),
        bytes=len(image), sections=len(parts),
        inherited_p5tb_sha256=p5tb_info["sha256"],
        original_native_groups=(263, 287, 289),
        relocated_native_groups=(268, 292, 294),
        relocated_routes={name:(route["old"], route["new"])
                          for name, route in expected.items()},
        preserved_public_stubs=PUBLIC_STUB_COUNT,
        signatures=119, pc16_max=max(map(abs, pc16.values())),
        blockers=10, installable=False,
        gates="AP20 RAM MODEL ONLY; A integral/B/C/D/DMA NOT EXECUTED")


def check(vasm: Path, reference: Path) -> None:
    from m19_g5_batch_word_capacity_source import build as build_p4b
    parent, report = build_p4b(vasm, reference, return_image=True)
    image, meta = stage(parent, report)
    assert sha256(image).hexdigest() == meta["sha256"]
    assert meta["installable"] is False
    print("G5_P5U_P5TB_STAGED_BOB_ROUTING_RAM_PASS", meta, flush=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--reference-alpha14", type=Path, required=True)
    args = parser.parse_args()
    check(args.vasm, args.reference_alpha14)
