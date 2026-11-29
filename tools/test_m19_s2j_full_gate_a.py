#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Qualify the exact S2j candidate in all inherited CPU models.
No writes to dist/, tests/current/, tests/passed/ or LAST_GOOD.
Runtime/compiled are AP20 placement models, not real AMOS execution.
"""
import argparse,base64,json,os,unittest
from hashlib import sha1,sha256
from pathlib import Path
from unittest.mock import patch
from build_m19_s2i_in_memory import ROOT
from build_m19_s2j_in_memory import build_s2j,protected
from test_m19_s2i_native_gate_a import cases as edit_cases
from test_m19_s2h_gate_a import cases as ergonomic_cases
from test_m19_s2g_playfield_gate_a import cases as playfield_cases
from test_m19_s2g_priority_gate_a import cases as layer_cases
from test_m19_s2f_public_gate_a import public,ClipBase,agapic_cases,regress
import test_m19_s2d_public_display_gate_a as display
from test_m19_s2j_visual_asc_static import check,DIR
from test_m19_s2j_public_gate_a import cases as geometry_cases

SUITES=('link','runtime','compiled','legacy-runtime','legacy-compiled',
        'agapic','pattern','safeport','bob','capture','chain','edit-runtime','edit-compiled','geometry-runtime','geometry-compiled')

def identity(raw):
    return dict(bytes=len(raw),sha256=sha256(raw).hexdigest(),
                git_blob=sha1(f'blob {len(raw)}'.encode()+b'\0'+raw).hexdigest())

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
    image,info=build_s2j(a.vasm)
    print('S2J_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    assert all(info[k]==v for k,v in identity(image).items())
    assert len(image)==170824 and info['sha256']=='6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760'
    assert info['git_blob']=='8f13225decc9db06d4788453b5f6c9799549a12a'
    asc=(DIR/'SPRITE_PUBLIC.asc').read_bytes()
    abk=(DIR/'AGSP_HOTSPOT_TEST.ABK').read_bytes()
    if a.suite=='link':
        second,meta=build_s2j(a.vasm)
        assert image==second and info==meta
        check()
        for tag,raw in (('LIB',image),('ASC',asc),('ABK',abk)):
            print('S2J_DELIVERY_ID',tag,json.dumps(identity(raw),sort_keys=True),flush=True)
            for i in range(0,len(raw),1536):
                print('S2J_PAYLOAD',tag,i//1536,base64.b64encode(raw[i:i+1536]).decode(),flush=True)
    elif a.suite in ('runtime','compiled'):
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
            capture_cases(image,layout)
            wide_cases(image,layout)
    elif a.suite=='chain':
        from test_m19_s2c_public_gate_a import chain
        chain(image)
    else:
        _,meta=regress.build_l2(a.vasm)
        regress.l2_gate.IMAGE,regress.l2_gate.META=image,meta
        result=unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(regress.l2_gate.L2GateA))
        assert result.wasSuccessful() and result.testsRun==10
    assert protected()==before
    path=a.receipt.resolve()
    assert not path.is_relative_to(ROOT)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='ascii') as out:
        json.dump(dict(suite=a.suite,**identity(image),asc=identity(asc),abk=identity(abk)),out,sort_keys=True)
    print('S2J_SUITE_PASS',a.suite,info['sha256'],flush=True)

if __name__=='__main__':main()
