#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2b2: source-built, RAM-only AP20 P1e native alloc/repack 128.

The complete candidate is sourced P4b->P5k->P5lb->P5lc->P5ld->P5le
plus P5lf appended to the SAME native group263, not a second Bob table.
No public signatures or prior AP20 stub bytes are changed; one private
RBSR stub273 invokes the new native entry. No installed .Lib generated.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5le_ap20_128_private_in_memory import link as link_p5le
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5le_p1e_prepared_128_emit import emit as emit_p5le
from m19_g5_p5lf_p1e_alloc_repack_128_emit import emit as emit_p5lf

P5LE_SHA="4354ec9cf011904b66d9edcd303017b4fb0c6b6835b43f346daf6cb95deb2995"
P5LE_BYTES=218712
NATIVE_GROUP=263
NEW_STUB=273
LABEL="p5lf_p1e_alloc_repack_commit_128_entry"
TITLE=(b"AMOSPro AGA P5lf private P1e Lst.Cree repack 128 source RAM\0"
       b"$VER: P5lf full private bank edit, no public API, not installed\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5le(parent,parent_report)
    if len(image)!=P5LE_BYTES or sha256(image).hexdigest()!=P5LE_SHA:
        raise ValueError("G5-P5le source parent AP20 candidate drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5le expected 273 AP20 sections group263")
    # Verified linked B7 and P5k labels from the P4b builder receipt.
    _,p5k=link_p5k(parent,parent_report)
    symbols=parent_report["bob_geometry_source"]["symbols"]
    if "registry_state" not in symbols:
        raise ValueError("B7 registry source label missing")
    reg_delta=(p5k["registered_b7_callback_offset"]
               -symbols["registry_state"])
    bd=p5k["selected_bank_delta"]
    gd=p5k["b5_guard_delta"]
    old_native,_,_=emit_p5le(bd,gd,reg_delta)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+old_native:
        raise ValueError("P5le exact source-native group changed")
    native,labels,source_meta=emit_p5lf(bd,gd,reg_delta)
    if not native.startswith(old_native) or len(native)%2:
        raise ValueError("P5lf changed old P5le native prefix")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[LABEL])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+1 or len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("G5-P5lf AP20 native section exceeds size")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("old public/private AP20 group modified")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("old private AP20 RBSR stubs changed")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("P5lf native suffix did not preserve P5le exact")
    prior=pc16_displacements(parts)
    new=pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in prior.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if new[i]!=expected:
            raise ValueError(f"prior RBSR PC16 drift {i}")
    if NEW_STUB not in new or max(abs(v) for v in new.values())>=32766:
        raise ValueError("new native private RBSR PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=changed or ttl!=TITLE:
        raise ValueError("P5lf HUNK/AP20 image roundtrip changed")
    prior_api,api=inspect(parse(image)),inspect(parse(result))
    if api["issues"] or token_role_issues(api["tokens"]) or api["tokens"]!=prior_api["tokens"]:
        raise ValueError("P5lf 119 AMOS token signatures changed")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("private P5lf command leaked into AMOS API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5le_sha=P5LE_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_sections_0_262=263,
        old_private_stubs_unmodified="264..272",
        native_group=NATIVE_GROUP,native_group_bytes=len(changed[NATIVE_GROUP]),
        native_source_bytes=len(native),native_sha256=source_meta["sha256"],
        registered_b7_registry_delta=reg_delta,
        new_private_stub=NEW_STUB,new_entry_offset=labels[LABEL],
        pc16_max=max(abs(x) for x in new.values()),
        P1e="PRIVATE P1e native Lst.Cree size/repack + P5le publish 128",
        rollback="Lst.Del on refusal; old P5le bytes intact",
        no_empty_bank="LAST IMAGE DELETE AND INITIAL EMPTY OLD STILL BLOCKED",
        cache="NO LIVE B7 CHIP REGISTRY; DMA/Close NOT INTEGRATED",
        public="UNCHANGED; NO TOKEN BOUND; NOT INSTALLED",
        gates="AP20 TARGETED ONLY; REAL AMOS B/C/D NOT RUN")

def build(vasm:Path,reference_alpha14:Path,*,return_image=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    image,meta=link(parent,report)
    return (image,meta) if return_image else meta

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    print("G5_P5LF_P1E_ALLOC_REPACK_128_AP20_RAM",
          build(args.vasm,args.reference_alpha14),flush=True)
