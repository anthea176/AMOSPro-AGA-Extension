#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P3 exact alpha.11 CPU/AP20 regression and protected pointer campaign.

All historical v11 public cases are exercised on the v12 bytes, with the
original independent-channel fixture (channel1 vacant). Then replay the
targeted v12 public pointer scenarios using their audited OS fixture.
Neither fixture is real Intuition, AMOS Runtime, Compiler or physical DMA.
"""
import argparse,json,os,unittest
from pathlib import Path
from itertools import product
from build_m19_s3a2_in_memory import build_s3a2,protected
from m19_s2k_gate_identity import protected_identity,identity
import test_m19_s3a1_integrated_gate_a as prior

EXACT=(180456,'956990070b25e18fa82e8e1ec9497743d9cacf1eb6ec3d53b7a722ea3275fd29',
       'cd48e66ae9913ab8e2456af42db367ea4b109d35')


def exact(image,info,candidate_sha=None):
    actual=identity(image)
    if candidate_sha is None:
        assert tuple(actual[k] for k in ('bytes','sha256','git_blob'))==EXACT
    else:
        # Exact identity emitted by the double-rebuild targeted job.
        assert actual['sha256']==candidate_sha and candidate_sha!=EXACT[1]
    assert all(info[k]==v for k,v in actual.items())
    assert (info['registry_version'],info['registry_bytes'],info['record_bytes'])==(12,1712,228)
    assert (info['commands'],info['signatures'],info['entries'])==(118,119,249)
    if candidate_sha is None:
        assert (info['unit142'],info['lifecycle_bytes'],info['sprite_unit_bytes'],info['bob_unit_bytes'])==(64042,2142,32336,63322)
    else:
        assert (info['unit142'],info['bob_unit_bytes'])==(64042,63322)
        assert info['lifecycle_free']>=16384 and info['sprite_group_free']>=16384
    return actual


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical',required=True,type=Path)
    p.add_argument('--active-alpha10',required=True,type=Path)
    p.add_argument('--suite',choices=prior.SUITES,required=True)
    p.add_argument('--candidate-sha',help='exact corrected image SHA from targeted double rebuild')
    a=p.parse_args()
    for k in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[k]=str(a.historical)
    before=protected();witnesses=protected_identity()
    image,info=build_s3a2(a.vasm,a.active_alpha10)
    exact(image,info,a.candidate_sha)
    print('S3A2_P3_EXACT_BUILT',json.dumps(info,sort_keys=True),flush=True)
    entries=(info['sprite_select_entry'],info['sprite_capture_entry'])
    if a.suite=='link':
        assert (image,info)==build_s3a2(a.vasm,a.active_alpha10)
    elif a.suite.split('-')[0] in prior.CPU_PLACEMENTS:
        parts=a.suite.split('-')
        widths=(int(parts[1]),) if len(parts)>=2 else prior.WIDTHS
        versions=(int(parts[2]),) if len(parts)==3 else prior.OS_VERSIONS
        # The inherited exercise is intentionally unchanged. It covers
        # 296 checks per width/version/placement, all eight pair layouts.
        assert tuple(prior.CHANNELS)==tuple(range(2,8))
        prior.exercise(image,info,parts[0],widths,versions)
        # Import ONLY after the old fixture has completed: V12 extends
        # the module-global physical channel set to include slot 6.
        import test_m19_s3a2_public_pointer_gate_a as pointer
        for w,ver in product(widths,versions):
            pointer.exercise(image,info,parts[0],w,ver)
            if a.candidate_sha is not None:
                pointer.exercise(image,info,parts[0],w,ver,progressive_shf=0)
                pointer.exercise(image,info,parts[0],w,ver,progressive_shf=0,chain_len=1)
    elif a.suite=='agapic':
        for layout in ('runtime','compiled'):
            prior.agapic_cases(image,layout)
    elif a.suite=='pattern':
        parent,_=prior.regress.build_l2(a.vasm)
        prior.regress.verify_linked_source(a.vasm,before[1])
        assert prior.regress.run_pattern_cases(parent,image)==184
    elif a.suite=='safeport':
        assert prior.regress.run_cases(image,info)==172
    elif a.suite=='capture':
        from test_m19_s2d_public_capture_gate_a import capture_cases,wide_cases
        for layout in ('runtime','compiled'):
            capture_cases(image,layout,entry_indices=entries)
            wide_cases(image,layout,entry_indices=entries)
    elif a.suite=='chain':
        from test_m19_s2c_public_gate_a import chain
        chain(image,entry_indices=entries)
    elif a.suite=='bob':
        _,meta=prior.regress.build_l2(a.vasm)
        prior.regress.l2_gate.IMAGE,prior.regress.l2_gate.META=image,meta
        class RemappedBobGateA(prior.regress.l2_gate.L2GateA):
            candidate_group=info['bob_group']
        result=unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(RemappedBobGateA))
        assert result.wasSuccessful() and result.testsRun==10
        prior.bob_bridge_cases(image,info)
    else:
        raise AssertionError(a.suite)
    assert protected()==before and protected_identity()==witnesses
    print('S3A2_P3_SUITE_PASS',a.suite,info['sha256'],flush=True)


if __name__=='__main__':main()
