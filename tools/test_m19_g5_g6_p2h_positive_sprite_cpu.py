#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2h: 64 true G5 P2e Bobs + G6 RGB24 and a POSITIVE native Sprite.

An in-memory exact AP20 candidate is linked into the existing, source-
authenticated G6 alpha.25 OS/AGSP CPU fixture. The only inter-fixture
transfer is the SHA-verified P2e BOBS unit, Sprite unit and 19 public
RBSR stubs; NEVER a full/installable Lib. Intuition, Exec, Gfx and DMA
are modeled, not actual WinUAE Runtime B / Compiler C / hardware D.
"""
from __future__ import annotations

import argparse
import json
from hashlib import sha256
from struct import unpack_from
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens
from build_m19_s2k_mixed_in_memory import CALLBACKS
from m19_g5_agbo_registry_full_source import BOB_GROUP, P2D_BASE, P2D_CONTEXT_DELTA
from test_m19_g4_sprite_bob_active_cpu import BobView, painted
import test_m19_g4_sprite_bob_active_cpu as active_bobs
from test_m19_g6_rgb4_relative_cpu import PIN
import test_m19_g6_rgb4_shared_cpu as shared

from alpha25 import build as build_alpha25
from test_alpha23 import RGB

A25_SHA = '20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12'
P2E_SHA = '0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe'
G6_SPRITE = 202
COUNT = 64


def candidate(base: bytes, receipt: dict, bobs: bytes, sprite: bytes) -> bytes:
    assert sha256(base).hexdigest() == A25_SHA
    assert receipt['candidate_sha256'] == P2E_SHA
    assert sha256(bobs).hexdigest() == receipt['bobs_unit_sha256']
    assert len(bobs) == receipt['bobs_unit_size'] == 65310
    assert sha256(sprite).hexdigest() == receipt['g6_sprite_sha256']
    assert len(sprite) == receipt['g6_sprite_size']
    assert receipt['g6_sprite_group'] == G6_SPRITE
    tok, units, title = unpack_ap20(base)
    assert len(units) == 260 and len(units[BOB_GROUP]) == 63342
    changed = receipt['relinked_public_bobs_stubs']
    assert len(changed) == 19
    updated = list(units)
    for name, encoded in changed.items():
        i = int(name)
        before, after = units[i], bytes.fromhex(encoded)
        assert before[:2] == after[:2] == RBSR
        assert before[2:4] == after[2:4] == b'\x00\xf8'
        assert before != after and len(before) == len(after)
        updated[i] = after
    assert units[G6_SPRITE][:-8] == sprite[:-8]
    updated[G6_SPRITE] = sprite
    updated[BOB_GROUP] = bobs
    assert sum(a != b for a,b in zip(units, updated)) == 21
    p2e = repack_ap20(base, tok, updated, title)
    assert sha256(p2e).hexdigest() == P2E_SHA
    return p2e


def positive_entry_receipt(image: bytes, info: dict, receipt: dict) -> None:
    """Replace ONLY the obsolete alpha.14 Bob-offset receipt in this fixture.

    G6 alpha.25's source/CORE receipt is already independently validated by
    build_alpha25; P2e's native 55,858 bytes, labels and public Close offset
    are separately source/SHA-authenticated before execution.
    """
    assert sha256(image).hexdigest() == P2E_SHA
    _tok, parts, _title = unpack_ap20(image)
    rows = list(walk_tokens(_tok))
    close, = [r for r in rows if r['name'] == 'aga screen close'
              and r['signature'] == 'I']
    stub = parts[close['instruction']]
    assert stub[:2] == RBSR and stub[6:] == b'\x4e\x75'
    group, offset = unpack_from('>HH', stub, 2)
    assert group == info['bob_group'] == BOB_GROUP
    assert parts[group].startswith(DISPATCH_V2)
    labels = receipt['source_labels']
    native = parts[group][P2D_BASE:P2D_BASE+55858]
    assert len(native) == 55858
    assert sha256(native).hexdigest() == receipt['native_sha256']
    first = labels['b8_b7_close_trampoline_entry']
    end = labels['b8_b7_end_trampoline_entry']
    assert 0 < first < end < len(native)
    assert len(DISPATCH_V2) + offset == P2D_BASE + first
    assert native[first:end] == parts[group][P2D_BASE+first:P2D_BASE+end]
    assert info['bob_context_delta'] == P2D_CONTEXT_DELTA
    assert info['bob_callbacks'] == {
        key: P2D_BASE + labels[name] for key,name in CALLBACKS.items()
    }
    print('G5_P2H_SOURCE_EXACT_P2E_PUBLIC_CLOSE_RECEIPT_PASS',
          {'close_index':close['instruction'],
           'native_sha256':receipt['native_sha256'],
           'offset':offset,'group':group},flush=True)


def positive(p2e: bytes, info: dict, placement: str,
             receipt: dict, geometry: tuple[int, int]) -> int:
    with patch.object(shared, 'PIN', PIN), patch.object(
            active_bobs, 'entry_receipt',
            lambda image,metadata: positive_entry_receipt(
                image,metadata,receipt)):
        m = RGB(p2e, info, placement, geometry=geometry)
        assert (m.screen_w, m.screen_h) == geometry
        # Exercise the physical-line-255 crossing, including line 256
        # in the taller supported screen, while 64 Bobs share G6 Copper.
        m.bands = list(m.bands) + [(230, 0, 0x9835d2)]
        if geometry[1] > 256:
            m.bands.append((256, 0, 0x16cade))
        assert m.bynum(29) and m.bank(29)
        assert m.bynum(30) == 0
        sprite_bank = m.bank(29)
        assert m.bob_token('aga bob bank', 30) == 1
        assert m.bob_token('get aga bob', 17, (20, 9, 4, 1)) == 1
        assert m.bob_token('make aga bob mask', 0, (1,)) == 1
        image = m.bank_image(30)
        assert (image.width, image.height, image.depth) == (17, 9, 8)
        assert image.mask is not None
        before = m.page(0), m.page(1)
        views = []
        for n in range(1, COUNT+1):
            x = 9 + (n*17)%260
            y = 12 + (n*11)%225
            assert m.set_bob(n, x, y, image=1) == 1, (
                'G5 P2e Bob registration', placement, n)
            views.append(BobView(image, x, y))
        assert m.callbacks()[0] and m.bob_base <= m.callbacks()[0] < m.bob_end
        # A 65th persistent Bob must be refused without corrupting the 64.
        assert m.set_bob(COUNT + 1, 150, 128, image=1) == 0
        bob_bank = m.bank(30)
        assert bob_bank
        assert (m.page(0),m.page(1)) == before

        m.prepare_rgb()
        assert m.copper_call('on') == ['make','rethink']
        m.mirror_verified()
        m.check_merge()
        g6_pin = m.read(PIN, 44)
        assert m.sprite(n=17, image=1, x=96, y=80) == 1, (
            'G6 Sprite positive publish',placement,m.ext_events[-10:])
        m.published(2, 1, 96, 80)
        assert m.read(PIN, 44) == g6_pin
        # Copper must remain owned while the Sprite is published.
        m.copper_call('off', want=0)
        m.mirror_verified()
        assert m.read(PIN, 44) == g6_pin
        assert m.bob_token('aga bob update') == 1
        assert m.page(1) == painted(before[1], views, m.stride, m.screen)
        assert m.page(0) == before[0]
        assert m.read(PIN, 44) == g6_pin
        assert m.bob_token('aga swap') == 1
        m.mirror_verified()
        # Paint and present the second physical page as well: exact
        # backgrounds, mirrored Copper and persistent Sprite publication.
        assert m.bob_token('aga bob update') == 1
        assert m.page(0) == painted(before[0], views, m.stride, m.screen)
        assert m.page(1) == painted(before[1], views, m.stride, m.screen)
        assert m.bob_token('aga swap') == 1
        m.mirror_verified()
        m.check_merge()
        assert m.sprite(n=17, image=1, x=104, y=84) == 1
        m.published(2, 1, 104, 84)
        assert m.read(PIN, 44) == g6_pin
        assert m.off(17) == 1
        m.copper_call('off')
        m.detached()
        m.cleared()
        m.bob_token('aga screen close')
        assert not m.get(PIN) and not m.bob_allocations and not m.copper_blocks
        assert not m.get(m.cell)
        assert m.bank(29) == sprite_bank and m.bank(30) == bob_bank
        m.empty_wide()
    print('G5_P2H_G6_RGB24_SPRITE_POSITIVE_64_BOBS_MC68020_CPU_PASS',
          placement, {'bob_slots':COUNT,'native_sprite_positive':2,
                      'geometry':geometry,'physical_pages_painted':2,
                      'rgb24_crosses_line_255':True,
                      'copper_off_with_sprite_refused':True,
                      'sprite_id':17,'image_id':1,
                      'rgb24':True,'native_bob_update':True,
                      'native_swap':True,'native_close':True,
                      'candidate_sha256':P2E_SHA,
                      'AMOS_OS_DMA':'MOCKED','real_Gates_B_C_D':'NOT RUN'},
          flush=True)
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('vasm','alpha14','alpha20','alpha22','alpha23','alpha24',
                 'receipt','bobs_unit','sprite_unit'):
        parser.add_argument('--'+name.replace('_','-'),
                            type=Path,required=True)
    args = parser.parse_args()
    receipt = json.loads(args.receipt.read_text(encoding='ascii'))
    with TemporaryDirectory(prefix='g5_p2h_') as folder:
        base, info, _ = build_alpha25(
            args.vasm.resolve(), args.alpha14.resolve(),
            args.alpha20.read_bytes(), args.alpha22.read_bytes(),
            args.alpha23.read_bytes(), args.alpha24.read_bytes(),
            Path(folder))
    bobs, sprite = args.bobs_unit.read_bytes(), args.sprite_unit.read_bytes()
    p2e = candidate(base, receipt, bobs, sprite)
    # P2e moves all MC68020 BOBS callbacks and the embedded Sprite/Bob
    # bridge by +1968 bytes, while the independent CORE/AGSP metadata
    # remains unchanged. Never reuse stale alpha.25 callback addresses.
    info = dict(info)
    source_labels = receipt['source_labels']
    assert info['bob_context_delta'] == P2D_CONTEXT_DELTA == 61192
    assert info['bob_prefix'] == P2D_BASE == 7038
    info['bob_callbacks'] = {
        key: P2D_BASE + source_labels[label]
        for key,label in CALLBACKS.items()
    }
    assert len(info['bob_callbacks']) == 5
    info['bob_at'] = unpack_from('>H',sprite,len(sprite)-4)[0]
    assert info['bob_at'] + 34 == 62976
    info['bob_tail_start'] = 62976
    info['bob_unit_bytes'] = len(bobs)
    print('G5_P2H_P2E_SOURCE_EXACT_AP20_IN_RAM_PASS',
          {'sha256':sha256(p2e).hexdigest(),'units':260,
           'no_installable_lib':True},flush=True)
    layouts = ('runtime', 'direct')
    geometries = ((320, 256), (352, 288))
    passed = sum(positive(p2e, info, placement, receipt, geometry)
                 for geometry in geometries for placement in layouts)
    assert passed == len(layouts) * len(geometries) == 4
    print('G5_P2H_G6_SPRITE_POSITIVE_GATE_A_PASS',
          {'scenarios':passed,'placements':len(layouts),
           'geometries':geometries,'bob_slots':COUNT,
           'Gates_B_C_D':'NOT RUN'},flush=True)


if __name__ == '__main__':
    main()
