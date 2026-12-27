#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private DPF2D raster profile; only the DPF island differs from DPF2B."""
import argparse
from hashlib import sha256
from pathlib import Path
from build_hwarf_dpf2b_in_memory import build as build_b
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20

def build(vasm):
    parent=build_b(vasm)
    image=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2d=True)
    t,p,n=unpack_ap20(parent)
    t2,p2,n2=unpack_ap20(image)
    assert t2==t and p2[-2:]==p[-2:]==[b'',b'']
    assert [i for i,(a,b) in enumerate(zip(p,p2)) if a!=b]==[274]
    assert n2!=n
    assert len(image)==241100
    assert sha256(image).hexdigest()=="927122d8158fe3973dd61dde97da60443ba868bb7e3d9af3259f7375390aeeca"
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--candidate',type=Path)
    a=p.parse_args()
    image=build(a.vasm.resolve())
    assert image==build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name=='AMOSPro_AGA_alpha37DPF2D.Lib'
        assert not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_DPF2D_BUILD_PASS',len(image),sha256(image).hexdigest())
