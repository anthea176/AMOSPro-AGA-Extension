#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 AGBO: source-derived FULL-register refusal, alpha.25 RAM candidate only.

Never edit the SHA-pinned P0c emitter, nor infer assembly from the .Lib.
Re-emit its complete MC68020 source with ONE branch-order correction, then
replace only the source-labelled bytes in the authenticated alpha.25 Bob unit.
No public API, binary file, historical builder, or protected asset is written.
"""
from __future__ import annotations

from hashlib import sha1, sha256
from pathlib import Path

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import repack_ap20, unpack_ap20
from m19_p0c_bank_registry_emit import emit_bank_registry
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update

ROOT = Path(__file__).resolve().parents[1]
P0C_SOURCE = ROOT / "tools/m19_p0c_bank_registry_emit.py"
P0C_BLOB = "81b19fdd16a2d9b3086f34cea9c299f20de4c80f"
P2D_SHA = "b1b36ed6d5ad04d3129ca0947636b5dfa8529800f397b4bc9de01c1393018c1b"
ALPHA25_SHA = "20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12"
LAST_GOOD_SHA = "a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc"
BOB_GROUP = 248
P2D_BASE = 7038
P2D_CONTEXT_DELTA = 61192

OLD = (
    "    c.tst(D(0));B(7,'registry_find_exit')\n"
    "    G('count',D(1))\n"
    "    c.tst(D(1));B(7,'registry_find_broken')"
)
NEW = (
    "    G('count',D(1))\n"
    "    c.tst(D(1));B(7,'registry_find_broken')\n"
    "    c.tst(D(0));B(7,'registry_find_exit')"
)


def source_pair() -> tuple[bytes, bytes, dict[str, int]]:
    raw = P0C_SOURCE.read_bytes()
    blob = sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    assert blob == P0C_BLOB, "historical P0c emitter changed"
    source = raw.decode("utf-8")
    assert source.count(OLD) == 1 and source.count(NEW) == 0
    namespace = {"__name__": "_g5_agbo_registry_full", "__file__": str(P0C_SOURCE)}
    exec(compile(source.replace(OLD, NEW), str(P0C_SOURCE), "exec"), namespace)
    old, labels = emit_bank_registry()
    fixed, fixed_labels = namespace["emit_bank_registry"]()
    assert fixed_labels == labels and len(old) == len(fixed) and old != fixed
    begin, end = labels["registry_find_next"], labels["registry_find_broken"]
    assert begin < end <= labels["registry_find_exit"]
    assert old[:begin] == fixed[:begin] and old[end:] == fixed[end:]
    assert any(a != b for a, b in zip(old[begin:end], fixed[begin:end]))
    return old, fixed, labels


def extended_p0j_pair() -> tuple[bytes, bytes, dict[str, int]]:
    """Also prove the very same fix fits the P0j explicit-bank source chain."""
    from m19_p0j_explicit_bank_stage_emit import emit_explicit_bank_stage

    old, fixed, labels = source_pair()
    extended, extended_labels = emit_explicit_bank_stage()
    assert all(extended_labels[k] == labels[k] for k in (
        "registry_find_next", "registry_find_broken", "registry_find_exit",
        "registry_prepare_after_stage", "registry_state"))
    begin, end = labels["registry_find_next"], labels["registry_find_broken"]
    assert extended[begin:end] == old[begin:end], "P0j registry-find window drift"
    candidate = extended[:begin] + fixed[begin:end] + extended[end:]
    assert len(candidate) == len(extended)
    assert candidate[:begin] == extended[:begin]
    assert candidate[end:] == extended[end:]
    return extended, candidate, extended_labels


def link_alpha25(parent: bytes, protected: bytes) -> tuple[bytes, dict]:
    """Make one exact, *in-memory* alpha.25 candidate. Never write dist/."""
    assert sha256(parent).hexdigest() == ALPHA25_SHA and len(parent) == 199216
    assert sha256(protected).hexdigest() == LAST_GOOD_SHA and len(protected) == 136708

    old, fixed, labels = source_pair()
    native, p2d_labels, _ = emit_bob_auto_update(P2D_CONTEXT_DELTA)
    assert len(native) == 53890 and sha256(native).hexdigest() == P2D_SHA
    begin, end = labels["registry_find_next"], labels["registry_find_broken"]
    assert p2d_labels["registry_find_next"] == begin
    assert p2d_labels["registry_find_broken"] == end
    assert native[begin:end] == old[begin:end], "P2d registry-find source window drift"
    assert 60928 - len(native) == P2D_BASE

    tokens, groups, title = unpack_ap20(parent)
    assert len(groups) == 260 and len(groups[BOB_GROUP]) == 63342
    assert len([r for r in walk_tokens(tokens) if r["signature"]]) == 120
    start, stop = P2D_BASE + begin, P2D_BASE + end
    group = groups[BOB_GROUP]
    assert group[start:stop] == old[begin:end], "alpha.25 registry source window differs"
    changed = group[:start] + fixed[begin:end] + group[stop:]
    assert len(changed) == len(group) and changed != group

    updated = list(groups)
    updated[BOB_GROUP] = changed
    assert all(a == b for i, (a, b) in enumerate(zip(groups, updated)) if i != BOB_GROUP)
    assert group[:start] == changed[:start] and group[stop:] == changed[stop:]
    assert pc16_displacements(updated) == pc16_displacements(groups)
    candidate = repack_ap20(parent, tokens, updated, title)
    assert len(candidate) == len(parent)
    assert unpack_ap20(candidate) == (tokens, updated, title)
    audit = inspect(parse(candidate))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    different = [i for i, (a, b) in enumerate(zip(group, changed)) if a != b]
    assert different and all(start <= i < stop for i in different)
    return candidate, {
        "parent_sha256": ALPHA25_SHA,
        "candidate_sha256": sha256(candidate).hexdigest(),
        "bytes": len(candidate),
        "group": BOB_GROUP,
        "source_git_blob": P0C_BLOB,
        "window": (start, stop),
        "changed_bytes": len(different),
        "api_signatures": 120,
        "ap20_sections": 260,
        "pc16_unchanged": True,
        "bob_group_bytes_unchanged": True,
        "installed_library": "UNCHANGED",
        "last_good": "UNCHANGED",
        "gates": "SOURCE + TARGETED CPU GATE A REQUIRED; B/C/D NOT RUN",
    }


if __name__ == "__main__":
    old, corrected, labels = source_pair()
    image, report = link_alpha25(
        (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes(),
        (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes(),
    )
    print("G5_AGBO_REGISTRY_SOURCE_LINK_PASS", report, "source_bytes", len(old))
