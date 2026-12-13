#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-ABA P2e: read-only alpha.25 AP20 P2d source and mixed tail inventory.

The active library is an EQUALITY WITNESS, not executable source.
This tool audits source-only MC68020 labels and exactly pinpoints unqualified
existing mutations before a full source-assembler relocation attempt.
No .Lib is produced, installed, saved or offered to AMOS/Compiler.
"""
from __future__ import annotations

from bisect import bisect_right
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from audit_ap20 import inspect,parse,walk_tokens
from m19_g5_agbo_registry_full_source import (
    ROOT,ALPHA25_SHA,LAST_GOOD_SHA,P2D_SHA,P2D_BASE,
    P2D_CONTEXT_DELTA,BOB_GROUP,
)
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
from m19_g5_aba_p2d_full_layout_probe import source_native_probe
from m19_g5_aba_p2d_geometry_overlay import overlay_g5_geometry
from ap20_v2_island_dispatch import pc16_displacements

NATIVE_END=60928
G4_TAIL_START=61008
G4_TAIL_LENGTH=2334
L2_SUFFIX=80
assert P2D_BASE==7038 and G4_TAIL_START-NATIVE_END==L2_SUFFIX


def runs(a:bytes,b:bytes):
    assert len(a)==len(b)
    start=None
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y and start is None:start=i
        elif x==y and start is not None:
            yield start,i
            start=None
    if start is not None:yield start,len(a)


def source_location(offset:int, labels:dict[str,int]):
    listed=sorted((v,k) for k,v in labels.items() if not k.startswith('_'))
    idx=bisect_right([v for v,k in listed],offset)-1
    return listed[idx] if idx>=0 else (None,None)


def inventory():
    active=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    protected=(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()
    assert len(active)==199216 and sha256(active).hexdigest()==ALPHA25_SHA
    assert len(protected)==136708 and sha256(protected).hexdigest()==LAST_GOOD_SHA
    tok,parts,title=unpack_ap20(active)
    assert len(parts)==260 and len(parts[BOB_GROUP])==63342
    assert len([r for r in walk_tokens(tok) if r['signature']])==120
    assert not inspect(parse(active))['issues']
    bob=parts[BOB_GROUP]
    assert bob.startswith(DISPATCH_V2) and len(bob)==63342
    old,old_labels,service=emit_bob_auto_update(P2D_CONTEXT_DELTA)
    assert len(old)==53890 and sha256(old).hexdigest()==P2D_SHA
    live=bob[P2D_BASE:NATIVE_END]
    differences=[]
    for a,b in runs(old,live):
        off=P2D_BASE+a
        parent,label=source_location(a,old_labels)
        differences.append(dict(group_range=(off,P2D_BASE+b),size=b-a,
                  old=old[a:b].hex(),new=live[a:b].hex(),
                  source_label=label,source_label_at=None if parent is None else P2D_BASE+parent))
    source,labels,new_service,oldsize=source_native_probe()
    assert oldsize==len(old) and new_service>service
    wide,report=overlay_g5_geometry(source,labels)
    assert report['changed_bytes']==117 and len(wide)==55858
    assert len(bob)-NATIVE_END==L2_SUFFIX+G4_TAIL_LENGTH
    # Public AP20 stubs that must be re-bound against newly-emitted labels,
    # including a DIRECT TOKEN RBSR if its offset moves.
    linked=[]
    for i,stub in enumerate(parts):
        if stub[:2]!=RBSR:continue
        group,offset=unpack_from('>HH',stub,2)
        if group!=BOB_GROUP:continue
        org=P2D_BASE+old_labels.get('p2d_public_swap',0)
        if P2D_BASE<=len(DISPATCH_V2)+offset<NATIVE_END:
            delta=len(DISPATCH_V2)+offset-P2D_BASE
            parent,label=source_location(delta,old_labels)
        else:
            delta,parent,label=None,None,None
        linked.append(dict(index=i,offset=offset,target_group_offset=offset+len(DISPATCH_V2),
                   section='p2d' if delta is not None else 'prefix_or_tail',
                   label=label,delta_from_nearest=None if parent is None else delta-parent))
    assert len(linked)==27, 'number of public stubs to BOBS unexpectedly changed'
    # Existing source-backed first-bind and G4/S2k suffix slices.
    tail_sha=sha256(bob[NATIVE_END:G4_TAIL_START]).hexdigest()
    g4_sha=sha256(bob[G4_TAIL_START:]).hexdigest()
    links=pc16_displacements(parts)
    print('G5_P2E_ACTIVE_ALPHA25_AP20_PROVENANCE',{
        'sha256':ALPHA25_SHA,'parts':len(parts),'bob_group':BOB_GROUP,
        'bob_bytes':len(bob),'p2d_source_sha256':P2D_SHA,
        'p2d_base':P2D_BASE,'p2d_end':NATIVE_END,
        'first_bind_suffix_bytes':L2_SUFFIX,'first_bind_suffix_sha256':tail_sha,
        'g4_s2k_tail_bytes':G4_TAIL_LENGTH,'g4_s2k_tail_sha256':g4_sha,
        'new_source_bytes':len(source),'new_wide_sha256':sha256(wide).hexdigest(),
        'max_current_pc16':max(map(abs,links.values())),
        'hypothetical_bob_bytes':len(bob)+len(wide)-len(old),
        'hypothetical_free':MAX_UNIT_BYTES-len(bob)-len(wide)+len(old),
        'source_mutated_ranges':len(differences),
        'source_mutated_bytes':sum(r['size'] for r in differences),
        'bobs_public_stubs':len(linked)},flush=True)
    for d in differences:
        print('G5_P2E_SOURCE_DELTA',d,flush=True)
    for d in linked:
        print('G5_P2E_STUB_SOURCE',d,flush=True)
    # The 19 after-P0j AP20 stubs include both source entries and later S2k
    # public paths. Their exact indices, old/new names, ABI get the witness.
    # Original L2 source references were identified from its VASM labels
    # (not inferred by disassembling current .Lib). A future linker must
    # regenerate their relative branches for the relocated P2d unit.
    for source_target in (0xDA10,0xC07A):
        absolute=source_target-P2D_BASE
        exact=[name for name,position in old_labels.items() if position==absolute]
        named=source_location(absolute,old_labels)
        new_target=labels.get(exact[0]) if len(exact)==1 else None
        print('G5_P2E_L2_SOURCE_REFERENCE',
              {'historical_group_offset':source_target,
               'historical_native_offset':absolute,'exact_source_labels':exact,
               'nearest_source':named,
               'new_native_offset':new_target,
               'new_group_offset':None if new_target is None else P2D_BASE+new_target},
              flush=True)
    print('G5_P2E_SOURCE_TAIL_RELINK_REQUIRED',
          'L2 local PC-relative target; G4/S2k callback PC32; embedded Sprite'
          ' RBSR to Bob; public AP20 BOBS stubs. Never splice old suffix.')
    return differences,linked


if __name__=='__main__':inventory()
