#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5t-b RAM-only AP20 third native group, no existing ABI edits.

Parent is exact qualified P5t-a HUNK (289 sections) from source.
Append group289: byte-exact P5t-a Close native prefix plus new P5t-b
End bridge, and three private RBSR stubs290 ARM,291 Close,292 Recovery.
Installed AMOS End points DIRECTLY into group289, no public End route.
Every original AP20 group/stub, token byte and PC16 stays identical.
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
from build_m19_g5_p5t_private_close_split_128_in_memory import (
    link as link_p5ta,ORIGINAL_GROUP,
)
from m19_g5_p5tb_dirty_ready_end_128_emit import (
    emit,ARM,CLOSE,RECOVER,CALLBACK
)

P5TA_PARENT_SHA="42c802b5b119f79ac97b667b438c8524c3dea04d9ec19d2787e218e07e744fbb"
P5TA_PARENT_BYTES=229472
P5TA_GROUP=287
NEW_GROUP=289
STUBS=((ARM,290),(CLOSE,291),(RECOVER,292))
TITLE=(b"AMOSPro AGA P5t-b private DIRTY/READY real End RAM ONLY\0"
       b"$VER: P5t-b source B7/P0c End, no public routing NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,_=link_p5ta(parent,parent_report)
    if len(image)!=P5TA_PARENT_BYTES or sha256(image).hexdigest()!=P5TA_PARENT_SHA:
        raise ValueError("G5-P5t-b qualified P5t-a parent RAM drift")
    tokens,parts,_=unpack_ap20(image)
    if (len(parts)!=NEW_GROUP or
            not parts[ORIGINAL_GROUP].startswith(DISPATCH_V2) or
            not parts[P5TA_GROUP].startswith(DISPATCH_V2)):
        raise ValueError("G5-P5t-b source AP20 layout/2 units drift")
    raw,labels,meta=emit()
    assert len(raw)%2==0 and 0<len(raw)<MAX_UNIT_BYTES-len(DISPATCH_V2)
    if labels[ARM]!=meta["prior_close_bytes"]+(
            labels[ARM]-labels["p5tb_live_context"]-
            (labels[ARM]-labels["p5tb_live_context"])):
        # No guessing of an entry offset from previous build index.
        raise ValueError("G5-P5t-b source label boundary drift")
    group=DISPATCH_V2+raw
    changed=[*parts,group]
    for name,idx in STUBS:
        if idx!=len(changed) or name not in labels or labels[name]&1:
            raise ValueError(f"G5-P5t-b malformed private entry {name}")
        changed.append(RBSR+pack(">HH",NEW_GROUP,labels[name])+bytes.fromhex("4e75"))
    if len(changed)!=293 or changed[:NEW_GROUP]!=parts:
        raise ValueError("G5-P5t-b altered old 289 AP20 sections")
    old_disp=pc16_displacements(parts)
    new_disp=pc16_displacements(changed)
    for idx,val in old_disp.items():
        if new_disp[idx]!=val:
            raise ValueError("G5-P5t-b modified existing AP20 PC16 offset")
    if any(abs(new_disp[idx])>=32766 for _,idx in STUBS):
        raise ValueError("G5-P5t-b independent new-group PC16 overflow")
    result=repack_ap20(image,tokens,changed,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if (tk,ps,ttl)!=(tokens,changed,TITLE) or result!=repack_ap20(image,tokens,changed,TITLE):
        raise ValueError("G5-P5t-b AP20 HUNK non-deterministic")
    a,b=inspect(parse(image)),inspect(parse(result))
    if (a["issues"] or b["issues"] or
            token_role_issues(b["tokens"]) or a["tokens"]!=b["tokens"]):
        raise ValueError("G5-P5t-b historical public token ABI drift")
    if len([x for x in walk_tokens(tk) if x["signature"]])!=119:
        raise ValueError("G5-P5t-b 119 AMOS token signatures drift")
    if any(x["instruction"]>=257 or x["function"]>=257 for x in walk_tokens(tk)):
        raise ValueError("G5-P5t-b leaked private AP20 stub into public API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_sha256=P5TA_PARENT_SHA,sections=len(ps),
        original_unchanged_sections=NEW_GROUP,
        original_263_bytes=len(parts[ORIGINAL_GROUP]),
        original_287_bytes=len(parts[P5TA_GROUP]),
        new_group=NEW_GROUP,new_group_bytes=len(group),
        native_sha256=meta["sha256"],
        private_stub_indices={name:idx for name,idx in STUBS},
        entry_offsets={name:labels[name] for name,_ in STUBS},
        end_callback_offset=labels[CALLBACK],
        pc16_max=max(map(abs,new_disp.values())),
        private_pc16={name:new_disp[idx] for name,idx in STUBS},
        signatures=119,
        end="B5 IDLE/DIRTY/READY -> original B7/P0c/AGA End",
        public="UNCHANGED 64/119, NO OPEN/END/CLOSE TOKEN; NOT INSTALLABLE",
        Gates="SOURCE/MC68020 CPU/AP20 RAM ONLY; B/C/D NOT RUN")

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
    print("G5_P5TB_PRIVATE_128_END_DIRTY_READY_AP20_RAM",
          build(args.vasm,args.reference_alpha14),flush=True)
