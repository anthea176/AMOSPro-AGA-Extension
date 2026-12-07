#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G2384: source-provenanced Get AGA Bob geometry update in one G238 AP20.

The alpha.14 public BOBS V2 native group includes an EXACT unmodified copy
of the original P0a 4550-byte source emitter, alongside live Bank Select,
transaction and newer Bob code. A full source-derived, length-preserving
replacement changes ONLY eight geometry bound operands. The entire group
remains at identical length and all public Rbsr targets retain offsets.
Source-proven embedded CORE/LIFE and Sprite/Bob links are separately
remapped after the G2/G23 island insertions; their code stays unchanged.
No dist writes; new image is in-memory only, with full structural guards.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from audit_ap20 import parse,inspect,token_role_issues,walk_tokens
from compiler_relocation import RBSR,unpack_ap20,repack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g238_iff_dynamic_candidate import build as build_g238
from m19_p0a_get_bob_emit import emit_get_bob as old_source
from m19_g4_p0a_get_bob_emit import emit_g4_p0a_get_bob as new_source
from m19_g2384_core_lifecycle_relocate import repair as repair_embedded_life
from m19_g2384_sprite_bob_relocate import repair as repair_embedded_sprite_bob

NAME="get aga bob"
SIGNATURE="I0,0,0,0,0"
ORIGINAL_SHA="d511e4997718d29062a0c5bfc781a440abc705bf0bb62c6da03250ac6a6bb4ac"
SOURCE_BYTES=4550
CHANGED_CEILINGS=8


def build(parent:bytes|None=None,*,opt020=True):
    base,meta=build_g238(parent,opt020=opt020)
    tokens,parts,title=unpack_ap20(base)
    old,oldlabels=old_source()
    new,newlabels=new_source()
    if not (len(old)==len(new)==SOURCE_BYTES and
            sha256(old).hexdigest()==ORIGINAL_SHA and
            oldlabels==newlabels):
        raise ValueError("G4 original source identity, size or labels changed")
    if old[:oldlabels["get_entry"]]!=new[:newlabels["get_entry"]]:
        raise ValueError("G4 shared bank selector or state changed")
    # Exact eight existing MC68020 CMP immediate operands: source changes
    # only at their trailing two bytes, never at branch displacements.
    changed=[i for i,(before,after) in enumerate(zip(old,new)) if before!=after]
    if len(changed)!=CHANGED_CEILINGS*2:
        raise ValueError(("G4 expected precisely eight native bound edits",changed))
    if not all(old[i-2:i]==new[i-2:i] for i in changed[::2]):
        raise ValueError("G4 native comparison opcode unexpectedly changed")
    if not all(old[i-2:i+2]==bytes.fromhex("00001000") and
               new[i-2:i+2]==bytes.fromhex("00007fff")
               for i in changed[::2]):
        raise ValueError("G4 source changes are not 4096 -> 32767 immediates")

    rows=list(walk_tokens(tokens))
    found=[r for r in rows if r["name"]==NAME and r["signature"]==SIGNATURE]
    if len(found)!=1 or found[0]["function"]!=1:
        raise ValueError("unexpected Get AGA Bob public command role")
    entry=found[0]["instruction"]
    if not 2<=entry<len(parts):
        raise ValueError("invalid native command entry")
    stub=parts[entry]
    if not stub.startswith(RBSR) or stub[6:8]!=bytes.fromhex("4e75"):
        raise ValueError("Get AGA Bob no longer has V2 public Rbsr stub")
    group,offset=unpack_from(">HH",stub,2)
    if not 2<=group<len(parts) or not parts[group].startswith(DISPATCH_V2):
        raise ValueError("Get AGA Bob lost native V2 group")
    first=offset+len(DISPATCH_V2)-oldlabels["get_entry"]
    if not (0<=first and first+len(old)<=len(parts[group])):
        raise ValueError("invalid source-proven Get entry span")
    unit=parts[group]
    if unit[first:first+len(old)]!=old:
        raise ValueError("source emitter is no longer EXACT group span")
    if first!=unit.index(old):
        raise ValueError("native source in group unexpectedly duplicated")
    if offset!=first+oldlabels["get_entry"]-len(DISPATCH_V2):
        raise ValueError("Get AGA Bob public Rbsr offset drift")
    updated=unit[:first]+new+unit[first+len(old):]
    if len(updated)!=len(unit) or len(updated)>MAX_UNIT_BYTES:
        raise ValueError("compiler group size changed")
    differences=[i for i,(a,b) in enumerate(zip(unit,updated)) if a!=b]
    if differences!=[first+i for i in changed]:
        raise ValueError("G4 modified bytes outside verified native source")
    amended=list(parts)
    amended[group]=updated
    canonical=(parent if parent is not None else
               (Path(__file__).resolve().parents[1]/"dist/AMOSPro_AGA.Lib").read_bytes())
    _,source_parts,_=unpack_ap20(canonical)
    amended,life_report=repair_embedded_life(canonical,source_parts,amended)
    amended,sprite_bob_report=repair_embedded_sprite_bob(
        canonical,source_parts,tokens,amended)
    newtitle=title.replace(b"G238-iff",b"G2384-bob")
    if newtitle==title:
        raise ValueError("source-only G238 parent title missing")
    if len(newtitle)%2:
        newtitle+=b"\0"
    candidate=repack_ap20(base,tokens,amended,newtitle)
    audit=inspect(parse(candidate))
    if audit["issues"] or token_role_issues(audit["tokens"]):
        raise AssertionError(("G2384 AP20 structural audit",audit["issues"]))
    if [(r["name"],r["instruction"],r["function"],r["signature"])
        for r in walk_tokens(unpack_ap20(candidate)[0])]!=[
            (r["name"],r["instruction"],r["function"],r["signature"])
            for r in rows]:
        raise AssertionError("G2384 public instruction and function ABI changed")
    reaches=pc16_displacements(amended)
    return candidate,dict(
        canonical_sha256=meta["canonical_sha256"],
        previous_g238_sha256=meta["sha256"],
        sha256=sha256(candidate).hexdigest(),bytes=len(candidate),
        names=118,signatures=119,entries=len(amended),
        group=group,group_bytes=len(unit),first=first,
        entry=entry,entry_offset=offset,
        native_bytes=len(new),changed_offsets=differences,
        changed_ceilings=CHANGED_CEILINGS,
        embedded_core_lifecycle_relocation=life_report,
        embedded_sprite_bob_relocation=sprite_bob_report,
        max_pc16=max(map(abs,reaches.values())),
        installable=False,gate_b="NOT RUN",gate_c="NOT RUN",gate_d="NOT RUN",
    )


if __name__=="__main__":
    image,meta=build()
    assert (image,meta)==build()
    print("G2384 NINE SOURCE-CORRECTED PUBLIC ROUTINES, ONE IN-MEMORY AP20",meta)
