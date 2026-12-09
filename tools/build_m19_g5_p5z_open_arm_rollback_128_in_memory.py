#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5z RAM HUNK: private after-P5s Open P5tb ARM/Close rollback.

Build only after exact P5y source HUNK 234956B / 302 sections.
Append-only source group294, new PRIVATE RBSR stub302. All public
119 signatures, all previous AP20 tokens/indices and 301 historical
sections except native group294 are unchanged. Public Open NOT linked.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5y_public_close_128_in_memory import stage as stage_p5y
from m19_g5_p5y_public_close_128_emit import emit as emit_p5y
from m19_g5_p5z_open_arm_rollback_128_emit import emit,ENTRY
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5Y_SHA256="8d8225cd934e2eb0794cd3de383bc166c7505f9a56c7669afb50d70ed32603d3"
P5Y_BYTES=234956
NATIVE_GROUP=294
PRIVATE_STUB=302
TITLE=(b"AMOSPro AGA G5 P5z source Open-post-arm rollback RAM ONLY\0"
       b"$VER: P5z private ARM/Close, public Open NOT ROUTED or installable\0")
TITLE+=bytes(len(TITLE)&1)
RTS=bytes.fromhex("4e75")


def stage(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    base,_=stage_p5y(parent,parent_report)
    if len(base)!=P5Y_BYTES or sha256(base).hexdigest()!=P5Y_SHA256:
        raise ValueError("G5-P5z exact P5y source RAM HUNK parent drift")
    tokens,parts,_=unpack_ap20(base)
    if len(parts)!=PRIVATE_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5z parent AP20 group/section drift")
    old,_,old_meta=emit_p5y()
    native,labels,new_meta=emit()
    if (parts[NATIVE_GROUP]!=DISPATCH_V2+old or
            not native.startswith(old) or
            new_meta["p5y_native_sha256"]!=old_meta["sha256"] or
            len(DISPATCH_V2)+len(native)>=MAX_UNIT_BYTES):
        raise ValueError("G5-P5z modified immutable P5y/P5tb native prefix")

    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    if len(changed)!=PRIVATE_STUB:
        raise ValueError("G5-P5z non-source AP20 section count")
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[ENTRY])+RTS)
    if (len(changed)!=303 or changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]
            or changed[NATIVE_GROUP][:len(parts[NATIVE_GROUP])]!=parts[NATIVE_GROUP]
            or changed[NATIVE_GROUP+1:PRIVATE_STUB]!=parts[NATIVE_GROUP+1:]):
        raise ValueError("G5-P5z rewrote historical AP20 sections/stubs")

    previous_pc=pc16_displacements(parts)
    current_pc=pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for idx,val in previous_pc.items():
        expected=val-growth if idx>NATIVE_GROUP else val
        if current_pc[idx]!=expected:
            raise ValueError(f"G5-P5z altered existing signed PC16 {idx}")
    if max(map(abs,current_pc.values()))>=32766:
        raise ValueError("G5-P5z signed PC16 exceeds AMOS Compiler budget")
    if unpack_from(">HH",changed[PRIVATE_STUB],2)!=(NATIVE_GROUP,labels[ENTRY]):
        raise ValueError("G5-P5z new RBSR not pointing at source entry")

    image=repack_ap20(base,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(image)
    if (tk,ps,ttl)!=(tokens,changed,TITLE) or image!=repack_ap20(base,tokens,changed,TITLE):
        raise ValueError("G5-P5z non-deterministic HUNK/invalid roundtrip")
    before=inspect(parse(base));after=inspect(parse(image))
    if (before["issues"] or after["issues"] or
            token_role_issues(after["tokens"]) or
            before["tokens"]!=after["tokens"] or
            sum(bool(row["signature"]) for row in walk_tokens(tk))!=119):
        raise ValueError("G5-P5z changed public AMOS API")
    for row in walk_tokens(tk):
        if row["name"]=="aga screen open" and (
                row["instruction"]>=PRIVATE_STUB or row["function"]>=PRIVATE_STUB):
            raise ValueError("G5-P5z accidentally linked original public Open")
    blockers=dependency_audit()
    if blockers["decision"]!="BLOCKED_PUBLIC_128" or blockers["blocker_count"]!=10:
        raise ValueError("G5-P5z legacy 64 public consumers no longer audited")
    return image,dict(
        status="RAM_PRIVATE_POST_OPEN_ONLY_NOT_INSTALLABLE",
        sha256=sha256(image).hexdigest(),bytes=len(image),
        sections=len(ps),parent_p5y_sha256=P5Y_SHA256,
        native_group=NATIVE_GROUP,native_bytes=new_meta["native_bytes"],
        native_sha256=new_meta["sha256"],
        private_stub=PRIVATE_STUB,entry=labels[ENTRY],
        unchanged_public_tokens=119,
        unchanged_sections_except_294=302,
        pc16_max=max(map(abs,current_pc.values())),
        complete="P5s already privately complete -> P5tb ARM; P5t-a Close on refusal",
        public_open="NOT ROUTED; historical token/stub unchanged",
        blockers=10,installable=False,
        gates="Targeted MC68020/AP20 only; A integral/B/C/D/DMA NOT EXECUTED")


def build(vasm:Path,reference_alpha14:Path,*,return_image=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    image,meta=stage(parent,report)
    return (image,meta) if return_image else meta


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    a=parser.parse_args()
    print("G5_P5Z_128_PRIVATE_OPEN_ARM_ROLLBACK_AP20_RAM_ONLY",
          build(a.vasm,a.reference_alpha14),flush=True)
