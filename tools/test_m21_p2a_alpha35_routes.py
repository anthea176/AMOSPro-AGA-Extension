#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Audit exact alpha.35 drawing entry points and replay single-PF G1.

No new DPF native code, no AMOS runtime/Compiler or real DMA.
"""
import argparse
from pathlib import Path
from audit_ap20 import walk_tokens
from compiler_relocation import unpack_ap20
from build_quad_compiler_alpha35 import build, verify_pair35
from build_primitives_in_memory import ROOT, active
from test_m19_g015_alpha26_g12_cpu import route, primitive_tests

ROUTES = {
    'aga screen open': (12, 146, 62656),
    'aga screen close': (229, 250, 30984),
    'aga double buffer': (18, 146, 2654),
    'aga swap': (228, 250, 48532),
    'aga blit copy': (31, 146, 8570),
    'aga blit fill': (33, 146, 9022),
    'aga blit clear': (35, 146, 9570),
    'aga blit line': (266, 269, 0),
    'aga blit quad': (268, 269, 4),
    'aga text': (63, 146, 12878),
    'aga plot': (91, 146, 22244),
    'aga draw': (93, 146, 22692),
    'aga box': (95, 146, 23640),
    'aga bank image draw': (105, 145, 5128),
    'aga palette set': (67, 146, 14850),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', required=True, type=Path)
    args = parser.parse_args()
    raw = build(args.vasm.resolve())
    assert raw == (ROOT / 'dist/AMOSPro_AGA.Lib').read_bytes()
    verify_pair35(raw, active())
    tok, parts, _ = unpack_ap20(raw)
    assert parts[-2:] == [b'', b'']
    rows = {r['name']: r for r in walk_tokens(tok) if r['signature']}
    assert all(route(parts, rows, name) == expected
               for name, expected in ROUTES.items())
    print('M21 P2a alpha35 exact route manifest PASS', len(ROUTES), flush=True)
    primitive_tests(raw, parts, rows, expected_group=146)
    print('M21 P2a baseline G1 PASS; single-PF only', flush=True)


if __name__ == '__main__':
    main()
