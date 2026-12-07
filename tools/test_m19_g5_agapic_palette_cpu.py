#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P2 public AGAPIC v2 Bank Palette Apply/Fade on the supplied AP20.

Both runtime and separate direct-caller placements execute the real CORE
dispatcher and native palette code on MC68020. Only AMOS bank lookup and
documented Exec/graphics entrypoints are modeled. No native parser, palette
serialization, interpolation, or error return is substituted.

Palette extraction checks the complete row-offset metadata, but deliberately
does not decode the RLE pixels. A malformed final padding bit is therefore an
accepted palette source, while malformed row offsets are refused. This is a
palette proof, not a new AGAPIC pixel-decoder or AGAPAL qualification.
"""
from __future__ import annotations

from functools import lru_cache
from struct import pack, pack_into, unpack_from

from m19_g5_agapic_test_support import (
    COLORMAP, DB, GFX, HEADER, MODE, SCREEN, STATE,
    PublicMachine, decode_image, encode_image,
)


APPLY, FADE = 'aga bank palette apply', 'aga bank palette fade'
BANK = 30
# G2384 inserted three earlier public islands. These are current token slots;
# offsets are RBSR payload offsets, before the 34-byte native dispatcher.
ROUTES = {APPLY: (138, 145, 0xC3A0, '00,0'),
          FADE: (140, 145, 0xC8B6, '00,0,0')}


def colors(depth):
    values = bytearray((i * 29 + 17) & 255 for i in range(3 * (1 << depth)))
    values[:3] = bytes((255, 0, 127))
    return bytes(values)


@lru_cache(maxsize=12)
def fixture(width, height, depth=4, masked=False, version=2):
    pixels = bytes((i * 3 + i // width) % (1 << depth)
                   for i in range(width * height))
    mask = bytes(i % 5 != 0 for i in range(len(pixels))) if masked else None
    return encode_image(width, height, depth, pixels, mask,
                        version=version, mode_id=MODE,
                        palette=colors(depth) if version == 2 else None)


def metadata_only(width, height, depth=1):
    """Palette-valid row metadata, without claiming validity of its RLE bytes.

    This avoids allocating billions of pixels for the unsigned-product test.
    Palette commands intentionally do not inspect the one-byte row bodies.
    Apart from the deliberately excessive area, all metadata is consistent.
    """
    rgb = colors(depth)
    table = (64 + len(rgb) + 3) & -4
    stream = table + 4 * (height + 1)
    total = stream + height
    extra = pack('>IHHIII3I', MODE, 1 << depth, 1, 64, len(rgb), 64, 0, 0, 0)
    return (pack(HEADER, b'AGAPIC', 2, 2, 1, width, height, depth,
                 2 * depth, table, stream, total) + extra + rgb
            + bytes(table - 64 - len(rgb))
            + pack('>' + 'I' * (height + 1), *range(stream, total + 1))
            + bytes(height))


def replace(raw, offset, fmt, value):
    changed = bytearray(raw)
    pack_into('>' + fmt, changed, offset, value)
    return bytes(changed)


def frames(initial, target, duration):
    """Independent integer oracle: signed quotient truncates towards zero.

    Intermediate colors use the published 8.8 DDA rule; the last frame must
    equal every target RGB24 component exactly. The unused palette stays put.
    """
    delta = [(b - a) * 256 for a, b in zip(initial, target)]
    step = [(abs(value) // duration) * (-1 if value < 0 else 1)
            for value in delta]
    result = []
    for frame in range(1, duration + 1):
        front = (target if frame == duration else
                 bytes((initial[i] * 256 + frame * step[i]) // 256
                       for i in range(len(target))))
        result.append(tuple(value * 0x01010101
                            for value in front + initial[len(target):]))
    return result


class PalettePublic(PublicMachine):
    def __init__(self, image, layout, *, depth):
        super().__init__(image, layout, depth=depth)
        assert self.routes[APPLY] == ROUTES[APPLY], self.routes[APPLY]
        assert self.routes[FADE] == ROUTES[FADE], self.routes[FADE]
        initial = bytearray((i * 17 + 61) & 255 for i in range(3 * 256))
        initial[:3] = bytes((0, 255, 128))
        self.initial_rgb = bytes(initial)
        self.rgb32 = [value * 0x01010101 for value in self.initial_rgb]
        self.palette = self.initial_rgb[:3 * (1 << depth)]
        self.loaded, self.events = [], []
        self.wait_count = 0
        self.source_pointer = self.source_stream = 0
        self._trap(GFX - 882, lambda _op, _pc: self._palette_service('load'))
        self._trap(GFX - 270, lambda _op, _pc: self._palette_service('wait'))

    def _memory_access(self, access, size_code, address, value):
        size = 1 << size_code
        if access == 'W':
            assert not (0x400000 <= address < 0xC00000), (
                'palette CPU wrote a bitmap', hex(address), size)
            assert not (0x1000000 <= address < 0x2000000), (
                'palette CPU wrote a bank', hex(address), size)
        pointer = getattr(self, 'source_pointer', 0)
        if pointer and pointer <= address < pointer + self.bank_sizes[pointer]:
            assert address + size <= pointer + self.source_stream, (
                'palette unexpectedly decoded/read RLE pixels', hex(address), size)
        super()._memory_access(access, size_code, address, value)

    def _os_service(self, name):
        if name == 'palette':
            assert self.wait_count == 0 and not self.loaded
            self.events.append(('get', 0))
        super()._os_service(name)

    def _palette_service(self, action):
        assert self.a(6) == GFX
        self.calls.append((action, self.d(0)))
        if action == 'wait':
            self.wait_count += 1
            self.events.append(('wait', self.wait_count))
        else:
            assert action == 'load' and self.a(0) == SCREEN + 44
            pointer = self.a(1)
            count, first = divmod(self.mem.r32(pointer), 65536)
            assert first == 0 and count == 1 << self.depth
            assert pointer in self.buffers and self.buffers[pointer] >= 8 + 12 * count
            assert self.mem.r32(pointer + 4 + 12 * count) == 0
            values = [self.mem.r32(pointer + 4 + 4 * i) for i in range(3 * count)]
            assert all(value == (value >> 24) * 0x01010101 for value in values)
            self.rgb32[:3 * count] = values
            self.loaded.append(tuple(self.rgb32))
            self.events.append(('load', self.wait_count))
            self.palette = bytes(value >> 24 for value in self.rgb32[:3 * count])
        self._return()


def case(image, layout, name, raw, *, depth=4, duration=3, index=0,
         mutate=None, expect=True, label=''):
    m = PalettePublic(image, layout, depth=depth)
    try:
        pointer = m.bank(BANK, raw)
        m.source_pointer = pointer
        # Bound reads by the actual metadata extent of the fixture. Refused
        # corrupt offsets must not cause a speculative read into pixel bytes.
        # Every mutation below preserves this original, truthful StreamOffset;
        # do not recalculate it from deliberately corrupted depth/height fields.
        m.source_stream = min(unpack_from('>I', raw, 24)[0], len(raw))
        if mutate is not None:
            mutate(m)
        before_bank = bytes(m.mem.r_block(pointer - 24, 24 + len(raw)))
        before_pages = m.page(), m.page(front=True)
        before_control = tuple(bytes(m.mem.r_block(address, size))
                               for address, size in ((STATE, 36), (DB, 24),
                                                     (SCREEN, 64), (COLORMAP, 4)))
        result = m.call(name, duration if name == FADE else index,
                        (index, BANK) if name == FADE else (BANK,))
        assert result == int(expect), (layout, name, label, result, m.calls[-12:])
        assert bytes(m.mem.r_block(pointer - 24, 24 + len(raw))) == before_bank
        assert (m.page(), m.page(front=True)) == before_pages
        assert tuple(bytes(m.mem.r_block(address, size))
                     for address, size in ((STATE, 36), (DB, 24),
                                           (SCREEN, 64), (COLORMAP, 4))) == before_control
        assert not m.buffers, ('palette allocation leak', label, m.buffers)
        assert m.reserve_count == m.change_count == m.erase_count == 0
        assert m.getmsg_calls == 0 and m.memory_counts['page_writes'] == 0
        assert m.memory_counts['page_reads'] == m.memory_counts['bank_writes'] == 0
        assert {item[0] for item in m.calls} <= {
            'Bnk.GetAdr', 'type', 'mode', 'alloc', 'free', 'palette', 'wait', 'load'}
        if expect:
            target = colors(depth)
            nframes = duration if name == FADE else 1
            assert m.loaded == frames(m.initial_rgb, target, nframes), (
                layout, name, label, 'RGB32 frames differ')
            expected_events = ([] if name == APPLY or duration == 1 else [('get', 0)])
            for frame in range(1, nframes + 1):
                if name == FADE:
                    expected_events.append(('wait', frame))
                expected_events.append(('load', frame if name == FADE else 0))
            assert m.events == expected_events, (label, m.events)
            assert m.alloc_count == m.free_count == m.mode_calls == 1
            assert m.rgb_calls == int(name == FADE and duration > 1)
            assert m.wait_count == (duration if name == FADE else 0)
        else:
            assert not m.loaded and not m.events and m.wait_count == m.rgb_calls == 0
            assert m.rgb32 == [value * 0x01010101 for value in m.initial_rgb]
            assert m.free_count == 0
            assert m.alloc_count == int(m.alloc_fail)
        m.guard_ok()
        return 1
    finally:
        m.close()


def run(image: bytes, info=None) -> int:
    count = 0
    geometries = ((32768, 1, 1, False), (65535, 1, 8, True),
                  (1, 32768, 4, False), (1, 65535, 4, True))
    for layout in ('runtime', 'direct'):
        for width, height, depth, masked in geometries:
            raw = fixture(width, height, depth, masked)
            for name in (APPLY, FADE):
                count += case(image, layout, name, raw, depth=depth,
                              label=f'{width}x{height}/{1 << depth}')
        # Deliberately invalid RLE padding, with valid offsets and RGB24.
        # The independent codec rejects it; the palette APIs must still work.
        bad = bytearray(fixture(65535, 1, 8, True))
        bad[-1] |= 1
        try:
            decode_image(bytes(bad))
        except AssertionError:
            pass
        else:
            raise AssertionError('malformed RLE fixture was accidentally valid')
        for name in (APPLY, FADE):
            count += case(image, layout, name, bytes(bad), depth=8,
                          label='RLE pixels intentionally not decoded')
        count += case(image, layout, FADE, fixture(32768, 1), duration=1,
                      label='exact one-frame fade')

    # Refusals are intentionally concentrated in one placement; both complete
    # valid paths above already exercise their separate relocation placements.
    base = fixture(32768, 2)
    table, stream = unpack_from('>II', base, 20)
    failures = (
        ('zero width', replace(base, 12, 'H', 0), 4, None, 0),
        ('zero height', replace(base, 14, 'H', 0), 4, None, 0),
        ('area just over 4Mi pixels', metadata_only(2049, 2049), 1, None, 0),
        ('unsigned MULU area high bit', metadata_only(65535, 65535), 1, None, 0),
        ('AGAPIC v1 has no palette', fixture(32768, 2, version=1), 4, None, 0),
        ('unknown version', replace(base, 6, 'H', 3), 4, None, 0),
        ('source depth nine', replace(base, 16, 'H', 9), 4, None, 0),
        ('palette count mismatch', replace(base, 36, 'H', 8), 4, None, 0),
        ('palette format mismatch', replace(base, 38, 'H', 2), 4, None, 0),
        ('palette padding nonzero', replace(fixture(32768, 2, 1), 70, 'B', 1), 1, None, 0),
        ('invalid ModeID', replace(base, 32, 'I', 0xffffffff), 4, None, 0),
        ('row table layout', replace(base, 20, 'I', table + 4), 4, None, 0),
        ('nonmonotonic row offsets', replace(base, table + 4, 'I', stream), 4, None, 0),
        ('row endpoint outside payload', replace(base, table + 8, 'I', len(base) + 1), 4, None, 0),
        ('wrong actual ModeID', base, 4, lambda m: setattr(m, 'mode_id', MODE + 1), 0),
        ('wrong screen depth', base, 4, lambda m: m.mem.w32(STATE + 28, 8), 0),
        ('too few screen colors', base, 4, lambda m: m.mem.w32(STATE + 20, 8), 0),
        ('too few ColorMap colors', base, 4, lambda m: m.mem.w16(COLORMAP + 2, 8), 0),
        ('missing screen', base, 4, lambda m: m.mem.w32(STATE, 0), 0),
        ('unsupported screen mode', base, 4, lambda m: m.mem.w32(STATE + 24, 0x800), 0),
        ('palette index must be zero', base, 4, None, 1),
        ('scratch OOM', base, 4, lambda m: setattr(m, 'alloc_fail', True), 0),
    )
    for label, raw, depth, mutate, index in failures:
        for name in (APPLY, FADE):
            count += case(image, 'runtime', name, raw, depth=depth, mutate=mutate,
                          index=index, expect=False, label=label)
    for duration in (0, 256):
        count += case(image, 'runtime', FADE, base, duration=duration,
                      expect=False, label='duration outside 1..255')
    assert count == 68, count
    print('G5_PUBLIC_AGAPIC_PALETTE_MC68020_PASS', count,
          'runtime/direct; UWORD axes; RGB32 exact; DDA; RLE metadata only; '
          'banks/pages unchanged; OS MODELED; AMOS B/C/D NOT RUN', flush=True)
    return count
