#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2a: source-built, RAM-only AP20 private 128 Bob back refresh.

Keep ALL P5lc 271 AP20 sections; grow only its native group263 using
byte-exact P5ld suffix, and add ONE unexposed RBSR stub 271.
Public AMOS 119 signatures, reserved and legacy stubs remain unchanged.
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
from build_m19_g5_p5lc_ap20_128_private_in_memory import link as link_p5lc
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5lc_consumers_128_emit import emit as emit_p5lc
from m19_g5_p5ld_back_update_128_emit import emit as emit_p5ld

P5LC_BYTES=216812
P5LC_SHA="45336429d4d58764d4ae9d80c7879df60b8a00a50689e7c5cd172aacb21a4e86"
NATIVE_GROUP=263
NEW_STUB=271
PRIVATE_LABEL="p5ld_p2d_update_back_128_entry"
TITLE=(b"AMOSPro AGA G5 P5ld 128 Bob B8 two physical pages PRIVATE RAM\0"
       b"$VER: G5 P5ld uninstalled, no public 128 binding\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5lc(parent,parent_report)
    if len(image)!=P5LC_BYTES or sha256(image).hexdigest()!=P5LC_SHA:
        raise ValueError("P5lc exact 216812-byte AP20 parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB:
        raise ValueError("P5lc AP20 expected 271 sections")
    # Use P4b/P5k *linked* source label deltas, NOT standalone B7.
    _,p5k_meta=link_p5k(parent,parent_report)
    bank_delta=p5k_meta["selected_bank_delta"]
    guard_delta=p5k_meta["b5_guard_delta"]
    old_native,_,_=emit_p5lc(bank_delta,guard_delta)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+old_native:
        raise ValueError("P5lc source-linked native group263 changed")
    native,labels,source_meta=emit_p5ld(bank_delta,guard_delta)
    if not native.startswith(old_native):
        raise ValueError("P5ld changed source-native P5lc prefix")
    new=list(parts)
    new[NATIVE_GROUP]=DISPATCH_V2+native
    new.append(RBSR+pack(">HH",NATIVE_GROUP,labels[PRIVATE_LABEL])+b"\x4e\x75")
    if len(new)!=272 or len(new[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("P5ld AP20 native size/capacity invalid")
    if new[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("P5ld touched public AP20 or prior groups")
    if new[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("P5ld touched old private RBSR stub source bytes")
    if not new[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("P5ld native does not preserve old group prefix")

    prior=pc16_displacements(parts)
    current=pc16_displacements(new)
    growth=len(new[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,old in prior.items():
        expected=old if i<NATIVE_GROUP else old-growth
        if current[i]!=expected:
            raise ValueError(f"unexpected previous RBSR PC16 at index {i}")
    if NEW_STUB not in current or abs(current[NEW_STUB])>=32766:
        raise ValueError("new private P5ld RBSR overflow")
    result=repack_ap20(image,tokens,new,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=new or ttl!=TITLE:
        raise ValueError("P5ld HUNK/AP20 roundtrip changed")
    prior_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"])
            or new_api["tokens"]!=prior_api["tokens"]):
        raise ValueError("P5ld public AMOS signature changed")
    if any(t["instruction"]>=257 or t["function"]>=257
           for t in walk_tokens(tk)):
        raise ValueError("private P5ld new stub leaked into AMOS API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_sha256=P5LC_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_sections_0_262=263,
        old_private_stubs_unmodified="264..270, plus original earlier",
        native_group=NATIVE_GROUP,native_group_bytes=len(new[NATIVE_GROUP]),
        native_bytes=len(native),native_sha256=source_meta["sha256"],
        new_private_stub=NEW_STUB,new_entry_offset=labels[PRIVATE_LABEL],
        pc16_max=max(abs(x) for x in current.values()),
        P2d="FULL PRIVATE BACK REFRESH/CLEAR, GUARDED SWAP SEPARATE",
        B8="TWO PHYSICAL SNAPSHOTS, ONE P5d 128 OBJECT OWNER",
        P1e="PREFLIGHT ONLY, BANK EDIT STILL HISTORICAL 64",
        public="NO TOKENS REBOUND; NOT INSTALLED",
        gates="AP20 TARGETED, B/C/D NOT RUN")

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
    print("G5_P5LD_PRIVATE_128_BACK_UPDATE_AP20_RAM",build(args.vasm,args.reference_alpha14),flush=True)
