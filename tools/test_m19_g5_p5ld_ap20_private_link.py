#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ld source AP20 full in-RAM HUNK/PC16 private back update."""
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
from build_m19_g5_p5lc_ap20_128_private_in_memory import link as link_p5lc
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from build_m19_g5_p5ld_ap20_128_private_in_memory import (
    link as link_p5ld,NATIVE_GROUP,NEW_STUB,PRIVATE_LABEL
)
from m19_g5_p5ld_back_update_128_emit import emit as emit_p5ld
from test_m19_p0j_public_draw_gate_a import dispatch_models

def check(vasm,reference):
    parent,report=build_p4b(vasm,reference,return_image=True)
    old,old_meta=link_p5lc(parent,report)
    image,meta=link_p5ld(parent,report)
    assert sha256(image).hexdigest()==meta["sha256"]
    assert image==link_p5ld(parent,report)[0], "AP20 P5ld candidate nondeterministic"
    tk,prior,_=unpack_ap20(old)
    tokens,ps,_=unpack_ap20(image)
    assert tokens==tk
    assert len(prior)==271 and len(ps)==272
    assert ps[:NATIVE_GROUP]==prior[:NATIVE_GROUP]
    assert ps[NATIVE_GROUP].startswith(prior[NATIVE_GROUP])
    assert ps[NATIVE_GROUP+1:NEW_STUB]==prior[NATIVE_GROUP+1:]
    _,p5k_meta=link_p5k(parent,report)
    native,labels,_=emit_p5ld(
        p5k_meta["selected_bank_delta"],p5k_meta["b5_guard_delta"])
    assert ps[NATIVE_GROUP]==DISPATCH_V2+native
    assert len(ps[NATIVE_GROUP])<MAX_UNIT_BYTES
    before,after=inspect(parse(old)),inspect(parse(image))
    assert not after["issues"] and before["tokens"]==after["tokens"]
    assert len([t for t in walk_tokens(tokens) if t["signature"]])==119
    assert all(t["function"]<257 and t["instruction"]<257
               for t in walk_tokens(tokens))
    shifts=pc16_displacements(ps)
    assert max(map(abs,shifts.values()))<32766
    stub=ps[NEW_STUB]
    assert stub.startswith(RBSR)
    assert unpack_from(">HH",stub,2)==(NATIVE_GROUP,labels[PRIVATE_LABEL])
    checks=10+dispatch_models(ps,NATIVE_GROUP,labels[PRIVATE_LABEL],NEW_STUB)
    print("G5_P5LD_FULL_AP20_128_TWO_PAGE_UPDATE_MC68020_LINK_PASS",
          checks,dict(sha256=meta["sha256"],bytes=meta["bytes"],
          sections=meta["ap20_sections"],group=meta["native_group"],
          group_bytes=meta["native_group_bytes"],PC16=meta["pc16_max"],
          old_271_sections="PRESERVED",public="BYTE-EXACT 119 SIGNATURES",
          native_128_B8="PRIVATE, NOT INSTALLED",
          WinUAE_Runtime_Compiler="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
