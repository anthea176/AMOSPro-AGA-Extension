#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c8: source-link private DIRTY READY Clear RAM AP20.

Exactly reconstructed P5ln parent; only native group263 grows, and
private stub282 is appended. All 119 AMOS public signatures, source
prefix and preexisting 282 sections are preserved.
No public Close/End rebinding, Lib output, installation or promotion.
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
from build_m19_g5_p5ln_ap20_128_private_in_memory import link as link_p5ln
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5ln_b8_clear_back_128_emit import emit as emit_p5ln
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import emit as emit_p5lo,ENTRY

P5LN_SHA="9d6749789d7bcaaf12a1a8c304799fb95f3455145096110b9fc503a4918c16bf"
P5LN_BYTES=225356
NATIVE_GROUP=263
NEW_STUB=282
TITLE=(b"AMOSPro AGA P5lo private 128 B8 Clear guard recovery RAM\0"
       b"$VER: P5lo B5 DIRTY READY recovery private, NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5ln(parent,parent_report)
    if len(image)!=P5LN_BYTES or sha256(image).hexdigest()!=P5LN_SHA:
        raise ValueError("G5-P5lo exact source-built P5ln parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5lo expected P5ln 282 sections")
    _,p5k=link_p5k(parent,parent_report)
    symbols=parent_report["bob_geometry_source"]["symbols"]
    cb=p5k["registered_b7_callback_offset"]
    for name in ("registry_state","registry_close_entry",
                 "guarded_swap_entry","guarded_close_entry"):
        if name not in symbols:
            raise ValueError("G5-P5lo B7 source symbol missing "+name)
    rd=cb-symbols["registry_state"]
    cd=cb-symbols["registry_close_entry"]
    sd=cb-symbols["guarded_swap_entry"]
    xd=cb-symbols["guarded_close_entry"]
    bd=p5k["selected_bank_delta"]
    gd=p5k["b5_guard_delta"]
    previous,_,_=emit_p5ln(bd,gd,rd,cd,sd,xd)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+previous:
        raise ValueError("G5-P5lo previous P5ln native source bytes drift")
    native,labels,source_meta=emit_p5lo(bd,gd,rd,cd,sd,xd)
    if not native.startswith(previous) or len(native)%2:
        raise ValueError("G5-P5lo not source append-only")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[ENTRY])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+1 or len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("G5-P5lo AP20 group/section limit")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("G5-P5lo public/source groups drift")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("G5-P5lo private stubs 264..281 drift")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("G5-P5lo prefix modified")
    old,new=pc16_displacements(parts),pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in old.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if new[i]!=expected:
            raise ValueError(f"G5-P5lo PC16 displacement drift {i}")
    if NEW_STUB not in new or max(abs(v) for v in new.values())>=32766:
        raise ValueError("G5-P5lo RBSR PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=changed or ttl!=TITLE:
        raise ValueError("G5-P5lo AP20 HUNK/V2 roundtrip drift")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"]) or
            new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("G5-P5lo AMOS public ABI drift")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("G5-P5lo private stub leaked into AMOS API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5lj_sha=P5LN_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_sections_0_262=263,
        old_private_stubs_unmodified="264..281",
        native_group=NATIVE_GROUP,native_group_bytes=len(changed[NATIVE_GROUP]),
        native_sha256=source_meta["sha256"],
        registered_b7_registry_delta=rd,
        registered_b7_close_delta=cd,
        registered_b7_swap_delta=sd,
        original_guarded_close_delta=xd,
        new_private_stub=NEW_STUB,new_entry_offset=labels[ENTRY],
        pc16_max=max(abs(x) for x in new.values()),
        lifecycle="PRIVATE DIRTY READY -> authenticated B8 BACK restore then B5 reset",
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
    print("G5_P5LO_PRIVATE_128_B8_CLEAR_GUARD_RECOVERY_RAM_AP20",
          build(args.vasm,args.reference_alpha14),flush=True)
