#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2b3b: append B7 checked Chip-retire bridge to RAM-only AP20.

Complete source-built parent P4b->P5lg exact identity. ONLY native group263
grows; stub275 stays unexposed. Original public 119 signatures preserved.
No Lib written or B/C/D qualification claimed.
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
from build_m19_g5_p5lg_ap20_128_private_in_memory import link as link_p5lg
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5lg_p1e_empty_edge_128_emit import emit as emit_p5lg
from m19_g5_p5lh_b7_retire_chip_128_emit import emit as emit_p5lh

P5LG_SHA="fecbcc73c7ba5f22cab537c8cd44eabd38f8fe72fc7f2b9129a54a22e049baa3"
P5LG_BYTES=223104
NATIVE_GROUP=263
NEW_STUB=275
LABEL="p5lh_b7_retire_chip_128_entry"
TITLE=(b"AMOSPro AGA P5lh private checked B7 Chip retirement RAM\0"
       b"$VER: P5lh B7 source cache release private, NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5lg(parent,parent_report)
    if len(image)!=P5LG_BYTES or sha256(image).hexdigest()!=P5LG_SHA:
        raise ValueError("G5-P5lg exact source-built RAM AP20 drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("P5lg expected 275 AP20 sections group263")
    _,p5k=link_p5k(parent,parent_report)
    symbols=parent_report["bob_geometry_source"]["symbols"]
    for name in ("registry_state","registry_close_entry"):
        if name not in symbols:
            raise ValueError("B7 native source receipt missing "+name)
    cb=p5k["registered_b7_callback_offset"]
    registry_delta=cb-symbols["registry_state"]
    close_delta=cb-symbols["registry_close_entry"]
    bd=p5k["selected_bank_delta"]
    gd=p5k["b5_guard_delta"]
    old_native,_,_=emit_p5lg(bd,gd,registry_delta)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+old_native:
        raise ValueError("P5lg exact source group drift")
    native,labels,source_meta=emit_p5lh(bd,gd,registry_delta,close_delta)
    if not native.startswith(old_native) or len(native)%2:
        raise ValueError("P5lh changed old P5lg native prefix")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[LABEL])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+1 or len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("P5lh AP20 native unit/sections capacity")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("P5lh changed public or preexisting AP20 groups")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("P5lh changed prior private 264..274 stubs")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("P5lh native not append-only")
    previous,current=pc16_displacements(parts),pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in previous.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if current[i]!=expected:
            raise ValueError(f"prior RBSR PC16 drift {i}")
    if NEW_STUB not in current or max(abs(v) for v in current.values())>=32766:
        raise ValueError("P5lh RBSR PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=changed or ttl!=TITLE:
        raise ValueError("P5lh AP20 HUNK/V2 roundtrip changed")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"]) or
            new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("P5lh AMOS public API drift")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("P5lh private cache retirement leaked to public API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5lg_sha=P5LG_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_sections_0_262=263,
        old_private_stubs_unmodified="264..274",
        native_group=NATIVE_GROUP,native_group_bytes=len(changed[NATIVE_GROUP]),
        native_sha256=source_meta["sha256"],
        registered_b7_registry_delta=registry_delta,
        registered_b7_close_delta=close_delta,
        new_private_stub=NEW_STUB,new_entry_offset=labels[LABEL],
        pc16_max=max(abs(x) for x in current.values()),
        B7="PRIVATE original registry_close -> checked_release/WaitBlit/FreeVec",
        P1e="P5lg empty edge and P5lf nonempty linked in SAME native group",
        public="UNCHANGED HISTORICAL 64; NOT INSTALLED",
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
    print("G5_P5LH_PRIVATE_B7_CHIP_CACHE_RETIRE_RAM_AP20",
          build(args.vasm,args.reference_alpha14),flush=True)
