#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5t RAM AP20: second MC68020 native unit + private RBSR, HUNK/PC16."""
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
from build_m19_g5_p5s_open_end_handoff_128_private_in_memory import link as link_p5s
from build_m19_g5_p5t_private_close_split_128_in_memory import (
    link as link_p5t,ORIGINAL_GROUP,NEW_GROUP,NEW_STUB
)
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=link_p5s(parent,report)
    result,meta=link_p5t(parent,report)
    assert sha256(result).hexdigest()==meta["sha256"]
    assert result==link_p5t(parent,report)[0], "P5t RAM HUNK non-deterministic"
    old_tk,old_parts,_=unpack_ap20(before)
    tk,parts,_=unpack_ap20(result)
    assert tk==old_tk
    assert len(old_parts)==287 and len(parts)==289
    assert parts[:len(old_parts)]==old_parts
    assert parts[ORIGINAL_GROUP]==old_parts[ORIGINAL_GROUP]
    assert parts[ORIGINAL_GROUP].startswith(DISPATCH_V2)
    assert parts[NEW_GROUP].startswith(DISPATCH_V2)
    assert parts[NEW_STUB].startswith(RBSR)
    assert unpack_from(">HH",parts[NEW_STUB],2)==(NEW_GROUP,0)
    assert all(parts[i]==old_parts[i] for i in range(len(old_parts)))
    old_pc,new_pc=pc16_displacements(old_parts),pc16_displacements(parts)
    assert all(new_pc[i]==v for i,v in old_pc.items())
    assert max(map(abs,new_pc.values()))<32766
    assert abs(new_pc[NEW_STUB])<32766
    a,b=inspect(parse(before)),inspect(parse(result))
    assert not a["issues"] and not b["issues"]
    assert a["tokens"]==b["tokens"]
    assert len([x for x in walk_tokens(tk) if x["signature"]])==119
    assert not any(x["function"]>=257 or x["instruction"]>=257
                   for x in walk_tokens(tk))
    checks=14+dispatch_models(parts,NEW_GROUP,0,NEW_STUB)
    blockers=dependency_audit()
    assert blockers["blocker_count"]==10
    assert blockers["decision"]=="BLOCKED_PUBLIC_128"
    checks+=3
    print("G5_P5T_SPLIT_PRIVATE_128_CLOSE_AP20_RAM_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],sections=meta["sections"],
        groups=(ORIGINAL_GROUP,NEW_GROUP),
        old_group_bytes=meta["original_native_group_bytes"],
        independent_group_bytes=meta["independent_native_bytes"],
        pc16_max=meta["pc16_max"],private_pc16=meta["private_pc16"],
        new_stub=NEW_STUB,signatures=119,blockers=blockers["blocker_count"],
        original_sections="ALL BYTE-EXACT",
        End="DIRTY/READY END CALLBACK NOT SOLVED",
        public="PRIVATE SPLIT ONLY; NOT INSTALLABLE",
        Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    args=p.parse_args()
    check(args.vasm,args.reference_alpha14)
