#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2B source candidate, R4 display plus M19 native Bob route."""
import argparse
from hashlib import sha256
from pathlib import Path
from build_hwarf_dpf2a_r4_in_memory import build as build_r4
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20

def build(vasm):
    parent=build_r4(vasm)
    candidate=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True)
    t,p,n=unpack_ap20(parent)
    t2,p2,n2=unpack_ap20(candidate)
    assert t2==t and p2[-2:]==p[-2:]==[b'',b'']
    assert [i for i,(a,b) in enumerate(zip(p,p2)) if a!=b]==[250,274]
    assert p2[250][:len(p[250])-64]==p[250][:len(p[250])-64]
    assert n2!=n
    assert len(candidate)==240980
    assert sha256(candidate).hexdigest()=='937f19b65426b2a290489ed11357b7751266765356b1d2d3009c781319e7e041'
    return candidate

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--candidate',type=Path)
    a=p.parse_args()
    image=build(a.vasm.resolve())
    assert image==build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name=='AMOSPro_AGA_alpha37DPF2B.Lib'
        assert not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_DPF2B_BUILD_PASS',len(image),sha256(image).hexdigest())
