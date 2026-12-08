#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c3b source-link private P5lj Update+Swap in RAM-only AP20.

Source-built P4b->P5li parent is pinned by exact size/SHA.
Only BOB native group263 grows append-only, with private stub277.
Existing 119 public signatures/tokens and stubs 264..276 remain intact.
Never install or write a Lib/ASC/ABK. Not the 128 PUBLIC switchover.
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
from build_m19_g5_p5li_ap20_128_private_in_memory import link as link_p5li
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as emit_p5li
from m19_g5_p5lj_p2d_update_swap_128_emit import emit as emit_p5lj,ENTRY

P5LI_SHA="b654f9a9a0bc710ff22663306257ec695553f117fb5f7c9301de45bb3bd13f1a"
P5LI_BYTES=223716
NATIVE_GROUP=263
NEW_STUB=277
TITLE=(b"AMOSPro AGA P5lj private 128 BACK Update guarded Swap RAM\0"
       b"$VER: P5lj 128 Update+Swap private, NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5li(parent,parent_report)
    if len(image)!=P5LI_BYTES or sha256(image).hexdigest()!=P5LI_SHA:
        raise ValueError("G5-P5lj source-built P5li parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5lj expected 277 P5li sections")
    _,p5k=link_p5k(parent,parent_report)
    symbols=parent_report["bob_geometry_source"]["symbols"]
    cb=p5k["registered_b7_callback_offset"]
    for name in ("registry_state","registry_close_entry","guarded_swap_entry"):
        if name not in symbols:
            raise ValueError("P5lj B7 source symbols missing "+name)
    rd=cb-symbols["registry_state"]
    cd=cb-symbols["registry_close_entry"]
    sd=cb-symbols["guarded_swap_entry"]
    bd=p5k["selected_bank_delta"]
    gd=p5k["b5_guard_delta"]
    old_native,_,_=emit_p5li(bd,gd,rd,cd)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+old_native:
        raise ValueError("G5-P5lj prior P5li AP20 source bytes drift")
    native,labels,source_meta=emit_p5lj(bd,gd,rd,cd,sd)
    if not native.startswith(old_native) or len(native)%2:
        raise ValueError("G5-P5lj native not source append-only")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[ENTRY])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+1 or len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("G5-P5lj HUNK group/sections overflow")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("G5-P5lj public groups drift")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("G5-P5lj old private stubs 264..276 drift")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("G5-P5lj native prefix mismatch")
    before,after=pc16_displacements(parts),pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in before.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if after[i]!=expected:
            raise ValueError(f"G5-P5lj PC16 drift stub {i}")
    if NEW_STUB not in after or max(abs(v) for v in after.values())>=32766:
        raise ValueError("G5-P5lj PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=changed or ttl!=TITLE:
        raise ValueError("G5-P5lj AP20 HUNK/V2 roundtrip changed")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"]) or
            new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("G5-P5lj public AMOS ABI drift")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("G5-P5lj private stub leaked to public tokens")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5li_sha=P5LI_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_sections_0_262=263,
        old_private_stubs_unmodified="264..276",
        native_group=NATIVE_GROUP,native_group_bytes=len(changed[NATIVE_GROUP]),
        native_sha256=source_meta["sha256"],
        registered_b7_registry_delta=rd,
        registered_b7_close_delta=cd,
        registered_b7_swap_delta=sd,
        new_private_stub=NEW_STUB,new_entry_offset=labels[ENTRY],
        pc16_max=max(abs(x) for x in after.values()),
        P2d="PRIVATE P5ld BACK 128 then original B7 guarded Swap",
        public="BYTE-EXACT HISTORICAL 64; NOT INSTALLED",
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
    print("G5_P5LJ_PRIVATE_128_BACK_UPDATE_THEN_SWAP_RAM_AP20",
          build(args.vasm,args.reference_alpha14),flush=True)
