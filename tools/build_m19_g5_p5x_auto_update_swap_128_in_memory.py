#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5x RAM-only AP20 Auto Update(0/1) + Aga Swap 128 staged routes.

Parent: exact qualified G5-P5u with only Bob/Off/Draw staged.
Append a source-native P5x mode/Swap bridge to *third* native group294
(P5t-b prefix intact), then two source-matched FUNCTION token routes:
Aga Bob Auto Update(mode) and Aga Swap. There is NO public Open/End
unification, so the resulting mixed configuration MUST NOT be installed.
No old public AP20 code, native group263, 292 or protected file changes.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack,pack_into,unpack_from

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import GETP,RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from m19_g5_batch_word_capacity_source import build as build_p4b
from m19_g5_p5u_p5tb_staged_bob_routes import stage as stage_p5u
from m19_g5_p5tb_dirty_ready_end_128_emit import emit as emit_p5tb
from m19_g5_p5x_auto_update_swap_128_emit import emit,MODE,SWAP
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5U_SHA="94b55af2897cd25b7045ffef59a75e8a0ac1cec68e332de653b4401e72b512eb"
P5U_BYTES=233840
NATIVE_GROUP=294
PREVIOUS_STUBS=(295,296,297)
NEW_GETP=298
STUBS=((MODE,299),(SWAP,300))
ROUTES=(
    ("aga bob auto update","00",MODE),
    ("aga swap","0",SWAP),
)
RTS=bytes.fromhex("4e75")
TITLE=(b"AMOSPro AGA G5 P5x staged 128 Bob Auto Update and Swap RAM ONLY\0"
       b"$VER: P5x partial public routing - NO OPEN END, NOT INSTALLABLE\0")
TITLE+=bytes(len(TITLE)&1)


def stage(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    base,p5u=stage_p5u(parent,parent_report)
    if len(base)!=P5U_BYTES or sha256(base).hexdigest()!=P5U_SHA:
        raise ValueError("G5-P5x exact G5-P5u RAM parent drift")
    tokens,parts,_=unpack_ap20(base)
    if len(parts)!=NEW_GETP or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5x unexpected source AP20 groups")
    prior,_,prior_meta=emit_p5tb()
    native,labels,meta=emit()
    if (parts[NATIVE_GROUP]!=DISPATCH_V2+prior or
            not native.startswith(prior) or
            sha256(prior).hexdigest()!=prior_meta["sha256"] or
            len(DISPATCH_V2)+len(native)>=MAX_UNIT_BYTES):
        raise ValueError("G5-P5x source native P5t-b group drift/size")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    changed.append(GETP)
    for label,idx in STUBS:
        if idx!=len(changed) or not labels[label] or labels[label]&1:
            raise ValueError("G5-P5x invalid native entry/stub index")
        changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[label])+RTS)
    if len(changed)!=301 or changed[NEW_GETP]!=GETP:
        raise ValueError("G5-P5x malformed AP20 route island")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("G5-P5x source group263/292 or public entries changed")
    if changed[NATIVE_GROUP][:(len(parts[NATIVE_GROUP]))]!=parts[NATIVE_GROUP]:
        raise ValueError("G5-P5x modified P5t-b native source prefix")
    if changed[NATIVE_GROUP+1:NEW_GETP]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("G5-P5x changed historical private End stubs")
    for idx,part in enumerate(parts):
        if idx!=NATIVE_GROUP and changed[idx]!=part:
            raise ValueError("G5-P5x changed an older AP20 section")

    old_api=inspect(parse(base))
    if old_api["issues"] or token_role_issues(old_api["tokens"]):
        raise ValueError("G5-P5x source public token metadata invalid")
    edited=bytearray(tokens)
    binding={}
    for name,sig,label in ROUTES:
        matches=[row for row in old_api["tokens"]
                 if row["name"]==name and row["signature"]==sig]
        if len(matches)!=1:
            raise ValueError("G5-P5x ambiguous public token "+name)
        row=matches[0]
        if row["instruction"]!=1 or not 1<row["function"]<257:
            raise ValueError("G5-P5x unexpected historical function role "+name)
        idx=dict(STUBS)[label]
        pack_into(">H",edited,row["offset"]+2,idx)
        binding[name]=dict(old=row["function"],new=idx,
                           signature=sig,label=label,
                           native_offset=labels[label])
    result=repack_ap20(base,bytes(edited),changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if (tk,ps,ttl)!=(bytes(edited),changed,TITLE):
        raise ValueError("G5-P5x AP20 HUNK roundtrip drift")
    if result!=repack_ap20(base,bytes(edited),changed,TITLE):
        raise ValueError("G5-P5x candidate RAM HUNK non-deterministic")
    new_api=inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"])
            or len(new_api["tokens"])!=len(old_api["tokens"])):
        raise ValueError("G5-P5x token ABI malformed")
    for old,new in zip(old_api["tokens"],new_api["tokens"]):
        if (old["name"],old["signature"])!=(new["name"],new["signature"]):
            raise ValueError("G5-P5x public API name/signature mutated")
        changed_route=binding.get(old["name"])
        if (new["instruction"]!=old["instruction"] or
                new["function"]!=(changed_route["new"]
                  if changed_route else old["function"])):
            raise ValueError("G5-P5x unexpected token routing change")
    if len([r for r in walk_tokens(tk) if r["signature"]])!=119:
        raise ValueError("G5-P5x 119 historical signatures drift")
    old_pc,new_pc=pc16_displacements(parts),pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for idx,v in old_pc.items():
        want=v-growth if idx in PREVIOUS_STUBS else v
        if new_pc[idx]!=want:
            raise ValueError(f"G5-P5x historical PC16 drift {idx}")
    if max(map(abs,new_pc.values()))>=32766:
        raise ValueError("G5-P5x Compiler signed PC16 out of bounds")
    if any(unpack_from(">HH",changed[idx],2)!=(
            NATIVE_GROUP,labels[name]) for name,idx in STUBS):
        raise ValueError("G5-P5x staged source offset mismatch")
    blockers=dependency_audit()
    if blockers["decision"]!="BLOCKED_PUBLIC_128" or blockers["blocker_count"]!=10:
        raise ValueError("G5-P5x historic public64 dependency changed")
    return result,dict(
        status="RAM_ONLY_PARTIAL_FIVE_ROUTES_NOT_INSTALLABLE",
        sha256=sha256(result).hexdigest(),bytes=len(result),
        sections=len(ps),p5u_parent_sha256=P5U_SHA,
        p5tb_native_prefix_bytes=len(prior),source_group=NATIVE_GROUP,
        new_native_sha256=meta["sha256"],
        new_native_bytes=meta["native_bytes"],
        signed_pc16_max=max(map(abs,new_pc.values())),
        routes={name:(route["old"],route["new"]) for name,route in binding.items()},
        preserved_historical_signatures=119,
        preserved_old_private_stubs=PREVIOUS_STUBS,
        mode="Aga Bob Auto Update(0/1) controls source P5lj 128 Back+Swap",
        swap="Mode0: original B7 guarded Swap; Mode1: P5lj then B7 Swap",
        blockers=10,installable=False,
        gates="AP20 RAM/MC68020 only; A integral/B/C/D/DMA NOT EXECUTED")


def build(vasm:Path,reference_alpha14:Path,*,return_image=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    image,meta=stage(parent,report)
    return (image,meta) if return_image else meta


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    print("G5_P5X_128_AUTO_UPDATE_SWAP_AP20_RAM",
          build(args.vasm,args.reference_alpha14),flush=True)
