#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Gate A on EXACT in-memory AP20 candidate native bytes (G5-ABA P2e).

Uses the source-relinked, VASM-qualified, 201184-byte AP20 image returned
by the P2e builder; extracts BOBS/P2d *from that image* and executes
real candidate MC68020 bytes in Unicorn with AMOS/Exec/Gfx mocked.

Reuses the 80 focused P0j B7-m1 ABA Draw/Close/End assertions in two
relocated model placements. This is NOT a live AMOS Runtime B, actual
Compiler C, WinUAE, or physical Amiga qualification.
"""
from __future__ import annotations

import argparse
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


def main(vasm:Path):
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
    p.add_argument('--vasm',required=True,type=Path)
    args=p.parse_args()
    main(args.vasm)
