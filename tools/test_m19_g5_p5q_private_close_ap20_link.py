#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5q source-built RAM AP20 private Close link, no public Close rebinding."""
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
from build_m19_g5_p5lo_ap20_128_private_in_memory import link as link_p5lo
from build_m19_g5_p5q_private_close_guard_ap20_in_memory import (
    link as link_p5q,NATIVE_GROUP,NEW_STUB
)
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5q_close_guard_128_emit import emit as emit_p5q,ENTRY
from test_m19_p0j_public_draw_gate_a import dispatch_models

def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=link_p5lo(parent,report)
    result,meta=link_p5q(parent,report)
    assert sha256(result).hexdigest()==meta["sha256"]
    assert result==link_p5q(parent,report)[0], "P5q nondeterministic build"
    old_tokens,prior,_=unpack_ap20(before)
    tokens,parts,_=unpack_ap20(result)
    assert tokens==old_tokens
    assert len(prior)==283 and len(parts)==284
    assert parts[:NATIVE_GROUP]==prior[:NATIVE_GROUP]
    assert parts[NATIVE_GROUP].startswith(prior[NATIVE_GROUP])
    assert parts[NATIVE_GROUP+1:NEW_STUB]==prior[NATIVE_GROUP+1:]
    _,p5k=link_p5k(parent,report)
    cb=p5k["registered_b7_callback_offset"]
    symbols=report["bob_geometry_source"]["symbols"]
    rd=cb-symbols["registry_state"]
    cd=cb-symbols["registry_close_entry"]
    sd=cb-symbols["guarded_swap_entry"]
    xd=cb-symbols["guarded_close_entry"]
    native,labels,_=emit_p5q(
        p5k["selected_bank_delta"],p5k["b5_guard_delta"],rd,cd,sd,xd)
    assert parts[NATIVE_GROUP]==DISPATCH_V2+native
    assert len(parts[NATIVE_GROUP])<MAX_UNIT_BYTES
    old_api,new_api=inspect(parse(before)),inspect(parse(result))
    assert not old_api["issues"] and not new_api["issues"]
    assert new_api["tokens"]==old_api["tokens"]
    assert len([r for r in walk_tokens(tokens) if r["signature"]])==119
    assert all(r["function"]<257 and r["instruction"]<257
               for r in walk_tokens(tokens))
    shifts=pc16_displacements(parts)
    assert max(map(abs,shifts.values()))<32766
    stub=parts[NEW_STUB]
    assert stub.startswith(RBSR)
    assert unpack_from(">HH",stub,2)==(NATIVE_GROUP,labels[ENTRY])
    checks=10+dispatch_models(parts,NATIVE_GROUP,labels[ENTRY],NEW_STUB)
    print("G5_P5Q_PRIVATE_128_GUARDED_CLOSE_MC68020_AP20_LINK_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],sections=meta["sections"],
        native_group=NATIVE_GROUP,group_bytes=meta["native_group_bytes"],
        PC16=meta["pc16_max"],source_close_delta=xd,
        old_private_stubs="PRESERVED",public="119 SIGNATURES BYTE-EXACT",
        close="PRIVATE CHECKED B5 NOT BUSY -> ORIGINAL B7/P5lb",
        Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
