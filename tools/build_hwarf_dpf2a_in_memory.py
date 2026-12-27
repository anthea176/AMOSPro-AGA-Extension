#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2A: isolated immediate Copper refresh, keep DPF1 and R3 exact."""
import argparse
from hashlib import sha256
from pathlib import Path
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20

def build(vasm):
    parent=build_dpf(vasm)
    candidate=build_dpf(vasm,dpf2a=True)
    t,p,n=unpack_ap20(parent)
    t2,p2,n2=unpack_ap20(candidate)
    assert t2==t and p2[:-3]==p[:-3] and p2[-2:]==p[-2:]==[b'',b'']
    assert p2[-3]!=p[-3] and n2!=n
    assert len(candidate)==235988 and sha256(candidate).hexdigest()=="b88a4ca10a17f060a7bffe8323e696fc6e978a2036f525fefe0a27b5cebb4a68"
    return candidate

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--candidate',type=Path)
    a=p.parse_args()
    image=build(a.vasm.resolve())
    assert image==build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name=='AMOSPro_AGA_alpha37DPF2A.Lib'
        assert not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_DPF2A_BUILD_PASS',len(image),sha256(image).hexdigest())
