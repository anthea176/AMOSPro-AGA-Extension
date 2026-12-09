#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5p: AP20 RAM-only Bob/Off/Draw 128 routing, NEVER a public release."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import GETP,RBSR,unpack_ap20
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5lo_ap20_128_private_in_memory import link as link_p5lo
from m19_g5_public_128_staged_bob_routes import (
    stage, ROUTES, PARENT_SHA, NATIVE_GROUP
)
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=link_p5lo(parent,report)
    assert sha256(before).hexdigest()==PARENT_SHA
    candidate,meta=stage(parent,report)
    assert sha256(candidate).hexdigest()==meta["sha256"]
    assert meta["installable"] is False
    assert meta["status"]=="RAM_ONLY_PARTIAL_REBIND_NOT_INSTALLABLE"
    tokens,parts,_=unpack_ap20(candidate)
    old_tokens,original,_=unpack_ap20(before)
    assert len(parts)==len(original)+5
    assert len(parts)==288 and meta["sections"]==288
    assert parts[:257]==original[:257] # all original public entries preserved
    for i in range(257,NATIVE_GROUP):
        old_group,old_off=unpack_from(">HH",original[i],2)
        new_group,new_off=unpack_from(">HH",parts[i],2)
        assert new_off==old_off
        assert new_group==(meta["staged_group"] if old_group==NATIVE_GROUP
                           else old_group)
    assert parts[meta["staged_group"]]==original[NATIVE_GROUP]
    assert sha256(parts[meta["staged_group"]]).hexdigest()==meta["source_group_sha256"]
    assert all(original[i].startswith(RBSR)
               for i in range(NATIVE_GROUP+1,len(original)))
    assert all(unpack_from(">H",parts[i+5],2)[0]==meta["staged_group"]
               for i in range(NATIVE_GROUP+1,len(original)))
    # Old public RBSR stubs remain source-byte-identical, but their tokens
    # are deliberately redirected ONLY inside a disposable RAM candidate.
    old=inspect(parse(before))
    new=inspect(parse(candidate))
    assert not old["issues"] and not new["issues"]
    assert len([r for r in walk_tokens(tokens) if r["signature"]])==119
    assert len([r for r in walk_tokens(old_tokens) if r["signature"]])==119

    checks=10
    for name,sig,role,label in ROUTES:
        item=meta["routes"][name]
        rows=[r for r in walk_tokens(tokens)
              if r["name"]==name and r["signature"]==sig]
        assert len(rows)==1 and rows[0][role]==item["new"]
        assert rows[0]["function" if role=="instruction" else "instruction"]==1
        if sig[1:]:
            assert parts[item["new"]-1]==GETP
        assert parts[item["new"]].startswith(RBSR)
        assert unpack_from(">HH",parts[item["new"]],2)==(
            meta["staged_group"],item["native_offset"])
        assert abs(pc16_displacements(parts)[item["new"]])<32766
        # The real AP20 marker is exercised as interpreter BSR.W and
        # Compiler-style detached native dispatcher (MODEL, not Gate C).
        checks+=dispatch_models(parts,meta["staged_group"],
                                item["native_offset"],item["new"])
        checks+=4
    blockers=dependency_audit()
    assert blockers["blocker_count"]==10
    assert blockers["decision"]=="BLOCKED_PUBLIC_128"
    assert all(x["capacity_status"]=="HISTORICAL_64_OR_DEPENDENT"
               for x in blockers["blockers"])
    checks+=5
    print("G5_P5P_STAGED_BOB_128_AP20_RAM_DISPATCH_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],
        sections=meta["sections"],group=meta["staged_group"],
        routes={name:(route["old"],route["new"])
                for name,route in meta["routes"].items()},
        direct_pc16=meta["direct_reach"],pc16_max=meta["pc16_max"],
        signatures=119,blockers=blockers["blocker_count"],
        public="PARTIAL STAGE ONLY, NOT INSTALLABLE",
        Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    args=p.parse_args()
    check(args.vasm,args.reference_alpha14)
