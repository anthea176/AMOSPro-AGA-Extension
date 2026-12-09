#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
# AGA_NATIVE_PURPOSE: AUDIT_ONLY
"""G5-P5ac read-only provenance/ABI audit for historical public Open.

G5-P5ab public Open remains index12/group145/offset62656. Probe the
exact P4b source-built HUNK and P5ab composition, not the distribution
Lib disassembly. There is NO routing, no native patch and no installation.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from audit_ap20 import inspect,parse,walk_tokens
from compiler_relocation import RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ab_six_public_routes_one_root_in_memory import stage
from m19_g5_p5aa_colocated_open_128_emit import (
    emit as emit_p5aa,ENTRY as P5AA_ENTRY,
)
from m19_g5_p5s_open_end_handoff_128_emit import ENTRY as P5S_ENTRY
from m19_g5_p5k_public_compat_128_emit import MARKER, PROLOGUE


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    image,meta=stage(parent,report)
    tokens,parts,_=unpack_ap20(image)
    rows=inspect(parse(image))["tokens"]
    opens=[r for r in walk_tokens(tokens) if r["name"]=="aga screen open"]
    assert len(opens)==1 and opens[0]["signature"]=="00,0,0,0"
    row=opens[0]
    assert (row["function"],row["instruction"])==(12,1)
    stub=parts[row["function"]]
    assert stub.startswith(RBSR) and len(stub) in (8,12)
    group,entry=unpack_from(">HH",stub,2)
    assert (group,entry)==(145,62656)
    old=parts[group]
    assert old.startswith(DISPATCH_V2)
    native_entry=len(DISPATCH_V2)+entry
    assert native_entry+64<len(old)
    # This is an inspection only, never generated production code.
    first=old[native_entry:native_entry+80]
    previous=old[entry:entry+80]

    # Recreate source labels from the same authoritative P4b symbol
    # receipts as the already-qualified P5aa builder (no binary reverse
    # compilation, no assumptions about fixed runtime load addresses).
    from build_m19_g5_p5aa_colocated_open_128_in_memory import stage as source_stage
    _,receipt=source_stage(parent,report)
    native,labels,_=emit_p5aa(receipt["source_p5s_args"])
    assert parts[313]==DISPATCH_V2+native
    # The P5s/P5z native island is a private CONSUMER of the B7
    # callback, NOT its source. Verify the callback in its ORIGINAL
    # parent source unit, and prohibit invented same-group LEA.
    from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
    _other,p5k=link_p5k(parent,report)
    b7_group=p5k["native_bob_group"]
    p5i=p5k["registered_b7_callback_offset"]
    assert b7_group==248 and 8<=p5i<len(parts[b7_group])-len(DISPATCH_V2)
    assert "p5s_p5i_b7_callback_entry" not in labels
    b7_native=parts[b7_group]
    # B7 labels from P5j are already GROUP-RELATIVE and include V2's
    # 34-byte dispatcher; adding it twice would read the wrong bytes.
    p5i_absolute=p5i
    assert b7_native[p5i_absolute-4:p5i_absolute]==MARKER.to_bytes(4,"big")
    assert b7_native[p5i_absolute:p5i_absolute+4]==PROLOGUE.to_bytes(4,"big")

    print("G5_P5AC_HISTORICAL_OPEN_AUDIT",
        dict(parent_sha256=meta["parent_sha256"],candidate_sha256=meta["sha256"],
             token_signature=row["signature"],token_role="function",
             old_group=group,old_index=row["function"],old_offset=entry,
             old_group_bytes=len(old),native_dispatch_bytes=len(DISPATCH_V2),
             old_source_open_head_hex=first[:48].hex(),
             old_direct_offset_head_hex=previous[:32].hex(),
             old_open_80_sha256=sha256(first).hexdigest(),
             state_a5_offset=0x1c8,observed_only=True,
             p5aa_group=313,p5aa_entry=labels[P5AA_ENTRY],
             p5s_entry=labels["p5s_"+P5S_ENTRY],
             verified_source_p5i_callback_offset=p5i,
             original_b7_group=b7_group,
             callback_not_local_to_p5aa=True,
             cross_group_callback_pointer_unresolved=True,
             b7_marker=hex(MARKER),b7_prologue=hex(PROLOGUE),
             historical_public_open_still_unbound=True,
             installable=False),flush=True)

    from capstone import Cs,CS_ARCH_M68K,CS_MODE_M68K_020
    dis=Cs(CS_ARCH_M68K,CS_MODE_M68K_020)
    for position,label in ((native_entry,"OFFSET_AFTER_DISPATCH"),
                           (entry,"OFFSET_FROM_GROUP_START")):
        print("G5_P5AC_"+label+"_AUDIT_ONLY",
              [(hex(x.address),x.mnemonic,x.op_str)
               for x in list(dis.disasm(old[position:position+80],position))[:13]],
              flush=True)
    return 17


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",required=True,type=Path)
    p.add_argument("--reference-alpha14",required=True,type=Path)
    a=p.parse_args()
    print("G5_P5AC_OPEN_AUDIT_PASS",check(a.vasm,a.reference_alpha14),
          "AUDIT ONLY NO PUBLIC REBIND NO RUNTIME",flush=True)
