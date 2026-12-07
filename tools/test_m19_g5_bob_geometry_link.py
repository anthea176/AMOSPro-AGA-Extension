#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One source-built RAM candidate: G5 Bob geometry and P11 regressions.

Actual MC68020/AP20 instructions; AMOS Main, AmigaOS and Blitter modeled.
No AMOS Runtime B, real Compiler C, hardware D, or full Gate A claim.
"""
from __future__ import annotations

import argparse
import gc
from hashlib import sha256
from pathlib import Path

from build_m19_g5_bob_geometry_link import build, P11_SHA
from build_m19_g4_sprite_public_link import ACTIVE_SHA
import test_m19_g4_sprite_public_cpu as helpers
from test_m19_g4_pointer_guard_cpu import run as pointer_run
from test_m19_g4_sprite_public_api_cpu import model_info, transactions
from test_m19_g4_bob_resolve_cpu import run as resolver_run
from test_m19_g4_sprite_bob_active_cpu import run as active_run
from test_m19_g4_sprite_commands_cpu import run as commands_run
from test_m19_g4_sprite_lifecycle_cpu import run as lifecycle_run
from test_m19_g4_sprite_bob_cpu import run as mixed_run
from test_m19_g5_bob_geometry_cpu import run as geometry_run
from test_m19_g5_bob_geometry_limits_cpu import run as limits_run

EXPECTED_SHA = '8f10883af53ecc9cf75df9dd78610c027f298ac180a7320e585a1794b93cf3b3'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', required=True, type=Path)
    parser.add_argument('--reference-alpha14', required=True, type=Path)
    args = parser.parse_args()
    assert sha256(args.reference_alpha14.read_bytes()).hexdigest() == ACTIVE_SHA
    image, report = build(args.vasm, args.reference_alpha14, return_image=True)
    assert report['sha256'] == EXPECTED_SHA
    assert report['previous_p11_sha256'] == P11_SHA
    geometry = report['bob_geometry_source']
    assert geometry['comparisons'] == 36 and geometry['changed_bytes'] == 117
    assert len(geometry['edits']) == 37
    print('G5_BOB_SOURCE_CHAIN_PASS', report['sha256'], report['bytes'],
          'P11', report['p11_source'], P11_SHA, 'Bob', report['bob_group'],
          'components', len(geometry['source_components']),
          'CMP', geometry['comparisons'], 'changed bytes', geometry['changed_bytes'],
          'entries', report['entries'], 'names', report['names'],
          'signatures', report['signatures'], 'Bob free', report['bob_free'],
          'PC16', report['internal_pc16'], report['reserve_internal_pc16'], flush=True)
    for edit in geometry['edits']:
        print('G5_SOURCE_EDIT', edit, flush=True)
    cpu = helpers.CPU(image, report)
    counts = dict(helpers=sum(fn(cpu) for fn in (
        helpers.test_display, helpers.test_hidden_y, helpers.test_normalize,
        helpers.test_intersect, helpers.test_descriptor)))
    del cpu
    counts['pointer'] = pointer_run(image, report)
    info = model_info(image, report, args.vasm, args.reference_alpha14)
    counts['limits'] = limits_run(image, info, geometry)
    counts['geometry_cycles'] = geometry_run(image, info)
    gc.collect()
    counts['resolver'] = resolver_run(image, info)
    counts['active'] = active_run(image, info)
    counts['transactions'] = transactions(image, info)
    counts['commands'] = commands_run(image, info)
    counts['lifecycle'] = lifecycle_run(image, info)
    counts['mixed'] = mixed_run(image, info)
    assert {key: counts[key] for key in (
        'helpers', 'pointer', 'resolver', 'active', 'transactions',
        'commands', 'lifecycle', 'mixed')} == dict(
        helpers=322, pointer=68, resolver=380, active=2, transactions=25,
        commands=6, lifecycle=18, mixed=2)
    assert counts['limits'] == 142 and counts['geometry_cycles'] == 2
    print('G5_BOB_GEOMETRY_CPU_PASS', counts, report['sha256'],
          'AMOS/OS/BLITTER MODELED; AMOS B/C/D NOT RUN; RAM ONLY', flush=True)


if __name__ == '__main__':
    main()
