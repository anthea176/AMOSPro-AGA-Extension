#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One source-built RAM candidate: AGAPIC, Batch, palettes and G5-P1 regressions.

Actual AP20/MC68020 instructions with modeled AMOS/OS/Blitter services.
No AMOS Runtime B, real Compiler C, hardware D or full Gate A claim.
"""
from __future__ import annotations

import argparse
import gc
from hashlib import sha256
from pathlib import Path

from build_m19_g4_sprite_public_link import ACTIVE_SHA
from build_m19_g5_bob_geometry_link import build as build_parent
from build_m19_g5_agapic_geometry_link import link, PARENT_SHA
from compiler_relocation import unpack_ap20
import test_m19_g5_bob_geometry_link as previous
from test_m19_g5_agapic_public_cpu import run as public_run
from test_m19_g5_agapic_batch_cpu import run as batch_run
from test_m19_g5_agapic_palette_cpu import run as palette_run

EXPECTED_SHA = 'd17fd3ef5ec4b6a28ff6c4119b528436f7b69285b3d923cf21162edffe01851d'


def regressions(image, report, vasm, reference_alpha14, *, parent, parent_report):
    # Historical model_info deliberately requires CORE byte-exact to G2384.
    # Derive only its fixture metadata from the authenticated P1 already built
    # in RAM. Every emulator below receives the actual P2 candidate bytes.
    assert sha256(parent).hexdigest() == parent_report['sha256'] == PARENT_SHA
    assert sha256(image).hexdigest() == report['sha256'] == EXPECTED_SHA
    old_tokens, old_groups, old_title = unpack_ap20(parent)
    tokens, groups, title = unpack_ap20(image)
    assert (tokens, title) == (old_tokens, old_title)
    assert [len(g) for g in groups] == [len(g) for g in old_groups]
    assert report['public_offsets'] == parent_report['public_offsets']
    assert report['source_symbols'] == parent_report['source_symbols']
    assert report['bob_dynamic_source'] == parent_report['bob_dynamic_source']
    assert report['embedded_core_lifecycle_relocation'] == parent_report['embedded_core_lifecycle_relocation']
    bob = report['bob_group']
    assert bob == parent_report['bob_group'] == 248
    assert groups[bob][34 + 5186:] == old_groups[bob][34 + 5186:]
    assert groups[report['sprite_group']] == old_groups[parent_report['sprite_group']]
    geometry = dict(report['bob_geometry_source'])
    assert geometry == parent_report['bob_geometry_source']
    assert sha256(old_groups[bob]).hexdigest() == geometry['bob_sha256']
    previous_bob_sha = geometry['bob_sha256']
    geometry['bob_sha256'] = sha256(groups[bob]).hexdigest()
    info = previous.model_info(parent, parent_report, vasm, reference_alpha14)
    print('G5_AGAPIC_REGRESSION_FIXTURE_PASS', 'metadata parent', PARENT_SHA,
          'executed candidate', EXPECTED_SHA, 'Bob SHA', previous_bob_sha,
          '->', geometry['bob_sha256'], 'Bob services unchanged after 5220', flush=True)
    cpu = previous.helpers.CPU(image, report)
    counts = dict(helpers=sum(fn(cpu) for fn in (
        previous.helpers.test_display, previous.helpers.test_hidden_y,
        previous.helpers.test_normalize, previous.helpers.test_intersect,
        previous.helpers.test_descriptor)))
    del cpu
    counts['pointer'] = previous.pointer_run(image, report)
    counts['limits'] = previous.limits_run(image, info, geometry)
    counts['geometry_cycles'] = previous.geometry_run(image, info)
    gc.collect()
    counts['resolver'] = previous.resolver_run(image, info)
    counts['active'] = previous.active_run(image, info)
    counts['transactions'] = previous.transactions(image, info)
    counts['commands'] = previous.commands_run(image, info)
    counts['lifecycle'] = previous.lifecycle_run(image, info)
    counts['mixed'] = previous.mixed_run(image, info)
    assert counts == dict(helpers=322, pointer=68, limits=142, geometry_cycles=2,
                         resolver=380, active=2, transactions=25, commands=6,
                         lifecycle=18, mixed=2), counts
    print('G5_AGAPIC_PREVIOUS_REGRESSIONS_PASS', counts, flush=True)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', required=True, type=Path)
    parser.add_argument('--reference-alpha14', required=True, type=Path)
    args = parser.parse_args()
    assert sha256(args.reference_alpha14.read_bytes()).hexdigest() == ACTIVE_SHA
    # Keep the one source-built predecessor in RAM for the metadata proof.
    parent, parent_report = build_parent(args.vasm, args.reference_alpha14, return_image=True)
    image, report = link(parent, parent_report)
    assert report['sha256'] == sha256(image).hexdigest() == EXPECTED_SHA
    assert report['previous_g5p1_sha256'] == PARENT_SHA
    assert report['bytes'] == len(image) == 194956
    geometry = report['agapic_geometry_source']
    assert geometry['comparisons'] == 28 and geometry['changed_bytes'] == 56
    assert geometry['changed_groups'] == [145, 248, 249]
    assert (report['entries'], report['names'], report['signatures']) == (257, 118, 119)
    assert report['core_life_links_unchanged'] and report['sprite_unchanged']
    print('G5_AGAPIC_SOURCE_CHAIN_PASS', report['sha256'], report['bytes'],
          'G5-P1', report['g5p1_source'], PARENT_SHA,
          'components', len(geometry['source_components']),
          'CMP', geometry['comparisons'], 'changed bytes', geometry['changed_bytes'],
          'entries', report['entries'], 'names', report['names'],
          'signatures', report['signatures'], 'CORE/LIFE',
          report['embedded_core_lifecycle_relocation'], flush=True)
    for edit in geometry['edits']:
        print('G5_AGAPIC_SOURCE_EDIT', edit, flush=True)
    counts = dict(public=public_run(image, report))
    gc.collect()
    counts['batch'] = batch_run(image, report)
    gc.collect()
    counts['palette'] = palette_run(image, report)
    assert counts == dict(public=656, batch=122, palette=68), counts
    gc.collect()
    previous_counts = regressions(image, report, args.vasm, args.reference_alpha14,
                                 parent=parent, parent_report=parent_report)
    print('G5_AGAPIC_GEOMETRY_CPU_PASS', counts, 'previous', previous_counts,
          report['sha256'],
          'AMOS/OS/BLITTER MODELED; AMOS B/C/D NOT RUN; RAM ONLY', flush=True)


if __name__ == '__main__':
    main()
