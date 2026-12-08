#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5j-a: real FULL G5 P4b source-built 0.15 AP20 in RAM.

Checks the *actual* linker, HUNK AP20 token ABI, 16-bit V2 group capacity
and PC16, private stub interpreter and Compiler-style MC68020 dispatch,
and exact source-derived B7/P5i native islands. OS services and cross-
unit entry dispatch modeled; not public 128 Bob, B/C/D or full Gate A.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020

from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import RBSR,unpack_ap20
from build_m19_g5_p5j_ap20_128_private_in_memory import (
    build,link,PARENT_SHA,PRIVATE_STUB,PRIVATE_GROUP,
    BOBS_GROUP,BOB_BASE_BYTES,AGA_GROUP,CORE_BYTES,MARKER,
)
from m19_g5_frame_paint_128_emit import emit as emit_p5i
from test_m19_p0j_public_draw_gate_a import dispatch_models


def check(vasm,reference):
    from m19_g5_batch_word_capacity_source import build as build_p4b
    original,meta=build_p4b(vasm,reference,return_image=True)
    result,report=link(original,meta)
    assert sha256(result).hexdigest()==report["sha256"]
    assert result==link(original,meta)[0], "nondeterministic source link"
    tokens,parts,_=unpack_ap20(result)
    assert len(parts)==259 and report["ap20_entries"]==259
    assert len(parts[AGA_GROUP])==CORE_BYTES and len(parts[BOBS_GROUP])<MAX_UNIT_BYTES
    assert parts[PRIVATE_GROUP]==DISPATCH_V2+emit_p5i()[0]
    assert parts[PRIVATE_STUB][:2]==RBSR
    g,offset=unpack_from(">HH",parts[PRIVATE_STUB],2)
    assert (g,offset)==(PRIVATE_GROUP,report["private_dispatch_offset"])
    assert parts[BOBS_GROUP][BOB_BASE_BYTES:BOB_BASE_BYTES+4]==MARKER
    assert report["pc16_new_stub"]==6
    assert max(map(abs,pc16_displacements(parts).values()))<32766
    api=inspect(parse(result))
    assert not api["issues"] and len([t for t in walk_tokens(tokens) if t["signature"]])==119
    assert all(t["instruction"]<257 and t["function"]<257
               for t in walk_tokens(tokens)), "private stub exposed"
    checks=10

    # Decode the ACTUAL appended native MC68020 code, including every
    # source-relative long trampoline; never decode/deduce from .Lib.
    c=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020)
    appended=parts[BOBS_GROUP][BOB_BASE_BYTES+4:]
    decoded=list(c.disasm(appended,0x100000+BOB_BASE_BYTES+4))
    assert sum(insn.size for insn in decoded)==len(appended)
    assert all(not insn.mnemonic.startswith("dc.") for insn in decoded)
    p5i=parts[PRIVATE_GROUP][len(DISPATCH_V2):]
    suffix=p5i[report["private_dispatch_offset"]:]
    decoded2=list(c.disasm(suffix,0x800000+report["private_dispatch_offset"]))
    assert sum(insn.size for insn in decoded2)==len(suffix)
    assert all(not insn.mnemonic.startswith("dc.") for insn in decoded2)
    checks+=3

    # A 68020 LEA 0(PC),A0/ADDA.L #delta,A0/JSR(A0) is relocatable
    # by its OWN instruction pointer, even for target spans >32766.
    offset=BOB_BASE_BYTES+4
    far=0; dests=set()
    while offset<len(parts[BOBS_GROUP])-10:
        if parts[BOBS_GROUP][offset:offset+4]==b"\x41\xfa\x00\x00" and \
           parts[BOBS_GROUP][offset+4:offset+6]==b"\xd1\xfc":
            delta=int.from_bytes(parts[BOBS_GROUP][offset+6:offset+10],
                                 "big",signed=True)
            dest=(offset+2)+delta
            assert 0<=dest<BOB_BASE_BYTES,(offset,dest)
            assert dest%2==0
            far+=1;dests.add(dest)
            offset+=10
        else:
            offset+=2
    assert far>=3,("expected real far native B7 calls",far)
    checks+=far
    # The single new AP20 private RBSR stub actually executes both
    # interpreter BSR.W and Compiler absolute JSR.L V2 dispatch models.
    checks+=dispatch_models(parts,PRIVATE_GROUP,
                            report["private_dispatch_offset"],PRIVATE_STUB)

    # Mutation fail-closed: a changed parent byte or missing source label
    # cannot be treated as an accepted integrated candidate.
    assert sha256(original).hexdigest()==PARENT_SHA
    tampered=bytearray(original);tampered[-30]^=1
    try:
        link(bytes(tampered),meta)
    except ValueError as error:
        assert "identity mismatch" in str(error)
        checks+=1
    else:
        raise AssertionError("altered P4b parent allowed")
    bad=dict(meta);bad["bob_geometry_source"]=dict(meta["bob_geometry_source"])
    bad["bob_geometry_source"]["symbols"]=dict(
        meta["bob_geometry_source"]["symbols"])
    del bad["bob_geometry_source"]["symbols"]["explicit_safe_blit_entry"]
    try:
        link(original,bad)
    except ValueError as error:
        assert "symbol" in str(error)
        checks+=1
    else:
        raise AssertionError("missing B7 source symbol allowed")

    # Execute ACTUAL linked AP20 group 248 (G5/P2d/B7) and group 258
    # (P5i), not merely the independent source emitters.
    from test_m19_g5_p5j_ap20_128_linked_cpu import check as linked_cpu
    checks+=linked_cpu(result,meta,report)

    print("G5_P5J_FULL_P4B_AP20_PRIVATE_128_MC68020_LINK_PASS",checks,dict(
        sha256=report["sha256"],bytes=report["bytes"],
        source_parent=report["source_parent_sha"],
        ap20_sections=report["ap20_entries"],
        tokens="BYTE EXACT; 119 signatures, NO NEW PUBLIC COMMAND",
        core145="UNCHANGED "+str(CORE_BYTES)+" bytes",
        bob248=report["bob_native_bytes"],
        p5i258=report["private_native_bytes"],
        pc16=report["pc16_max_after"],
        far68020_trampolines=far,
        dispatch="RUNTIME/COMPILER MODELS ONLY",
        public="128 BOB STILL BLOCKED; B/C/D NOT RUN",
    ),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    args=p.parse_args()
    check(args.vasm,args.reference_alpha14)
