#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact 201184-byte G5 P2e AP20 native CPU gate using split, pinned fixtures.

PREPARE in CURRENT alpha25 checkout: re-link AP20 with vasm, verify exact
candidate SHA, extract the 55,858-byte P2d native, G6 CORE/Sprite
native groups and source manifest to temporary runner files. Never export
a complete/installable Lib.

RUN in ISOLATED R88 checkout: read the EXACT extracted native bytes, check
manifest/native/source provenance, execute original 80 G5 ABA Draw/Close/End
assertions on actual extracted MC68020 bytes in two mock-OS placements.

MOCK AMOS/Exec/Gfx, NOT real Compiler, WinUAE Runtime B, or physical Amiga.
"""
from __future__ import annotations

import argparse,json
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from unittest.mock import patch

from audit_ap20 import walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR

from amos_link_test_support import relocate
from compiler_relocation import unpack_ap20
from m19_g5_agbo_registry_full_source import ROOT,P2D_BASE,BOB_GROUP
from m19_g5_aba_p2d_full_layout_probe import source_native_probe
from m19_g5_aba_p2e_source_link import build_candidate

import test_m19_g5_aba_p2d_single_pass_cpu as old_gate
from test_m19_g5_aba_p2d_single_pass_cpu import EpochB7

EXPECTED_IMAGE_SHA='0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe'
EXPECTED_NATIVE_LEN=55858
NATIVE_FILE='G5_P2E_VERIFIED_P2D_NATIVE_MC68020.bin'
RECEIPT_FILE='G5_P2E_SOURCE_CPU_RECEIPT.json'
G6_CORE_FILE='G5_P2E_VERIFIED_G6_CORE_NATIVE_MC68020.bin'
G6_SPRITE_FILE='G5_P2E_VERIFIED_G6_SPRITE_NATIVE_MC68020.bin'
G6_RGB24_FILE='G5_P2E_VERIFIED_G6_RGB24_NATIVE_MC68020.bin'
BOBS_FULL_FILE='G5_P2E_VERIFIED_BOBS_AP20_UNIT_MC68020.bin'


def prepare(vasm:Path,out:Path):
    image,meta=build_candidate(vasm)
    assert sha256(image).hexdigest()==meta['candidate_sha256']==EXPECTED_IMAGE_SHA
    tokens,parts,title=unpack_ap20(image)
    native=parts[BOB_GROUP][P2D_BASE:P2D_BASE+EXPECTED_NATIVE_LEN]
    assert len(native)==EXPECTED_NATIVE_LEN
    source,labels,service,oldlen=source_native_probe()
    assert len(source)==len(native) and len(labels)>200
    assert native[labels['b7_multiframe_draw_entry']:
                  labels['b7_multiframe_draw_entry']+8]==(
           source[labels['b7_multiframe_draw_entry']:
                  labels['b7_multiframe_draw_entry']+8])
    assert native[labels['p2b_resolve_entry']:labels['p2b_resolve_entry']+8]==(
           source[labels['p2b_resolve_entry']:labels['p2b_resolve_entry']+8])
    assert labels['notify_entry']<len(native)
    # Transfer ONLY authentic G6 native group payloads to the isolated
    # R88 fixture. Its dist/ is intentionally a different historical Lib.
    # No complete/installable alpha25 or alpha26 .Lib is ever exported.
    rows=list(walk_tokens(tokens))
    g6_routes={}
    g6_group=None
    for name in ('clear','wait','move','end','on','off'):
        row,=[r for r in rows if r['name']=='aga copper '+name
              and r['signature']]
        stub=parts[row['function']]
        assert stub[:2]==RBSR and stub[6:]==bytes.fromhex('4e75')
        group,offset=unpack_from('>HH',stub,2)
        assert parts[group].startswith(DISPATCH_V2)
        if g6_group is None:
            g6_group=group
        assert group==g6_group
        g6_routes[name]=len(DISPATCH_V2)+offset
    spr_row,=[r for r in rows if r['name']=='aga sprite'
             and r['signature']=='00,0,0,0']
    spr_stub=parts[spr_row['function']]
    assert spr_stub[:2]==RBSR
    g6_sprite_group,g6_sprite_off=unpack_from('>HH',spr_stub,2)
    assert g6_sprite_group!=g6_group
    g6_core=parts[g6_group]
    g6_sprite=parts[g6_sprite_group]
    # The rich G6/AGSP OS model requires ALL exact relinked public BOBS
    # stubs, not only the 55,858-byte P2d native core. Never write a Lib.
    # The canonical test slot now contains alpha.26, while the P2e source
    # delta must still be compared with the exact alpha.25 parent in Git.
    # Do not mistake already-relinked alpha.26 public stubs for old entries.
    from subprocess import check_output
    from verify_g5_g6_alpha26_delivery import ALPHA26_SHA, BASE_REF
    from m19_g5_agbo_registry_full_source import ALPHA25_SHA
    canonical=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    canonical_sha=sha256(canonical).hexdigest()
    if canonical_sha==ALPHA26_SHA:
        historical=check_output(
            ['git','show',BASE_REF+':dist/AMOSPro_AGA.Lib'],cwd=ROOT)
    elif canonical_sha==ALPHA25_SHA:
        historical=canonical
    else:
        raise ValueError('Unknown active library SHA in P2e CPU fixture')
    if sha256(historical).hexdigest()!=ALPHA25_SHA:
        raise ValueError('Historical alpha.25 source parent SHA changed')
    parent_parts=unpack_ap20(historical)[1]
    public_changes={i:part.hex() for i,(before,part) in
                    enumerate(zip(parent_parts,parts))
                    if part!=before and i not in (BOB_GROUP,g6_sprite_group)}
    assert len(public_changes)==19 and len(parts[BOB_GROUP])==65310
    assert all(parts[i][:2]==RBSR and parent_parts[i][:2]==RBSR
               for i in public_changes)
    rgb_row,=[r for r in rows if r['name']=='aga copper rgb'
             and r['signature']=='00,0']
    rgb_stub=parts[rgb_row['function']]
    assert rgb_stub[:2]==RBSR and rgb_stub[6:]==bytes.fromhex('4e75')
    g6_rgb_group,g6_rgb_off=unpack_from('>HH',rgb_stub,2)
    assert g6_rgb_group not in (g6_group,g6_sprite_group)
    g6_rgb=parts[g6_rgb_group]
    assert g6_rgb.startswith(DISPATCH_V2)
    assert all(len(unit)<65536 for unit in (g6_core,g6_sprite,g6_rgb))
    out.mkdir(parents=True,exist_ok=True)
    (out/NATIVE_FILE).write_bytes(native)
    (out/G6_CORE_FILE).write_bytes(g6_core)
    (out/G6_SPRITE_FILE).write_bytes(g6_sprite)
    (out/G6_RGB24_FILE).write_bytes(g6_rgb)
    (out/BOBS_FULL_FILE).write_bytes(parts[BOB_GROUP])
    receipt=dict(bobs_unit_sha256=sha256(parts[BOB_GROUP]).hexdigest(),
         bobs_unit_size=len(parts[BOB_GROUP]),
         relinked_public_bobs_stubs=public_changes,
         g6_rgb_group=g6_rgb_group,
         g6_rgb_offset=len(DISPATCH_V2)+g6_rgb_off,
         g6_rgb_size=len(g6_rgb),
         g6_rgb_sha256=sha256(g6_rgb).hexdigest(),
         g6_copper_group=g6_group,
         g6_sprite_group=g6_sprite_group,
         g6_sprite_offset=len(DISPATCH_V2)+g6_sprite_off,
         g6_copper_routes=g6_routes,
         g6_core_sha256=sha256(g6_core).hexdigest(),
         g6_core_size=len(g6_core),
         g6_sprite_sha256=sha256(g6_sprite).hexdigest(),
         g6_sprite_size=len(g6_sprite),
         candidate_sha256=EXPECTED_IMAGE_SHA,
         native_sha256=sha256(native).hexdigest(),
         native_len=EXPECTED_NATIVE_LEN,
         source_labels=labels,
         source_sha256=sha256(source).hexdigest(),
         runner_artifacts_not_lib=True)
    (out/RECEIPT_FILE).write_text(json.dumps(receipt,sort_keys=True),
                                 encoding='ascii')
    print('G5_P2E_EXACT_CPU_PREPARE_PASS',
          {'candidate_sha256':EXPECTED_IMAGE_SHA,
           'native_sha256':receipt['native_sha256'],
           'native_bytes':len(native),'source_labels':len(labels),
           'no_installable_lib':True},flush=True)


def run(out:Path):
    manifest=json.loads((out/RECEIPT_FILE).read_text(encoding='ascii'))
    native=(out/NATIVE_FILE).read_bytes()
    if (manifest['candidate_sha256']!=EXPECTED_IMAGE_SHA
        or manifest['native_len']!=EXPECTED_NATIVE_LEN
        or len(native)!=EXPECTED_NATIVE_LEN
        or sha256(native).hexdigest()!=manifest['native_sha256']
        or not manifest['runner_artifacts_not_lib']):
        raise AssertionError('Exact P2e native fixture provenance differs')
    source,labels,service,oldlen=source_native_probe()
    if labels!=manifest['source_labels']:
        raise AssertionError('Source-native label map differs from alpha25')
    if sha256(source).hexdigest()!=manifest['source_sha256']:
        raise AssertionError('P2d source diverged between checkout and R88 fixture')

    class ExactCandidateMachine(EpochB7):
        def __init__(self,src,layout):
            super().__init__(src,layout)
            self.native=native
            self.labels=dict(labels)
            self.uc.mem_write(self.entry,relocate(native,self.entry,{},self.uc))
            self.labels['routed_paint_all_entry']=self.labels['b7_multiframe_draw_entry']

    checks=0
    with patch.object(old_gate,'EpochB7',ExactCandidateMachine):
        for layout in ('interpreted','compiled'):
            checks+=old_gate.test_single_aba(layout)
            checks+=old_gate.test_single_failure(layout)
            checks+=old_gate.test_two_bobs_end(layout)
            checks+=old_gate.test_preflight_no_hook(layout)
    assert checks==80
    print('G5_P2E_EXACT_AP20_NATIVE_MC68020_CPU_GATE_A_PASS',
          {'checks':checks,'layouts':2,'candidate_sha256':EXPECTED_IMAGE_SHA,
           'native_bytes':len(native),'source_native_sha256':sha256(native).hexdigest(),
           'AMOS_Exec_Gfx':'MOCKED','real_Compiler_WinUAE':'NOT_EXECUTED'},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument('--prepare',action='store_true')
    modes.add_argument('--run',action='store_true')
    p.add_argument('--vasm',type=Path)
    p.add_argument('--fixture-dir',type=Path,required=True)
    a=p.parse_args()
    if a.prepare:
        if a.vasm is None:p.error('--prepare requires --vasm')
        prepare(a.vasm,a.fixture_dir)
    else:
        run(a.fixture_dir)
