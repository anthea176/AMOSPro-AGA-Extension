#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5r: append SOURCE B7 End callback private test group, RAM AP20 ONLY.

The exact P5q candidate is the parent, with group263 append-only and
two new PRIVATE RBSR stubs (End hook registrar and post-End recovery).
The End callback itself is stored only as an authenticated AMOS pointer.
All historical 119 public signatures and 284 original AP20 sections
are retained byte-exact except the expanded private native group.
NOT INSTALLABLE. No public Open/End token, no actual Compiler Gate C.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5q_private_close_guard_ap20_in_memory import link as link_p5q
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5q_close_guard_128_emit import emit as emit_p5q
from m19_g5_p5r_end_callback_128_emit import (
    emit as emit_p5r,END_ARM,END_CALLBACK,POST_RECOVER,
)

P5Q_SHA="22d95c6ac5259c79d846b58e7a3299640d7eca17ab10ff1507492775ec7a62dc"
P5Q_BYTES=226856
NATIVE_GROUP=263
NEW_STUB=284
KEYS=(("arm",END_ARM),("post_end_recover",POST_RECOVER))
TITLE=(b"AMOSPro AGA P5r private 128 End callback RAM-only\0"
       b"$VER: P5r B7 End->P5lb two-page postclose STAGED NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5q(parent,parent_report)
    if len(image)!=P5Q_BYTES or sha256(image).hexdigest()!=P5Q_SHA:
        raise ValueError("G5-P5r exact P5q CPU/AP20 PASS RAM parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5r P5q native group/section layout drift")
    _,p5k=link_p5k(parent,parent_report)
    cb=p5k["registered_b7_callback_offset"]
    symbols=parent_report["bob_geometry_source"]["symbols"]
    required=("registry_state","registry_close_entry","guarded_swap_entry",
              "guarded_close_entry","b7_end_entry")
    if any(n not in symbols for n in required):
        raise ValueError("G5-P5r authoritative P4b B7 End label missing")
    rd,cd,sd,xd,ed=(cb-symbols[n] for n in required)
    bd=p5k["selected_bank_delta"]
    gd=p5k["b5_guard_delta"]
    p5q,_,_=emit_p5q(bd,gd,rd,cd,sd,xd)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+p5q:
        raise ValueError("G5-P5r exact P5q source prefix changed")
    native,labels,source_meta=emit_p5r(bd,gd,rd,cd,sd,xd,ed)
    if not native.startswith(p5q) or len(native)%2:
        raise ValueError("G5-P5r new native source is not append-only")
    changed=list(parts)
    changed[NATIVE_GROUP]=DISPATCH_V2+native
    for _,entry in KEYS:
        changed.append(RBSR+pack(">HH",NATIVE_GROUP,labels[entry])+b"\x4e\x75")
    if len(changed)!=NEW_STUB+len(KEYS):
        raise ValueError("G5-P5r wrong new private section count")
    if len(changed[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("G5-P5r group too large for AP20 Compiler V2")
    if changed[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("G5-P5r historical public units/stubs changed")
    if changed[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("G5-P5r historical private RBSR stubs changed")
    if not changed[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("G5-P5r native prefix mutated")

    old_disp=pc16_displacements(parts)
    new_disp=pc16_displacements(changed)
    growth=len(changed[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in old_disp.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if new_disp[i]!=expected:
            raise ValueError(f"G5-P5r displaced historical RBSR entry {i}")
    for i in range(NEW_STUB,len(changed)):
        if i not in new_disp:
            raise ValueError("G5-P5r missing private End RBSR")
    if max(map(abs,new_disp.values()))>=32766:
        raise ValueError("G5-P5r source group AP20 signed PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if (tk,ps,ttl)!=(tokens,changed,TITLE):
        raise ValueError("G5-P5r HUNK AP20 roundtrip drift")
    before=inspect(parse(image))
    after=inspect(parse(result))
    if (before["issues"] or after["issues"]
            or token_role_issues(after["tokens"])
            or before["tokens"]!=after["tokens"]):
        raise ValueError("G5-P5r changed historical AMOS API/token ABI")
    if len([r for r in walk_tokens(tk) if r["signature"]])!=119:
        raise ValueError("G5-P5r 119 signatures changed")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("G5-P5r private End leaked into public API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        p5q_parent_sha256=P5Q_SHA,sections=len(ps),
        native_group=NATIVE_GROUP,group_bytes=len(changed[NATIVE_GROUP]),
        new_private_stubs={k:NEW_STUB+i for i,(k,_) in enumerate(KEYS)},
        private_offsets={k:labels[v] for k,v in KEYS},
        callback_native_offset=labels[END_CALLBACK],
        original_b7_end_delta=ed,source_native_sha256=source_meta["sha256"],
        pc16_max=max(map(abs,new_disp.values())),
        signatures=119,
        lifecycle="B7 END ORIGINAL FIRST; P5lb B8/P5d/P5k POSTCLOSE ONLY",
        precondition="EXACT B7 END ALREADY ARMED, P5d/B8 and B5 IDLE",
        public="NO PUBLIC END/OPEN/CLOSE/BOB 128; NOT INSTALLABLE",
        Gates="TARGETED MC68020 CPU/AP20; B/C/D NOT RUN")

def build(vasm:Path,reference_alpha14:Path,*,return_image=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    image,meta=link(parent,report)
    return (image,meta) if return_image else meta

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    print("G5_P5R_STAGED_PRIVATE_B7_END_AP20_RAM",
          build(args.vasm,args.reference_alpha14),flush=True)
