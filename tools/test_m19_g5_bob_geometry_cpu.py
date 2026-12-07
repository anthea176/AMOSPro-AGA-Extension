#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5: large AGBO images through the linked public Bob commands.

The candidate executes every Bob, mask, staging, Flip, collision and B8
instruction. Only the inherited AMOS/AmigaOS/Blitter boundary is modeled.
The local AGBO reader accepts the new numeric geometry without changing
the historical format parser. No Runtime B, real Compiler C or DMA claim.
"""
from __future__ import annotations

import gc
from dataclasses import dataclass
from struct import pack, pack_into, unpack_from

from audit_ap20 import walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, unpack_ap20
from test_m19_g4_sprite_bob_active_cpu import (
    ActiveBobs, BobView, painted, BOB_BANK, CANARY,
    DB, SB0, SB1, SAFE, DISP, STUBS, EXEC, STATE,
)
from test_m19_g4_sprite_commands_cpu import intersection, EMPTY


MAX_BANK_BYTES = 16 * 1024 * 1024
MAX_PIXELS = 4 * 1024 * 1024
EXTRA_COMMANDS = {
    'aga bob col': '00,0,0',
    'aga ins bob': '00,0,0,0,0',
}


@dataclass(frozen=True)
class Image:
    image_id: int
    width: int
    height: int
    depth: int
    stride: int
    planes: bytes
    mask: bytes | None
    hotspot_x: int
    hotspot_y: int


def read_agbo(raw):
    """Independent AGBO v1 oracle; no historical parser or native helper."""
    assert isinstance(raw, bytes) and 32 <= len(raw) <= MAX_BANK_BYTES
    magic, version, flags, count, entry_bytes, directory, data_start, total, generation, reserved = (
        unpack_from('>4s4H5I', raw))
    assert (magic, version, flags, entry_bytes, directory, total, reserved) == (
        b'AGBO', 1, 0, 40, 32, len(raw), 0)
    assert count <= 4096 and generation != 0
    assert data_start == 32 + 40 * count and data_start <= total
    result = {}
    cursor, previous = data_start, 0
    for index in range(count):
        ident, w, h, depth, stride, image_flags, pixoff, pixlen, maskoff, masklen, hx, hy, r0, r1 = (
            unpack_from('>6H4I2h2I', raw, 32 + 40 * index))
        assert previous < ident <= 4096
        assert 1 <= w <= 32767 and 1 <= h <= 32767 and 1 <= depth <= 8
        assert w * h <= MAX_PIXELS and stride == 2 * ((w + 15) // 16)
        assert stride <= 4096 and image_flags in (0, 1) and r0 == r1 == 0
        plane_bytes = stride * h
        assert pixoff == cursor and pixlen == plane_bytes * depth
        assert (maskoff, masklen) == ((cursor + pixlen, plane_bytes)
                                      if image_flags else (0, 0))
        end = cursor + pixlen + masklen
        assert end <= total
        pixels = raw[cursor:cursor + pixlen]
        mask = raw[cursor + pixlen:end] if image_flags else None
        # All unused low bits of every planar row must be zero, including
        # the independent mask. Exact lengths also reject trailing bytes.
        unused = (1 << ((-w) % 16)) - 1
        if unused:
            for block, planes in ((pixels, depth), (mask, 1)):
                if block is None:
                    continue
                for plane in range(planes):
                    for y in range(h):
                        at = plane * plane_bytes + y * stride + stride - 2
                        assert unpack_from('>H', block, at)[0] & unused == 0
        result[ident] = Image(ident, w, h, depth, stride, pixels, mask, hx, hy)
        cursor, previous = end, ident
    assert cursor == total
    return generation, result


class GeometryBobs(ActiveBobs):
    """Keep the real candidate services and extend only fixture storage."""

    def __init__(self, image, info, placement, width, height, colors):
        super().__init__(image, info, placement, width, height, colors)
        # The old AMOS fixture's 384KiB bump heap cannot hold repeated large
        # bank transactions. This disjoint Fast area is not Bob/Chip state.
        self.uc.mem_map(0x1000000, 0x1000000)
        self.g5_bank_next = 0x1000000
        self.g5_bank_allocations = set()
        tokens, parts, _ = unpack_ap20(image)
        rows = list(walk_tokens(tokens))
        group = info['bob_group']
        for n, (name, signature) in enumerate(EXTRA_COMMANDS.items()):
            row, = [r for r in rows if (r['name'], r['signature']) == (name, signature)]
            index = row['function']
            stub = parts[index]
            assert stub[:2] == RBSR and unpack_from('>H', stub, 2)[0] == group
            offset = unpack_from('>H', stub, 4)[0]
            assert 0 <= offset < len(parts[group]) - len(DISPATCH_V2)
            if placement == 'runtime':
                pc = self.bob_base - sum(map(len, parts[index:group]))
                delta = self.bob_base - (pc + 2)
                assert index < group and -32768 <= delta <= 32767
                raw = pack('>Hh', 0x6100, delta) + stub[4:]
            else:
                pc = STUBS + 0x1000 + n * 0x20
                raw = pack('>HIH', 0x4eb9, self.bob_base, offset) + b'\x4e\x75'
            self.uc.mem_write(pc, raw)
            self.bob_entries[name] = pc
        self.uc.ctl_remove_cache(0, 0x400000)

    def allocate(self, size):
        if not hasattr(self, 'g5_bank_next'):
            return super().allocate(size)
        pointer = self.g5_bank_next
        self.g5_bank_next += ((size + 15) & -16) + 32
        assert self.g5_bank_next < 0x2000000 and 24 <= size <= MAX_BANK_BYTES + 24
        self.uc.mem_write(pointer, bytes(size) + CANARY)
        self.allocations[pointer] = size
        self.created.append(pointer)
        self.g5_bank_allocations.add(pointer)
        return pointer

    def on_code(self, uc, address, size, user):
        if address == EXEC - 534 and hasattr(self, 'g5_bank_next'):
            pointer = self.a(1)
            if 0x1000000 <= pointer < 0x2000000:
                valid = any(p <= pointer < p + count
                            for p, count in self.allocations.items()
                            if p in self.g5_bank_allocations)
                self.volatile(uc, int(valid))
                return
        return super().on_code(uc, address, size, user)

    def native_call(self, *args, **kwargs):
        result = super().native_call(*args, **kwargs)
        if hasattr(self, 'g5_bank_allocations'):
            for pointer, size in self.allocations.items():
                if pointer in self.g5_bank_allocations:
                    assert self.read(pointer + size, len(CANARY)) == CANARY
        return result

    def bank_bytes(self, bank=BOB_BANK):
        node = self.bynum(bank)
        assert node and self.read(node + 16, 8) == b'AGABOBS '
        return self.read(node + 24, self.get(node + 4) - 16)

    def bank_image(self, bank, ident=1):
        return read_agbo(self.bank_bytes(bank))[1][ident]

    def bob_collision(self, a, b, mode):
        before = (self.page(0), self.page(1), self.bank_bytes(),
                  self.read(self.bob_ctx, 1048), dict(self.bob_allocations))
        result = self.bob_token('aga bob col', mode, (b, a))
        assert before == (self.page(0), self.page(1), self.bank_bytes(),
                          self.read(self.bob_ctx, 1048), dict(self.bob_allocations))
        return result


def set_pixel(m, page, x, y, color):
    """Initial OS bitmap fixture only; never used to repair a native result."""
    assert 0 <= x < m.screen_w and 0 <= y < m.screen_h
    for plane, pointer in enumerate(m.pages[page]):
        at, bit = pointer + y * m.stride + x // 8, 128 >> (x % 8)
        value = m.read(at, 1)[0]
        m.uc.mem_write(at, bytes(((value | bit) if color & (1 << plane)
                                 else (value & (255 ^ bit)),)))


def color_at(planes, stride, x, y):
    at, bit = y * stride + x // 8, 128 >> (x % 8)
    return sum(int(bool(raw[at] & bit)) << plane for plane, raw in enumerate(planes))


def capture_oracle(im, background, screen_stride, x0, y0):
    """Compare every captured bit and mask to the independent source page."""
    assert im.mask is not None
    zero = opaque = False
    plane_size = im.stride * im.height
    for y in range(im.height):
        for x in range(im.width):
            color = color_at(background, screen_stride, x0 + x, y0 + y)
            pos, bit = y * im.stride + x // 8, 128 >> (x % 8)
            actual = sum(int(bool(im.planes[p * plane_size + pos] & bit)) << p
                         for p in range(im.depth))
            assert actual == color, ('capture pixel', x, y, actual, color)
            assert bool(im.mask[pos] & bit) == bool(color), ('native mask', x, y)
            zero |= color == 0
            opaque |= color != 0
    assert zero and opaque


def assert_render(m, backgrounds, view):
    page, front = m.back(), 1 - m.back()
    old_front = m.page(front)
    blits = len(m.paint_blits)
    assert m.bob_token('aga bob update') == 1
    want = painted(backgrounds[page], (view,), m.stride, m.screen)
    assert m.page(page) == want, ('render pixels', m.screen, view.mode, view.clip)
    assert m.page(front) == old_front and not m.pending_blit
    assert len(m.paint_blits) > blits, 'successful Update did not execute graphics'
    return want


def collision_oracle(m, a, b, want=None):
    overlap = intersection(a.rectangle(m.screen), b.rectangle(m.screen))
    expected = (int(overlap != EMPTY),
                int(any(a.opaque(x, y) and b.opaque(x, y)
                        for y in range(overlap[1], overlap[3])
                        for x in range(overlap[0], overlap[2]))))
    if want is not None:
        assert expected == want
    for mode, value in enumerate(expected):
        assert m.bob_collision(17, 18, mode) == value, ('Bob Col', mode, value)
        assert m.bob_collision(18, 17, mode) == value, ('Bob Col reverse', mode, value)


def prepare(image, info, placement, width, height, colors):
    m = GeometryBobs(image, info, placement, width, height, colors)
    wide = width > 4096
    iw, ih = (4097, 9) if wide else (17, 4097)
    source = (4, 4)
    origin = (8, 3) if wide else (8, 8)
    peer_origin = (4096, 4) if wide else (10, 4096)
    high_local = (iw - 1, 0) if wide else (0, ih - 1)
    high_pixel = (origin[0] + high_local[0], origin[1] + high_local[1])
    max_color = (1 << m.nplanes) - 1
    # Deterministic transparent/opaque source pairs, including coordinates
    # read from the large image beyond the former 4096 boundary.
    spots = [(0, 0, 0), (1, 0, max_color), (*high_local, max_color)]
    for dx, color in ((0, 0), (1, max_color)):
        spots.append((peer_origin[0] - origin[0] + dx,
                      peer_origin[1] - origin[1], color))
    for x, y, color in spots:
        set_pixel(m, 1, source[0] + x, source[1] + y, color)
    for page in range(2):
        set_pixel(m, page, *high_pixel, 0)
    backgrounds = m.page(0), m.page(1)
    assert m.bynum(BOB_BANK) == 0
    assert m.bob_token('aga bob bank', BOB_BANK) == 1
    for ident, w, h in ((1, iw, ih), (2, 9, 9)):
        assert m.bob_token('get aga bob', source[1] + h - 1,
                           (source[0] + w - 1, source[1], source[0], ident)) == 1
        assert m.bob_token('make aga bob mask', 0, (ident,)) == 1
        capture_oracle(m.bank_image(BOB_BANK, ident), backgrounds[1], m.stride, *source)
    assert not m.bob_allocations
    # No public Hotspot Bob setter exists. This fixture supplies AGBO file
    # metadata BEFORE any object/stage, after proving the real Get/Mask
    # output. Only generation and image1's signed hotspot change; no native
    # context, callback, pixels, mask, allocation or instruction is patched.
    original = m.bank_bytes()
    generation, captured = read_agbo(original)
    raw = bytearray(original)
    pack_into('>I', raw, 24, generation + 1)
    pack_into('>hh', raw, 32 + 28, 2, -1)
    changes = {i for i, (a, b) in enumerate(zip(original, raw)) if a != b}
    assert changes <= set(range(24, 28)) | set(range(60, 64))
    node = m.bynum(BOB_BANK)
    m.uc.mem_write(node + 24, bytes(raw))
    _, checked = read_agbo(m.bank_bytes())
    assert checked[1].planes == captured[1].planes and checked[1].mask == captured[1].mask
    assert (checked[1].hotspot_x, checked[1].hotspot_y) == (2, -1)
    assert checked[2] == captured[2]
    # Explicit Ins uses number-of-planes, not the screen color count. The
    # transaction itself stages the whole new bank while no Bob uses the
    # two large images. The first Update below uses only small image2.
    def edit_state():
        return (m.bank_bytes(), m.page(0), m.page(1), dict(m.bob_allocations),
                dict(m.allocations), m.read(m.bob_ctx, 1048))
    before = edit_state()
    assert m.bob_token('aga ins bob', m.nplanes, (ih, 32768, 3, BOB_BANK)) == 0
    assert before == edit_state()
    # Both axes are valid, but the retained four-million-pixel budget is
    # exceeded. Refusal preserves the bank, both heaps, context and pages.
    assert m.bob_token('aga ins bob', m.nplanes, (2049, 2049, 3, BOB_BANK)) == 0
    assert before == edit_state()
    m.fail_alloc = True
    assert m.bob_token('aga ins bob', m.nplanes, (ih, iw, 3, BOB_BANK)) == 0
    m.fail_alloc = False
    assert before == edit_state()
    assert m.bob_token('aga ins bob', m.nplanes, (ih, iw, 3, BOB_BANK)) == 1
    raw = m.bank_bytes()
    generation, images = read_agbo(raw)
    inserted = images[3]
    assert (inserted.width, inserted.height, inserted.depth) == (iw, ih, m.nplanes)
    assert not any(inserted.planes) and inserted.mask is not None and not any(inserted.mask)
    for ident in (1, 2):
        capture_oracle(images[ident], backgrounds[1], m.stride, *source)
    assert images[1] == checked[1] and images[2] == checked[2]
    assert (m.page(0), m.page(1)) == backgrounds and not m.paint_blits
    big, small = images[1], images[2]
    view = BobView(big, origin[0] + big.hotspot_x, origin[1] + big.hotspot_y)
    peer = BobView(small, *peer_origin)
    assert m.set_bob(18, peer.x, peer.y, image=2) == 1
    assert_render(m, backgrounds, peer)
    # The full directory (including both unused large images) was staged.
    stage_size = len(raw) - unpack_from('>I', raw, 16)[0]
    stages = [(p, n) for p, (n, flags, kind) in m.bob_allocations.items()
              if flags == 3 and kind == 'vec' and n == stage_size]
    assert len(stages) == 1
    assert m.read(stages[0][0], stage_size) == bytes(raw[-stage_size:])
    assert m.bob_token('aga bob off', 18) == 1
    assert m.set_bob(17, view.x, view.y) == 1
    assert_render(m, backgrounds, view)
    assert max(high_pixel) > 4096
    assert color_at(m.page(m.back()), m.stride, *high_pixel) == max_color
    assert color_at(backgrounds[m.back()], m.stride, *high_pixel) == 0
    print('G5_PUBLIC_BOB_CAPTURE_STAGE_RENDER_PASS', placement, width, height, colors,
          'image', iw, ih, 'stride', big.stride, 'stage', stage_size,
          'unused large image validated', flush=True)
    return m, backgrounds, view, peer


def cycle(image, info, placement, width, height, colors, *, end):
    m, backgrounds, view, peer = prepare(image, info, placement, width, height, colors)
    bank = m.bank_bytes()
    pointer = m.os_pointer()
    assert m.set_bob(18, peer.x, peer.y, image=2) == 1
    collision_oracle(m, view, peer, (1, 1))
    for a, b, mode in ((0, 18, 0), (17, 65, 1), (17, 18, 2)):
        assert m.bob_collision(a, b, mode) == -1
    assert m.bob_token('aga bob off', 18) == 1
    # Exact one-pixel public limits at x/y>=4096 discriminate transparent
    # masks from rectangle overlap; all expected pixels use original planes.
    for dx, pixel in ((0, 0), (1, 1)):
        px, py = peer.x + dx, peer.y
        clip = (px, py, px + 1, py + 1)
        for ident in (17, 18):
            assert m.bob_token('aga limit bob', 1, (1, py, px, ident)) == 1
        assert m.set_bob(18, peer.x, peer.y, image=2) == 1
        clipped = BobView(view.image, view.x, view.y, 0, clip)
        collision_oracle(m, clipped, BobView(peer.image, peer.x, peer.y, 0, clip), (1, pixel))
        assert m.bob_token('aga bob off', 18) == 1
        assert_render(m, backgrounds, clipped)
    for ident in (17, 18):
        assert m.bob_token('aga limit bob', 0, (0, 0, 0, ident)) == 1
    # Reflect both the image and its nonzero signed hotspot, keeping the
    # same visible origin. The native Flip must materialize the large data.
    assert m.bob_token('aga bob flip', 3, (17,)) == 1
    ox, oy = view.origin
    x = ox + view.image.width - 1 - view.image.hotspot_x
    y = oy + view.image.height - 1 - view.image.hotspot_y
    assert m.set_bob(17, x, y) == 1
    flipped = BobView(view.image, x, y, 3)
    first_frame = assert_render(m, backgrounds, flipped)
    assert (m.bob_token('aga x bob', 17), m.bob_token('aga y bob', 17),
            m.bob_token('aga i bob', 17)) == (x, y, 1)
    assert m.set_bob(18, peer.x, peer.y, image=2) == 1
    collision_oracle(m, flipped, peer)
    assert m.bob_token('aga bob off', 18) == 1
    stable = (m.page(0), m.page(1), m.bank_bytes(), m.read(m.bob_ctx, 1048),
              dict(m.bob_allocations))
    assert m.set_bob(65, x, y) == 0
    assert stable == (m.page(0), m.page(1), m.bank_bytes(), m.read(m.bob_ctx, 1048),
                      dict(m.bob_allocations))
    assert m.bob_token('aga swap') == 1 and m.back() == 0
    assert_render(m, backgrounds, flipped)
    assert m.page(1) == first_frame
    snapshots = [m.read(p, size) for p, (size, flags, kind) in m.bob_allocations.items()
                 if kind == 'mem' and flags == 0x10001 and
                 size == m.plane_bytes * m.nplanes]
    assert sorted(snapshots) == sorted(b''.join(page) for page in backgrounds)
    writes = m.native_page_writes
    assert m.bob_token('aga bob clear') == 1
    assert m.native_page_writes > writes and m.page(0) == backgrounds[0]
    assert m.bob_token('aga swap') == 1 and m.back() == 1
    assert m.bob_token('aga bob clear') == 1
    assert (m.page(0), m.page(1)) == backgrounds
    assert m.bob_token('aga bob off', 17) == 1
    assert m.bob_token('aga bob update') == 1
    assert (m.page(0), m.page(1)) == backgrounds
    # Teardown while a genuine large Bob is still painted and owns a stage.
    assert m.set_bob(17, view.x, view.y) == 1
    assert m.bob_token('aga bob flip', 0, (17,)) == 1
    assert_render(m, backgrounds, view)
    callback = m.callbacks()[0]
    assert callback == m.callbacks()[1] and m.bob_base <= callback < m.bob_end
    if end:
        m.native_call(callback, preserve_all=True)
    else:
        m.bob_token('aga screen close')
    assert m.get(STATE) == 0 and not m.bob_allocations and not m.db_live
    assert sorted(m.closed_buffers) == [SB0, SB1]
    assert sorted(m.closed_ports) == [SAFE, DISP]
    assert m.bank_bytes() == bank and m.os_pointer() == pointer
    freed = len(m.bob_frees), tuple(m.closed_buffers), tuple(m.closed_ports), tuple(m.life_visits)
    m.bob_token('aga screen close')
    assert freed == (len(m.bob_frees), tuple(m.closed_buffers), tuple(m.closed_ports), tuple(m.life_visits))
    assert m.native_page_reads > 0 and m.native_page_writes > 0
    assert all(m.bob_native_visits[name] > 0
               for name in ('IDENTITY', 'CONTEXT', 'LOOKUP', 'IMAGE', 'MODE', 'HOT'))
    print('G5_PUBLIC_BOB_GEOMETRY_CASE_PASS', placement, width, height, colors,
          'End' if end else 'Close', 'two physical pages; Get/Mask/Ins/Update/Flip/Limit/Col;',
          'graphics calls', len(m.paint_blits), 'page reads', m.native_page_reads,
          'page writes', m.native_page_writes, 'native callbacks', dict(m.bob_native_visits),
          'Bob allocations remaining', len(m.bob_allocations), flush=True)
    del m
    gc.collect()
    return 1


def run(image: bytes, info: dict) -> int:
    count = cycle(image, info, 'runtime', 4113, 17, 16, end=False)
    count += cycle(image, info, 'direct', 49, 4113, 256, end=True)
    assert count == 2
    print('G5_PUBLIC_BOB_GEOMETRY_MC68020_PASS', count,
          'NATIVE BOB+B8; AMOS/OS/BLITTER MODELED; AMOS B/C/D NOT RUN', flush=True)
    return count
