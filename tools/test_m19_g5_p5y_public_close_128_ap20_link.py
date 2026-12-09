#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5y source-pinned AMOS Screen Close instruction AP20/PC16 proof.

Exercise exact public RBSR #301 and native group294 P5y entry in
interpreter-style and Compiler-style CPU dispatcher models. Actual
AMOS Runtime/Compiler, OS and DMA remain untested. RAM-only image.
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
from build_m19_g5_p5x_auto_update_swap_128_in_memory import stage as stage_p5x
from build_m19_g5_p5y_public_close_128_in_memory import (
    stage,NAME,PUBLIC_CLOSE_STUB,NATIVE_GROUP,P5X_SHA256
)
from m19_g5_p5y_public_close_128_emit import emit,ENTRY
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=stage_p5x(parent,report)
    assert sha256(before).hexdigest()==P5X_SHA256
    image,meta=stage(parent,report)
    assert meta["sha256"]==sha256(image).hexdigest()
    assert image==stage(parent,report)[0]
    assert not meta["installable"]
    tokens,parts,_=unpack_ap20(image)
    old_tokens,old_parts,_=unpack_ap20(before)
    assert len(parts)==302 and len(old_parts)==301
    assert parts[:NATIVE_GROUP]==old_parts[:NATIVE_GROUP]
    assert parts[NATIVE_GROUP].startswith(DISPATCH_V2)
    assert parts[NATIVE_GROUP].startswith(old_parts[NATIVE_GROUP])
    assert parts[NATIVE_GROUP+1:PUBLIC_CLOSE_STUB]==old_parts[NATIVE_GROUP+1:]
    assert parts[PUBLIC_CLOSE_STUB].startswith(RBSR)
    assert len([r for r in walk_tokens(tokens) if r["signature"]])==119
    assert len([r for r in walk_tokens(old_tokens) if r["signature"]])==119
    assert not inspect(parse(image))["issues"]
    assert meta["pc16_max"]==max(map(abs,pc16_displacements(parts).values()))<32766

    _,labels,native_meta=emit()
    assert len(parts[NATIVE_GROUP])==len(DISPATCH_V2)+native_meta["native_bytes"]
    assert unpack_from(">HH",parts[PUBLIC_CLOSE_STUB],2)==(
        NATIVE_GROUP,labels[ENTRY])
    after_row=[r for r in walk_tokens(tokens) if r["name"]==NAME]
    before_row=[r for r in walk_tokens(old_tokens) if r["name"]==NAME]
    assert len(before_row)==len(after_row)==1
    assert after_row[0]["instruction"]==PUBLIC_CLOSE_STUB
    assert after_row[0]["function"]==before_row[0]["function"]==1
    assert after_row[0]["signature"]==before_row[0]["signature"]
    assert meta["close"]["signature"]==after_row[0]["signature"]
    assert meta["close"]["old_source_group"]==248
    assert meta["close"]["old_source_offset"]==29036
    assert meta["close"]["source_group_preserved"]
    assert meta["original_legacy_group263_ref_count"]==len(
        meta["original_legacy_group263_refs"])
    # The historic public Close goes to retained native unit248, NOT
    # moved unit263. Audit all old public stubs independently so any
    # references to relocated unit263 must be diagnosed, not guessed.
    for idx in meta["original_legacy_group263_refs"]:
        assert parts[idx].startswith(RBSR)
        assert unpack_from(">H",parts[idx],2)[0]==263
    assert parts[263]!=parts[268]
    checks=26

    # All other 118 public roles and 301 historical sections remain
    # identical; P5x's five staged tokens are not silently diverted.
    b=inspect(parse(before))["tokens"]
    a=inspect(parse(image))["tokens"]
    assert len(a)==len(b)
    for old,new in zip(b,a):
        assert old["name"]==new["name"]
        assert old["signature"]==new["signature"]
        assert old["function"]==new["function"]
        if old["name"]!=NAME:
            assert old["instruction"]==new["instruction"]
        checks+=1
    for idx,part in enumerate(old_parts):
        if idx!=NATIVE_GROUP:
            assert parts[idx]==part
            checks+=1

    # RBSR CPU dispatcher tests cover interpreter-style and detached
    # Compiler-style AP20 routing of the ACTUAL emitted native suffix.
    dispatch=dispatch_models(parts,NATIVE_GROUP,labels[ENTRY],PUBLIC_CLOSE_STUB)
    assert dispatch==2
    checks+=dispatch

    old_pc,new_pc=pc16_displacements(old_parts),pc16_displacements(parts)
    delta=len(parts[NATIVE_GROUP])-len(old_parts[NATIVE_GROUP])
    for idx,v in old_pc.items():
        assert new_pc[idx]==(v-delta if idx>NATIVE_GROUP else v)
        checks+=1
    blockers=dependency_audit()
    assert blockers["blocker_count"]==10
    assert blockers["decision"]=="BLOCKED_PUBLIC_128"
    checks+=4
    print("G5_P5Y_128_SCREEN_CLOSE_AMOS_AP20_RAM_PASS",
          checks,dict(sha256=meta["sha256"],bytes=meta["bytes"],
          sections=meta["sections"],native_group=NATIVE_GROUP,
          native_sha256=meta["native_sha256"],
          close=meta["close"],dispatcher_models=dispatch,
          legacy_public_group263_refs=meta["original_legacy_group263_ref_count"],
          PC16=meta["pc16_max"],signatures=119,blockers=10,
          public="RAM STAGE ONLY; Open legacy; NOT INSTALLABLE",
          Gates="TARGETED CPU/AP20; B/C/D/DMA NOT EXECUTED"),
          flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
