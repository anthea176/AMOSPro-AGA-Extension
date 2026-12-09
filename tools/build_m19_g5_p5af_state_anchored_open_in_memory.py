#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5af: derive Open's relocated pointer from source AGA State.

RAM ONLY. Same P5ae native group315; only its PRIVATE RBSR stub314
retargets an append-only, source-native wrapper. No new AP20 section,
no change of public Open, Bob/Swap/Close owners, signatures or End.
Original B7 getter pointer remains an explicit *private* A1 input.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ae_private_open_transaction_in_memory import (
    stage as stage_p5ae,PRIVATE_STUB,NEW_P5AA_GROUP,
)
from m19_g5_p5ae_private_open_transaction_128_emit import (
    ENTRY as P5AE_ENTRY,GETP_SOURCE_OPEN_HEAD,
)
from m19_g5_p5af_state_anchored_open_128_emit import (
    emit,ENTRY as P5AF_ENTRY,AGA_STATE_NATIVE,AGA_OPEN_NATIVE,
)
from m19_p0c_program_end_bridge_emit import (
    END_SIGNATURE,END_STATE_DELTA,
)
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5AE_SHA256="bf455a4f75eda58838b0cd365da7bead53dcfdb75872ec3bcac298a40ceca18d"
P5AE_BYTES=273232
P5AE_SECTIONS=316
AGA_GROUP=145
RTS=bytes.fromhex("4e75")
TITLE=(b"AMOSPro AGA G5 P5af state-derived original Open private RAM ONLY\0"
       b"$VER: P5af B7 still requires private A1; NOT INSTALLABLE\0")
TITLE+=bytes(len(TITLE)&1)


def stage(parent:bytes, report:dict)->tuple[bytes,dict]:
    base,previous=stage_p5ae(parent,report)
    if (len(base)!=P5AE_BYTES or sha256(base).hexdigest()!=P5AE_SHA256 or
            previous["installable"] is not False):
        raise ValueError("G5-P5af parent P5ae HUNK SHA drift")
    tokens,parts,_=unpack_ap20(base)
    if (len(parts)!=P5AE_SECTIONS or
            not parts[NEW_P5AA_GROUP].startswith(DISPATCH_V2) or
            not parts[AGA_GROUP].startswith(DISPATCH_V2) or
            len(parts[AGA_GROUP])!=64042 or
            previous["new_private_stub"]!=PRIVATE_STUB or
            previous["new_p5aa_group"]!=NEW_P5AA_GROUP):
        raise ValueError("G5-P5af P5ae/AGA source group layout changed")

    aga=parts[AGA_GROUP]
    # The *same* original AGA native group includes State, End and
    # Open, so State->Open subtraction is invariant after relocation.
    endpos=len(DISPATCH_V2)+AGA_STATE_NATIVE+END_STATE_DELTA
    openpos=len(DISPATCH_V2)+AGA_OPEN_NATIVE
    if (endpos!=len(DISPATCH_V2)+0x5a or
            openpos!=62690 or
            aga[endpos:endpos+12]!=b"".join(pack(">I",x) for x in END_SIGNATURE) or
            unpack_from(">I",aga,openpos)[0]!=GETP_SOURCE_OPEN_HEAD):
        raise ValueError("G5-P5af AGA State/End/Open source ABI not authenticated: "
                         f"endpos={endpos} actual_end={aga[endpos:endpos+12].hex()} "
                         f"expected_end={b\u0027\u0027.join(pack(\u0027>I\u0027,x) for x in END_SIGNATURE).hex()} "
                         f"openpos={openpos} actual_open={aga[openpos:openpos+8].hex()} "
                         f"expected_open={GETP_SOURCE_OPEN_HEAD:08x}")

    old_native=parts[NEW_P5AA_GROUP]
    if (previous["p5aa_native_sha256"]!=sha256(old_native).hexdigest() or
            previous["native_labels"]["entry"]<len(DISPATCH_V2)):
        raise ValueError("G5-P5af old P5ae source not matched")
    native,labels,receipt=emit(
        old_native,{P5AE_ENTRY:previous["native_labels"]["entry"]})
    if (not native.startswith(old_native) or
            len(native)>MAX_UNIT_BYTES or
            labels[P5AF_ENTRY]!=receipt["group_entry"] or
            receipt["original_open_state_delta"]!=AGA_OPEN_NATIVE-AGA_STATE_NATIVE or
            receipt["original_p5ae_entry"]!=previous["native_labels"]["entry"]):
        raise ValueError("G5-P5af append-only native source drift")
    offset=receipt["unsigned_rbsr_offset"]
    if offset&1 or offset>=65536:
        raise ValueError("G5-P5af AP20 V2 unsigned offset invalid")

    newparts=list(parts)
    assert parts[PRIVATE_STUB]==RBSR+pack(">HH",NEW_P5AA_GROUP,
                                        previous["new_private_offset"])+RTS
    newparts[PRIVATE_STUB]=RBSR+pack(">HH",NEW_P5AA_GROUP,offset)+RTS
    newparts[NEW_P5AA_GROUP]=native
    for i,old in enumerate(parts):
        if i not in (PRIVATE_STUB,NEW_P5AA_GROUP) and newparts[i]!=old:
            raise ValueError("G5-P5af nonprivate AP20 segment changed")
    oldpc=pc16_displacements(parts)
    newpc=pc16_displacements(newparts)
    if (newpc!=oldpc or max(map(abs,newpc.values()))>=32766 or
            newpc[PRIVATE_STUB]!=6):
        raise ValueError("G5-P5af any compiler PC16 relocation changed")

    image=repack_ap20(base,tokens,newparts,TITLE)
    tk,ps,ttl=unpack_ap20(image)
    if (tk,ps,ttl)!=(tokens,newparts,TITLE):
        raise ValueError("G5-P5af AP20 HUNK roundtrip changed")
    before=inspect(parse(base));after=inspect(parse(image))
    if (before["issues"] or after["issues"] or
            token_role_issues(after["tokens"]) or
            before["tokens"]!=after["tokens"] or
            sum(bool(row["signature"]) for row in walk_tokens(tk))!=119):
        raise ValueError("G5-P5af public AMOS ABI drift")
    o=[r for r in walk_tokens(tk) if r["name"]=="aga screen open"]
    if (len(o)!=1 or o[0]["function"]!=12 or
            o[0]["signature"]!="00,0,0,0" or
            unpack_from(">HH",newparts[12],2)!=(AGA_GROUP,AGA_OPEN_NATIVE)):
        raise ValueError("G5-P5af original public Open rebound")
    for name,i in previous["public_routes"].items():
        if unpack_from(">H",newparts[i],2)[0]!=NEW_P5AA_GROUP:
            raise ValueError(f"G5-P5af public route {name} lost common owner")
    blockers=dependency_audit()
    if blockers["decision"]!="BLOCKED_PUBLIC_128" or blockers["blocker_count"]!=10:
        raise ValueError("G5-P5af cannot drop unresolved 64-slot consumers")
    return image,dict(
        status="RAM_PRIVATE_SINGLE_GETTER_POINTER_STATE_ANCHORED_OPEN_NOT_INSTALLABLE",
        sha256=sha256(image).hexdigest(),bytes=len(image),
        sections=len(newparts),parent_sha256=P5AE_SHA256,
        state_ptr_a5=0x1c8,aga_group=AGA_GROUP,
        source_state_native_offset=AGA_STATE_NATIVE,
        source_open_rbsr_offset=AGA_OPEN_NATIVE,
        source_end_state_delta=END_STATE_DELTA,
        open_from_state_delta=receipt["original_open_state_delta"],
        new_private_stub=PRIVATE_STUB,p5aa_group=NEW_P5AA_GROUP,
        wrapper_group_entry=receipt["group_entry"],
        wrapper_rbsr_offset=offset,
        original_p5ae_entry=receipt["original_p5ae_entry"],
        appended_native_bytes=receipt["appended_bytes"],
        p5aa_native_sha256=receipt["sha256"],
        signed_pc16_max=max(map(abs,newpc.values())),
        original_open_function12=(AGA_GROUP,AGA_OPEN_NATIVE),
        public_routes=previous["public_routes"],
        signatures=119,legacy_64_blockers=10,installable=False,
        still_missing=("B7 P5ad getter pointer in private A1 with Runtime/Compiler loading",
                       "single public Open transaction and final End owner",
                       "ten historical 64-slot public consumers",
                       "Gate A integral, B/C/D, real DMA"),
        gates="Targeted source/68020/AP20 only; real Open & P5aa body mocked",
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
    print("G5_P5AF_STATE_ANCHORED_OPEN_PRIVATE_RAM_ONLY",
          build(args.vasm,args.reference_alpha14),flush=True)
