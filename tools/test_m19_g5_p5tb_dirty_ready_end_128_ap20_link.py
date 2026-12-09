#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5t-b RAM-only HUNK/AP20/PC16 3 native groups, true End callback."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5t_private_close_split_128_in_memory import link as link_p5ta
from build_m19_g5_p5tb_dirty_ready_end_128_in_memory import (
    link as link_p5tb,NEW_GROUP,STUBS
)
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=link_p5ta(parent,report)
    result,meta=link_p5tb(parent,report)
    assert sha256(result).hexdigest()==meta["sha256"]
    assert result==link_p5tb(parent,report)[0], "P5t-b RAM HUNK non-deterministic"
    old_tk,old_parts,_=unpack_ap20(before)
    tk,parts,_=unpack_ap20(result)
    assert tk==old_tk
    assert len(old_parts)==289 and len(parts)==293
    assert parts[:len(old_parts)]==old_parts
    assert all(parts[g].startswith(DISPATCH_V2) for g in (263,287,289))
    assert meta["new_group"]==NEW_GROUP
    assert parts[289].startswith(DISPATCH_V2)
    assert parts[289][len(DISPATCH_V2):].startswith(
        __import__("m19_g5_p5t_private_close_split_128_emit").emit()[0])
    old_pc,new_pc=pc16_displacements(old_parts),pc16_displacements(parts)
    assert all(new_pc[i]==v for i,v in old_pc.items())
    assert max(map(abs,new_pc.values()))<32766
    assert all(abs(new_pc[idx])<32766 for _,idx in STUBS)
    a,b=inspect(parse(before)),inspect(parse(result))
    assert not a["issues"] and not b["issues"]
    assert a["tokens"]==b["tokens"]
    assert len([x for x in walk_tokens(tk) if x["signature"]])==119
    assert not any(x["function"]>=257 or x["instruction"]>=257
                   for x in walk_tokens(tk))
    checks=18
    for name,idx in STUBS:
        assert parts[idx].startswith(RBSR)
        assert unpack_from(">HH",parts[idx],2)==(NEW_GROUP,meta["entry_offsets"][name])
        checks+=dispatch_models(parts,NEW_GROUP,meta["entry_offsets"][name],idx)
        checks+=3
    assert 0<meta["end_callback_offset"]<len(parts[NEW_GROUP])-len(DISPATCH_V2)
    blockers=dependency_audit()
    assert blockers["blocker_count"]==10
    assert blockers["decision"]=="BLOCKED_PUBLIC_128"
    checks+=5
    print("G5_P5TB_PRIVATE_128_END_DIRTY_READY_AP20_RAM_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],sections=meta["sections"],
        groups=(263,287,NEW_GROUP),new_group_bytes=meta["new_group_bytes"],
        pc16_max=meta["pc16_max"],private_pc16=meta["private_pc16"],
        stubs=meta["private_stub_indices"],End_Callback=meta["end_callback_offset"],
        preserved_sections=289,signatures=119,blockers=10,
        end="B7/P0c original; DIRTY/READY guarded, BUSY refused",
        public="PRIVATE; NOT INSTALLABLE",Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
