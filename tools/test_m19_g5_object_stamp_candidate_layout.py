#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5b exact G5-P4b candidate AGA object/stamp layout audit.

Read-only. Rebuild source-pinned full 0.15 RAM candidate, find historical
object/identity region by BYTE IDENTITY, and evaluate whether expanding to
128 slots fits in the same V2 group. Do NOT repack or activate the variant.
"""
from __future__ import annotations

from pathlib import Path
from hashlib import sha256
from compiler_relocation import unpack_ap20
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from m19_g5_batch_word_capacity_source import build as build_p4b
from m19_p0f_object_identity_emit import (
    OBJ as old_object,AGA_CORE,emit_object_identity
)
from m19_g5_object_capacity_probe import emit as object_variants
from m19_g5_object_stamp_layout_probe import generate

PIN="f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1"

def verify(vasm,reference):
    binary,report=build_p4b(vasm,reference,return_image=True)
    assert sha256(binary).hexdigest()==PIN==report["sha256"]
    _tokens,groups,_title=unpack_ap20(binary)
    assert len(groups)==257
    old,_labels=emit_object_identity()
    object64,object128,_labels,_diff=object_variants()
    assert old_object==object64
    marker=object64+AGA_CORE+old
    occurrences=[(i,group.find(marker)) for i,group in enumerate(groups)
                 if group.find(marker)>=0]
    assert len(occurrences)==1,("object/identity region is not byte-exact",occurrences)
    group_id,start=occurrences[0]
    assert group_id==145,("AGA group unexpectedly moved",group_id)
    length=len(groups[group_id])
    offset_after=start+len(marker)
    expansion=(128-64)*(24+16)
    projected=length+expansion
    layout=generate()
    assert layout["layout_fits_compiler_unit"]
    assert projected<=MAX_UNIT_BYTES,("Compiler V2 group overflow",projected,MAX_UNIT_BYTES)
    assert len(marker)==len(object64)+len(AGA_CORE)+len(old)
    assert groups[group_id][offset_after:]==b"", (
        "P0f identity no longer ends the AGA group; source relink needs tail relocation",
        len(groups[group_id])-offset_after)
    assert len(groups[group_id])==layout["total_old"],("P5b full group size drift",length,layout["total_old"])
    assert projected==layout["total_new"]
    print("G5_P5B_FULL_CANDIDATE_AGA_LAYOUT_PASS",dict(
       parent_sha256=PIN,group=group_id,old_group_bytes=length,
       projected_128_group_bytes=projected,max_group_bytes=MAX_UNIT_BYTES,
       free_bytes=MAX_UNIT_BYTES-projected,region_start=start,
       old_region_bytes=len(marker),added_bytes=expansion,
       bridge_offset_old=layout["existing_bridge_delta"],
       bridge_offset_new=layout["new_bridge_delta"],
       public_bob_128="NOT LINKED",p1e_edit="NOT LINKED",
       p2d_swap="NOT LINKED",B_C_D="NOT EXECUTED"),flush=True)

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",required=True,type=Path)
    parser.add_argument("--reference-alpha14",required=True,type=Path)
    a=parser.parse_args()
    verify(a.vasm,a.reference_alpha14)
