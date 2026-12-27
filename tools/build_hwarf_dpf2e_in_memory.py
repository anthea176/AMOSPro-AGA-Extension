#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2E: exact noninstrumented DPF2B parent, PF1 dirty rows only."""
import argparse
from hashlib import sha256
from pathlib import Path
from build_hwarf_dpf2b_in_memory import build as build_b
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20

def build(vasm):
    parent=build_b(vasm)
    candidate=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True)
    t,p,n=unpack_ap20(parent)
    t2,p2,n2=unpack_ap20(candidate)
    assert t2==t and p2[-2:]==p[-2:]==[b'',b'']
    assert [i for i,(a,b) in enumerate(zip(p,p2)) if a!=b]==[274]
    assert n2!=n
    assert len(candidate)==241828
    assert sha256(candidate).hexdigest()=="4bfdd0e59ab595ea2ddb2e267fea9831c5242ba08d79daceebdfdbe5c0f345ae"
    return candidate

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--candidate',type=Path)
    a=p.parse_args()
    image=build(a.vasm.resolve())
    assert image==build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name=='AMOSPro_AGA_alpha37DPF2E.Lib'
        assert not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_DPF2E_BUILD_PASS',len(image),sha256(image).hexdigest())
