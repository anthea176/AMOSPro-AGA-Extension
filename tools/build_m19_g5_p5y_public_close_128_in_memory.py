#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5y RAM-only AP20 sixth staged route: Aga Screen Close.

Source parent: exact P5x HUNK 234916B/301 sections/119 signatures.
Append-only native group294, new instruction RBSR 301, redirect only
the original 'aga screen close' token INSTRUCTION index. No new tokens.
True public Open remains legacy/64: this mixed image is NON INSTALLABLE.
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
from build_m19_g5_p5x_auto_update_swap_128_in_memory import stage as stage_p5x
from m19_g5_p5u_p5tb_staged_bob_routes import INSERT_AT,ISLAND_SIZE
from m19_g5_p5x_auto_update_swap_128_emit import emit as emit_p5x
from m19_g5_p5y_public_close_128_emit import emit,ENTRY
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5X_SHA256="7745901a1843e8b4ccf43bb618a171cbb5e13f53b9c26fc158591df7082f132e"
P5X_BYTES=234916
P5X_SECTIONS=301
# Source-verified by exact P5x HUNK 7745901a... and CI decode.
# These are the ACTUAL historic public Aga Screen Close RBSR operands.
OLD_CLOSE_GROUP=248
OLD_CLOSE_OFFSET=29036
NATIVE_GROUP=294
PUBLIC_CLOSE_STUB=301
NAME="aga screen close"
RTS=bytes.fromhex("4e75")
TITLE=(b"AMOSPro AGA G5 P5y staged 128 Bob Screen Close RAM ONLY\0"
       b"$VER: P5y Close routed, Open still 64 NOT INSTALLABLE\0")
TITLE+=bytes(len(TITLE)&1)


def stage(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    base,meta_x=stage_p5x(parent,parent_report)
    if len(base)!=P5X_BYTES or sha256(base).hexdigest()!=P5X_SHA256:
        raise ValueError("G5-P5y exact qualified P5x HUNK source changed")
    tokens,parts,_=unpack_ap20(base)
    if len(parts)!=P5X_SECTIONS or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5y parent AP20 group/section layout drift")
    prefix,_,meta=emit_p5x()
    native,labels,newmeta=emit()
    if (parts[NATIVE_GROUP]!=DISPATCH_V2+prefix or
            not native.startswith(prefix) or
            newmeta["p5x_native_sha256"]!=sha256(prefix).hexdigest() or
            len(DISPATCH_V2)+len(native)>=MAX_UNIT_BYTES):
        raise ValueError("G5-P5y native P5x source prefix modified")

    original=inspect(parse(base))
    if original["issues"] or token_role_issues(original["tokens"]):
        raise ValueError("G5-P5y parent public tokens malformed")
    matches=[row for row in walk_tokens(tokens) if row["name"]==NAME]
    if len(matches)!=1:
        raise ValueError("G5-P5y historical Aga Screen Close ambiguous")
    row=matches[0]
    if (not row["signature"] or row["function"]!=1 or
            not 1<row["instruction"]<257):
        raise ValueError("G5-P5y historical Screen Close instruction ABI drift")
    old_stub=parts[row["instruction"]]
    if (not old_stub.startswith(RBSR) or
            old_stub[6:8]!=RTS or len(old_stub) not in (8,12)):
        raise ValueError("G5-P5y original Screen Close RBSR not verified")
    old_group,old_offset=unpack_from(">HH",old_stub,2)
    # The exact P5x image reveals public Aga Screen Close is a legacy
    # source unit248 entry at offset29036, NOT group263. Verify this
    # source-proven pointer before making any partial public token edit.
    if (old_group,old_offset)!=(OLD_CLOSE_GROUP,OLD_CLOSE_OFFSET):
        raise ValueError(
            f"G5-P5y historical Close source changed: "
            f"got group={old_group} offset={old_offset}")
    if (not parts[old_group].startswith(DISPATCH_V2)
            or old_offset & 1
            or old_offset>=len(parts[old_group])-len(DISPATCH_V2)):
        raise ValueError("G5-P5y legacy Close source unit/offset invalid")
    # Independently inventory any old public relays that could still
    # target native source group263, relocated to268 by P5u. A zero
    # count is valid; NEVER infer stale relays from the Close route.
    historical_stale=tuple(
        idx for idx in range(257)
        if parts[idx].startswith(RBSR) and
        unpack_from(">H",parts[idx],2)[0]==INSERT_AT
    )

    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    assert len(changed)==PUBLIC_CLOSE_STUB
    changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[ENTRY])+RTS)
    if len(changed)!=302 or changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("G5-P5y altered historical AP20 groups")
    if changed[NATIVE_GROUP][:len(parts[NATIVE_GROUP])]!=parts[NATIVE_GROUP]:
        raise ValueError("G5-P5y native group294 prefix not identical")
    if changed[NATIVE_GROUP+1:PUBLIC_CLOSE_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("G5-P5y changed P5u/P5x private routing")

    edited=bytearray(tokens)
    pack_into(">H",edited,row["offset"],PUBLIC_CLOSE_STUB)
    image=repack_ap20(base,bytes(edited),changed,TITLE)
    tk,ps,ttl=unpack_ap20(image)
    if (tk,ps,ttl)!=(bytes(edited),changed,TITLE):
        raise ValueError("G5-P5y AP20 HUNK roundtrip changed")
    if image!=repack_ap20(base,bytes(edited),changed,TITLE):
        raise ValueError("G5-P5y AP20 HUNK not deterministic")

    after=inspect(parse(image))
    if (after["issues"] or token_role_issues(after["tokens"]) or
            len(after["tokens"])!=len(original["tokens"])):
        raise ValueError("G5-P5y public AMOS signature/role drift")
    for before,new in zip(original["tokens"],after["tokens"]):
        if (before["name"],before["signature"])!=(new["name"],new["signature"]):
            raise ValueError("G5-P5y changed AMOS name/signature")
        if (new["instruction"]!=(
                PUBLIC_CLOSE_STUB if new["name"]==NAME else before["instruction"])
                or new["function"]!=before["function"]):
            raise ValueError("G5-P5y unexpected public token change")
    if sum(bool(r["signature"]) for r in walk_tokens(tk))!=119:
        raise ValueError("G5-P5y 119 historical signatures drift")

    before_pc=pc16_displacements(parts)
    after_pc=pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for idx,old in before_pc.items():
        expected=old-growth if NATIVE_GROUP<idx<PUBLIC_CLOSE_STUB else old
        if after_pc[idx]!=expected:
            raise ValueError(f"G5-P5y original PC16 relocation changed: {idx}")
    if max(map(abs,after_pc.values()))>=32766:
        raise ValueError("G5-P5y AMOS Compiler PC16 overflow")
    if unpack_from(">HH",changed[PUBLIC_CLOSE_STUB],2)!=(
            NATIVE_GROUP,labels[ENTRY]):
        raise ValueError("G5-P5y public Close native offset not source-proven")
    blockers=dependency_audit()
    if blockers["decision"]!="BLOCKED_PUBLIC_128" or blockers["blocker_count"]!=10:
        raise ValueError("G5-P5y 10 historical 64 consumer blockers must remain")
    return image,dict(
        status="RAM_ONLY_PARTIAL_SIX_ROUTES_NOT_INSTALLABLE",
        sha256=sha256(image).hexdigest(),bytes=len(image),
        sections=len(ps),parent_p5x_sha256=P5X_SHA256,
        native_group=NATIVE_GROUP,native_bytes=newmeta["native_bytes"],
        native_sha256=newmeta["sha256"],
        close=dict(old=row["instruction"],new=PUBLIC_CLOSE_STUB,
                   signature=row["signature"],role="instruction",
                   native_offset=labels[ENTRY],
                   old_source_group=old_group,
                   old_source_offset=old_offset,
                   source_group_preserved=True),
        preserved_public_signatures=119,
        original_legacy_group263_refs=historical_stale,
        original_legacy_group263_ref_count=len(historical_stale),
        historical_group263="INVENTORIED; any such references must be rebased before install",
        unchanged_sections_except_native_group_and_new=301,
        pc16_max=max(map(abs,after_pc.values())),
        routes="P5u Bob/Off/Draw, P5x Auto Update/Swap, P5y Screen Close",
        owner="P5tb End+Close authenticated after P5s private Open/ARM",
        blockers=10,installable=False,
        gates="AP20 RAM/MC68020 only; Gate A integral/B/C/D/DMA NOT EXECUTED")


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
    print("G5_P5Y_128_SCREEN_CLOSE_AP20_RAM_ONLY",
          build(args.vasm,args.reference_alpha14),flush=True)
