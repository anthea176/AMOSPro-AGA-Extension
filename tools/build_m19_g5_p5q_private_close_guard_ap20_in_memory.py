#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5q: private guarded 128 Close, source-built AP20 RAM candidate ONLY.

Exact G5-P5lo BUSY r2 parent plus append-only MC68020 P5q guard and one
PRIVATE RBSR stub. No public End/Open/Close token rebinding, no output Lib.
All existing 283 AP20 sections are source-pinned (group263 is extended)
and all 119 AMOS token signatures retain byte-for-byte identity.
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
from build_m19_g5_p5lo_ap20_128_private_in_memory import link as link_p5lo
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import emit as emit_p5lo
from m19_g5_p5q_close_guard_128_emit import emit as emit_p5q,ENTRY

P5LO_SHA="3602c7a7b547d97ade04cd512a9dfae1d107e6a12de18ba919c8d51f936d1b5c"
P5LO_BYTES=226216
NATIVE_GROUP=263
NEW_STUB=283
TITLE=(b"AMOSPro AGA P5q private 128 Close guarded RAM ONLY\0"
       b"$VER: P5q B5 BUSY refusal and original B7 postclose NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5lo(parent,parent_report)
    if len(image)!=P5LO_BYTES or sha256(image).hexdigest()!=P5LO_SHA:
        raise ValueError("G5-P5q exact qualified P5lo BUSY r2 RAM parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5q unexpected P5lo AP20 group/stub layout")
    _,p5k=link_p5k(parent,parent_report)
    bd=p5k["selected_bank_delta"]
    gd=p5k["b5_guard_delta"]
    rd=meta["registered_b7_registry_delta"]
    cd=meta["registered_b7_close_delta"]
    sd=meta["registered_b7_swap_delta"]
    xd=meta["original_guarded_close_delta"]
    prefix,_,_=emit_p5lo(bd,gd,rd,cd,sd,xd)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+prefix:
        raise ValueError("G5-P5q P5lo source prefix drift")
    native,labels,source_meta=emit_p5q(bd,gd,rd,cd,sd,xd)
    if not native.startswith(prefix) or len(native)%2:
        raise ValueError("G5-P5q Close wrapper not append-only")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[ENTRY])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+1 or len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("G5-P5q AP20 size/section bound")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("G5-P5q old public/native sections changed")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("G5-P5q old private stubs changed")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("G5-P5q private native prefix changed")
    old_disp=pc16_displacements(parts)
    new_disp=pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in old_disp.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if new_disp[i]!=expected:
            raise ValueError(f"G5-P5q source relative RBSR drift at {i}")
    if NEW_STUB not in new_disp or max(abs(x) for x in new_disp.values())>=32766:
        raise ValueError("G5-P5q Compiler PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=changed or ttl!=TITLE:
        raise ValueError("G5-P5q AP20 HUNK roundtrip drift")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"]) or
            new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("G5-P5q public ABI drift")
    if len([r for r in walk_tokens(tk) if r["signature"]])!=119:
        raise ValueError("G5-P5q unexpected public signature count")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("G5-P5q private entry leaked into AMOS API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        p5lo_parent_sha256=P5LO_SHA,sections=len(ps),
        preserved_public_tokens=119,preserved_sections_0_262=263,
        old_private_stubs_unmodified="264..282",native_group=NATIVE_GROUP,
        native_group_bytes=len(changed[NATIVE_GROUP]),
        source_native_sha256=source_meta["sha256"],
        new_private_stub=NEW_STUB,new_entry_offset=labels[ENTRY],
        pc16_max=max(abs(x) for x in new_disp.values()),
        guarded_close="B5 IDLE/valid DIRTY/READY; refuse BUSY/stale",
        original_close="B7 guarded Screen Close -> B8/P5d/P5k retirement",
        public="BYTE-EXACT HISTORICAL 64; NOT INSTALLABLE",
        Gates="TARGETED CPU/AP20 ONLY; REAL AMOS B/C/D NOT RUN")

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
    print("G5_P5Q_PRIVATE_128_GUARDED_CLOSE_RAM_AP20",
          build(args.vasm,args.reference_alpha14),flush=True)
