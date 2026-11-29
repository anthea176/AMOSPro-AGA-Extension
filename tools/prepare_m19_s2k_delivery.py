#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Read-only receipt for the Gate A qualified alpha.9 candidate.
Output bytes to indexed CI log lines, not a second installable artifact.
"""
import argparse,base64,json
from pathlib import Path
from build_m19_s2k_mixed_in_memory import build_mixed_collision,protected
from m19_s2k_gate_identity import candidate_identity,protected_identity,identity,ROOT
from test_m19_s2k_visual_asc_static import check

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    before=protected()
    originals=protected_identity()
    asc=check()
    image,info=build_mixed_collision(a.vasm)
    second,meta=build_mixed_collision(a.vasm)
    assert image==second and info==meta and not info['installable']
    candidate_identity(image,info)
    bank=(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    assert protected()==before and protected_identity()==originals
    for tag,data in (('LIB',image),('ASC',asc),('ABK',bank)):
        print('S2K_DELIVERY_ID',tag,json.dumps(identity(data),sort_keys=True),flush=True)
        for i in range(0,len(data),1536):
            print('S2K_PAYLOAD',tag,i//1536,base64.b64encode(data[i:i+1536]).decode(),flush=True)
    print('S2K_DELIVERY_BYTES_AND_PREFLIGHT_PASS_NOT_ACTIVATION',flush=True)

if __name__=='__main__':main()
