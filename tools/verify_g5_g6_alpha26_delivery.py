#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact read-only 0.15.0-alpha.26 delivery verification.

The source-linked, MC68020-tested P2e candidate was built in RAM and
SHA-pinned by the 14/12/2026 P2e Gate A workflow. This verifier checks
the installed named artifact against that exact P2e source receipt and
the alpha.25 predecessor, *not* just a plausible AP20 title.

This is not WinUAE Runtime B, AMOS Compiler C or physical hardware D.
"""
from __future__ import annotations

from hashlib import sha1, sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements

ROOT = Path(__file__).resolve().parents[1]
BASE_REF = "8e89d55b31d3b9eba9aa915c86d2f6a031ad4a5b"
ALPHA25_SHA = "20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12"
P2E_SOURCE_SHA = "0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe"
ALPHA26_SHA = "3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be"
LAST_GOOD_SHA = "a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc"
ABK_SHA = "b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0"
ASC_BLOB = "04bc675c15ffbebb130bc625d65e0dba9918971f"
BOB_GROUP = 248
SPRITE_GROUP = 202


def digest(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def blob_id(raw: bytes) -> str:
    return sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()


def verify_library(raw: bytes, protected: bytes, root: Path = ROOT) -> bool:
    root = Path(root)
    assert len(raw) == 201184 and digest(raw) == ALPHA26_SHA, "alpha.26 exact installed SHA"
    assert len(protected) == 136708 and digest(protected) == LAST_GOOD_SHA, "LAST_GOOD changed"
    old = check_output(
        ["git", "show", f"{BASE_REF}:dist/AMOSPro_AGA.Lib"], cwd=root
    )
    assert len(old) == 199216 and digest(old) == ALPHA25_SHA, "source alpha.25 base not authentic"
    oldtok, oldparts, oldtitle = unpack_ap20(old)
    tok, parts, title = unpack_ap20(raw)
    assert tok == oldtok and len(parts) == len(oldparts) == 260, "AP20 public structure changed"
    assert title == oldtitle.replace(b"0.15.0-alpha.25", b"0.15.0-alpha.26"), "title / $VER delta"
    assert title.count(b"0.15.0-alpha.26") == 2, "alpha.26 version strings"
    assert digest(repack_ap20(raw, tok, parts, oldtitle)) == P2E_SOURCE_SHA, (
        "alpha.26 native units differ from source-linked, CPU-tested P2e"
    )
    assert parts[BOB_GROUP].startswith(DISPATCH_V2)
    assert len(parts[BOB_GROUP]) == 65310
    assert MAX_UNIT_BYTES - len(parts[BOB_GROUP]) == 224
    changed = {i for i, (before, after) in enumerate(zip(oldparts, parts))
               if before != after}
    assert len(changed) == 21 and {BOB_GROUP, SPRITE_GROUP} <= changed, (
        "unexpected native unit delta", changed
    )
    assert oldparts[SPRITE_GROUP][:-8] == parts[SPRITE_GROUP][:-8], (
        "G6 Sprite body must remain byte-identical"
    )
    relinked = changed - {BOB_GROUP, SPRITE_GROUP}
    assert len(relinked) == 19
    for i in relinked:
        before, after = oldparts[i], parts[i]
        assert len(before) == len(after) and before[:4] == after[:4], (
            "BOBS RBSR public ABI drift", i
        )
        assert before[:2] == after[:2] == RBSR and before[6:] == after[6:], (
            "BOBS public opcode / return changed", i
        )
        oldgroup, _ = unpack_from(">HH", before, 2)
        newgroup, newoff = unpack_from(">HH", after, 2)
        assert oldgroup == newgroup == BOB_GROUP
        assert newoff % 2 == 0 and len(DISPATCH_V2) + newoff < len(parts[BOB_GROUP])
    close = parts[228]
    assert close[:2] == RBSR and unpack_from(">HH", close, 2) == (BOB_GROUP, 30984), (
        "source public Close location changed"
    )
    assert len(parts[202]) == len(oldparts[202]), "Sprite group changed size"
    offsets = pc16_displacements(parts)
    assert max(map(abs, offsets.values())) < 32766, "PC16 native branch out of range"
    audit = inspect(parse(raw))
    assert not audit["issues"] and not token_role_issues(audit["tokens"]), "AP20 invalid"
    assert sum(bool(row["signature"]) for row in walk_tokens(tok)) == 120, (
        "public signatures changed"
    )
    assert repack_ap20(raw, tok, parts, title) == raw, "AP20 pack is not reversible"
    print("G5G6_ALPHA26_EXACT_DELIVERY_PASS",
          len(raw), digest(raw), "120 signatures / 260 AP20 / 64 Bobs / 224 free")
    return True


def verify_asc(raw: bytes, bank: bytes) -> bool:
    assert len(raw) == 11562 and blob_id(raw) == ASC_BLOB, "current alpha.26 ASC changed"
    assert raw.isascii(), "AMOS alpha.26 ASC must be exact ASCII"
    assert b"SOURCE_TAG G5G6_ALPHA26_BC_V1" in raw
    assert ALPHA26_SHA.encode("ascii") in raw
    assert b"PRG_STATE " in raw and b"RUN_MODE " in raw
    assert b"BOBS_CREATED " in raw and b"BOB_MOVES " in raw
    assert len(bank) == 8308 and digest(bank) == ABK_SHA, "protected ABK changed"
    print("G5G6_ALPHA26_EXACT_ASC_ABK_PASS", len(raw), ASC_BLOB)
    return True


if __name__ == "__main__":
    verify_library(
        (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes(),
        (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes(),
    )
    verify_asc(
        (ROOT / "tests/current/G5_G6_ALPHA26.asc").read_bytes(),
        (ROOT / "tests/current/AGSP_HOTSPOT_TEST.ABK").read_bytes(),
    )
