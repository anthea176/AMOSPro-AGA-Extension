#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5aa source-built co-located post-Open, private AP20 RAM candidate.

P5z exact parent SHA 474b9d... (235020B, 303 sections). New private
stub303 DIRECTLY before new native group304; unsigned native offset may
exceed 32767, but source V2 uses unsigned UWORD + ADDA.L. All original
public token bytes and old groups/stubs preserved. The new co-located
roots are private; original public Open/Bob/Swap/Close have NOT yet been
redirected to them. NEVER install partial candidate.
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
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from build_m19_g5_p5z_open_arm_rollback_128_in_memory import stage as stage_p5z
from m19_g5_p5aa_colocated_open_128_emit import (
    source_parts,emit,ENTRY
)
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5Z_SHA256="474b9dbface5c6ebacc83bb44831f7a62390c5e2f22c64d720b00df64bcde87c"
P5Z_BYTES=235020
P5Z_SECTIONS=303
SOURCE_P5S_GROUP=268  # original source group263, moved +5 by P5u island
SOURCE_P5Z_GROUP=294  # appended P5t-b/P5y/P5z native group
PRIVATE_STUB=303
NATIVE_GROUP=304
RTS=bytes.fromhex("4e75")
TITLE=(b"AMOSPro AGA G5 P5aa COLOCATED P5s/P5z private RAM ONLY\0"
       b"$VER: P5aa no public Open/other routes, NOT INSTALLABLE\0")
TITLE+=bytes(len(TITLE)&1)


def stage(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    base,_=stage_p5z(parent,parent_report)
    if len(base)!=P5Z_BYTES or sha256(base).hexdigest()!=P5Z_SHA256:
        raise ValueError("G5-P5aa pinned P5z source HUNK parent drift")
    tokens,parts,_=unpack_ap20(base)
    if len(parts)!=P5Z_SECTIONS:
        raise ValueError("G5-P5aa original AP20 section count changed")
    # Reconstruct the EXACT production source emission parameters
    # originally used by build_m19_g5_p5s_open_end_handoff, not the
    # stand-alone B7 CPU fixture defaults. No HUNK disassembly or
    # unverified runtime absolute function pointer is introduced.
    _,p5k=link_p5k(parent,parent_report)
    symbols=parent_report["bob_geometry_source"]["symbols"]
    cb=p5k["registered_b7_callback_offset"]
    names=("registry_state","registry_close_entry",
           "guarded_swap_entry","guarded_close_entry","b7_end_entry")
    if any(name not in symbols for name in names):
        raise ValueError("G5-P5aa P4b source B7 symbols changed")
    source_args=(p5k["selected_bank_delta"],p5k["b5_guard_delta"],
                 *(cb-symbols[name] for name in names))
    native,labels,meta=emit(source_args)
    p5s,_,p5z,_,_,_=source_parts(source_args)
    for group,source,name in ((SOURCE_P5S_GROUP,p5s,"P5s"),
                              (SOURCE_P5Z_GROUP,p5z,"P5z")):
        actual=parts[group]
        expected=DISPATCH_V2+source
        if actual!=expected:
            raise ValueError(
                f"G5-P5aa {name} group{group} byte provenance drift: "
                f"actual={len(actual)} bytes sha={sha256(actual).hexdigest()} "
                f"expect={len(expected)} bytes sha={sha256(expected).hexdigest()} "
                f"prefix={actual[:16].hex()}")
    if (not native.startswith(p5s+p5z) or
            len(DISPATCH_V2)+len(native)>=MAX_UNIT_BYTES or
            labels[ENTRY]>0xffff or labels[ENTRY]&1):
        raise ValueError("G5-P5aa co-located native source/offset overflow")

    # Put PRIVATE RBSR entry BEFORE the long native group. An entry
    # AFTER a >32KiB native group would violate AMOS GRouB signed PC16.
    changed=[*parts,RBSR+pack(">HH",NATIVE_GROUP,labels[ENTRY])+RTS,
             DISPATCH_V2+native]
    if (len(changed)!=305 or changed[:P5Z_SECTIONS]!=parts or
            changed[PRIVATE_STUB][:2]!=RBSR or
            not changed[NATIVE_GROUP].startswith(DISPATCH_V2+p5s+p5z)):
        raise ValueError("G5-P5aa changed preexisting AP20 units")

    oldpc=pc16_displacements(parts)
    newpc=pc16_displacements(changed)
    if (any(newpc[k]!=v for k,v in oldpc.items()) or
            newpc[PRIVATE_STUB]!=6 or
            max(map(abs,newpc.values()))>=32766):
        raise ValueError("G5-P5aa AP20 cross-unit PC16 budget")
    if unpack_from(">HH",changed[PRIVATE_STUB],2)!=(NATIVE_GROUP,labels[ENTRY]):
        raise ValueError("G5-P5aa private stub target/unsigned offset mismatch")

    image=repack_ap20(base,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(image)
    if (tk,ps,ttl)!=(tokens,changed,TITLE) or image!=repack_ap20(base,tokens,changed,TITLE):
        raise ValueError("G5-P5aa non-deterministic HUNK roundtrip")
    before=inspect(parse(base));after=inspect(parse(image))
    if (before["issues"] or after["issues"] or token_role_issues(after["tokens"]) or
            before["tokens"]!=after["tokens"] or
            sum(bool(row["signature"]) for row in walk_tokens(tk))!=119):
        raise ValueError("G5-P5aa changed public AMOS name/signature/token")
    blockers=dependency_audit()
    if blockers["decision"]!="BLOCKED_PUBLIC_128" or blockers["blocker_count"]!=10:
        raise ValueError("G5-P5aa 64-slot consumer blockers must remain")
    return image,dict(
        status="RAM_PRIVATE_COLOCATED_POST_OPEN_NOT_INSTALLABLE",
        sha256=sha256(image).hexdigest(),bytes=len(image),
        sections=len(ps),parent_p5z_sha256=P5Z_SHA256,
        native_group=NATIVE_GROUP,native_bytes=len(native),
        native_sha256=meta["sha256"],
        source_p5s_sha256=meta["p5s_sha256"],
        source_p5z_sha256=meta["p5z_sha256"],
        source_p5s_args=source_args,
        source_p5s_parametrization=meta["p5s_parametrization"],
        private_stub=PRIVATE_STUB,entry=labels[ENTRY],
        pc16_max=max(map(abs,newpc.values())),private_pc16=newpc[PRIVATE_STUB],
        copied_source_groups=(SOURCE_P5S_GROUP,SOURCE_P5Z_GROUP),
        public_tokens="BYTE IDENTICAL to P5z; 119 signatures",
        public_open="HISTORICAL index12/group145 unchanged",
        separated_roots="original public Bob/Swap/Close still use old copies",
        source="P5s -> P5z via TWO LOCAL BSR.W calls; no cross-AP20 caller",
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
    print("G5_P5AA_128_COLOCATED_PRIVATE_OPEN_AP20_RAM_ONLY",
          build(a.vasm,a.reference_alpha14),flush=True)
