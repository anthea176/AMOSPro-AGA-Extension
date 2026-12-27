#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2A R2: align CSB/ScrollVPort to WaitTOF; preserve prior exact builds."""
import argparse
from hashlib import sha256
from pathlib import Path
from build_hwarf_dpf2a_in_memory import build as build_r1
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20


def build(vasm):
    parent = build_r1(vasm)
    candidate = build_dpf(vasm, dpf2a=True, dpf2a_r2=True)
    t, p, n = unpack_ap20(parent)
    t2, p2, n2 = unpack_ap20(candidate)
    assert t2 == t and p2[:-3] == p[:-3] and p2[-2:] == p[-2:] == [b'', b'']
    assert p2[-3] != p[-3] and n2 != n
    assert len(candidate) == 236000
    assert sha256(candidate).hexdigest() == "28c1c67a7b17506792fa509c15ef6d13d2da6844232904d8c7d274bedd5df13a"
    return candidate


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm', required=True, type=Path)
    p.add_argument('--candidate', type=Path)
    a = p.parse_args()
    image = build(a.vasm.resolve())
    assert image == build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name == 'AMOSPro_AGA_alpha37DPF2AR2.Lib'
        assert not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_DPF2A_R2_BUILD_PASS', len(image), sha256(image).hexdigest())
