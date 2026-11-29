#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2k P3 regression of exact alpha.9, following targeted P2c.
Keep the inherited S2j suite set and explicitly remap relocated entries.
No native installation; Runtime/Compiler here are CPU placement models.
"""
import argparse,json,os,unittest
from pathlib import Path
from unittest.mock import patch
from build_m19_s2k_mixed_in_memory import build_mixed_collision,protected
from m19_s2k_gate_identity import candidate_identity,protected_identity,receipt
from compiler_relocation import unpack_ap20,RBSR
from audit_ap20 import walk_tokens
from struct import unpack_from
from test_m19_s2i_native_gate_a import cases as edit_cases
from test_m19_s2h_gate_a import cases as ergonomic_cases
from test_m19_s2g_playfield_gate_a import cases as playfield_cases
from test_m19_s2g_priority_gate_a import cases as layer_cases
from test_m19_s2f_public_gate_a import public,ClipBase,agapic_cases,regress
import test_m19_s2d_public_display_gate_a as display
from test_m19_s2j_visual_asc_static import check
from test_m19_s2j_public_gate_a import cases as geometry_cases

SUITES=('runtime','compiled','legacy-runtime','legacy-compiled',
        'agapic','pattern','safeport','bob','capture','chain','edit-runtime','edit-compiled','geometry-runtime','geometry-compiled')

def remapped_entries(image,info):
    tok,parts,_=unpack_ap20(image)
    rows=list(walk_tokens(tok))
    entries=(info['sprite_select_entry'],info['sprite_capture_entry'])
    for i in entries:
        assert parts[i].startswith(RBSR) and unpack_from('>H',parts[i],2)[0]==info['sprite_group']
    assert entries==(158,160)
    for name,i in zip(('aga sprite bank','get aga sprite'),entries):
        row,=[r for r in rows if r['name']==name]
        assert i in (row['instruction'],row['function'])
    return entries

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',type=Path,required=True)
    p.add_argument('--historical',type=Path,required=True)
    p.add_argument('--suite',choices=SUITES,required=True)
    p.add_argument('--receipt',type=Path,required=True)
    a=p.parse_args()
    for key in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[key]=str(a.historical)
    before=protected()
    protected_before=protected_identity()
    image,info=build_mixed_collision(a.vasm)
    print('S2K_P3_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    candidate_identity(image,info)
    entry_indices=remapped_entries(image,info)
    if a.suite in ('runtime','compiled'):
        ergonomic_cases(image,info,a.suite)
        playfield_cases(image,info,a.suite)
        layer_cases(image,info,a.suite)
    elif a.suite.startswith('geometry-'):
        geometry_cases(image,info,a.suite[9:])
    elif a.suite.startswith('edit-'):
        edit_cases(image,info,a.suite[5:])
    elif a.suite.startswith('legacy-'):
        layout=a.suite[7:]
        public(image,info,layout)
        with patch.object(display,'WidePublic',ClipBase):
            display.cases(image,info,layout,clipping=True)
    elif a.suite=='agapic':
        for layout in ('runtime','compiled'):agapic_cases(image,layout)
    elif a.suite=='pattern':
        prior,_=regress.build_l2(a.vasm)
        regress.verify_linked_source(a.vasm,before[1])
        assert regress.run_pattern_cases(prior,image)==184
    elif a.suite=='safeport':
        assert regress.run_cases(image,info)==172
    elif a.suite=='capture':
        from test_m19_s2d_public_capture_gate_a import capture_cases,wide_cases
        for layout in ('runtime','compiled'):
            capture_cases(image,layout,entry_indices=entry_indices)
            wide_cases(image,layout,entry_indices=entry_indices)
    elif a.suite=='chain':
        from test_m19_s2c_public_gate_a import chain
        chain(image,entry_indices=entry_indices)
    else:
        _,meta=regress.build_l2(a.vasm)
        regress.l2_gate.IMAGE,regress.l2_gate.META=image,meta
        class RemappedBobGateA(regress.l2_gate.L2GateA):
            candidate_group=info['bob_group']
        result=unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(RemappedBobGateA))
        assert result.wasSuccessful() and result.testsRun==10
    assert protected()==before
    receipt(a.receipt,'regression-'+a.suite,image,info,protected_before)
    print('S2K_P3_SUITE_PASS',a.suite,info['sha256'],flush=True)

if __name__=='__main__':main()
