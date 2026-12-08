#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-b source-built RAM AP20 private B8 two physical page integration.

Extend exactly P5k group263 IN PLACE with an append-only P5l-a/B8/P5l-b
suffix, preserving every existing byte and private RBSR 257..262.
Add 4 private RBSR stubs 264..267 targeting existing group263.
NO new AMOS token, no public Bob/B8/Close redirection, no disk Lib.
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
from build_m19_g5_p5k_ap20_128_private_in_memory import (
    link as link_p5k,NEW_GROUP,PRIVATE_KEYS as P5K_KEYS,
)
from m19_g5_p5k_public_compat_128_emit import emit as emit_p5k
from m19_g5_p5lb_two_page_bridge_emit import emit as emit_p5lb

P5K_SHA="a1e27deda4d852eb475de7c1a97be67a57948f3cc30a8ee9f524220fe1e7d61a"
P5K_BYTES=205104
FIRST_STUB=NEW_GROUP+1
PRIVATE_KEYS=(
    ("bind","p5lb_b8_bind_entry"),
    ("capture","p5lb_b8_capture_entry"),
    ("restore","p5lb_b8_restore_entry"),
    ("retire_after_close","p5lb_b8_retire_after_close_entry"),
)
TITLE=(b"AMOSPro AGA G5-P5lb B8 two-page shared 128 PRIVATE SOURCE RAM\0"
       b"$VER: G5 P5lb not installed public 128 still blocked\0")
TITLE+=bytes(len(TITLE)&1)


def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5k(parent,parent_report)
    if len(image)!=P5K_BYTES or sha256(image).hexdigest()!=P5K_SHA:
        raise ValueError("P5k exact RAM source parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_GROUP+1 or NEW_GROUP!=263:
        raise ValueError("P5k AP20 layout unexpectedly changed")
    old,_,old_meta=emit_p5k(meta["selected_bank_delta"],meta["b5_guard_delta"])
    if parts[NEW_GROUP]!=DISPATCH_V2+old:
        raise ValueError("P5k group263 source prefix not exact")
    native,labels,source_meta=emit_p5lb(
        meta["selected_bank_delta"],meta["b5_guard_delta"])
    if not native.startswith(old):
        raise ValueError("P5lb native does not preserve exact P5k prefix")
    new=list(parts)
    new[NEW_GROUP]=DISPATCH_V2+native
    stubs=[
        RBSR+pack(">HH",NEW_GROUP,labels[name])+b"\x4e\x75"
        for _,name in PRIVATE_KEYS
    ]
    new.extend(stubs)
    if len(new)!=FIRST_STUB+len(stubs):
        raise ValueError("P5lb AP20 private stub count mismatch")
    if len(new[NEW_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("P5lb Compiler V2 native unit capacity exceeded")
    if new[:NEW_GROUP]!=parts[:NEW_GROUP]:
        raise ValueError("P5k stubs or old source changed")
    old_disp=pc16_displacements(parts)
    new_disp=pc16_displacements(new)
    for i,offset in old_disp.items():
        if new_disp[i]!=offset:
            raise ValueError("P5lb changed existing Compiler PC16 dispatch")
    if not all(abs(new_disp[FIRST_STUB+i])<32766 for i in range(len(stubs))):
        raise ValueError("P5lb new private stubs exceeded PC16")
    result=repack_ap20(image,tokens,new,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=new or ttl!=TITLE:
        raise ValueError("P5lb AP20 HUNK roundtrip changed")
    before=inspect(parse(image))
    after=inspect(parse(result))
    if (after["issues"] or token_role_issues(after["tokens"])
            or before["tokens"]!=after["tokens"]):
        raise ValueError("P5lb mutated public token table")
    if any(t["instruction"]>=257 or t["function"]>=257
           for t in walk_tokens(tk)):
        raise ValueError("P5lb private entries exposed to AMOS")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5k_sha=P5K_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_existing_sections=263,private_group=NEW_GROUP,
        private_group_bytes=len(new[NEW_GROUP]),
        private_stubs={key:FIRST_STUB+i for i,(key,_) in enumerate(PRIVATE_KEYS)},
        private_offsets={key:labels[name] for key,name in PRIVATE_KEYS},
        source_b8_bytes=source_meta["source_b8_bytes"],
        source_p5la_bytes=source_meta["source_p5la_bytes"],
        pc16_max=max(abs(x) for x in new_disp.values()),
        shared_128_owner="P5d/P0f original, NOT a second Bob table",
        two_pages="source-pinned native B8 Safe/WaitBlit per-BitMap snapshots",
        public="UNCHANGED HISTORICAL 64, NOT INSTALLED",
        gates="TARGETED AP20/CPU ONLY; B/C/D NOT RUN")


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
    print("G5_P5LB_AP20_PRIVATE_B8_128_SOURCE_ONLY",build(args.vasm,args.reference_alpha14),
          flush=True)
