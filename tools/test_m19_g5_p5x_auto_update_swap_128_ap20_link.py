#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5x AP20/HUNK/PC16 and dual CPU dispatch models, RAM-only.

The image intentionally contains FIVE staged function routes: three
from P5u and Auto Update(0/1) plus Aga Swap. Not installable until
public Open/End and all historic 64 consumers are unified.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import GETP,RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from m19_g5_p5u_p5tb_staged_bob_routes import stage as stage_p5u
from build_m19_g5_p5x_auto_update_swap_128_in_memory import (
    stage,ROUTES,NATIVE_GROUP,NEW_GETP,STUBS,P5U_SHA
)
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_p5x_auto_update_swap_128_emit import emit as emit_p5x
from m19_g5_b7_128_dependency_audit import audit as dependency_audit


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=stage_p5u(parent,report)
    assert sha256(before).hexdigest()==P5U_SHA
    candidate,meta=stage(parent,report)
    assert sha256(candidate).hexdigest()==meta["sha256"]
    assert candidate==stage(parent,report)[0]
    assert not meta["installable"]
    tokens,parts,_=unpack_ap20(candidate)
    old_tokens,old_parts,_=unpack_ap20(before)
    assert len(parts)==301 and len(old_parts)==298
    assert parts[:NATIVE_GROUP]==old_parts[:NATIVE_GROUP]
    assert parts[NATIVE_GROUP].startswith(DISPATCH_V2)
    assert parts[NATIVE_GROUP].startswith(old_parts[NATIVE_GROUP])
    assert parts[NATIVE_GROUP+1:NEW_GETP]==old_parts[NATIVE_GROUP+1:]
    assert parts[NEW_GETP]==GETP
    assert len([r for r in walk_tokens(tokens) if r["signature"]])==119
    assert len([r for r in walk_tokens(old_tokens) if r["signature"]])==119
    assert not inspect(parse(candidate))["issues"]
    assert meta["signed_pc16_max"]<32766
    assert max(map(abs,pc16_displacements(parts).values()))==meta["signed_pc16_max"]

    _,native_offsets,_=emit_p5x()
    checks=14
    cpu_models=0
    for name,sig,label in ROUTES:
        idx=dict(STUBS)[label]
        rows=[r for r in walk_tokens(tokens)
              if r["name"]==name and r["signature"]==sig]
        before_rows=[r for r in walk_tokens(old_tokens)
                     if r["name"]==name and r["signature"]==sig]
        assert len(rows)==len(before_rows)==1
        assert rows[0]["function"]==idx
        assert rows[0]["instruction"]==before_rows[0]["instruction"]==1
        assert rows[0]["signature"]==before_rows[0]["signature"]
        assert parts[idx].startswith(RBSR)
        group,offset=unpack_from(">HH",parts[idx],2)
        assert group==NATIVE_GROUP
        assert offset==native_offsets[label]
        assert 0<offset<len(parts[group])-len(DISPATCH_V2)
        if name=="aga bob auto update":
            assert parts[idx-1]==GETP
        cpu_models+=dispatch_models(parts,group,offset,idx)
        checks+=7

    # The entire original P5u native prefix and old private RBSR
    # indices/targets remain unchanged, despite the added mode logic.
    for idx in range(0,len(old_parts)):
        if idx==NATIVE_GROUP:
            continue
        assert parts[idx]==old_parts[idx]
    for idx in range(NATIVE_GROUP+1,NEW_GETP):
        assert parts[idx].startswith(RBSR)
        assert unpack_from(">H",parts[idx],2)[0] in (NATIVE_GROUP-2,NATIVE_GROUP)
        checks+=1
    blockers=dependency_audit()
    assert blockers["blocker_count"]==10
    assert blockers["decision"]=="BLOCKED_PUBLIC_128"
    checks+=5
    print("G5_P5X_128_AUTO_UPDATE_SWAP_STAGED_AP20_CPU_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],sections=meta["sections"],
        native_group=NATIVE_GROUP,native_bytes=meta["new_native_bytes"],
        routes=meta["routes"],cpu_dispatch_models=cpu_models,
        pc16_max=meta["signed_pc16_max"],signatures=119,
        blockers=10,public="RAM ONLY, NOT INSTALLABLE",
        Gates="TARGETED AP20/MC68020; B/C/D/DMA NOT EXECUTED"),
        flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
