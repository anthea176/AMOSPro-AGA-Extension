#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 P2c: source-verified AP20 placement budget (READ ONLY).

No generated .Lib, no synthetic bytes may be installed. Uses exact alpha25,
the P2d source-emitted 68020 chain and the P2b emitted source, not a
disassembly or guessed AP20 section. A synthetic NOP *size only* is used
for accounting; NEVER call it a functional candidate.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from compiler_relocation import RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect,parse
from m19_g5_agbo_registry_full_source import (
    ALPHA25_SHA,LAST_GOOD_SHA,BOB_GROUP,P2D_BASE,
    P2D_CONTEXT_DELTA,P2D_SHA,extended_p0j_pair,
)
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
from m19_g5_aba_p2b_chip_bridge_emit import emit_aba_chip_bridge

ROOT=Path(__file__).resolve().parents[1]
NO_WRITE=True


def main():
    active=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    protected=(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()
    assert len(active)==199216 and sha256(active).hexdigest()==ALPHA25_SHA
    assert len(protected)==136708 and sha256(protected).hexdigest()==LAST_GOOD_SHA
    tokens,parts,_=unpack_ap20(active)
    assert len(parts)==260
    assert not inspect(parse(active))['issues']
    native,labels,_=emit_bob_auto_update(P2D_CONTEXT_DELTA)
    assert len(native)==53890 and sha256(native).hexdigest()==P2D_SHA
    old_p0j,fixed_p0j,labels_p0j=extended_p0j_pair()
    p2b,labels_p2b=emit_aba_chip_bridge()
    assert len(old_p0j)==len(fixed_p0j)==19208
    assert len(p2b)==21128
    assert p2b.startswith(fixed_p0j)
    assert len(p2b)-len(fixed_p0j)==1920
    assert labels['explicit_registry_prepare_entry']==labels_p0j['explicit_registry_prepare_entry']
    assert labels['registry_find_next']==labels_p0j['registry_find_next']
    assert P2D_BASE==60928-len(native)
    unit=parts[BOB_GROUP]
    assert len(unit)==63342 and unit.startswith(DISPATCH_V2)
    assert MAX_UNIT_BYTES==65534
    assert len(unit)>P2D_BASE+len(native)
    assert unit[P2D_BASE+labels['registry_find_next']:
                P2D_BASE+labels['registry_find_broken']]==(
                    old_p0j[labels_p0j['registry_find_next']:
                            labels_p0j['registry_find_broken']])
    spare=MAX_UNIT_BYTES-len(unit)
    after_p2b=spare-(len(p2b)-len(fixed_p0j))
    assert spare==2192 and after_p2b==272

    # Identify AP20 entry stubs whose offsets would be invalid after a
    # source insertion at the P0j boundary. They must be linked anew.
    insertion=P2D_BASE+len(fixed_p0j)
    before=[];affected=[]
    for i,part in enumerate(parts):
        if not part.startswith(RBSR):
            continue
        group,offset=unpack_from('>HH',part,2)
        if group==BOB_GROUP:
            (affected if offset>=insertion else before).append((i,offset))
    # No assumption about future source arrangement. Raw splicing is
    # UNSAFE even if a hypothetical AP20 payload is under the word limit.
    assert insertion< len(unit) and len(affected)>0
    base_pc16=pc16_displacements(parts)
    assert base_pc16
    proposed=len(unit)+1920
    assert proposed<=MAX_UNIT_BYTES
    print('G5_P2C_AP20_BUDGET_SOURCE_PASS',
          {'alpha25_sha':ALPHA25_SHA,'protected_sha':LAST_GOOD_SHA,
           'parts':len(parts),'bob_group':BOB_GROUP,
           'bob_bytes':len(unit),'max_unit_bytes':MAX_UNIT_BYTES,
           'original_free':spare,'p0j_bytes':len(fixed_p0j),
           'p2b_bytes':len(p2b),'added_bytes':1920,
           'hypothetical_group_bytes':proposed,'hypothetical_free':after_p2b,
           'native_old_source_bytes':len(native),'source_insert_offset':insertion,
           'ap20_stub_offsets_before':len(before),
           'ap20_stub_offsets_after_need_relink':len(affected),
           'affected_examples':affected[:12],
           'max_current_ap20_pc16':max(map(abs,base_pc16.values()))},
          flush=True)
    print('G5_P2C_LAYOUT_LIMIT_NOT_IMPLEMENTED',
          'Hypothetical size only; no relocations/branches/Draw are patched; '
          'separate integration/placement and full Gate A required.',flush=True)


if __name__=='__main__':
    main()
