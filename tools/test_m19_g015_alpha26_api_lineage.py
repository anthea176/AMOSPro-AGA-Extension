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
from struct import unpack_from
import json
import re
from subprocess import check_output

from audit_ap20 import inspect, parse, token_role_issues
from compiler_relocation import RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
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
SOURCE_FAMILIES = {
    "G2": (
        "aga cache blit", "aga f blit", "aga f chip bank create",
        "aga f chip stage", "aga f icon", "aga f icon bank create",
        "aga f icon bank put", "aga f icon capture",
    ),
    "G3": (
        "aga c2p blit", "aga c2p close", "aga c2p convert",
        "aga c2p open", "aga c2p zoom", "aga iff load",
        "aga iff to chunky",
    ),
}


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


def executable_route(raw: bytes, parts: list[bytes], name: str) -> dict:
    tokens = inspect(parse(raw))["tokens"]
    rows=[row for row in tokens if row["name"].casefold()==name]
    assert len(rows)==1, ("missing or overloaded target",name,rows)
    row=rows[0]
    active=[v for v in (row["instruction"],row["function"]) if v>1]
    assert len(active)==1, ("ambiguous API token role",name,active)
    idx=active[0]
    assert 2<=idx<len(parts),(name,idx,len(parts))
    entry=parts[idx]
    assert entry,("empty native route",name,idx)
    result={"entry":idx,"entry_sha256":sha256(entry).hexdigest(),
            "relayed":entry.startswith(RBSR)}
    if entry.startswith(RBSR):
        assert len(entry)>=8,("truncated relay",name)
        group,offset=unpack_from(">HH",entry,2)
        assert 2<=group<len(parts),("bad target group",name,group)
        assert offset%2==0 and offset<len(parts[group]),(
            "bad target offset",name,offset)
        result.update({"group":group,"offset":offset,
                       "target_sha256":sha256(parts[group]).hexdigest()})
    else:
        result.update({"group":idx,"offset":0,
                       "target_sha256":sha256(entry).hexdigest()})
    return result


def bounded_public_window(parts: list[bytes], route: dict) -> tuple[int,str]:
    """AP20 entry to next RBSR target. Same bytes => local window same only.

    Private cross-calls may still point elsewhere and are NOT certified by
    this limited window. The ownership/ABI of each group remains separate.
    """
    if not route["relayed"]:
        data=parts[route["entry"]]
        return len(data),sha256(data).hexdigest()
    group=route["group"]
    native=parts[group]
    assert native.startswith(DISPATCH_V2),("not a Compiler V2 unit",group)
    start=len(DISPATCH_V2)+route["offset"]
    assert start<len(native)
    boundaries=[]
    for part in parts:
        if not part.startswith(RBSR):
            continue
        target,off=unpack_from(">HH",part,2)
        if target==group:
            pos=len(DISPATCH_V2)+off
            assert pos<len(native),("invalid relay target",group,off)
            if pos>start:
                boundaries.append(pos)
    end=min(boundaries,default=len(native))
    assert end>start,("empty native route window",group,start)
    data=native[start:end]
    return len(data),sha256(data).hexdigest()


def group_lineage(old: bytes, older: list[bytes], new: bytes,
                  newer: list[bytes]) -> dict:
    report={}
    for family,command_names in sorted(SOURCE_FAMILIES.items()):
        changed=[]
        matched=[]
        for name in command_names:
            a=executable_route(old,older,name)
            b=executable_route(new,newer,name)
            alen,adigest=bounded_public_window(older,a)
            blen,bdigest=bounded_public_window(newer,b)
            local_equal=alen==blen and adigest==bdigest
            if (a["entry_sha256"]==b["entry_sha256"] and
                a["target_sha256"]==b["target_sha256"] and
                a["offset"]==b["offset"]):
                matched.append(name)
            else:
                changed.append({"name":name,
                                "old_entry":a["entry"],
                                "new_entry":b["entry"],
                                "old_group":a["group"],
                                "new_group":b["group"],
                                "same_target_bytes":a["target_sha256"]
                                                    ==b["target_sha256"],
                                "same_entry_bytes":a["entry_sha256"]
                                                   ==b["entry_sha256"],
                                "same_bounded_public_window_bytes":local_equal,
                                "bounded_window_length_old_new":[alen,blen]})
        report[family]={"total":len(command_names),
                        "entry_and_group_byte_identical":len(matched),
                        "potentially_changed":changed}
    return report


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
    installed=(ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()
    protected=(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    if sha256(installed).hexdigest()==ALPHA26_SHA:
        assert sha256(protected).hexdigest()==LAST_GOOD_SHA
        current=installed
        current_asc=list((ROOT/"tests/current").glob("*.asc"))
        assert [p.name for p in current_asc]==["G5_G6_ALPHA26.asc"]
        asc=current_asc[0].read_bytes()
    else:
        from verify_g015_alpha27_delivery import verify_library as verify_successor, PARENT_REF, historical_l2b
        from verify_g015_alpha28_delivery import ALPHA28_SHA, verify_library as verify_alpha28
        from build_primitives_in_memory import ALPHA29_SHA, ALPHA30_SHA
        from build_mixed_depth_release import ALPHA34_SHA
        from build_quad_compiler_alpha35 import ALPHA35_SHA
        from build_m21_alpha36_public_in_memory import ALPHA36_R3_SHA
        from verify_hwarf_dpf2g_delivery import DPF2G_SHA
        from verify_hwarf_scroll50_delivery import SCROLL50R2_SHA
        from verify_m21_g2b_delivery import G2B_SHA
        from verify_m21_g3a2_delivery import G3A2_SHA
        from verify_m21_g3b2_delivery import G3B2_SHA
        from verify_m21_g3c1_delivery import G3C1_SHA
        from verify_m21_g3c2_delivery import G3C2_SHA

        from verify_m21_g3d_delivery import G3D_SHA
        from verify_m21_g4a_delivery import G4A_SHA
        from verify_m21_g4b1_delivery import G4B1_SHA
        from verify_m21_g4b2_delivery import G4B2_SHA
        from verify_m21_g5a1_delivery import G5A1_SHA
        from verify_m21_g5a2_delivery import G5A2_SHA
        from verify_m21_g5b1_delivery import G5B1_SHA
        from verify_m21_g5b2_delivery import G5B2_SHA
        from verify_m21_g5b3a_delivery import G5B3A_SHA
        from verify_m21_g5b3b1_delivery import G5B3B1_SHA
        from verify_m21_g5b3b2_delivery import G5B3B2_SHA
        from verify_m21_g5c1b_delivery import G5C1B_SHA
        from verify_m21_g5c1a_delivery import G5C1A_SHA
        from verify_m21_g5b4_delivery import G5B4_SHA
        from verify_m21_g5b3c2_delivery import G5B3C2_SHA
        from verify_m21_g5b3c1_delivery import G5B3C1_SHA
        if sha256(installed).hexdigest() in (G5C1B_SHA, G5C1A_SHA, G5B4_SHA, G5B3C2_SHA, G5B3C1_SHA, G5B3B2_SHA, G5B3B1_SHA, G5B3A_SHA, G5B2_SHA, G5B1_SHA, G5A2_SHA, G5A1_SHA, G4B2_SHA, G4B1_SHA, G4A_SHA, G3D_SHA, G3C2_SHA, G3C1_SHA, G3B2_SHA, G3A2_SHA, G2B_SHA, SCROLL50R2_SHA, ALPHA29_SHA, ALPHA30_SHA, ALPHA34_SHA, ALPHA35_SHA, ALPHA36_R3_SHA, DPF2G_SHA):
            from active_library import verify_active
            assert verify_active(ROOT)[0] == installed
        elif sha256(installed).hexdigest()==ALPHA28_SHA:
            verify_alpha28(installed,protected,ROOT)
        else:
            verify_successor(installed,protected,ROOT)
        protected=historical_l2b(ROOT)
        current=check_output(["git","show",PARENT_REF+":dist/AMOSPro_AGA.Lib"],cwd=ROOT)
        asc=check_output(["git","show",PARENT_REF+":tests/current/G5_G6_ALPHA26.asc"],cwd=ROOT)
    assert len(current)==ALPHA26_SIZE and sha256(current).hexdigest()==ALPHA26_SHA
    verify_library(current,protected,ROOT)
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
    native_lineage=group_lineage(historical,oldparts,current,parts)
    assert all(detail["same_bounded_public_window_bytes"]
               for family_report in native_lineage.values()
               for detail in family_report["potentially_changed"]), (
                   "G2/G3 local public native route diverged: isolate source",
                   native_lineage)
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
        "g2_g3_native_route_lineage":native_lineage,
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
