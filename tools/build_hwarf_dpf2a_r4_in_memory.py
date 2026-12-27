#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF2A R4: R3 fixed PF1, conditional post-copy field pacing."""
import argparse
from hashlib import sha256
from pathlib import Path
from build_hwarf_dpf2a_r3_in_memory import build as build_r3
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20


def build(vasm):
    parent = build_r3(vasm)
    candidate = build_dpf(vasm, dpf2a=True, dpf2a_r3=True, dpf2a_r4=True)
    t, p, n = unpack_ap20(parent)
    t2, p2, n2 = unpack_ap20(candidate)
    assert t2 == t and p2[:-3] == p[:-3] and p2[-2:] == p[-2:] == [b'', b'']
    assert p2[-3] != p[-3] and n2 != n
    assert len(candidate) == 235928
    assert sha256(candidate).hexdigest() == "d871474f66b3da3b8630d4d19cd08b04fbc5e519012b7b78e36cea43ca1efc61"
    return candidate


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm', required=True, type=Path)
    p.add_argument('--candidate', type=Path)
    a = p.parse_args()
    image = build(a.vasm.resolve())
    assert image == build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name == 'AMOSPro_AGA_alpha37DPF2AR4.Lib'
        assert not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_DPF2A_R4_BUILD_PASS', len(image), sha256(image).hexdigest())
