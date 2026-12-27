#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2F: exact qualified DPF2E parent, conservative X intervals."""
import argparse
from hashlib import sha256
from pathlib import Path
from build_hwarf_dpf2e_in_memory import build as build_e
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20

def build(vasm):
    parent=build_e(vasm)
    candidate=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True)
    t,p,n=unpack_ap20(parent)
    t2,p2,n2=unpack_ap20(candidate)
    assert t2==t and p2[-2:]==p[-2:]==[b'',b'']
    assert [i for i,(a,b) in enumerate(zip(p,p2)) if a!=b]==[274]
    assert n2!=n
    assert len(candidate)==242768
    assert sha256(candidate).hexdigest()=="405d532bd05dcb6f6046d364a53bc794224439a03cb25a1126f16c0494069ad7"
    return candidate

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--candidate',type=Path)
    a=p.parse_args()
    image=build(a.vasm.resolve())
    assert image==build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name=='AMOSPro_AGA_alpha37DPF2F.Lib'
        assert not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_DPF2F_BUILD_PASS',len(image),sha256(image).hexdigest())
