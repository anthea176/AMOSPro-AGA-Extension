#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c6: source-link private after-B7-Open completion RAM AP20.

Exactly reconstructed P5ll parent; only native group263 grows, and
private stub280 is appended. All 119 AMOS public signatures, source
prefix and preexisting 280 sections are preserved.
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
from build_m19_g5_p5ll_ap20_128_private_in_memory import link as link_p5ll
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5ll_unbound_open_rollback_emit import emit as emit_p5ll
from m19_g5_p5lm_open_completion_transaction_emit import emit as emit_p5lm,ENTRY

P5LL_SHA="7c0d769429b2573fe56e52d7504dd43eca4330c1fa398a9ad29af92e585babff"
P5LL_BYTES=224520
NATIVE_GROUP=263
NEW_STUB=280
TITLE=(b"AMOSPro AGA P5lm private Open completion P5k B8 RAM\0"
       b"$VER: P5lm after B7 Open P5k B8 rollback, NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5ll(parent,parent_report)
    if len(image)!=P5LL_BYTES or sha256(image).hexdigest()!=P5LL_SHA:
        raise ValueError("G5-P5lm exact source-built P5ll parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5lm expected P5ll 280 sections")
    _,p5k=link_p5k(parent,parent_report)
    symbols=parent_report["bob_geometry_source"]["symbols"]
    cb=p5k["registered_b7_callback_offset"]
    for name in ("registry_state","registry_close_entry",
                 "guarded_swap_entry","guarded_close_entry"):
        if name not in symbols:
            raise ValueError("G5-P5lm B7 source symbol missing "+name)
    rd=cb-symbols["registry_state"]
    cd=cb-symbols["registry_close_entry"]
    sd=cb-symbols["guarded_swap_entry"]
    xd=cb-symbols["guarded_close_entry"]
    bd=p5k["selected_bank_delta"]
    gd=p5k["b5_guard_delta"]
    previous,_,_=emit_p5ll(bd,gd,rd,cd,sd,xd)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+previous:
        raise ValueError("G5-P5lm previous P5ll native source bytes drift")
    native,labels,source_meta=emit_p5lm(bd,gd,rd,cd,sd,xd)
    if not native.startswith(previous) or len(native)%2:
        raise ValueError("G5-P5lm not source append-only")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[ENTRY])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+1 or len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("G5-P5lm AP20 group/section limit")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("G5-P5lm public/source groups drift")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("G5-P5lm private stubs 264..279 drift")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("G5-P5lm prefix modified")
    old,new=pc16_displacements(parts),pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in old.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if new[i]!=expected:
            raise ValueError(f"G5-P5lm PC16 displacement drift {i}")
    if NEW_STUB not in new or max(abs(v) for v in new.values())>=32766:
        raise ValueError("G5-P5lm RBSR PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=changed or ttl!=TITLE:
        raise ValueError("G5-P5lm AP20 HUNK/V2 roundtrip drift")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"]) or
            new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("G5-P5lm AMOS public ABI drift")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("G5-P5lm private stub leaked into AMOS API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5lj_sha=P5LL_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_sections_0_262=263,
        old_private_stubs_unmodified="264..279",
        native_group=NATIVE_GROUP,native_group_bytes=len(changed[NATIVE_GROUP]),
        native_sha256=source_meta["sha256"],
        registered_b7_registry_delta=rd,
        registered_b7_close_delta=cd,
        registered_b7_swap_delta=sd,
        original_guarded_close_delta=xd,
        new_private_stub=NEW_STUB,new_entry_offset=labels[ENTRY],
        pc16_max=max(abs(x) for x in new.values()),
        lifecycle="PRIVATE B7 opened screen then P5k boot/B8 bind; checked Close + P5ll on failure",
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
    print("G5_P5LM_PRIVATE_128_AFTER_B7_OPEN_COMPLETION_RAM_AP20",
          build(args.vasm,args.reference_alpha14),flush=True)
