#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5t-a TWO AP20 NATIVE GROUPS, RAM-only, without modifying P5s.

Keep every source group/stub from qualified P5s (287 entries) BYTE-EXACT.
Append an independent MC68020 native group287 and one private RBSR
stub288 targeting it. Cross-group P5q Close is invoked by dynamically
deriving a SOURCE-PINNED delta from the genuine P5r AMOS End callback.
Never use a made-up absolute address, cross-group BSR.W or alter tokens.

This is a test-only stage, NOT installable and NOT true AMOS Compiler C.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5s_open_end_handoff_128_private_in_memory import (
    link as link_p5s
)
from m19_g5_p5t_private_close_split_128_emit import emit,ENTRY

P5S_SHA="4babf900d7ce0c8f641425fdeab6d78937c7447793b3feb6509aecba97bdf4f5"
P5S_BYTES=228104
ORIGINAL_GROUP=263
NEW_GROUP=287
NEW_STUB=288
TITLE=(b"AMOSPro AGA P5t dual-group private 128 Close RAM-only\0"
       b"$VER: P5t split P5r End disarm then source P5q Close NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5s(parent,parent_report)
    if len(image)!=P5S_BYTES or sha256(image).hexdigest()!=P5S_SHA:
        raise ValueError("G5-P5t exact qualified P5s RAM parent drift")
    tokens,parts,_=unpack_ap20(image)
    if (len(parts)!=NEW_GROUP or
            not parts[ORIGINAL_GROUP].startswith(DISPATCH_V2)):
        raise ValueError("G5-P5t unexpected P5s AP20 layout")
    native,labels,source_meta=emit()
    if not 0<len(native)<MAX_UNIT_BYTES-len(DISPATCH_V2):
        raise ValueError("G5-P5t new independent native group out of range")
    if labels[ENTRY]!=0 or len(native)%2:
        raise ValueError("G5-P5t new private entry offset/alignment invalid")
    new_group=DISPATCH_V2+native
    stub=RBSR+pack(">HH",NEW_GROUP,labels[ENTRY])+bytes.fromhex("4e75")
    sections=[*parts,new_group,stub]
    if len(sections)!=NEW_STUB+1 or sections[:NEW_GROUP]!=parts:
        raise ValueError("G5-P5t mutated historical stubs or native units")
    # OLD group263 and every old private/public stub remain EXACT bytes,
    # including all P5r/P5s source route offsets and RBSR group indices.
    if sections[ORIGINAL_GROUP]!=parts[ORIGINAL_GROUP]:
        raise ValueError("G5-P5t old source group unexpectedly modified")
    old_pc16=pc16_displacements(parts)
    new_pc16=pc16_displacements(sections)
    if any(new_pc16[i]!=v for i,v in old_pc16.items()):
        raise ValueError("G5-P5t altered any historical signed PC16 link")
    if NEW_STUB not in new_pc16 or abs(new_pc16[NEW_STUB])>=32766:
        raise ValueError("G5-P5t independent group RBSR PC16 overflow")
    if unpack_from(">HH",stub,2)!=(NEW_GROUP,0):
        raise ValueError("G5-P5t incorrect private new-group route")
    result=repack_ap20(image,tokens,sections,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if (tk,ps,ttl)!=(tokens,sections,TITLE):
        raise ValueError("G5-P5t HUNK packing not deterministic")
    if result!=repack_ap20(image,tokens,sections,TITLE):
        raise ValueError("G5-P5t non-deterministic RAM HUNK")
    a,b=inspect(parse(image)),inspect(parse(result))
    if (a["issues"] or b["issues"] or
            token_role_issues(b["tokens"]) or a["tokens"]!=b["tokens"]):
        raise ValueError("G5-P5t public token or role drift")
    if len([x for x in walk_tokens(tk) if x["signature"]])!=119:
        raise ValueError("G5-P5t missing 119 AMOS signatures")
    if any(x["instruction"]>=257 or x["function"]>=257
           for x in walk_tokens(tk)):
        raise ValueError("G5-P5t private route leaked to public AMOS")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        p5s_parent_sha256=P5S_SHA,
        sections=len(sections),public_signatures=119,
        unchanged_original_sections=NEW_GROUP,
        original_native_group=ORIGINAL_GROUP,
        original_native_group_bytes=len(parts[ORIGINAL_GROUP]),
        independent_native_group=NEW_GROUP,
        independent_native_bytes=len(new_group),
        independent_native_sha256=source_meta["sha256"],
        new_private_stub=NEW_STUB,private_entry_offset=labels[ENTRY],
        pc16_max=max(map(abs,new_pc16.values())),
        private_pc16=new_pc16[NEW_STUB],
        cross_group="SOURCE-PINNED REGISTERED P5r End -> P5q dynamic JSR",
        public="UNCHANGED HISTORICAL 64; NOT INSTALLABLE",
        Gates="TARGETED MC68020/AP20 ONLY; B/C/D NOT RUN")

def build(vasm:Path,reference_alpha14:Path,*,return_image=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    result,meta=link(parent,report)
    return (result,meta) if return_image else meta

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    a=parser.parse_args()
    print("G5_P5T_SPLIT_PRIVATE_128_CLOSE_AP20_RAM",
          build(a.vasm,a.reference_alpha14),flush=True)
