#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4: execute public Sprite/Bob Col through the repaired native AP20 link.

Sprite publication, the public mixed entry, Bob bridge/resolver and the
collision kernel are candidate MC68020 instructions. The six existing Bob
service callbacks remain explicit fixture models, with ownership assertions;
this is not coexistence with Bobs actually painted on an Amiga screen.
Exercise the G4 variable-geometry Bob resolver on legacy and extended
screens. Actual Bob creation/rendering is a separate coexistence fixture.
Run on the already-built image; no VASM, Lib or manual artifact write.
"""
from __future__ import annotations

import gc
from struct import pack, unpack_from

from unicorn import UC_HOOK_CODE

from audit_ap20 import walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, unpack_ap20
from m19_s2k_collision import Image
from test_m19_g4_sprite_commands_cpu import Commands, EMPTY, intersection


def authenticate(image, info):
    tokens, parts, _ = unpack_ap20(image)
    rows = list(walk_tokens(tokens))
    mixed, = [r for r in rows if r['name'] == 'aga sprite bob col']
    assert mixed['signature'] == '00,0,0'
    assert mixed['function'] == info['sprite_mixed_entry']
    stub = parts[mixed['function']]
    assert stub[:2] == RBSR and unpack_from('>HH', stub, 2) == (
        info['sprite_group'], info['sprite_mixed_at'])
    destinations = []
    for name in ('get aga bob', 'aga screen close'):
        row, = [r for r in rows if r['name'] == name]
        public = parts[row['instruction']]
        assert public[:2] == RBSR
        destinations.append(unpack_from('>H', public, 2)[0])
    bob = info['bob_group']
    assert destinations == [bob, bob], ('mixed tail/public Bob mismatch', destinations, bob)
    assert parts[bob].startswith(DISPATCH_V2), ('mixed callee is not native V2', bob)
    site, offset = info['mixed_site'], info['bob_at']
    assert parts[info['sprite_group']][site:] == (
        RBSR + pack('>HH', bob, offset) + b'\x4e\x75')
    bridge = len(DISPATCH_V2) + offset
    assert bridge == info['bob_tail_start'] and bridge < len(parts[bob])
    return parts[bob], bridge


class MixedTransactions(Commands):
    """Count actual native entries without replacing or redirecting them."""

    def __init__(self, image, info, layout, width, receipt):
        placement = 'runtime' if layout == 'runtime' else 'direct'
        super().__init__(image, info, layout, width, 40, placement)
        bob, bridge = receipt
        assert self.read(self.bob_base, len(bob)) == bob
        self.bridge_visits = 0
        self.public_query_visits = 0
        self.uc.hook_add(UC_HOOK_CODE, self.observe_entry, user_data='bridge',
                         begin=self.bob_base + bridge, end=self.bob_base + bridge)
        self.uc.hook_add(UC_HOOK_CODE, self.observe_entry, user_data='public',
                         begin=self.mixed_pc, end=self.mixed_pc)

    def observe_entry(self, _uc, _address, _size, name):
        if name == 'bridge':
            self.bridge_visits += 1
        else:
            assert name == 'public'
            self.public_query_visits += 1

    def checked_query(self, a, b, mode, want, *, bridge, reads, callbacks=None):
        before = self.stable()
        old_bridge, old_public, old_callbacks = (
            self.bridge_visits, self.public_query_visits, self.bob_visits)
        # Inherited query invokes the true AP20 entry and checks public
        # register/stack ABI, Sprite borrow, Bob context and source bytes.
        actual = self.query(a, b, mode)
        assert actual == want, (self.case_label, a, b, mode, actual, want)
        assert self.public_query_visits == old_public + 1
        assert self.bridge_visits == old_bridge + bridge, (
            self.case_label, 'native bridge visits', old_bridge, self.bridge_visits)
        assert self.bob_reads == reads, (self.case_label, 'identity reads', self.bob_reads)
        if callbacks is not None:
            assert self.bob_visits == old_callbacks + callbacks
        assert self.stable() == before, 'mixed query changed state, allocation or OS pointer'


def bob_geometry(m):
    """Independent screen-space geometry for the explicitly modeled Bob."""
    im = m.bob_image
    hx, hy = m.bob_hot
    if m.bob_mode & 1:
        hx = im.w - 1 - hx
    if m.bob_mode & 2:
        hy = im.h - 1 - hy
    origin = m.bob_x - hx, m.bob_y - hy
    clip = (0, 0, m.screen_w, m.screen_h)
    for limit in (m.bob_global, m.bob_local):
        if limit != EMPTY:
            clip = intersection(clip, limit)
    rect = intersection((origin[0], origin[1],
                         origin[0] + im.w, origin[1] + im.h), clip)
    return origin, rect


def bob_opaque(m, origin, x, y):
    im = m.bob_image
    xx, yy = x - origin[0], y - origin[1]
    if m.bob_mode & 1:
        xx = im.w - 1 - xx
    if m.bob_mode & 2:
        yy = im.h - 1 - yy
    assert 0 <= xx < im.w and 0 <= yy < im.h
    if im.n == 0:
        return True
    assert im.n == 1
    return bool(im.data[yy * im.stride + xx // 8] & (128 >> (xx % 8)))


def compare(m, want=None):
    av = m.views[17]
    origin, rect = bob_geometry(m)
    overlap = intersection(av.rect, rect)
    expected = (int(overlap != EMPTY),
                int(any(av.opaque(x, y) and bob_opaque(m, origin, x, y)
                        for y in range(overlap[1], overlap[3])
                        for x in range(overlap[0], overlap[2]))))
    if want is not None:
        assert expected == want, ('independent mixed fixture', expected, want)
    for mode, value in enumerate(expected):
        m.checked_query(17, 17, mode, value, bridge=1, reads=2)
    return expected


def mask_image(points):
    # Odd Bob width exercises mask stride/padding independently of the
    # 16/32/64-pixel hardware Sprite width. Padding remains transparent.
    stride, height = 4, 9
    data = bytearray(stride * height)
    for x, y in points:
        assert 0 <= x < 17 and 0 <= y < height
        data[y * stride + x // 8] |= 128 >> (x % 8)
    return Image(17, height, 1, bytes(data))


def anchor_bob(m, origin):
    hx, hy = m.bob_hot
    if m.bob_mode & 1:
        hx = m.bob_image.w - 1 - hx
    if m.bob_mode & 2:
        hy = m.bob_image.h - 1 - hy
    m.bob_x, m.bob_y = origin[0] + hx, origin[1] + hy


def cycle(image, info, receipt, layout, width):
    m = MixedTransactions(image, info, layout, width, receipt)
    m.screen_geometry(320, 256, 256)
    m.case_label = ('G4 native mixed', layout, width, '320x256')
    pointer = m.os_pointer()
    m.checked_query(17, 17, 0, -1, bridge=0, reads=0)
    assert m.sprite(n=17, image=1, x=80, y=80) == 1
    av = m.check_sprite(17, 1, 80, 80)
    origin = av.rect[:2]
    m.bob_hot = (3, -2)
    m.bob_image = Image(17, 9, 0, b'')
    anchor_bob(m, origin)
    m.bob_setup()
    compare(m, (1, 1))

    # Keep the same overlapping Bob rectangle and vary its single mask
    # bit at independently identified opaque/transparent Sprite pixels.
    _, rect = bob_geometry(m)
    overlap = intersection(av.rect, rect)
    points = {}
    for y in range(overlap[1], overlap[3]):
        for x in range(overlap[0], overlap[2]):
            points.setdefault(av.opaque(x, y), (x, y))
    assert set(points) == {False, True}, ('mixed mask fixture', points)
    for opaque in (True, False):
        x, y = points[opaque]
        m.bob_image = mask_image(((x - origin[0], y - origin[1]),))
        m.bob_setup()
        compare(m, (1, int(opaque)))

    m.bob_image = mask_image(((0, 0), (16, 8), (5, 3)))
    m.bob_mode = 3
    anchor_bob(m, origin)
    m.bob_setup()
    compare(m)
    assert m.flip(17, 3) == 1
    m.check_sprite(17, 1, 80, 80, 3)
    compare(m)
    anchor_bob(m, (250, 200))
    m.bob_setup()
    compare(m, (0, 0))

    for args in ((0, 17, 0), (17, 0, 1), (17, 65, 0),
                 (17, 17, 2), (17, 17, -1), (18, 17, 0)):
        m.checked_query(*args, -1, bridge=0, reads=0)
    m.checked_query(17, 18, 0, -1, bridge=1, reads=1)
    m.bob_active = False
    m.checked_query(17, 17, 0, -1, bridge=1, reads=1)
    m.bob_active = True
    m.bob_drift = True
    m.checked_query(17, 17, 1, -1, bridge=1, reads=2)
    m.bob_drift = False
    assert m.off(17) == 1
    m.empty_wide()
    m.checked_query(17, 17, 0, -1, bridge=0, reads=0)
    assert m.os_pointer() == pointer

    # Each fresh registry pins the new geometry. Both public queries
    # must reach the real resolver and its dynamic validator beyond the
    # old X=320/Y=256 boundary, with two checked Bob identity reads.
    for w, h, colors in ((352, 288, 16), (640, 480, 256)):
        m.screen_geometry(w, h, colors)
        m.case_label = ('G4 native mixed variable geometry', layout, width, w, h)
        x, y = w-22, h-18
        assert m.sprite(n=17, image=1, x=x, y=y) == 1
        av = m.check_sprite(17, 1, x, y)
        # A wide Sprite has a centered hotspot and may start below320.
        # Place the Bob so the entire queried overlap is beyond both
        # former screen bounds, independently of that Sprite origin.
        origin = max(321, av.rect[0]), max(257, av.rect[1])
        assert origin[0] < av.rect[2] and origin[1] < av.rect[3]
        m.bob_mode = 0
        m.bob_image = Image(17, 9, 0, b'')
        anchor_bob(m, origin)
        m.bob_setup()
        compare(m, (1, 1))
        assert m.off(17) == 1
        m.empty_wide()
        assert m.os_pointer() == pointer
    print('G4_SPRITE_BOB_NATIVE_LINK_CYCLE_MC68020_PASS', layout, width,
          'public queries', m.public_query_visits,
          'native bridge visits', m.bridge_visits,
          '320x256 rectangle/pixel/absence/invalid/identity-drift',
          '352x288/16 and 640x480/256 rectangle/pixel PASS', flush=True)
    del m
    gc.collect()
    return 1


def run(image, info):
    receipt = authenticate(image, info)
    MixedTransactions.SOURCE_SYMBOLS = info['source_symbols']
    count = sum(cycle(image, info, receipt, layout, width)
                for layout, width in (('runtime', 16), ('compiled', 64)))
    assert count == 2
    print('G4_SPRITE_BOB_NATIVE_LINK_MC68020_PASS', count,
          'native public bridge/resolver; Bob services modeled',
          'variable geometry; AMOS B/C/D NOT RUN', flush=True)
    return count
