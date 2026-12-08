#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5k: extend complete source-built G5-P5j AP20 RAM candidate safely.

Add AMOS-ABI-shaped Bob Set, Off, Draw, private boot and unbind entries in
ONE P5i native V2 group with ONE 128 P5d allocation/P0f stamp table.
Their registration binds exact source-pinned B7 code to owner A5 and
derives selected-bank/B5 guard addresses from verified group248 labels.

No new AMOS token is declared. All original 257 AP20 entries and all
119 token signatures are BYTE EXACT; private RBSR stubs are 257..262 and
group263 is the expanded P5i source. Runtime/Compiler V2/HUNK PC16
are checked. Public Old 64 Bob/P1e/P2d/B8/Close must NOT be redirected
until all consumers and teardown are qualified. No disk Lib generated.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5j_ap20_128_private_in_memory import (
    link as link_p5j, PRIVATE_STUB as OLD_PRIVATE,PRIVATE_GROUP as OLD_GROUP,
    BOBS_GROUP,AGA_GROUP,CORE_BYTES,PARENT_SHA,
)
from m19_g5_p5k_public_compat_128_emit import emit as emit_p5k
from m19_g5_frame_paint_128_emit import emit as emit_p5i

P5J_SHA="daefa0476c575960ec07b909b98d5095c4bca78b375d17cf1fcb4f6f141b93c1"
P5J_BYTES=203824
NEW_FIRST=257
PRIVATE_KEYS=(
    ("legacy_p5i_draw","frame_paint_128_entry"),
    ("boot","p5k_boot_entry"),
    ("bob_set","p5k_bob_set_entry"),
    ("bob_off","p5k_bob_off_entry"),
    ("bob_draw","p5k_bob_draw_entry"),
    ("unbind","p5k_unbind_after_close_entry"),
)
NEW_GROUP=NEW_FIRST+len(PRIVATE_KEYS)
TITLE=(b"AMOSPro AGA G5-P5k private public-ABI 128 Bob SOURCE RAM\0"
       b"$VER: G5 P5k staged private only NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)


def link(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    # The only authorized parent is a complete, source-built P4b candidate
    # identical to the exact G5-P5j prior version, never .Lib disassembly.
    p5j,p5j_meta=link_p5j(parent,parent_report)
    if (len(p5j)!=P5J_BYTES or sha256(p5j).hexdigest()!=P5J_SHA
            or p5j_meta["sha256"]!=P5J_SHA
            or p5j_meta["source_parent_sha"]!=PARENT_SHA):
        raise ValueError("G5-P5j exact RAM source parent drift")
    tokens,parts,_=unpack_ap20(p5j)
    if (len(parts)!=259 or OLD_PRIVATE!=257 or OLD_GROUP!=258 or
            not parts[OLD_GROUP].startswith(DISPATCH_V2)):
        raise ValueError("unexpected P5j native group layout")
    old_api=inspect(parse(p5j))
    if old_api["issues"] or token_role_issues(old_api["tokens"]):
        raise ValueError("original AP20 public tokens malformed")
    source_symbols=parent_report["bob_geometry_source"]["symbols"]
    cb=p5j_meta["b7_callback_group_offset"]
    if ("bank_active_state" not in source_symbols
            or "frame_guard_state" not in source_symbols):
        raise ValueError("P4b source label receipts incomplete")
    bank_delta=cb-source_symbols["bank_active_state"]
    guard_delta=cb-source_symbols["frame_guard_state"]
    p5k,labels,meta=emit_p5k(bank_delta,guard_delta)
    assert p5k.startswith(emit_p5i()[0])
    if parts[OLD_GROUP]!=DISPATCH_V2+p5k[:8216]:
        raise ValueError("P5k did not preserve P5j private 128 code")
    new_stubs=[RBSR+pack(">HH",NEW_GROUP,labels[name])+b"\x4e\x75"
               for _,name in PRIVATE_KEYS]
    changed=[*parts[:OLD_PRIVATE],*new_stubs,DISPATCH_V2+p5k]
    if len(changed)!=NEW_GROUP+1:
        raise ValueError("AP20 private segments not contiguous")
    if any(len(part)>MAX_UNIT_BYTES for part in changed
           if part.startswith(DISPATCH_V2)):
        raise ValueError("G5-P5k V2/compiler native unit too large")
    if changed[:OLD_PRIVATE]!=parts[:OLD_PRIVATE]:
        raise ValueError("public AP20 stubs changed")
    old_disp=pc16_displacements(parts)
    new_disp=pc16_displacements(changed)
    if any(new_disp[i]!=old_disp[i] for i in old_disp if i<OLD_PRIVATE):
        raise ValueError("historical public BSR offsets changed")
    if not all(abs(new_disp[NEW_FIRST+n])<32766 for n in range(len(new_stubs))):
        raise ValueError("new private AP20 RBSR PC16 overflow")
    result=repack_ap20(p5j,tokens,changed,TITLE)
    tk,ps,_=unpack_ap20(result)
    if tk!=tokens or ps!=changed:
        raise ValueError("G5-P5k AP20 HUNK roundtrip changed")
    audit=inspect(parse(result))
    if (audit["issues"] or token_role_issues(audit["tokens"])
            or audit["tokens"]!=old_api["tokens"]):
        raise ValueError("AP20 public ABI mutated")
    if any(r["instruction"]>=257 or r["function"]>=257
           for r in walk_tokens(tokens)):
        raise ValueError("accidentally exposed private 128 command")
    return result,dict(
        sha256=sha256(result).hexdigest(),bytes=len(result),
        parent_p5j_sha=P5J_SHA,source_parent_p4b_sha=PARENT_SHA,
        ap20_sections=len(ps),names=118,signatures=119,
        unchanged_public_sections=257,
        native_aga_group=AGA_GROUP,aga_bytes=len(ps[AGA_GROUP]),
        native_bob_group=BOBS_GROUP,bob_bytes=len(ps[BOBS_GROUP]),
        slots=128,private_first=NEW_FIRST,private_group=NEW_GROUP,
        private_entries=dict((key,NEW_FIRST+i) for i,(key,_) in enumerate(PRIVATE_KEYS)),
        private_offsets=dict((key,labels[name]) for key,name in PRIVATE_KEYS),
        private_native_bytes=len(ps[NEW_GROUP]),private_native_sha256=meta["native_sha256"],
        registered_b7_callback_offset=cb,selected_bank_delta=bank_delta,
        b5_guard_delta=guard_delta,pc16_max=max(abs(x) for x in new_disp.values()),
        shared_owner="P5d AllocMem 128 slots+P0f 128 stamps, same as P5i",
        public="NOT ACTIVE - historical public Bob 64 still untouched",
        gate="PRIVATE MC68020 CPU TEST REQUIRED; B/C/D NOT RUN",
    )


def build(vasm,reference_alpha14=None,*,return_image=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    image,meta=link(parent,report)
    return (image,meta) if return_image else meta


if __name__=="__main__":
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    print("G5_P5K_AP20_PRIVATE_PUBLIC_SHAPED_128_SOURCE_ONLY",build(a.vasm,a.reference_alpha14),
          flush=True)
