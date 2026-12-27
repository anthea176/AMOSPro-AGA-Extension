#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2G: exact qualified DPF2F parent, opaque quad interior stores."""
import argparse
from hashlib import sha256
from pathlib import Path
from build_hwarf_dpf2f_in_memory import build as build_f
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20

def build(vasm):
    parent=build_f(vasm)
    candidate=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True)
    t,p,n=unpack_ap20(parent)
    t2,p2,n2=unpack_ap20(candidate)
    assert t2==t and p2[-2:]==p[-2:]==[b'',b'']
    assert [i for i,(a,b) in enumerate(zip(p,p2)) if a!=b]==[274]
    assert n2!=n
    assert len(candidate)==242952
    assert sha256(candidate).hexdigest()=="619c841a0cd2151819ea3615577ff6c92141052082a39319ed4de59c6f937c48"
    return candidate

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--candidate',type=Path)
    a=p.parse_args()
    image=build(a.vasm.resolve())
    assert image==build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name=='AMOSPro_AGA_alpha37DPF2G.Lib'
        assert not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_DPF2G_BUILD_PASS',len(image),sha256(image).hexdigest())
