#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ag RAM AP20 private Runtime-layout pointer derivation, NEVER install.

Prove the source-concatenation invariant of AMOS interpreter +B.s, then
append an exact MC68020 B7-getter validator to the P5af owner group.
The public Open function12/group145 and 6 Bob/Swap/Close routes do NOT
change. The native source refuses a Compiler layout with no valid getter.
No real AMOS Runtime/Compiler execution is claimed.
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
from build_m19_g5_p5af_state_anchored_open_in_memory import (
    stage as stage_p5af,AGA_GROUP,PRIVATE_STUB,NEW_P5AA_GROUP,
)
from m19_g5_p5af_state_anchored_open_128_emit import (
    ENTRY as P5AF_ENTRY,AGA_STATE_GROUP,AGA_OPEN_RBSR,
)
from m19_g5_p5ag_contiguous_b7_getter_128_emit import (
    emit,ENTRY as P5AG_ENTRY,GETTER_SIGNATURE,
    B7_GETTER_GROUP_OFFSET,B7_CALLBACK_GROUP_OFFSET,
)
from m19_g5_p5k_public_compat_128_emit import MARKER,PROLOGUE
from m19_g5_b7_128_dependency_audit import audit as dependency_audit

P5AF_SHA256="34bc4f2fa033bbd9d023306e0528c9ca56bf6bc2a3b0ce6b0207df059a26e78b"
P5AF_BYTES=273520
P5AF_SECTIONS=316
B7_GROUP=249
RTS=bytes.fromhex("4e75")
TITLE=(b"AMOSPro AGA G5 P5ag contiguous AP20 Runtime B7 guarded RAM ONLY\0"
       b"$VER: P5ag NOT Compiler-safe; public Open UNCHANGED; NOT INSTALLABLE\0")
TITLE+=bytes(len(TITLE)&1)
assert (AGA_GROUP,B7_GROUP,PRIVATE_STUB,NEW_P5AA_GROUP)==(145,249,314,315)


def stage(parent:bytes,report:dict)->tuple[bytes,dict]:
    image,meta=stage_p5af(parent,report)
    if (len(image)!=P5AF_BYTES or sha256(image).hexdigest()!=P5AF_SHA256
            or meta["installable"] is not False):
        raise ValueError("G5-P5ag original P5af HUNK drift")
    tokens,parts,_=unpack_ap20(image)
    if (len(parts)!=P5AF_SECTIONS or
            not parts[AGA_GROUP].startswith(DISPATCH_V2) or
            not parts[B7_GROUP].startswith(DISPATCH_V2) or
            not parts[NEW_P5AA_GROUP].startswith(DISPATCH_V2) or
            meta["new_private_stub"]!=PRIVATE_STUB or
            meta["p5aa_group"]!=NEW_P5AA_GROUP or
            meta["state_ptr_a5"]!=0x1c8 or
            meta["source_state_group_offset"]!=AGA_STATE_GROUP):
        raise ValueError("G5-P5ag original AP20 source topology changed")
    b7=parts[B7_GROUP]
    getter_at=B7_GETTER_GROUP_OFFSET
    cb=B7_CALLBACK_GROUP_OFFSET
    if (b7[getter_at:getter_at+10]!=GETTER_SIGNATURE or
            b7[cb-4:cb]!=pack(">I",MARKER) or
            b7[cb:cb+4]!=pack(">I",PROLOGUE) or
            getter_at+10!=len(b7)):
        raise ValueError("G5-P5ag B7 getter/callback source signature drift")
    if unpack_from(">HH",parts[12],2)!=(AGA_GROUP,AGA_OPEN_RBSR):
        raise ValueError("G5-P5ag original public Open source changed")
    # From interpreter +B.s Library_Load: code native segments are
    # concatenated in increasing AP20 index, ONE relocated code allocation.
    starts=[]
    position=0
    for part in parts:
        starts.append(position)
        position+=len(part)
    delta=starts[B7_GROUP]+getter_at-(starts[AGA_GROUP]+AGA_STATE_GROUP)
    assert delta==sum(len(parts[i]) for i in range(AGA_GROUP,B7_GROUP))+getter_at-AGA_STATE_GROUP
    if not 65536<delta<0x10000000 or delta&1:
        raise ValueError("G5-P5ag State-to-getter delta out of MC68020 domain")

    root=parts[NEW_P5AA_GROUP]
    if (sha256(root).hexdigest()!=meta["p5aa_native_sha256"] or
            not root.startswith(DISPATCH_V2) or
            meta["wrapper_group_entry"]>=len(root)):
        raise ValueError("G5-P5ag P5af prefix source mismatch")
    newroot,labels,receipt=emit(
        root,{P5AF_ENTRY:meta["wrapper_group_entry"]},
        state_to_getter=delta)
    if (not newroot.startswith(root) or len(newroot)>MAX_UNIT_BYTES or
            labels[P5AG_ENTRY]!=len(root) or
            receipt["state_to_getter"]!=delta or
            receipt["p5af_local_entry"]!=meta["wrapper_group_entry"]):
        raise ValueError("G5-P5ag append-only Runtime guard invalid")
    newoff=receipt["unsigned_rbsr_offset"]
    expected=RBSR+pack(">HH",NEW_P5AA_GROUP,
                       meta["wrapper_rbsr_offset"])+RTS
    if parts[PRIVATE_STUB]!=expected:
        raise ValueError("G5-P5ag original private AP20 pointer stub changed")
    newparts=list(parts)
    newparts[PRIVATE_STUB]=RBSR+pack(">HH",NEW_P5AA_GROUP,newoff)+RTS
    newparts[NEW_P5AA_GROUP]=newroot
    if (any(newparts[i]!=parts[i] for i in range(len(parts))
            if i not in (PRIVATE_STUB,NEW_P5AA_GROUP)) or
            newparts[AGA_GROUP]!=parts[AGA_GROUP] or
            newparts[B7_GROUP]!=parts[B7_GROUP]):
        raise ValueError("G5-P5ag historical source bytes modified")
    oldpc=pc16_displacements(parts)
    newpc=pc16_displacements(newparts)
    if (oldpc!=newpc or newpc[PRIVATE_STUB]!=6 or
            max(map(abs,newpc.values()))>=32766):
        raise ValueError("G5-P5ag AP20 GRouB signed PC16 drift")
    out=repack_ap20(image,tokens,newparts,TITLE)
    tk,ps,ttl=unpack_ap20(out)
    if (tk,ps,ttl)!=(tokens,newparts,TITLE):
        raise ValueError("G5-P5ag HUNK roundtrip failed")
    old=inspect(parse(image));new=inspect(parse(out))
    if (old["issues"] or new["issues"] or token_role_issues(new["tokens"]) or
            old["tokens"]!=new["tokens"] or
            sum(bool(r["signature"]) for r in walk_tokens(tk))!=119):
        raise ValueError("G5-P5ag changed AMOS public token ABI")
    for name,i in meta["public_routes"].items():
        if unpack_from(">H",newparts[i],2)[0]!=NEW_P5AA_GROUP:
            raise ValueError(f"G5-P5ag public owner {name} lost")
    blocked=dependency_audit()
    if blocked["decision"]!="BLOCKED_PUBLIC_128" or blocked["blocker_count"]!=10:
        raise ValueError("G5-P5ag cannot claim public128")
    return out,dict(
        status="RAM_PRIVATE_RUNTIME_LAYOUT_PROBE_COMPILER_FAIL_CLOSED",
        sha256=sha256(out).hexdigest(),bytes=len(out),
        sections=len(newparts),parent_sha256=P5AF_SHA256,
        state_ptr_a5=0x1c8,aga_group=AGA_GROUP,
        source_state_group_offset=AGA_STATE_GROUP,
        b7_group=B7_GROUP,b7_getter_group_offset=getter_at,
        b7_callback_group_offset=cb,
        runtime_state_to_getter_delta=delta,
        ap20_code_total_bytes=position,
        wrapper_group_entry=receipt["group_entry"],
        wrapper_rbsr_offset=newoff,
        previous_p5af_entry=meta["wrapper_group_entry"],
        appended_native_bytes=receipt["appended_bytes"],
        p5aa_native_sha256=receipt["sha256"],
        signed_pc16_max=max(map(abs,newpc.values())),
        original_open_function12=(AGA_GROUP,AGA_OPEN_RBSR),
        public_routes=meta["public_routes"],signatures=119,
        legacy_64_blockers=10,installable=False,
        runtime_layout="SOURCE-MODEL only, AMOS Runtime B NOT EXECUTED",
        compiler_layout="NONCONTIGUOUS CAN FAIL: not usable as public Compiler bridge",
        still_missing=("Runtime Gate B and true Compiler Gate C",
                       "Compiler-safe group-to-group B7 getter provisioning",
                       "ten historical 64-slot consumers",
                       "integral Gate A / physical DMA / Gate D"),
    )


def build(vasm:Path,reference_alpha14:Path,*,return_image:bool=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    image,receipt=stage(parent,report)
    return (image,receipt) if return_image else receipt


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    print("G5_P5AG_SOURCE_CONTIGUOUS_B7_RUNTIME_LAYOUT_PRIVATE_RAM_ONLY",
          build(args.vasm,args.reference_alpha14),flush=True)
