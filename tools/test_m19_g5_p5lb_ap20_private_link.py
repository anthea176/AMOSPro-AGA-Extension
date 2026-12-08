#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5lb complete AP20 RAM private two-page link/provenance regression."""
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
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from build_m19_g5_p5lb_ap20_128_private_in_memory import (
    link as link_p5lb,NEW_GROUP,FIRST_STUB,PRIVATE_KEYS,
)
from m19_g5_p5lb_two_page_bridge_emit import emit as emit_p5lb
from test_m19_p0j_public_draw_gate_a import dispatch_models


def check(vasm,reference):
    parent,report=build_p4b(vasm,reference,return_image=True)
    p5k,kmeta=link_p5k(parent,report)
    image,meta=link_p5lb(parent,report)
    assert sha256(image).hexdigest()==meta["sha256"]
    assert image==link_p5lb(parent,report)[0], "RAM builder nondeterministic"
    tk,parts,_=unpack_ap20(p5k)
    tokens,ps,_=unpack_ap20(image)
    assert tokens==tk and ps[:NEW_GROUP]==parts[:NEW_GROUP]
    assert len(parts)==264 and len(ps)==268
    native,labels,source_meta=emit_p5lb(
        kmeta["selected_bank_delta"],kmeta["b5_guard_delta"])
    assert ps[NEW_GROUP]==DISPATCH_V2+native
    assert ps[NEW_GROUP].startswith(parts[NEW_GROUP])
    assert len(ps[NEW_GROUP])<MAX_UNIT_BYTES
    before,after=inspect(parse(p5k)),inspect(parse(image))
    assert not after["issues"] and after["tokens"]==before["tokens"]
    assert len([t for t in walk_tokens(tokens) if t["signature"]])==119
    assert all(t["function"]<257 and t["instruction"]<257
               for t in walk_tokens(tokens))
    shifts=pc16_displacements(ps)
    assert max(map(abs,shifts.values()))<32766
    count=9
    for i,(key,label) in enumerate(PRIVATE_KEYS):
        stub=ps[FIRST_STUB+i]
        assert stub.startswith(RBSR)
        assert unpack_from(">HH",stub,2)==(NEW_GROUP,labels[label])
        count+=dispatch_models(ps,NEW_GROUP,labels[label],FIRST_STUB+i)
        count+=1
    print("G5_P5LB_FULL_AP20_PRIVATE_TWO_PAGE_B8_128_MC68020_LINK_PASS",
          count,dict(sha256=meta["sha256"],bytes=meta["bytes"],
                     sections=meta["ap20_sections"],group=NEW_GROUP,
                     group_bytes=meta["private_group_bytes"],
                     PC16=meta["pc16_max"],source_native_bytes=len(native),
                     legacy_public="BYTE EXACT",
                     OS_Blitter="MODELED IN SEPARATE CPU GATE",
                     B_C_D="NOT EXECUTED"),flush=True)
    return count


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
