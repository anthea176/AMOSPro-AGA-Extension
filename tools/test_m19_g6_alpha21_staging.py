#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Prepare alpha.21 in memory from the exact G6 source-linked CPU prototype.

No installable Lib, no change to dist, active AMOS tests, or LAST_GOOD.
This is a staging identity and limited CPU smoke, not Gates B/C/D.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import unpack_ap20
from m19_g6_rgb4_relative_source import build, CORE, SPRITE, PIN_AT, SHA20
import test_m19_g6_rgb4_relative_cpu as relative
import test_m19_g6_rgb4_shared_cpu as shared

PRIVATE_SHA = "664a20fd331a1e7ea6b138630dc6e32ddcea40537d8344bbea5c57bcf58429bf"
PRIVATE_BYTES = 196640


def stage(vasm: Path, parent: Path, installed: Path, work: Path):
    alpha20 = installed.read_bytes()
    assert sha256(alpha20).hexdigest() == SHA20, "installed alpha.20 drift"
    private, info, offsets = build(vasm, parent, alpha20, work)
    assert len(private) == PRIVATE_BYTES
    assert sha256(private).hexdigest() == PRIVATE_SHA, "G6 private image drift"
    old_tokens, old_units, old_title = unpack_ap20(alpha20)
    tokens, units, title = unpack_ap20(private)
    assert tokens == old_tokens and len(units) == len(old_units) == 257
    # The source builder may already carry a private title distinct from
    # alpha.20. The complete private SHA above is the exact identity.
    # Never infer a version from this AP20 metadata or relabel its bytes.
    assert len(title) % 2 == 0 and len(old_title) % 2 == 0
    changed = {i for i, (a, b) in enumerate(zip(old_units, units)) if a != b}
    public = set()
    for key in ("clear", "on", "off"):
        matched = [r for r in walk_tokens(tokens)
                   if r["name"] == "aga copper " + key and r["signature"]]
        assert len(matched) == 1, (key, matched)
        public.add(matched[0]["function"])
    print("G6_ALPHA21_STAGING_PARTS", sorted(changed), "expected",
          sorted({CORE, SPRITE} | public), "title bytes", len(title), flush=True)
    assert changed == {CORE, SPRITE} | public, (changed, public)
    assert len(offsets) == 6
    staged = private  # alpha.21 preparation identity, no relabelling or binary export
    assert len(staged) == len(private)
    check_tokens, check_units, check_title = unpack_ap20(staged)
    assert check_tokens == old_tokens and check_units == units and check_title == title
    disps = pc16_displacements(check_units)
    assert disps == pc16_displacements(units)
    assert all(abs(n) < 32768 for n in disps.values())
    audit = inspect(parse(staged))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert all(len(unit) <= 65534 for unit in check_units)
    assert info["unit142"] == len(check_units[CORE])
    assert len(check_units[CORE]) - PIN_AT + info["g6_delta"] <= 2048
    print("G6_ALPHA21_STAGING_PASS", "bytes", len(staged),
          "SHA256", sha256(staged).hexdigest(),
          "changed AP20 units", sorted(changed),
          "original private identity, unchanged tokens, source/PIN, ABI and PC16; in-memory only", flush=True)
    return staged, info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--reference-alpha14", type=Path, required=True)
    parser.add_argument("--candidate-alpha20", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="g6_alpha21_staging_") as work:
        image, info = stage(args.vasm.resolve(), args.reference_alpha14.resolve(),
                            args.candidate_alpha20.resolve(), Path(work))
        if args.smoke:
            with patch.object(shared, "PIN", relative.PIN):
                relative.copper_bob_cycle(image, info, "runtime", 320, 256, 0x0C40)
            relative.exercise(image, info, "direct", 352, 288, 0x0840, end=True)
            print("G6_ALPHA21_STAGING_CPU_SMOKE_PASS 2 representative CPU cases;"
                  " no historical replay; AmigaOS merge/DMA and Gates B/C/D NOT RUN",
                  flush=True)
    print("G6_ALPHA21_NOT_INSTALLABLE no dist artifact produced", flush=True)


if __name__ == "__main__":
    main()
