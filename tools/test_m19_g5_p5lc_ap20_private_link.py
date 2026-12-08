#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c1 complete source-built in-RAM AP20 128 consumer ABI regression."""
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
from build_m19_g5_p5lb_ap20_128_private_in_memory import link as link_p5lb
from build_m19_g5_p5lc_ap20_128_private_in_memory import (
    link as link_p5lc,NEW_GROUP,FIRST_STUB,PRIVATE_KEYS,
)
from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
from m19_g5_p5lc_consumers_128_emit import emit as emit_p5lc
from test_m19_p0j_public_draw_gate_a import dispatch_models

def check(vasm,reference):
    parent,report=build_p4b(vasm,reference,return_image=True)
    old,old_meta=link_p5lb(parent,report)
    image,meta=link_p5lc(parent,report)
    assert sha256(image).hexdigest()==meta["sha256"]
    assert image==link_p5lc(parent,report)[0], "AP20 build non-deterministic"
    tk,old_parts,_=unpack_ap20(old)
    tokens,parts,_=unpack_ap20(image)
    assert tokens==tk
    assert len(old_parts)==268 and len(parts)==271
    assert parts[:263]==old_parts[:263]
    assert parts[264:268]==old_parts[264:268]
    assert parts[263].startswith(old_parts[263])
    _,b7,_=emit_b7()
    native,labels,sm=emit_p5lc(
        b7["p5i_b7_callback_entry"]-b7["bank_active_state"],
        b7["p5i_b7_callback_entry"]-b7["frame_guard_state"])
    assert parts[263]==DISPATCH_V2+native
    assert len(parts[263])<MAX_UNIT_BYTES
    before,after=inspect(parse(old)),inspect(parse(image))
    assert not after["issues"] and after["tokens"]==before["tokens"]
    assert len([t for t in walk_tokens(tokens) if t["signature"]])==119
    assert all(t["function"]<257 and t["instruction"]<257
               for t in walk_tokens(tokens))
    shifts=pc16_displacements(parts)
    assert max(map(abs,shifts.values()))<32766
    checks=10
    for i,(key,label) in enumerate(PRIVATE_KEYS):
        stub=parts[FIRST_STUB+i]
        assert stub.startswith(RBSR)
        assert unpack_from(">HH",stub,2)==(NEW_GROUP,labels[label])
        checks+=dispatch_models(parts,NEW_GROUP,labels[label],FIRST_STUB+i)
        checks+=1
    print("G5_P5LC_FULL_AP20_128_SHARED_CONSUMERS_MC68020_LINK_PASS",
          checks,dict(sha256=meta["sha256"],bytes=meta["bytes"],
          sections=meta["ap20_sections"],group=meta["native_group"],
          group_bytes=meta["native_group_bytes"],PC16=meta["PC16_max"],
          old_268_sections="PRESERVED",public="BYTE-EXACT 119 SIGNATURES",
          P1e="PRE-FLIGHT ONLY",P2d="SCAN/CAPTURE ONLY",
          system="OS/DMA MODELED IN CPU GATE; B/C/D NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    check(args.vasm,args.reference_alpha14)
