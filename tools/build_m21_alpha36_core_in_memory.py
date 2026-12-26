#!/usr/bin/env python3
"""Alpha.36 private core link preflight; never outputs an installable Lib."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory
from audit_ap20 import inspect, parse, token_role_issues
from ap20_v2_island_dispatch import DISPATCH_V2, pc16_displacements, MAX_UNIT_BYTES
from compiler_relocation import RBSR, unpack_ap20, repack_ap20
from build_quad_compiler_alpha35 import build as build35, verify_pair35
from build_primitives_in_memory import ROOT, active

SRC = ROOT / 'src/native/m21/M21_ALPHA36_CORE_MC68020.s'

def assemble(vasm):
    with TemporaryDirectory() as tmp:
        result = []
        for i in range(2):
            out = Path(tmp) / str(i)
            run([str(vasm), '-Fbin', '-m68020', '-no-opt', '-quiet',
                 '-I'+str(SRC.parent), '-o', str(out), str(SRC)], check=True)
            result.append(out.read_bytes())
        assert result[0] == result[1]
        assert all(result[0][i:i+2] == b'\x60\x00' for i in range(0,20,4))
        return result[0]

def build(vasm):
    parent = build35(vasm)
    verify_pair35(parent, active())
    assert (ROOT/'dist/AMOSPro_AGA.Lib').read_bytes() == parent
    tokens, parts, title = unpack_ap20(parent)
    assert parts[-2:] == [b'', b'']
    native = assemble(vasm)
    group = len(parts)-2 + 5
    new = parts[:-2] + [RBSR + pack('>HH', group, offset) + b'\x4e\x75'
                        for offset in range(0,20,4)]
    new += [DISPATCH_V2 + native, b'', b'']
    assert len(new[group]) <= MAX_UNIT_BYTES
    # Deliberately retain alpha.35 title and tokens: NOT a release candidate.
    image = repack_ap20(parent, tokens, new, title)
    assert unpack_ap20(image) == (tokens, new, title)
    assert new[:len(parts)-2] == parts[:-2]
    assert new[-2:] == [b'', b'']
    oldlinks, links = pc16_displacements(parts), pc16_displacements(new)
    assert all(links[k] == v for k,v in oldlinks.items())
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert repack_ap20(image, tokens, parts, title) == parent
    return image

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm', required=True, type=Path)
    args = p.parse_args()
    image = build(args.vasm.resolve())
    assert build(args.vasm.resolve()) == image
    print('M21_ALPHA36_PRIVATE_CORE_LINK_PASS', len(image), sha256(image).hexdigest())
