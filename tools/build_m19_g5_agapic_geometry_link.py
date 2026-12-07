#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P2 AGAPIC + Batch + palette consumers, one source-built RAM candidate."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from build_m19_g5_bob_geometry_link import build as build_g5p1
from m19_g2384_core_lifecycle_relocate import ROOT_AT, SIGNATURE, SITES, TAIL
from m19_g5_agapic_geometry_source import apply_agapic

PARENT_SHA = '8f10883af53ecc9cf75df9dd78610c027f298ac180a7320e585a1794b93cf3b3'
PARENT_BYTES = 194956


def link(parent, parent_report):
    assert len(parent) == PARENT_BYTES and sha256(parent).hexdigest() == PARENT_SHA
    assert parent_report['sha256'] == PARENT_SHA
    tokens, groups, title = unpack_ap20(parent)
    assert len(groups) == 257
    updated, geometry = apply_agapic(tokens, groups)
    assert pc16_displacements(updated) == pc16_displacements(groups)
    # Both internal CORE->LIFE RBSR records stay exact at their source sites.
    core_links = parent_report['embedded_core_lifecycle_relocation']
    core, life = core_links['core_group'], core_links['life_group']
    assert (core, life) == (145, 146)
    assert tuple(core_links['life_offsets']) == (0, 4)
    assert updated[life] == groups[life] and len(updated[life]) == 2194
    assert updated[core][ROOT_AT:TAIL] == groups[core][ROOT_AT:TAIL] == SIGNATURE
    displacements = []
    for site, entry in zip(SITES, (0, 4)):
        expected = RBSR + pack('>HH', life, entry) + b'\x4e\x75'
        assert updated[core][site:site + 8] == groups[core][site:site + 8] == expected
        displacement = sum(map(len, updated[core:life])) - site - 2
        assert 0 < displacement < 32766 and displacement % 2 == 0
        displacements.append(displacement)
    assert displacements == core_links['core_life_pc16']
    image = repack_ap20(parent, tokens, updated, title)
    assert len(image) == len(parent)
    assert unpack_ap20(image) == (tokens, updated, title)
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows = [row for row in walk_tokens(tokens) if row['signature']]
    assert len(rows) == 119 and len({row['name'] for row in rows}) == 118
    result = dict(parent_report)
    result.update(sha256=sha256(image).hexdigest(), bytes=len(image),
                  g5p1_source='BYTE EXACT', previous_g5p1_sha256=PARENT_SHA,
                  agapic_geometry_source=geometry, names=118, signatures=119,
                  sprite_unchanged=True, core_life_unchanged=False,
                  core_life_links_unchanged=True,
                  qualification='G5-P2 source/MC68020 CPU, modeled AMOS/OS; RAM only')
    return image, result


def build(vasm, reference_alpha14=None, *, return_image=False):
    parent, parent_report = build_g5p1(vasm, reference_alpha14, return_image=True)
    image, report = link(parent, parent_report)
    return (image, report) if return_image else report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', required=True, type=Path)
    parser.add_argument('--reference-alpha14', required=True, type=Path)
    args = parser.parse_args()
    result = build(args.vasm, args.reference_alpha14)
    print('G5_AGAPIC_GEOMETRY_LINK_PASS', result, flush=True)
