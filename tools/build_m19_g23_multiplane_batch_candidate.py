#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G23 batch: single in-memory AP20 candidate for G2 + G3 source corrections.

Uses canonical SHA-pinned alpha.14 and source-built G2 three-routine batch,
then source-generated G3 C2P Open, Blit, Zoom, Convert. Preserves every
public command signature and the inherited direct/Rbsr ownership rules.
No dist/ writes, no promotion, no implicit AMOS Runtime/Compiler claim.
"""
from __future__ import annotations

from hashlib import sha256
from struct import unpack_from
from audit_ap20 import parse,inspect,walk_tokens,token_role_issues
from compiler_relocation import RBSR,unpack_ap20,repack_ap20
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g2_multiplane_batch_candidate import (
    build as build_g2,install_island)
from m19_g3_c2p_dynamic_open_emit import emit_g3_c2p_open,BANK as BANK_OPEN
from m19_g3_c2p_dynamic_blit_emit import emit_g3_blit,BANK as BANK_BLIT
from m19_g3_c2p_dynamic_zoom_emit import emit_g3_zoom,BANK as BANK_ZOOM
from m19_g3_c2p_dynamic_convert_emit import emit_g3_convert,BANK as BANK_CONVERT

COMMANDS=(
    ("aga c2p open",emit_g3_c2p_open,BANK_OPEN,1),
    ("aga c2p blit",emit_g3_blit,BANK_BLIT,2),
    ("aga c2p zoom",emit_g3_zoom,BANK_ZOOM,2),
    ("aga c2p convert",emit_g3_convert,BANK_CONVERT,1),
)


def source_rows(image):
    return [r for r in walk_tokens(unpack_ap20(image)[0]) if r["signature"]]


def install_g3(image:bytes,name:str,native:bytes):
    tok,parts,title=unpack_ap20(image)
    rows=source_rows(image)
    target=[r for r in rows if r["name"]==name]
    if len(target)!=1:
        raise ValueError(f"{name}: expected one public named signature")
    index=target[0]["function"]
    previous=parts[index]
    # The entire wrapper itself may be a historical AP20 island.
    # Replacing a direct native island is safe only when no other entry
    # targets the same group via token table or external Rbsr dispatch.
    if previous.startswith(RBSR) and previous[6:8]==bytes.fromhex("4e75"):
        output,report=install_island(image,name,target[0]["signature"],native)
        report.update(strategy="new_v2_group")
        return output,report
    if sum(r["function"]==index or r["instruction"]==index for r in rows)!=1:
        raise ValueError(f"{name}: shared direct native group cannot be replaced")
    for at,part in enumerate(parts):
        if at==index or not part.startswith(RBSR):
            continue
        if unpack_from(">H",part,2)[0]==index:
            raise ValueError(f"{name}: external Rbsr reaches direct native group")
    if len(native)>MAX_UNIT_BYTES or len(native)%2:
        raise ValueError(f"{name}: native group > Compiler unit limit")
    new=list(parts);new[index]=native
    output=repack_ap20(image,tok,new,title)
    audit=inspect(parse(output))
    if audit["issues"] or token_role_issues(audit["tokens"]):
        raise AssertionError((name,audit["issues"]))
    if [(r["name"],r["signature"]) for r in source_rows(output)]!=[
            (r["name"],r["signature"]) for r in rows]:
        raise AssertionError("public tokens changed")
    links=pc16_displacements(new)
    return output,dict(name=name,entry=index,group=index,bytes=len(native),
                       strategy="replace_unique_direct_native",
                       pc16_max=max(map(abs,links.values())))


def build(parent:bytes|None=None,*,opt020=True):
    original,basic=build_g2(parent,opt020=opt020)
    source_api=[(r["name"],r["signature"]) for r in source_rows(original)]
    image=original
    reports=[]
    for name,emitter,marker,expected_markers in COMMANDS:
        native,labels=emitter()
        if native.count(marker)!=expected_markers:
            raise ValueError(f"{name}: AMOS Bnk.GetAdr relocations drifted")
        image,detail=install_g3(image,name,native)
        reports.append(detail)
    tok,parts,title=unpack_ap20(image)
    changed_title=title.replace(b"G2-batch",b"G23-batch")
    if changed_title==title:
        raise ValueError("G2 source batch title missing")
    if len(changed_title)%2:
        changed_title+=b"\0"
    image=repack_ap20(image,tok,parts,changed_title)
    audit=inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert [(r["name"],r["signature"]) for r in source_rows(image)]==source_api
    links=pc16_displacements(parts)
    return image,dict(
        canonical_sha256=basic["parent_sha256"],
        image_sha256=sha256(image).hexdigest(),
        bytes=len(image),public_names=118,signatures=119,
        ap20_entries=len(parts),g2=basic["islands"],g3=reports,
        maximum_pc16=max(map(abs,links.values())),
        installable=False,runtime_tested=False,compiler_tested=False,
    )


if __name__=="__main__":
    raw,info=build()
    assert (raw,info)==build()
    print("G23 SEVEN ROUTINES SINGLE SOURCE-ONLY AP20 GATE A",info)
