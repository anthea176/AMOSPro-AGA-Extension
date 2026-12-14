#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15 G0: exact alpha.20 -> alpha.26 AP20 API lineage and B/C scope audit.

Read-only. Compares immutable historical Git blob bytes to the only active
alpha.26 Library; inventories the *names referenced in the active ASC*, not
the commands known to have executed or their functional/visual correctness.
Historical alpha.20 B/C qualifications do NOT transfer to alpha.26.
No WinUAE execution, no new AMOS Compiler, no native build, no public API edit.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha1, sha256
from pathlib import Path
import json
import re
from subprocess import check_output

from audit_ap20 import inspect, parse, token_role_issues
from compiler_relocation import unpack_ap20
from verify_g5_g6_alpha26_delivery import (
    ROOT, ALPHA26_SHA, LAST_GOOD_SHA, ABK_SHA, verify_asc,
    verify_library,
)
from verify_g6_test_delivery import G6_ALPHA20_SHA, G6_ALPHA20_BLOB
from test_g5g6_alpha26_bc_evidence import verify_archive

ALPHA20_SIZE = 194888
ALPHA26_SIZE = 201184
ALPHA20_UNITS = 257
ALPHA26_UNITS = 260
NEW_SIGNATURE = ("aga copper rgb", "00,0")
PUBLIC_PREFIXES = ("aga ", "get aga ", "make aga ", "no aga ")
MODES_IN_BC = ((320, 256, 8), (352, 288, 8))


def get_public(raw: bytes) -> tuple[Counter, set[str]]:
    audit = inspect(parse(raw))
    assert not audit["issues"] and not token_role_issues(audit["tokens"]), (
        "AP20 invalid, do not claim source lineage", audit["issues"])
    rows = [r for r in audit["tokens"]
            if r["name"].casefold().startswith(PUBLIC_PREFIXES)]
    assert rows and all(r["signature"] for r in rows)
    return (Counter((r["name"].casefold(), r["signature"]) for r in rows),
            {r["name"].casefold() for r in rows})


def source_references(source: str, names: set[str]) -> set[str]:
    """Lexical reference only; skip quoted log strings and AMOS remarks."""
    refs: set[str] = set()
    ordered = sorted(names, key=lambda x: (-len(x), x))
    for raw in source.splitlines():
        # AMOS strings are double-quoted and can contain "Aga ..." log text.
        line = re.sub(r'"(?:[^"]|"")*"', ' ', raw).split("'")[0]
        if re.match(r"(?i)^\s*(rem\b|')", line):
            continue
        for name in ordered:
            rx = rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])"
            m = re.search(rx, line, flags=re.IGNORECASE)
            if m:
                refs.add(name)
                line = line[:m.start()] + (" " * (m.end()-m.start())) + line[m.end():]
    return refs


def family(name: str) -> str:
    n = name.casefold()
    if "copper" in n:
        return "G6 Copper"
    if n.startswith(("aga f ", "aga cache ")):
        return "G2 Fast Icons / Chip cache"
    if "c2p" in n or "chunky" in n or "iff" in n:
        return "G3 C2P / IFF"
    if "sprite" in n or n in ("aga bob col",):
        return "G4 Sprites / collisions"
    if any(w in n for w in ("bob", "c block", "bank image", "image region", "image capture")):
        return "G5 AGBO / images / Bobs"
    return "G1 Screen / primitives / input / palette"


def self_test() -> None:
    names={"aga bob", "aga bob off", "aga bob update", "aga copper rgb",
           "aga double buffer", "get aga bob"}
    src = "\n".join((
        'Print #1,"Aga Bob Off is a log, not an instruction"',
        "' Aga Copper RGB should be ignored here",
        "Rem Aga Copper RGB 1,23",
        "Aga Bob 1,0,0,1 : Aga Bob Off 2",
        "If Aga Bob Update=1",
        "_RC=Aga Double Buffer",
        "Get AGA Bob 1,0,0,15,15",
    ))
    refs=source_references(src,names)
    assert refs==names-{"aga copper rgb"},refs
    assert family("Aga Copper Wait")=="G6 Copper"
    assert family("Aga F Chip Stage")=="G2 Fast Icons / Chip cache"
    assert family("Aga C2P Open")=="G3 C2P / IFF"
    assert family("Aga Sprite Off")=="G4 Sprites / collisions"
    assert family("Get AGA Bob")=="G5 AGBO / images / Bobs"
    assert family("Aga Screen Open")=="G1 Screen / primitives / input / palette"
    assert NEW_SIGNATURE not in Counter((n, "") for n in refs)
    print("G015_ALPHA26_G0_LINEAGE_SELFTEST_PASS",len(refs),flush=True)


def check_repo() -> None:
    current=(ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()
    protected=(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert len(current)==ALPHA26_SIZE and sha256(current).hexdigest()==ALPHA26_SHA
    assert sha256(protected).hexdigest()==LAST_GOOD_SHA
    verify_library(current,protected,ROOT)
    current_asc=list((ROOT/"tests/current").glob("*.asc"))
    assert [p.name for p in current_asc]==["G5_G6_ALPHA26.asc"], (
        "single active ASC changed",current_asc)
    asc=current_asc[0].read_bytes()
    abk=(ROOT/"tests/current/AGSP_HOTSPOT_TEST.ABK").read_bytes()
    assert sha256(abk).hexdigest()==ABK_SHA
    verify_asc(asc,abk)
    historical=check_output(["git","cat-file","blob",G6_ALPHA20_BLOB],cwd=ROOT)
    assert len(historical)==ALPHA20_SIZE
    assert sha256(historical).hexdigest()==G6_ALPHA20_SHA
    assert sha1(b"blob "+str(len(historical)).encode("ascii")+b"\0"+historical
               ).hexdigest()==G6_ALPHA20_BLOB

    before,oldnames=get_public(historical)
    now,names=get_public(current)
    assert len(oldnames)==118 and sum(before.values())==119
    assert len(names)==119 and sum(now.values())==120
    assert now-before==Counter({NEW_SIGNATURE:1}), (
        "unexpected new public signatures",now-before)
    assert before-now==Counter(), (
        "historical public signatures removed or changed",before-now)
    assert "aga sprite exclusive" not in names
    oldtok,oldparts,_=unpack_ap20(historical)
    tok,parts,_=unpack_ap20(current)
    assert len(oldparts)==ALPHA20_UNITS and len(parts)==ALPHA26_UNITS
    shared=min(len(oldparts),len(parts))
    common_unchanged=[i for i in range(shared) if oldparts[i]==parts[i]]
    common_changed=[i for i in range(shared) if oldparts[i]!=parts[i]]
    assert common_unchanged and common_changed, "unexpected empty source lineage"
    assert oldtok!=tok, "new RGB24 token not seen in AP20"
    evidence=verify_archive(ROOT/"docs/evidence",ROOT)
    assert len(evidence)==2, "two different real B/C logs required"

    refs=source_references(asc.decode("ascii"),names)
    essentials={"aga detect","aga screen open","aga double buffer","aga swap",
                "aga bob","aga bob update","aga copper rgb","aga sprite",
                "get aga bob","aga screen close"}
    assert essentials<=refs,(essentials-refs,sorted(refs))
    grouped: dict[str,dict[str,list[str]]] = defaultdict(lambda:{"in_active_asc":[],"not_in_active_asc":[]})
    for name in sorted(names):
        label="in_active_asc" if name in refs else "not_in_active_asc"
        grouped[family(name)][label].append(name)
    assert set(grouped)=={
        "G1 Screen / primitives / input / palette",
        "G2 Fast Icons / Chip cache","G3 C2P / IFF",
        "G4 Sprites / collisions","G5 AGBO / images / Bobs","G6 Copper",
    },set(grouped)
    table={key:{"exported_names":sum(map(len,val.values())),
                "source_references":len(val["in_active_asc"]),
                "not_referenced":len(val["not_in_active_asc"]),
                "missing_names":val["not_in_active_asc"]}
           for key,val in sorted(grouped.items())}
    assert sum(v["exported_names"] for v in table.values())==119
    assert sum(v["source_references"] for v in table.values())==len(refs)
    print("G015_ALPHA26_G0_AP20_LINEAGE_PASS",json.dumps({
        "alpha20":G6_ALPHA20_SHA, "alpha26":ALPHA26_SHA,
        "public_names_old":len(oldnames), "public_names_new":len(names),
        "only_new_public_signature":NEW_SIGNATURE,
        "ap20_units_old_new":[len(oldparts),len(parts)],
        "same_index_native_units_unchanged":len(common_unchanged),
        "same_index_native_units_changed":len(common_changed),
        "three_extra_units":len(parts)-len(oldparts),
        "source_differences_not_functional_coverage":True,
    },sort_keys=True),flush=True)
    print("G015_ALPHA26_BC_SCOPE_PASS",json.dumps({
        "source_tag":"G5G6_ALPHA26_BC_V1",
        "real_bc_modes_width_height_planes":MODES_IN_BC,
        "runtime_and_compiler_evidence":"ARCHIVED_PASS_PREVIOUS",
        "strict_interpreter_0":"NOT_TESTED",
        "physical_D":"NOT_TESTED",
        "current_asc_referenced_public_names":len(refs),
        "all_other_names_not_claimed_BC":len(names)-len(refs),
        "family_groups":table,
        "lexical_reference_is_not_proof_of_executed_command":True,
    },sort_keys=True),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--check-repo",action="store_true")
    args=p.parse_args()
    if not (args.self_test or args.check_repo):
        p.error("specify --self-test or --check-repo")
    if args.self_test:
        self_test()
    if args.check_repo:
        check_repo()
