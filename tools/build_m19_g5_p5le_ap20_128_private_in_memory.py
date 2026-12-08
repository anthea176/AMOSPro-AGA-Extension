#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2b1: RAM AP20 link of real prepared P1e 128 bank-node commit.

Preserves exact G5-P5ld 272 sections, grows only the private native group
263 and adds one unexposed RBSR entry 272. No public AP20 token is rebound.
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
from build_m19_g5_p5ld_ap20_128_private_in_memory import link as link_p5ld
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5ld_back_update_128_emit import emit as emit_p5ld
from m19_g5_p5le_p1e_prepared_128_emit import emit as emit_p5le

P5LD_BYTES=217228
P5LD_SHA="640e93bf6c168e972448cbd2f81cf710b7797d054a6534f13311fe4e2625285f"
NATIVE_GROUP=263
NEW_STUB=272
LABEL="p5le_p1e_commit_prepared_bank_128_entry"
TITLE=(b"AMOSPro AGA P5le private prepared P1e 128 bank source RAM\0"
       b"$VER: P5le private staged bank-node commit not installed\0")
TITLE+=bytes(len(TITLE)&1)

def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    image,meta=link_p5ld(parent,parent_report)
    if len(image)!=P5LD_BYTES or sha256(image).hexdigest()!=P5LD_SHA:
        raise ValueError("G5-P5ld exact source-built AP20 parent drift")
    tokens,parts,_=unpack_ap20(image)
    if len(parts)!=NEW_STUB or not parts[NATIVE_GROUP].startswith(DISPATCH_V2):
        raise ValueError("G5-P5ld expected 272 AP20 sections and group263")
    # Same P4b/P5k source label receipt that justified B7's bank and guard.
    _,p5k=link_p5k(parent,parent_report)
    symbols=parent_report["bob_geometry_source"]["symbols"]
    if "registry_state" not in symbols:
        raise ValueError("missing source-backed B7 Chip-cache registry label")
    callback=p5k["registered_b7_callback_offset"]
    registry_delta=callback-symbols["registry_state"]
    if not (8<=registry_delta<=65534 and registry_delta%2==0):
        raise ValueError("B7 callback-to-registry source delta invalid")
    bdelta=p5k["selected_bank_delta"]
    gdelta=p5k["b5_guard_delta"]
    old_native,_,_=emit_p5ld(bdelta,gdelta)
    if parts[NATIVE_GROUP]!=DISPATCH_V2+old_native:
        raise ValueError("P5ld source group is not exact expected prefix")
    native,labels,source_meta=emit_p5le(bdelta,gdelta,registry_delta)
    if not native.startswith(old_native) or len(native)%2:
        raise ValueError("P5le native suffix changed P5ld source")
    new=list(parts)
    new[NATIVE_GROUP]=DISPATCH_V2+native
    new.append(RBSR+pack(">HH",NATIVE_GROUP,labels[LABEL])+b"\x4e\x75")
    if len(new)!=273 or len(new[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("P5le AP20 group/PC16 capacity")
    if new[:NATIVE_GROUP]!=parts[:NATIVE_GROUP]:
        raise ValueError("P5le mutated historical public or P5k dispatch")
    if new[NATIVE_GROUP+1:NEW_STUB]!=parts[NATIVE_GROUP+1:]:
        raise ValueError("P5le mutated P5lb/c/d private stub bytes")
    if not new[NATIVE_GROUP].startswith(parts[NATIVE_GROUP]):
        raise ValueError("P5le did not preserve P5ld group exact prefix")
    previous=pc16_displacements(parts)
    current=pc16_displacements(new)
    growth=len(new[NATIVE_GROUP])-len(parts[NATIVE_GROUP])
    for i,offset in previous.items():
        expected=offset if i<NATIVE_GROUP else offset-growth
        if current[i]!=expected:
            raise ValueError(f"prior RBSR PC16 drift {i}")
    if NEW_STUB not in current or max(abs(x) for x in current.values())>=32766:
        raise ValueError("P5le private BSR displacement out of range")
    result=repack_ap20(image,tokens,new,TITLE)
    tk,ps,ttl=unpack_ap20(result)
    if tk!=tokens or ps!=new or ttl!=TITLE:
        raise ValueError("P5le HUNK/V2 roundtrip changed")
    old_api,new_api=inspect(parse(image)),inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"]) or
            new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("P5le AMOS public token ABI changed")
    if any(t["instruction"]>=257 or t["function"]>=257 for t in walk_tokens(tk)):
        raise ValueError("P5le private stub leaked into AMOS API")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5ld_sha=P5LD_SHA,ap20_sections=len(ps),
        public_names=118,public_signatures=119,
        unchanged_sections_0_262=263,
        old_private_stubs_unmodified="264..271",
        native_group=NATIVE_GROUP,native_group_bytes=len(new[NATIVE_GROUP]),
        native_source_bytes=len(native),native_sha256=source_meta["sha256"],
        registered_b7_registry_delta=registry_delta,
        new_private_stub=NEW_STUB,new_entry_offset=labels[LABEL],
        pc16_max=max(abs(x) for x in current.values()),
        P1e="PRIVATE ATOMIC PREPARED NODE/STAMPS COMMIT; ALLOCATION/REPACK EXTERNAL",
        old_chip="REFUSE IF ANY REGISTRY CHIP CACHE ACTIVE",
        public="UNCHANGED HISTORICAL 64; NOT INSTALLED",
        gates="AP20 TARGETED ONLY; REAL B/C/D NOT RUN")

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
    print("G5_P5LE_P1E_PREPARED_128_AP20_SOURCE_RAM",
          build(args.vasm,args.reference_alpha14),flush=True)
