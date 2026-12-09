#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact G5-P5z RAM HUNK public-Open-unbound and private ARM AP20 proof.

Preserve public 119 names/signatures AND the original public Screen Open
stub/tokens. Confirm new private #302 points to source native group294
and exercises actual RBSR in two modeled CPU dispatch placements.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5y_public_close_128_in_memory import stage as stage_p5y
from build_m19_g5_p5z_open_arm_rollback_128_in_memory import (
    stage,P5Y_SHA256,NATIVE_GROUP,PRIVATE_STUB
)
from m19_g5_p5z_open_arm_rollback_128_emit import emit,ENTRY
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=stage_p5y(parent,report)
    assert sha256(before).hexdigest()==P5Y_SHA256
    image,meta=stage(parent,report)
    assert image==stage(parent,report)[0]
    assert sha256(image).hexdigest()==meta["sha256"]
    assert meta["installable"] is False
    tokens,parts,_=unpack_ap20(image)
    old_tokens,old_parts,_=unpack_ap20(before)
    assert tokens==old_tokens
    assert len(parts)==303 and len(old_parts)==302
    assert parts[:NATIVE_GROUP]==old_parts[:NATIVE_GROUP]
    assert parts[NATIVE_GROUP].startswith(DISPATCH_V2)
    assert parts[NATIVE_GROUP].startswith(old_parts[NATIVE_GROUP])
    assert parts[NATIVE_GROUP+1:PRIVATE_STUB]==old_parts[NATIVE_GROUP+1:]
    assert parts[PRIVATE_STUB].startswith(RBSR)
    assert not inspect(parse(image))["issues"]
    assert len([r for r in walk_tokens(tokens) if r["signature"]])==119
    assert meta["pc16_max"]==max(map(abs,pc16_displacements(parts).values()))<32766
    checks=16

    source,labels,native_meta=emit()
    assert len(parts[NATIVE_GROUP])==len(DISPATCH_V2)+len(source)
    assert unpack_from(">HH",parts[PRIVATE_STUB],2)==(NATIVE_GROUP,labels[ENTRY])
    assert labels[ENTRY]==native_meta["entry_offset"]
    dispatch=dispatch_models(parts,NATIVE_GROUP,labels[ENTRY],PRIVATE_STUB)
    assert dispatch==2
    checks+=dispatch+4

    api_before=inspect(parse(before))["tokens"]
    api_after=inspect(parse(image))["tokens"]
    assert api_before==api_after and len(api_before)==len(api_after)
    # Pin original public Open *as it is*; do not assume syntax/arity
    # or role. This private milestone must leave its exact stub intact.
    open_rows=[row for row in walk_tokens(tokens) if row["name"]=="aga screen open"]
    assert len(open_rows)==1
    original_open=open_rows[0]
    roles=[role for role in ("instruction","function") if original_open[role]>1]
    assert len(roles)==1,("G5-P5z unexpected source Open API role",original_open)
    old_idx=original_open[roles[0]]
    assert old_idx<257 and parts[old_idx]==old_parts[old_idx]
    assert parts[old_idx].startswith(RBSR)
    old_group,old_offset=unpack_from(">HH",parts[old_idx],2)
    assert parts[old_group].startswith(DISPATCH_V2)
    assert 0<=old_offset<len(parts[old_group])-len(DISPATCH_V2)
    checks+=9

    # All older AP20 sections unaffected except growing source group294.
    for i,part in enumerate(old_parts):
        if i!=NATIVE_GROUP:
            assert parts[i]==part
            checks+=1
    before_pc,after_pc=pc16_displacements(old_parts),pc16_displacements(parts)
    delta=len(parts[NATIVE_GROUP])-len(old_parts[NATIVE_GROUP])
    for idx,value in before_pc.items():
        assert after_pc[idx]==(value-delta if idx>NATIVE_GROUP else value)
        checks+=1

    blockers=dependency_audit()
    assert blockers["blocker_count"]==10
    assert blockers["decision"]=="BLOCKED_PUBLIC_128"
    checks+=4
    print("G5_P5Z_128_PRIVATE_OPEN_ARM_ROLLBACK_AP20_RAM_PASS",
          checks,dict(sha256=meta["sha256"],bytes=meta["bytes"],
          sections=meta["sections"],native_sha256=meta["native_sha256"],
          group=NATIVE_GROUP,private_stub=PRIVATE_STUB,
          native_entry=labels[ENTRY],dispatch_models=dispatch,
          PC16=meta["pc16_max"],signatures=119,
          original_open=dict(role=roles[0],entry=old_idx,
                             group=old_group,offset=old_offset,
                             signature=original_open["signature"]),
          blockers=10,
          public="OPEN NOT ROUTED; all public tokens unchanged",
          installable=False,
          gates="Targeted AP20/MC68020 only; A integral/B/C/D/DMA NOT EXECUTED"),
          flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
