#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact 201184-byte G5 P2e AP20 native CPU gate using split, pinned fixtures.

PREPARE in CURRENT alpha25 checkout: re-link AP20 with vasm, verify exact
candidate SHA, extract ONLY the emitted 55,858-byte P2d native and source
label manifest to temporary runner files. Never export an installable Lib.

RUN in ISOLATED R88 checkout: read the EXACT extracted native bytes, check
manifest/native/source provenance, execute original 80 G5 ABA Draw/Close/End
assertions on actual extracted MC68020 bytes in two mock-OS placements.

MOCK AMOS/Exec/Gfx, NOT real Compiler, WinUAE Runtime B, or physical Amiga.
"""
from __future__ import annotations

import argparse,json
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from amos_link_test_support import relocate
from compiler_relocation import unpack_ap20
from m19_g5_agbo_registry_full_source import P2D_BASE,BOB_GROUP
from m19_g5_aba_p2d_full_layout_probe import source_native_probe
from m19_g5_aba_p2e_source_link import build_candidate

import test_m19_g5_aba_p2d_single_pass_cpu as old_gate
from test_m19_g5_aba_p2d_single_pass_cpu import EpochB7

EXPECTED_IMAGE_SHA='0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe'
EXPECTED_NATIVE_LEN=55858
NATIVE_FILE='G5_P2E_VERIFIED_P2D_NATIVE_MC68020.bin'
RECEIPT_FILE='G5_P2E_SOURCE_CPU_RECEIPT.json'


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
    out.mkdir(parents=True,exist_ok=True)
    (out/NATIVE_FILE).write_bytes(native)
    receipt=dict(candidate_sha256=EXPECTED_IMAGE_SHA,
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
