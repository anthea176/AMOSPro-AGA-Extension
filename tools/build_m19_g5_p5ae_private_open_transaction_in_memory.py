#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ae RAM AP20 private transaction prototype; NO public Open rebinding.

Keep true Open index12/group145 byte-exact and six P5ad public routes
on ONE P5aa owner. Append a TRUSTED-pointer transaction entry inside
the source-identical P5aa native group; insert its PRIVATE RBSR stub
immediately before that group. The open pointer and B7 getter pointer
are NOT magically supplied by AP20: source-independent provisioning is
still an explicit blocker. Never install this image.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack,pack_into,unpack_from

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ad_b7_callback_export_in_memory import (
    stage as stage_p5ad, P5AA_GROUP as OLD_P5AA_GROUP,
)
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5aa_colocated_open_128_emit import emit as emit_p5aa
from m19_g5_p5ae_private_open_transaction_128_emit import emit,ENTRY
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5AD_SHA256="a232e9cf749fdbe98722aff73ab8e3a3f3f4b8a5ed9f173201c70451023c3002"
P5AD_BYTES=272800
P5AD_SECTIONS=315
PRIVATE_STUB=OLD_P5AA_GROUP
NEW_P5AA_GROUP=PRIVATE_STUB+1
RTS=bytes.fromhex("4e75")
TITLE=(b"AMOSPro AGA G5 P5ae private trusted Open transaction RAM ONLY\0"
       b"$VER: P5ae no public Open/End bridge; NOT INSTALLABLE\0")
TITLE+=bytes(len(TITLE)&1)
assert (PRIVATE_STUB,NEW_P5AA_GROUP)==(314,315)


def stage(parent:bytes, report:dict)->tuple[bytes,dict]:
    base,previous=stage_p5ad(parent,report)
    if (len(base)!=P5AD_BYTES or sha256(base).hexdigest()!=P5AD_SHA256 or
            previous["installable"] is not False):
        raise ValueError("G5-P5ae pinned G5-P5ad HUNK source changed")
    tokens,parts,_=unpack_ap20(base)
    if (len(parts)!=P5AD_SECTIONS or
            not parts[OLD_P5AA_GROUP].startswith(DISPATCH_V2) or
            previous["p5aa_group"]!=OLD_P5AA_GROUP):
        raise ValueError("G5-P5ae original P5ad AP20 layout changed")
    _,p5k=link_p5k(parent,report)
    symbols=report["bob_geometry_source"]["symbols"]
    cb=p5k["registered_b7_callback_offset"]
    names=("registry_state","registry_close_entry",
           "guarded_swap_entry","guarded_close_entry","b7_end_entry")
    if any(n not in symbols for n in names):
        raise ValueError("G5-P5ae P4b B7 source symbol drift")
    args=(p5k["selected_bank_delta"],p5k["b5_guard_delta"],
          *(cb-symbols[n] for n in names))
    oldnative,labels,_=emit_p5aa(args)
    if parts[OLD_P5AA_GROUP]!=DISPATCH_V2+oldnative:
        raise ValueError("G5-P5ae source P5aa/P5s/P5z native does not match HUNK")

    native,all_labels,receipt=emit(parts[OLD_P5AA_GROUP],labels)
    if (not native.startswith(parts[OLD_P5AA_GROUP]) or
            len(native)>MAX_UNIT_BYTES or
            receipt["source_prefix_bytes"]!=len(parts[OLD_P5AA_GROUP]) or
            receipt["private_group_entry"]!=all_labels[ENTRY]):
        raise ValueError("G5-P5ae unexpected native pointer-sequencer mutation")
    entry_off=receipt["unsigned_rbsr_offset"]
    if entry_off&1 or entry_off>=65536:
        raise ValueError("G5-P5ae unsigned AP20 native entry overflow")

    old=inspect(parse(base))
    if old["issues"] or token_role_issues(old["tokens"]):
        raise ValueError("G5-P5ae source AMOS tokens invalid")
    if any(r[role]>=PRIVATE_STUB for r in walk_tokens(tokens)
           for role in ("instruction","function")):
        raise ValueError("G5-P5ae unexpected public use of private native group")

    changed=[]
    rebase=0
    for i,part in enumerate(parts):
        if i==OLD_P5AA_GROUP:
            changed.append(RBSR+pack(">HH",NEW_P5AA_GROUP,entry_off)+RTS)
            changed.append(native)
            continue
        if part.startswith(RBSR):
            if (len(part) not in (8,12) or part[6:8]!=RTS or
                    (len(part)==12 and part[8:]!=b"GetP")):
                raise ValueError("G5-P5ae incompatible existing RBSR encoding")
            grp,off=unpack_from(">HH",part,2)
            if grp>=OLD_P5AA_GROUP:
                changed.append(RBSR+pack(">HH",grp+1,off)+part[6:])
                rebase+=1
                continue
        changed.append(part)

    if (len(changed)!=P5AD_SECTIONS+1 or
            changed[NEW_P5AA_GROUP]!=native or
            changed[PRIVATE_STUB][:2]!=RBSR or
            changed[145]!=parts[145] or
            changed[249]!=parts[249]):
        raise ValueError("G5-P5ae AP20 insertion touched existing source units")
    for i,part in enumerate(parts[:-1]):
        if i==OLD_P5AA_GROUP:
            continue
        if part.startswith(RBSR):
            old_group,old_off=unpack_from(">HH",part,2)
            new_group,new_off=unpack_from(">HH",changed[i],2)
            if new_off!=old_off or new_group!=old_group+int(old_group>=PRIVATE_STUB):
                raise ValueError("G5-P5ae existing RBSR target changed")
        elif changed[i]!=part:
            raise ValueError("G5-P5ae existing public/native entry mutated")

    oldpc=pc16_displacements(parts)
    newpc=pc16_displacements(changed)
    if (len(newpc)!=len(oldpc)+1 or
            not newpc or newpc[PRIVATE_STUB]!=6 or
            max(map(abs,newpc.values()))>=32766):
        raise ValueError("G5-P5ae PC16 signed displacement cannot be represented")
    image=repack_ap20(base,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(image)
    if (tk,ps,ttl)!=(tokens,changed,TITLE):
        raise ValueError("G5-P5ae AP20/HUNK roundtrip not byte-exact")
    after=inspect(parse(image))
    if (after["issues"] or token_role_issues(after["tokens"]) or
            after["tokens"]!=old["tokens"] or
            sum(bool(row["signature"]) for row in walk_tokens(tk))!=119):
        raise ValueError("G5-P5ae altered AMOS public name/signature/token")
    public_open=[r for r in walk_tokens(tk) if r["name"]=="aga screen open"]
    if (len(public_open)!=1 or public_open[0]["function"]!=12 or
            public_open[0]["signature"]!="00,0,0,0" or
            unpack_from(">HH",changed[12],2)!=(145,62656)):
        raise ValueError("G5-P5ae original public Open unexpectedly rebound")
    for name,new_idx in previous["public_routes"].items():
        if unpack_from(">H",changed[new_idx],2)[0]!=NEW_P5AA_GROUP:
            raise ValueError("G5-P5ae six public Bob/Swap/Close owners diverged")

    blockers=dependency_audit()
    if blockers["decision"]!="BLOCKED_PUBLIC_128" or blockers["blocker_count"]!=10:
        raise ValueError("G5-P5ae 64-slot legacy families must stay blocked")
    return image,dict(
        status="RAM_PRIVATE_TRUSTED_POINTER_OPEN_TRANSACTION_NOT_INSTALLABLE",
        sha256=sha256(image).hexdigest(), bytes=len(image),
        sections=len(changed), parent_sha256=P5AD_SHA256,
        new_private_stub=PRIVATE_STUB, new_p5aa_group=NEW_P5AA_GROUP,
        new_private_offset=entry_off,
        source_completion_offset=receipt["original_completion_group_entry"],
        appended_native_bytes=receipt["added_bytes"],
        p5aa_native_sha256=receipt["sha256"],
        p5aa_source_sha256=receipt["source_prefix_sha256"],
        native_labels=dict(entry=all_labels[ENTRY],
                           completion=receipt["original_completion_group_entry"]),
        links_rebased=rebase,
        signed_pc16_max=max(map(abs,newpc.values())),
        original_open_function12=(145,62656),
        public_routes=previous["public_routes"],
        signatures=119, legacy_64_blockers=10, installable=False,
        still_missing=("real AP20/runtime provisioning of two private native pointers",
                       "public Open and End atomic integration",
                       "ten historical 64-slot consumer families",
                       "Gate A integral, B/C/D, real DMA"),
        gates="Targeted source/68020/AP20 only; no true Runtime/Compiler",
    )


def build(vasm:Path,reference_alpha14:Path,*,return_image:bool=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    image,meta=stage(parent,report)
    return (image,meta) if return_image else meta


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    print("G5_P5AE_PRIVATE_OPEN_TRANSACTION_RAM_ONLY",
          build(args.vasm,args.reference_alpha14),flush=True)
