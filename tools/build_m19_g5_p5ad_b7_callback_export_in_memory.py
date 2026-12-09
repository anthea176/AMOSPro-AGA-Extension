#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ad: stage a private B7 P5I! callback exporter in one AP20 island.

An RBSR stub is inserted immediately BEFORE the original B7 native unit,
with source-native LEA (PC) returning the relocated B7 callback in A0.
Rebase all affected AP20 group/entry indices exactly; only the B7 native
suffix gains 10 bytes. Existing Open is untouched, and P5aa remains the
one source-native owner of six public 128 Bob/Swap/Close routes.

This is NOT a public Open handoff. No installation, no new public token,
no manual tests, no changes to any production or LAST_GOOD binary.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ab_six_public_routes_one_root_in_memory import (
    stage as stage_p5ab, ROUTES, NEW_NATIVE_GROUP as P5AB_OWNER,
)
from m19_g5_p5ad_b7_callback_export_128_emit import emit
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5AB_SHA256 = "9de862f97f74861c6f8630a38da595e0d51bd24e0e77f5ffebbbab9e3be5aa60"
P5AB_BYTES = 272768
P5AB_SECTIONS = 314
SOURCE_B7_GROUP = 248
EXPORT_STUB = SOURCE_B7_GROUP
B7_GROUP = EXPORT_STUB+1
P5AA_GROUP = P5AB_OWNER+1
RTS = bytes.fromhex("4e75")
TITLE = (b"AMOSPro AGA G5 P5ad B7 callback private PC-relative exporter RAM ONLY\0"
         b"$VER: P5ad no public Open/End handoff, NOT INSTALLABLE\0")
TITLE += bytes(len(TITLE)&1)
assert (EXPORT_STUB,B7_GROUP,P5AA_GROUP)==(248,249,314)


def stage(parent: bytes, report: dict) -> tuple[bytes, dict]:
    base, previous = stage_p5ab(parent, report)
    if (len(base) != P5AB_BYTES or sha256(base).hexdigest() != P5AB_SHA256
            or previous["installable"] is not False):
        raise ValueError("G5-P5ad pinned G5-P5ab native source/HUNK drift")
    tokens, parts, _ = unpack_ap20(base)
    _, p4b_parts, _ = unpack_ap20(parent)
    if (len(parts)!=P5AB_SECTIONS or
            len(p4b_parts[SOURCE_B7_GROUP])!=63342 or
            not p4b_parts[SOURCE_B7_GROUP].startswith(DISPATCH_V2) or
            len(parts[P5AB_OWNER])>=MAX_UNIT_BYTES):
        raise ValueError("G5-P5ad original P4b/P5ab AP20 group layout drift")
    native, labels, src = emit((
        p4b_parts[SOURCE_B7_GROUP],
        report["bob_geometry_source"]["symbols"],
    ))
    if (parts[SOURCE_B7_GROUP]!=native[:-src["appended_bytes"]] or
            len(native)>MAX_UNIT_BYTES or src["callback_group_offset"]!=63346):
        raise ValueError("G5-P5ad B7 provider not a source-exact append")
    if len(parts[145]) != 64042:
        raise ValueError("G5-P5ad original AGA Open source was altered")

    before = inspect(parse(base))
    if before["issues"] or token_role_issues(before["tokens"]):
        raise ValueError("G5-P5ad original AMOS tokens malformed")
    edited = bytearray(tokens)
    token_updates=0
    for row in walk_tokens(tokens):
        for role, off in (("instruction",0),("function",2)):
            old = row[role]
            if old>=EXPORT_STUB:
                if old>=65535:
                    raise ValueError("G5-P5ad AMOS token 16-bit index overflow")
                pack_into(">H", edited, row["offset"]+off, old+1)
                token_updates+=1

    changed=[]
    rebased_links=0
    for i,part in enumerate(parts):
        if i==SOURCE_B7_GROUP:
            changed.append(RBSR+pack(">HH",B7_GROUP,
                                    src["getter_rbsr_unsigned_offset"])+RTS)
            changed.append(native)
            continue
        if part.startswith(RBSR):
            if (len(part) not in (8,12) or part[6:8]!=RTS or
                    (len(part)==12 and part[8:]!=b"GetP")):
                raise ValueError(f"G5-P5ad unsupported AP20 native entry at {i}")
            group,off=unpack_from(">HH",part,2)
            if group>=EXPORT_STUB:
                if group>=65535:
                    raise ValueError("G5-P5ad AP20 native group index overflow")
                changed.append(RBSR+pack(">HH",group+1,off)+part[6:])
                rebased_links+=1
                continue
        changed.append(part)
    if (len(changed)!=P5AB_SECTIONS+1 or
            changed[B7_GROUP]!=native or
            changed[P5AA_GROUP]!=parts[P5AB_OWNER] or
            changed[145]!=parts[145]):
        raise ValueError("G5-P5ad moved/changed unintended native source")
    for i,part in enumerate(parts):
        j=i+int(i>=EXPORT_STUB)
        if i==SOURCE_B7_GROUP:
            continue
        if part.startswith(RBSR):
            old_group,old_off=unpack_from(">HH",part,2)
            new_group,new_off=unpack_from(">HH",changed[j],2)
            if new_off!=old_off or new_group!=old_group+int(old_group>=EXPORT_STUB):
                raise ValueError(f"G5-P5ad historical RBSR relocation drift at {i}")
        elif changed[j]!=part:
            raise ValueError(f"G5-P5ad unexpected native/marker change at {i}")

    oldpc=pc16_displacements(parts)
    newpc=pc16_displacements(changed)
    if (not newpc or len(newpc)!=len(oldpc)+1 or
            max(map(abs,newpc.values()))>=32766 or
            newpc[EXPORT_STUB]!=6):
        raise ValueError("G5-P5ad original Compiler PC16 / new B7 stub overflow")

    image=repack_ap20(base,bytes(edited),changed,TITLE)
    tk,ps,ttl=unpack_ap20(image)
    if (tk,ps,ttl)!=(bytes(edited),changed,TITLE):
        raise ValueError("G5-P5ad HUNK/AP20 roundtrip mismatch")
    after=inspect(parse(image))
    if (after["issues"] or token_role_issues(after["tokens"]) or
            len(before["tokens"])!=len(after["tokens"]) or
            [(r["name"],r["signature"]) for r in before["tokens"]]!=
            [(r["name"],r["signature"]) for r in after["tokens"]]):
        raise ValueError("G5-P5ad changed public AMOS ABI/tokens")
    for old,new in zip(before["tokens"],after["tokens"]):
        for role in ("instruction","function"):
            if new[role]!=old[role]+int(old[role]>=EXPORT_STUB):
                raise ValueError("G5-P5ad public token index rebase mismatch")
    rows={r["name"]:r for r in walk_tokens(tk) if r["signature"]}
    if (len(rows)!=118 or
            sum(bool(row["signature"]) for row in walk_tokens(tk))!=119):
        raise ValueError("G5-P5ad altered 119 AMOS public signatures")
    open_row=rows["aga screen open"]
    if (open_row["function"]!=12 or open_row["signature"]!="00,0,0,0" or
            unpack_from(">HH",changed[12],2)!=(145,62656)):
        raise ValueError("G5-P5ad original public Screen Open was touched")
    for name,*_ in ROUTES:
        mapped=rows[name]
        r=previous["routes"][name]
        n=r["new"]+1
        if (mapped[r["role"]]!=n or
                unpack_from(">H",changed[n],2)[0]!=P5AA_GROUP):
            raise ValueError(f"G5-P5ad unified 128 owner lost: {name}")
    blockers=dependency_audit()
    if blockers["decision"]!="BLOCKED_PUBLIC_128" or blockers["blocker_count"]!=10:
        raise ValueError("G5-P5ad unresolved 64-slot consumers wrongly accepted")
    return image, dict(
        status="RAM_ONLY_PRIVATE_RELOCATABLE_B7_EXPORT_NOT_INSTALLABLE",
        sha256=sha256(image).hexdigest(), bytes=len(image),
        sections=len(changed), parent_sha256=P5AB_SHA256,
        export_stub=EXPORT_STUB, b7_group=B7_GROUP,
        export_rbsr_offset=src["getter_rbsr_unsigned_offset"],
        export_callback_group_offset=src["callback_group_offset"],
        export_getter_group_offset=src["getter_group_offset"],
        export_pc_relative_displacement=src["pc_relative_displacement"],
        b7_native_sha256=src["sha256"],
        b7_native_bytes=len(native), old_b7_sha256=src["prefix_sha256"],
        appended_native_bytes=src["appended_bytes"],
        p5aa_group=P5AA_GROUP, signatures=119,
        rebased_rbsr=rebased_links, rebased_token_roles=token_updates,
        signed_pc16_max=max(map(abs,newpc.values())),
        original_open_function12=(145,62656),
        public_routes={n:previous["routes"][n]["new"]+1 for n,*_ in ROUTES},
        legacy_64_blockers=10, installable=False,
        still_missing=("AP20 multi-dispatch Open orchestration and End owner",
                       "ten historical 64-slot public consumers",
                       "Gate A integral, B/C/D, real DMA"),
        gates="Targeted MC68020/ABI/AP20 only; NOT Runtime/Compiler/DMA",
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
    a=parser.parse_args()
    print("G5_P5AD_B7_RELOCATABLE_PRIVATE_EXPORT_RAM_ONLY",
          build(a.vasm,a.reference_alpha14),flush=True)
