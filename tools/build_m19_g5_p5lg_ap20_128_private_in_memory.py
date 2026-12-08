#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2b3a: append source-built P5lg canonical-empty P1e to RAM AP20.

Complete parent P4b->P5lf source-built in memory, exact P5lf checksum.
Grow ONLY native group 263, append one private RBSR stub 274, preserve all
public AMOS tokens and prior stubs. No installation, Runtime/Compiler claim.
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
from build_m19_g5_p5lf_ap20_128_private_in_memory import link as link_p5lf
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5lf_p1e_alloc_repack_128_emit import emit as emit_p5lf
from m19_g5_p5lg_p1e_empty_edge_128_emit import emit as emit_p5lg

P5LF_SHA="3e5185fe2d30cbde63519fa32aac201035f4054733ff97e6e19dfed41df38b21"
P5LF_BYTES=220784
NATIVE_GROUP=263
NEW_STUB=274
LABEL="p5lg_p1e_empty_edge_128_entry"
TITLE=(b"AMOSPro AGA P5lg private 128 P1e canonical empty source RAM\0"
       b"$VER: P5lg private empty edge; NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5lf(parent,parent_report)
    if len(image)!=P5LF_BYTES or sha256(image).hexdigest()!=P5LF_SHA:
        raise ValueError("G5-P5lf exact RAM source parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("P5lf expected 274 sections/group263")
    _,p5k=link_p5k(parent,parent_report)
    symbols=parent_report["bob_geometry_source"]["symbols"]
    if "registry_state" not in symbols:
        raise ValueError("Missing source-backed B7 registry label")
    cb=p5k["registered_b7_callback_offset"]
    registry_delta=cb-symbols["registry_state"]
    bank_delta=p5k["selected_bank_delta"]
    guard_delta=p5k["b5_guard_delta"]
    old_native,_,_=emit_p5lf(bank_delta,guard_delta,registry_delta)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+old_native:
        raise ValueError("P5lf native group not source-pinned")
    native,labels,source_meta=emit_p5lg(bank_delta,guard_delta,registry_delta)
    if not native.startswith(old_native) or len(native)%2:
        raise ValueError("P5lg mutated P5lf native prefix")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[LABEL])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+1 or len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("P5lg native group/HUNK section capacity")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("P5lg modified old public/native sections 0..262")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("P5lg modified original 264..273 private stub bytes")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("P5lg P5lf native append-only violated")
    before=pc16_displacements(parts)
    after=pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in before.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if after[i]!=expected:raise ValueError(f"prior RBSR PC16 drift {i}")
    if NEW_STUB not in after or max(abs(v) for v in after.values())>=32766:
        raise ValueError("P5lg new/old private RBSR PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=changed or ttl!=TITLE:
        raise ValueError("P5lg AP20 V2/HUNK roundtrip changed")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"]) or
            new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("P5lg public AMOS tokens mutated")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("P5lg unexposed private command leaked")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5lf_sha=P5LF_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_sections_0_262=263,
        old_private_stubs_unmodified="264..273",
        native_group=NATIVE_GROUP,native_group_bytes=len(changed[NATIVE_GROUP]),
        native_sha256=source_meta["sha256"],
        registered_b7_registry_delta=registry_delta,
        new_private_stub=NEW_STUB,new_entry_offset=labels[LABEL],
        pc16_max=max(abs(x) for x in after.values()),
        P1e="PRIVATE old empty insert / last delete to canonical 32-byte bank",
        cache="LIVE B7 CHIP REGISTRY REFUSED",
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
    print("G5_P5LG_P1E_CANONICAL_EMPTY_AP20_RAM",
          build(args.vasm,args.reference_alpha14),flush=True)
