#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c1 RAM AP20: 128 P1e/P2d private consumers on one P5lb group.

Append-only to EXACT source-built P5lb group263 and stubs 264..267.
Add 3 RBSR private entries 268..270 without public token changes.
The read-only P1e guard and one-shot P2d capture are NOT public commands.
No library is written to dist/, no new assembler/toolchain.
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
from build_m19_g5_p5lb_ap20_128_private_in_memory import link as link_p5lb,NEW_GROUP
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5lb_two_page_bridge_emit import emit as emit_p5lb
from m19_g5_p5lc_consumers_128_emit import emit as emit_p5lc

P5LB_SHA="44e8ad176f7497a9a72c9a79a9c7daaa11d4efed321ed02dd6cf5f27fd857565"
P5LB_BYTES=216212
FIRST_STUB=268
PRIVATE_KEYS=(
    ("p2d_scan","p5lc_p2d_scan_128_entry"),
    ("p1e_preflight","p5lc_p1e_preflight_128_entry"),
    ("p2d_first_capture","p5lc_p2d_capture_once_128_entry"),
)
TITLE=(b"AMOSPro AGA G5-P5lc 128 P1e P2d PRIVATE SOURCE RAM\0"
       b"$VER: G5-P5lc private guards not installable public API\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5lb(parent,parent_report)
    if len(image)!=P5LB_BYTES or sha256(image).hexdigest()!=P5LB_SHA:
        raise ValueError("P5lb exact 216212-byte RAM source parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=FIRST_STUB or NEW_GROUP!=263:
        raise ValueError("P5lb AP20 HUNK native group layout changed")

    # The *linked* P4b/P5k Bob248 native labels are authoritative:
    # standalone B7 offsets are NOT the same placement.
    _,p5k_meta=link_p5k(parent,parent_report)
    bank_delta=p5k_meta["selected_bank_delta"]
    guard_delta=p5k_meta["b5_guard_delta"]
    prior,_,_=emit_p5lb(bank_delta,guard_delta)
    if parts[NEW_GROUP]!=DISPATCH_V2+prior:
        raise ValueError("source-verified P5lb group263 parent not exact")

    native,labels,source_meta=emit_p5lc(bank_delta,guard_delta)
    if not native.startswith(prior):
        raise ValueError("new native source changed any P5lb byte")
    new=list(parts)
    new[NEW_GROUP]=DISPATCH_V2+native
    stubs=[
        RBSR+pack(">HH",NEW_GROUP,labels[label])+b"\x4e\x75"
        for _,label in PRIVATE_KEYS
    ]
    new.extend(stubs)
    if len(new)!=FIRST_STUB+len(stubs):
        raise ValueError("P5lc 3 private stubs not contiguous")
    if len(new[NEW_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("P5lc private V2 native unit exceeds limit")
    if new[:NEW_GROUP]!=parts[:NEW_GROUP]:
        raise ValueError("public AP20 native groups or dispatch mutated")
    if new[NEW_GROUP+1:FIRST_STUB]!=parts[NEW_GROUP+1:]:
        raise ValueError("previous P5lb 4 private stubs mutated")
    if not new[NEW_GROUP].startswith(parts[NEW_GROUP]):
        raise ValueError("P5lb native byte-exact prefix changed")
    old_pc16=pc16_displacements(parts)
    new_pc16=pc16_displacements(new)
    growth=len(new[NEW_GROUP])-len(parts[NEW_GROUP])
    for i,offset in old_pc16.items():
        if i<NEW_GROUP:
            # The public BSR offsets and P5k prior private stubs are
            # located BEFORE the grown group263 and must stay byte-exact.
            if new_pc16[i]!=offset:
                raise ValueError(f"public/P5k private PC16 changed: {i}")
        elif NEW_GROUP<i<FIRST_STUB:
            # Previous P5lb private RBSR stubs are AFTER group263. Their
            # source-to-target PC16 legitimately grows by group growth,
            # while the stubs' HUNK bytes/target remain EXACTLY identical.
            if new_pc16[i]!=offset-growth:
                raise ValueError(f"P5lb private RBSR displacement drift: {i}")
        else:
            raise ValueError(f"unrecognized prior PC16 dispatch: {i}")
    for i in range(len(stubs)):
        if abs(new_pc16[FIRST_STUB+i])>=32766:
            raise ValueError("P5lc new private PC16 out of range")
    result=repack_ap20(image,tokens,new,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=new or ttl!=TITLE:
        raise ValueError("AP20 V2/HUNK bytes not roundtripped")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"])
            or new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("P5lc public API token role changed")
    if any(t["instruction"]>=257 or t["function"]>=257
           for t in walk_tokens(tk)):
        raise ValueError("private P5lc command leaked into public table")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5lb_sha=P5LB_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_existing_sections=263,
        untouched_previous_private_stubs=10,
        native_group=NEW_GROUP,native_group_bytes=len(new[NEW_GROUP]),
        native_source_bytes=len(native),native_source_sha256=source_meta["sha256"],
        new_stubs={key:FIRST_STUB+i for i,(key,_) in enumerate(PRIVATE_KEYS)},
        new_offsets={key:labels[label] for key,label in PRIVATE_KEYS},
        PC16_max=max(abs(x) for x in new_pc16.values()),
        P1e="READ ONLY PRE-FLIGHT 128 STAMPS, NOT A BANK EDIT",
        P2d="128 SCAN AND FIRST B8 CAPTURE, NO DRAW/SWAP",
        owner="SAME P5d/P0f 128 object table",
        public="UNCHANGED HISTORICAL 64; NOT INSTALLED",
        gates="AP20 TARGETED ONLY; REAL B/C/D NOT RUN")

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
    print("G5_P5LC_PRIVATE_128_CONSUMERS_AP20_SOURCE_RAM",
          build(args.vasm,args.reference_alpha14),flush=True)
