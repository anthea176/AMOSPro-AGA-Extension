#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Full alpha.5 Gate A, exact candidate; no installed writes."""
import argparse,base64,json,os,unittest
from pathlib import Path
from hashlib import sha1,sha256
from unittest.mock import patch
from build_m19_s2g_playfield_in_memory import build_playfield,protected,ROOT
from test_m19_s2g_playfield_gate_a import cases as pf_cases
from test_m19_s2g_priority_gate_a import cases
from test_m19_s2f_public_gate_a import public,ClipBase,agapic_cases,regress
import test_m19_s2d_public_display_gate_a as display
from verify_m19_s2e_delivery import verify_abk
from amos_preflight import analyze_source

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',type=Path,required=True)
    p.add_argument('--historical',type=Path,required=True)
    p.add_argument('--suite',required=True,choices=('link','runtime','compiled','legacy-runtime','legacy-compiled','agapic','pattern','safeport','bob','capture','chain'))
    a=p.parse_args()
    for k in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[k]=str(a.historical)
    before=protected()
    image,info=build_playfield(a.vasm)
    print('S2GPF_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    if a.suite=='link':
        second,meta=build_playfield(a.vasm)
        assert image==second and info==meta
        path=ROOT/'tests/proto/sprite_s2g_playfield/NATIVE_PLAYFIELD.asc'
        asc=path.read_bytes()
        bank=(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
        verify_abk(bank)
        assert bank==(path.parent/'AGSP_HOTSPOT_TEST.ABK').read_bytes()
        findings=analyze_source(path,strict_target=True)
        assert all(f.code=='ZERO_COUNT_LOOP' and f.level=='AVERTISSEMENT' for f in findings),findings
        assert asc.isascii() and b'M19_PLAYFIELD_NATIVE_V1' in asc
        assert b'Next _ORDER' in asc and b'_DIR$=Dir$' in asc
        for tag,data in (('LIB',image),('ASC',asc),('ABK',bank)):
            digest=sha256(data).hexdigest()
            blob=sha1(f'blob {len(data)}'.encode()+b'\0'+data).hexdigest()
            print('S2GPF_DELIVERY_ID',tag,len(data),digest,blob,flush=True)
            for i in range(0,len(data),1536):
                print('S2GPF_PAYLOAD',tag,i//1536,base64.b64encode(data[i:i+1536]).decode(),flush=True)
    elif a.suite in ('runtime','compiled'):
        pf_cases(image,info,a.suite)
        cases(image,info,a.suite)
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
            capture_cases(image,layout);wide_cases(image,layout)
    elif a.suite=='chain':
        from test_m19_s2c_public_gate_a import chain
        chain(image)
    else:
        _,meta=regress.build_l2(a.vasm)
        regress.l2_gate.IMAGE,regress.l2_gate.META=image,meta
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(regress.l2_gate.L2GateA))
        assert result.wasSuccessful() and result.testsRun==10
    assert protected()==before
    print('S2GPF_SUITE_PASS '+a.suite,flush=True)
if __name__=='__main__':main()
