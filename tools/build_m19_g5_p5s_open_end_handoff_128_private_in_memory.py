#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5s source-built AP20 private post-Open End handoff; RAM ONLY.

Preserve exact P5r qualified 286-section parent, all 119 AMOS token
signatures and all old stubs, while appending one B7/P5lm/P5r private
completion entry to existing group263 and one private RBSR stub286.
No public Screen Open or End changes and no installed Library.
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
from build_m19_g5_p5r_end_callback_128_private_in_memory import link as link_p5r
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5r_end_callback_128_emit import emit as emit_p5r
from m19_g5_p5s_open_end_handoff_128_emit import emit as emit_p5s,ENTRY

P5R_SHA="cdbdfc4cf5c843eee69f140ffc19a9f14454676223dc9202f013e53a1200c5d1"
P5R_BYTES=227608
NATIVE_GROUP=263
NEW_STUB=286
TITLE=(b"AMOSPro AGA P5s original Open -> P5lm/B7 End private RAM ONLY\0"
       b"$VER: P5s staged P5r End Open handoff NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5r(parent,parent_report)
    if len(image)!=P5R_BYTES or sha256(image).hexdigest()!=P5R_SHA:
        raise ValueError("G5-P5s exact qualified P5r RAM parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5s unexpected P5r AP20 group/stub layout")
    _,p5k=link_p5k(parent,parent_report)
    cb=p5k["registered_b7_callback_offset"]
    symbols=parent_report["bob_geometry_source"]["symbols"]
    names=("registry_state","registry_close_entry","guarded_swap_entry",
           "guarded_close_entry","b7_end_entry")
    if any(n not in symbols for n in names):
        raise ValueError("G5-P5s source B7 callback/End labels missing")
    rd,cd,sd,xd,ed=(cb-symbols[n] for n in names)
    bd=p5k["selected_bank_delta"]
    gd=p5k["b5_guard_delta"]
    prefix,_,_=emit_p5r(bd,gd,rd,cd,sd,xd,ed)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+prefix:
        raise ValueError("G5-P5s source-pinned P5r prefix drift")
    native,labels,source_meta=emit_p5s(bd,gd,rd,cd,sd,xd,ed)
    if not native.startswith(prefix) or len(native)%2:
        raise ValueError("G5-P5s not append-only MC68020 native")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[ENTRY])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+1 or len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("G5-P5s native group too large for AP20")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("G5-P5s historical public/native section drift")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("G5-P5s historical private stub drift")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("G5-P5s old native prefix mutated")
    old_disp=pc16_displacements(parts)
    new_disp=pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in old_disp.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if new_disp[i]!=expected:
            raise ValueError(f"G5-P5s previous signed PC16 drift at {i}")
    if NEW_STUB not in new_disp or max(map(abs,new_disp.values()))>=32766:
        raise ValueError("G5-P5s Compiler signed PC16 range overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if (tk,ps,ttl)!=(tokens,changed,TITLE):
        raise ValueError("G5-P5s AP20/HUNK deterministic roundtrip drift")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (old_api["issues"] or new_api["issues"] or
            token_role_issues(new_api["tokens"]) or
            old_api["tokens"]!=new_api["tokens"]):
        raise ValueError("G5-P5s changed historical public AMOS ABI")
    if len([r for r in walk_tokens(tk) if r["signature"]])!=119:
        raise ValueError("G5-P5s unexpected AMOS signature count")
    if any(t["function"]>=257 or t["instruction"]>=257 for t in walk_tokens(tk)):
        raise ValueError("G5-P5s private entry leaked into public API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        p5r_parent_sha256=P5R_SHA,sections=len(ps),
        preserved_public_signatures=119,
        old_private_stubs_unmodified="264..285",
        native_group=NATIVE_GROUP,native_group_bytes=len(changed[NATIVE_GROUP]),
        native_source_sha256=source_meta["sha256"],
        new_private_stub=NEW_STUB,new_entry_offset=labels[ENTRY],
        pc16_max=max(map(abs,new_disp.values())),
        flow="ORIGINAL OPEN -> P5lm P5d/B8 -> B7 End -> P5r ARM",
        public="BYTE-EXACT HISTORICAL 64; NOT INSTALLABLE",
        Gates="TARGETED MC68020 CPU/AP20 ONLY; B/C/D NOT RUN")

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
    print("G5_P5S_OPEN_TO_B7_END_PRIVATE_128_RAM_AP20",
          build(args.vasm,args.reference_alpha14),flush=True)
