#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Build the opt-in G5 Bob geometry candidate in memory from qualified P11.

No installed Lib, LAST_GOOD, manual test, historical builder or API change.
Only the exact Bob248 source differences declared by the G5 emitter apply.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import repack_ap20, unpack_ap20
from build_m19_g4_sprite_public_link import build as build_p11
from m19_g5_bob_geometry_source import apply_geometry

P11_SHA = '024bf4e91dc7c1d0af5690ef260f60a45a2b11067793aeb7a4d5d052dfe34ff2'
P11_BYTES = 194956
BOB_GROUP = 248


def link(parent, parent_report):
    assert len(parent) == P11_BYTES and sha256(parent).hexdigest() == P11_SHA
    assert parent_report['sha256'] == P11_SHA
    assert parent_report['bob_group'] == BOB_GROUP
    tokens, groups, title = unpack_ap20(parent)
    assert len(groups) == 257 and len(groups[BOB_GROUP]) == 63342
    updated = list(groups)
    updated[BOB_GROUP], geometry = apply_geometry(groups[BOB_GROUP])
    assert all(a == b for i, (a, b) in enumerate(zip(groups, updated))
               if i != BOB_GROUP)
    assert [len(g) for g in groups] == [len(g) for g in updated]
    assert pc16_displacements(updated) == pc16_displacements(groups)
    image = repack_ap20(parent, tokens, updated, title)
    assert len(image) == len(parent)
    assert unpack_ap20(image) == (tokens, updated, title)
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows = [row for row in walk_tokens(tokens) if row['signature']]
    assert len(rows) == 119 and len({r['name'] for r in rows}) == 118
    callbacks = parent_report['bob_dynamic_source']['bob_callbacks']
    assert all(offset == geometry['symbols'][{
        'IMAGE': 'explicit_image_resolve_entry',
        'LOOKUP': 'explicit_bank_lookup_entry',
    }[name]] for name, offset in callbacks.items() if name in ('IMAGE', 'LOOKUP'))
    report = dict(parent_report)
    report.update(sha256=sha256(image).hexdigest(), bytes=len(image),
                  p11_source='BYTE EXACT', previous_p11_sha256=P11_SHA,
                  bob_geometry_source=geometry, names=118, signatures=119,
                  sprite_unchanged=True, core_life_unchanged=True,
                  qualification='G5 Bob geometry CPU/OS model only')
    return image, report


def build(vasm, reference_alpha14=None, *, return_image=False):
    parent, parent_report = build_p11(vasm, reference_alpha14, return_image=True)
    image, report = link(parent, parent_report)
    return (image, report) if return_image else report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', required=True, type=Path)
    parser.add_argument('--reference-alpha14', type=Path)
    args = parser.parse_args()
    result = build(args.vasm, args.reference_alpha14)
    print('G5_BOB_GEOMETRY_LINK_PASS', result, flush=True)
