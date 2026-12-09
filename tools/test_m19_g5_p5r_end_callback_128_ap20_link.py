#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5r End registrar/recovery RAM AP20 link and source HUNK/PC16."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import unpack_ap20,RBSR
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5q_private_close_guard_ap20_in_memory import link as link_p5q
from build_m19_g5_p5r_end_callback_128_private_in_memory import (
    link as link_p5r,NATIVE_GROUP,NEW_STUB,KEYS
)
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=link_p5q(parent,report)
    result,meta=link_p5r(parent,report)
    assert sha256(result).hexdigest()==meta["sha256"]
    assert result==link_p5r(parent,report)[0], "P5r non-deterministic RAM HUNK"
    old_tk,old_parts,_=unpack_ap20(before)
    tk,parts,_=unpack_ap20(result)
    assert tk==old_tk
    assert len(old_parts)==284
    assert len(parts)==286 and len(parts[NATIVE_GROUP])<MAX_UNIT_BYTES
    assert parts[:NATIVE_GROUP]==old_parts[:NATIVE_GROUP]
    assert parts[NATIVE_GROUP].startswith(old_parts[NATIVE_GROUP])
    assert parts[NATIVE_GROUP+1:NEW_STUB]==old_parts[NATIVE_GROUP+1:]
    old=inspect(parse(before))
    new=inspect(parse(result))
    assert not old["issues"] and not new["issues"]
    assert old["tokens"]==new["tokens"]
    assert len([r for r in walk_tokens(tk) if r["signature"]])==119
    assert not any(r["instruction"]>=257 or r["function"]>=257
                   for r in walk_tokens(tk))
    assert max(map(abs,pc16_displacements(parts).values()))<32766
    assert parts[NATIVE_GROUP].startswith(DISPATCH_V2)
    assert meta["original_b7_end_delta"]>0
    checks=10
    for i,(name,_) in enumerate(KEYS):
        stub=NEW_STUB+i
        offset=meta["private_offsets"][name]
        assert parts[stub].startswith(RBSR)
        assert unpack_from(">HH",parts[stub],2)==(NATIVE_GROUP,offset)
        checks+=dispatch_models(parts,NATIVE_GROUP,offset,stub)
        checks+=3
    blockers=dependency_audit()
    assert blockers["blocker_count"]==10
    assert blockers["decision"]=="BLOCKED_PUBLIC_128"
    checks+=3
    print("G5_P5R_STAGED_PRIVATE_B7_END_MC68020_AP20_LINK_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],
        sections=meta["sections"],group=meta["native_group"],
        group_bytes=meta["group_bytes"],PC16=meta["pc16_max"],
        original_b7_end_delta=meta["original_b7_end_delta"],
        stubs=meta["new_private_stubs"],callback=meta["callback_native_offset"],
        signatures=119,blockers=blockers["blocker_count"],
        public="UNBOUND/STAGED; NOT INSTALLABLE",
        Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    args=p.parse_args()
    check(args.vasm,args.reference_alpha14)
