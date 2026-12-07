#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G238 single source-only AP20 image: G23 seven + dynamic IFF-to-chunky.

Base is the SHA-pinned alpha.14 Lib and only trusted source emitters.
Same 118 public names/119 signatures; no new token or installed binary.
All changes are made to an ephemeral bytes object, with AP20 link checks.
"""
from __future__ import annotations

from hashlib import sha256
from audit_ap20 import parse,inspect,token_role_issues
from compiler_relocation import unpack_ap20,repack_ap20
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g23_multiplane_batch_candidate import (
    build as build_g23,install_g3,source_rows)
from m19_g3_iff_to_chunky_dynamic_emit import emit_g3_iff_to_chunky,BANK

NAME="aga iff to chunky"
SIGNATURE="02,0"


def build(parent:bytes|None=None,*,opt020=True):
    base,meta=build_g23(parent,opt020=opt020)
    source_api=[(r["name"],r["signature"]) for r in source_rows(base)]
    hits=[r for r in source_rows(base) if r["name"]==NAME]
    if len(hits)!=1 or hits[0]["signature"]!=SIGNATURE:
        raise ValueError("unexpected indexed ILBM command ABI")
    native,labels=emit_g3_iff_to_chunky()
    if native.count(BANK)!=1:
        raise ValueError("bank address source marker unexpectedly relocated")
    candidate,detail=install_g3(base,NAME,native)
    tok,parts,title=unpack_ap20(candidate)
    revised=title.replace(b"G23-batch",b"G238-iff")
    if revised==title:
        raise ValueError("missing source-only parent title")
    if len(revised)%2:
        revised+=b"\0"
    candidate=repack_ap20(candidate,tok,parts,revised)
    audit=inspect(parse(candidate))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert [(r["name"],r["signature"]) for r in source_rows(candidate)]==source_api
    links=pc16_displacements(parts)
    return candidate,dict(
        canonical_sha256=meta["canonical_sha256"],
        previous_g23_sha256=meta["image_sha256"],
        sha256=sha256(candidate).hexdigest(),
        public_names=118,signatures=119,
        entries=len(parts),g2=meta["g2"],g3=meta["g3"],
        iff=detail,max_pc16=max(map(abs,links.values())),
        installable=False,
        gate_a="source/CPU only; full Gate A on complete rebuilt Lib pending",
        gate_b="NOT RUN",gate_c="NOT RUN",gate_d="NOT RUN",
    )


if __name__=="__main__":
    candidate,details=build()
    assert (candidate,details)==build()
    print("G238 8 ROUTINES SINGLE SOURCE-ONLY AP20 IMAGE",details)
