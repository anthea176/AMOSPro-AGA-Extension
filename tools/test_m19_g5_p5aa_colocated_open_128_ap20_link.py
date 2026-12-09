#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5aa exact AP20 clone bridge, unsigned offsets and native CPU route.

Check the private co-located group and executable RBSR stub on two
dispatcher CPU models, preserving all original public Open/Bob/Swap/Close
token bytes and old source groups. This is NOT a true AMOS Compiler
executable or installable Library.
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
from build_m19_g5_p5z_open_arm_rollback_128_in_memory import stage as stage_p5z
from build_m19_g5_p5aa_colocated_open_128_in_memory import (
    stage,P5Z_SHA256,PRIVATE_STUB,NATIVE_GROUP,
    SOURCE_P5S_GROUP,SOURCE_P5Z_GROUP
)
from m19_g5_p5aa_colocated_open_128_emit import (
    emit,source_parts,ENTRY
)
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_g5_b7_128_dependency_audit import audit as dependency_audit


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    before,_=stage_p5z(parent,report)
    assert sha256(before).hexdigest()==P5Z_SHA256
    image,meta=stage(parent,report)
    assert image==stage(parent,report)[0]
    assert sha256(image).hexdigest()==meta["sha256"]
    assert meta["installable"] is False
    tokens,parts,_=unpack_ap20(image)
    old_tokens,old_parts,_=unpack_ap20(before)
    assert tokens==old_tokens
    assert len(parts)==305 and len(old_parts)==303
    assert parts[:303]==old_parts
    assert parts[PRIVATE_STUB][:2]==RBSR
    assert parts[NATIVE_GROUP].startswith(DISPATCH_V2)
    assert not inspect(parse(image))["issues"]
    assert len([r for r in walk_tokens(tokens) if r["signature"]])==119
    assert meta["pc16_max"]==max(map(abs,pc16_displacements(parts).values()))<32766
    checks=14

    assert meta["source_p5s_parametrization"]=="SOURCE P4b parent"
    native,labels,native_meta=emit(meta["source_p5s_args"])
    p5s,sl,p5z,zl,_,_=source_parts(meta["source_p5s_args"])
    # The independent CPU fixture uses different source B7 delta words.
    # Prove identical entry/ABI/control-flow labels and EXACT identical
    # wrapper/rollback bytes, while the HUNK variant is rebuilt using
    # source P4b symbols instead of cloned binary or guessed addresses.
    fixture,fixture_labels,fixture_meta=emit()
    assert fixture_labels==labels
    assert fixture[len(p5s):]==native[len(p5s):]
    assert fixture_meta["p5s_bytes"]==len(p5s)
    assert native.startswith(p5s+p5z)
    assert parts[SOURCE_P5S_GROUP]==DISPATCH_V2+p5s
    assert parts[SOURCE_P5Z_GROUP]==DISPATCH_V2+p5z
    assert sha256(parts[SOURCE_P5S_GROUP]).hexdigest()==(
        "f1ab10d6330c3be7e0242d1d2052e77865e6f1d964730e60d19c237fce0b5c06")
    assert parts[NATIVE_GROUP]==DISPATCH_V2+native
    assert unpack_from(">HH",parts[PRIVATE_STUB],2)==(NATIVE_GROUP,labels[ENTRY])
    assert labels[ENTRY]==len(p5s)+len(p5z)==native_meta["entry"]
    assert labels[ENTRY]>32767 # deliberately exercise V2 UWORD not ADDA.W
    assert len(parts[NATIVE_GROUP])<65534
    checks+=10

    # Private stub before native group -> GRouB signed displacement +6
    # even with 37KiB source body and unsigned entry offset >32767.
    pc=pc16_displacements(parts)
    assert pc[PRIVATE_STUB]==6 and meta["private_pc16"]==6
    dispatch=dispatch_models(parts,NATIVE_GROUP,labels[ENTRY],PRIVATE_STUB)
    assert dispatch==2
    checks+=dispatch+2

    api_before=inspect(parse(before))["tokens"]
    api_after=inspect(parse(image))["tokens"]
    assert api_before==api_after and len(api_before)==len(api_after)
    open_rows=[row for row in walk_tokens(tokens) if row["name"]=="aga screen open"]
    assert len(open_rows)==1
    row=open_rows[0]
    assert row["signature"]=="00,0,0,0"
    assert row["function"]==12
    g,offset=unpack_from(">HH",parts[row["function"]],2)
    assert (g,offset)==(145,62656)
    assert parts[row["function"]]==old_parts[row["function"]]
    for name in ("aga bob","aga bob off","aga bob draw",
                 "aga bob auto update","aga swap","aga screen close"):
        old=[x for x in api_before if x["name"]==name]
        new=[x for x in api_after if x["name"]==name]
        assert old==new and len(new)==1
        checks+=1
    checks+=10

    # The exact prior 303 sections are byte preserved; none of their
    # public/private RBSR relocations or token targets was shifted.
    original_pc=pc16_displacements(old_parts)
    for i,part in enumerate(old_parts):
        assert parts[i]==part
        checks+=1
    for i,value in original_pc.items():
        assert pc[i]==value
        checks+=1
    blockers=dependency_audit()
    assert blockers["blocker_count"]==10
    assert blockers["decision"]=="BLOCKED_PUBLIC_128"
    checks+=4

    print("G5_P5AA_128_COLOCATED_POST_OPEN_AP20_RAM_PASS",
          checks,dict(sha256=meta["sha256"],bytes=meta["bytes"],
          sections=meta["sections"],native_sha256=meta["native_sha256"],
          group=NATIVE_GROUP,private_stub=PRIVATE_STUB,
          native_entry=labels[ENTRY],pc16_max=meta["pc16_max"],
          entry_offset_is_unsigned=labels[ENTRY]>32767,
          dispatcher_models=dispatch,
          historical_open=dict(index=12,group=145,offset=62656),
          copied_source_groups=(SOURCE_P5S_GROUP,SOURCE_P5Z_GROUP),
          signatures=119,blockers=10,
          public="TOKEN BYTE-EXACT; NONE rebased to cloned roots",
          installable=False,
          gates="Targeted AP20/MC68020 only, B/C/D/DMA NOT EXECUTED"),
          flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
