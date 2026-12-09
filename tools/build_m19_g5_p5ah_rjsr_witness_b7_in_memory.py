#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ah: RAM-only source AP20 witness of B7 relocation via AMOS Rjsr.

Intentional ALTERNATIVE to P5ag contiguous-only discovery. We return to
the byte-exact P5af HUNK, then append a private source MC68020 wrapper
and a NON-EXECUTED 6-byte Rjsr to ext13 native group249. AMOS source
+ B.s GRouJ and compiler/+APComp.s LRouJ can patch/include group249,
subject to real Runtime/Compiler validation. No public Open rebinding,
no installed Lib, no LAST_GOOD changes and no Rjsr execution.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from struct import pack,unpack_from
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5af_state_anchored_open_in_memory import (
    stage as stage_p5af,AGA_GROUP,PRIVATE_STUB,NEW_P5AA_GROUP,
)
from m19_g5_p5af_state_anchored_open_128_emit import ENTRY as P5AF_ENTRY
from m19_g5_p5ah_rjsr_witness_b7_getter_emit import (
    emit,ENTRY as P5AH_ENTRY,LINK,RJSR,EXTENSION,B7_GROUP,
    B7_GETTER_GROUP_OFFSET,B7_CALLBACK_GROUP_OFFSET,GETTER_SIGNATURE,
)
from m19_g5_p5k_public_compat_128_emit import MARKER,PROLOGUE
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5AF_SHA256="34bc4f2fa033bbd9d023306e0528c9ca56bf6bc2a3b0ce6b0207df059a26e78b"
P5AF_BYTES=273520
P5AF_SECTIONS=316
AGA_INIT_SOURCE_BLOB="b2de0fc624e1c2451e9ceb53f71218963d967b46"
AGA_INIT_SOURCE="src/native/m19_p2d/M19_UNIT142_INIT_ENTRY_MC68020.s"
RTS=bytes.fromhex("4e75")
TITLE=(b"AMOSPro AGA G5 P5ah non-executed Rjsr relocation witness RAM ONLY\0"
       b"$VER: P5ah Compiler/Runtime real reloc unqualified; NOT INSTALLABLE\0")
TITLE+=bytes(len(TITLE)&1)
assert (AGA_GROUP,B7_GROUP,PRIVATE_STUB,NEW_P5AA_GROUP)==(145,249,314,315)


def stage(parent:bytes,report:dict)->tuple[bytes,dict]:
    orig,prev=stage_p5af(parent,report)
    if (len(orig)!=P5AF_BYTES or sha256(orig).hexdigest()!=P5AF_SHA256
            or prev["installable"] is not False):
        raise ValueError("G5-P5ah P5af authoritative parent HUNK changed")
    path=Path(__file__).resolve().parents[1]/AGA_INIT_SOURCE
    raw=path.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()
    if (blob!=AGA_INIT_SOURCE_BLOB or
            raw.count(b"moveq #13,d0")!=1 or
            raw.count(b"move.l a0,456(a5)")!=1):
        raise ValueError("G5-P5ah source AGA extension number13/State not authenticated")

    tok,parts,_=unpack_ap20(orig)
    if (len(parts)!=P5AF_SECTIONS or
            not parts[AGA_GROUP].startswith(DISPATCH_V2) or
            not parts[B7_GROUP].startswith(DISPATCH_V2) or
            not parts[NEW_P5AA_GROUP].startswith(DISPATCH_V2) or
            prev["new_private_stub"]!=PRIVATE_STUB or
            prev["p5aa_group"]!=NEW_P5AA_GROUP or
            prev["wrapper_group_entry"]>=len(parts[NEW_P5AA_GROUP])):
        raise ValueError("G5-P5ah original AP20 source topology changed")
    b7=parts[B7_GROUP]
    if (b7[B7_GETTER_GROUP_OFFSET:B7_GETTER_GROUP_OFFSET+10]!=GETTER_SIGNATURE
            or b7[B7_CALLBACK_GROUP_OFFSET-4:B7_CALLBACK_GROUP_OFFSET]!=pack(">I",MARKER)
            or b7[B7_CALLBACK_GROUP_OFFSET:B7_CALLBACK_GROUP_OFFSET+4]!=pack(">I",PROLOGUE)
            or len(b7)!=B7_GETTER_GROUP_OFFSET+10
            or unpack_from(">HH",parts[12],2)!=(AGA_GROUP,62656)):
        raise ValueError("G5-P5ah source B7 getter/native marker or public Open changed")

    base=parts[NEW_P5AA_GROUP]
    if (sha256(base).hexdigest()!=prev["p5aa_native_sha256"] or
            prev["wrapper_rbsr_offset"]!=prev["wrapper_group_entry"]-34):
        raise ValueError("G5-P5ah original P5af source prefix altered")
    native,labels,receipt=emit(
        base,{P5AF_ENTRY:prev["wrapper_group_entry"]})
    if (not native.startswith(base) or len(native)>MAX_UNIT_BYTES or
            labels[P5AH_ENTRY]!=receipt["group_entry"] or
            labels[LINK]!=receipt["marker_at"] or
            native[labels[LINK]:]!=RJSR or
            receipt["marker_extension"]!=EXTENSION or
            receipt["marker_native_group"]!=B7_GROUP):
        raise ValueError("G5-P5ah Rjsr relocation witness altered prefix")
    offset=receipt["unsigned_rbsr_offset"]
    if not (0<=offset<=65535 and offset%2==0):
        raise ValueError("G5-P5ah RBSR private offset overflow")
    expected=RBSR+pack(">HH",NEW_P5AA_GROUP,
                       prev["wrapper_rbsr_offset"])+RTS
    if parts[PRIVATE_STUB]!=expected:
        raise ValueError("G5-P5ah original private P5af stub changed")
    changed=list(parts)
    changed[PRIVATE_STUB]=RBSR+pack(">HH",NEW_P5AA_GROUP,offset)+RTS
    changed[NEW_P5AA_GROUP]=native
    if (any(changed[i]!=parts[i] for i in range(len(parts))
             if i not in (PRIVATE_STUB,NEW_P5AA_GROUP)) or
            changed[AGA_GROUP]!=parts[AGA_GROUP] or
            changed[B7_GROUP]!=parts[B7_GROUP]):
        raise ValueError("G5-P5ah existing AP20 group modified")
    oldpc=pc16_displacements(parts)
    newpc=pc16_displacements(changed)
    if (oldpc!=newpc or newpc[PRIVATE_STUB]!=6 or
            max(map(abs,newpc.values()))>=32766):
        raise ValueError("G5-P5ah historical GRouB PC16 drift")
    image=repack_ap20(orig,tok,changed,TITLE)
    tk,ps,ttl=unpack_ap20(image)
    if (tk,ps,ttl)!=(tok,changed,TITLE):
        raise ValueError("G5-P5ah AP20/HUNK roundtrip drift")
    before=inspect(parse(orig));after=inspect(parse(image))
    if (before["issues"] or after["issues"] or
            token_role_issues(after["tokens"]) or
            before["tokens"]!=after["tokens"] or
            sum(bool(row["signature"]) for row in walk_tokens(tk))!=119):
        raise ValueError("G5-P5ah public tokens changed")
    for name,i in prev["public_routes"].items():
        if unpack_from(">H",changed[i],2)[0]!=NEW_P5AA_GROUP:
            raise ValueError(f"G5-P5ah public {name} lost common 128 owner")
    blockers=dependency_audit()
    if blockers["decision"]!="BLOCKED_PUBLIC_128" or blockers["blocker_count"]!=10:
        raise ValueError("G5-P5ah ten historical 64-slot consumers unresolved")
    return image,dict(
        status="RAM_PRIVATE_RJSR_NONEXECUTED_SOURCE_RELOCATION_WITNESS",
        sha256=sha256(image).hexdigest(),bytes=len(image),
        sections=len(changed),parent_sha256=P5AF_SHA256,
        state_ptr_a5=0x1c8,aga_group=AGA_GROUP,
        b7_group=B7_GROUP,source_extension_number=EXTENSION,
        init_source_git_blob=blob,
        b7_getter_group_offset=B7_GETTER_GROUP_OFFSET,
        b7_callback_group_offset=B7_CALLBACK_GROUP_OFFSET,
        marker_group_entry=receipt["marker_at"],
        marker_bytes=receipt["marker_hex"],
        marker_expected_after_relocation="4eb9 + relocated group249 address",
        wrapper_group_entry=receipt["group_entry"],
        wrapper_rbsr_offset=offset,
        original_p5af_entry=prev["wrapper_group_entry"],
        appended_native_bytes=receipt["appended_bytes"],
        p5aa_native_sha256=receipt["sha256"],
        signed_pc16_max=max(map(abs,newpc.values())),
        original_open_function12=(AGA_GROUP,62656),
        public_routes=prev["public_routes"],
        signatures=119,legacy_64_blockers=10,installable=False,
        historical_rjsr_warning="R49/R50 Runtime B FAILED while executing Rjsr; this marker MUST NOT be executed",
        compiler_contract="SOURCE only; requires real AMOS Compiler to resolve +include group249",
        runtime_contract="SOURCE only; requires +B.s compatible AMOS Runtime to patch own extension13",
        still_missing=("Gate B and C for actual Rjsr patching and target inclusion",
                       "single public Open transaction before any rebinding",
                       "ten historical 64-slot consumers",
                       "Gate A integral/D/physical DMA"),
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
    print("G5_P5AH_NONEXECUTED_AP20_RELOCATION_WITNESS_PRIVATE_RAM_ONLY",
          build(args.vasm,args.reference_alpha14),flush=True)
