#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 AGAPIC public capture/info/draw/region on exact linked candidate bytes.

Every command passes through its real AP20 entry. The independent fixture
codec/oracle checks complete physical pages, masks and captured bank contents.
AMOS/Exec/graphics services are modeled; no Runtime B, Compiler C or DMA claim.
"""
from __future__ import annotations

from struct import pack_into, unpack_from

from m19_g5_agapic_test_support import (
    PublicMachine, Image, encode_image, decode_image, plane_pixels, paint,
    STATE, DB, BITMAP0, BITMAP1, COLORMAP, MODE,
)


class Checks:
    def __init__(self):
        self.counts = dict(capture=0, info=0, draw=0, region=0, refusal=0)
        self.memory = {}

    def add(self, family):
        self.counts[family] += 1

    def close(self, machine):
        for key, value in machine.memory_counts.items():
            self.memory[key] = self.memory.get(key, 0) + value
        machine.close()


def bank_snapshot(m):
    return {n: (bytes(m.mem.r_block(p - 24, 24)), m.bank_bytes(n))
            for n, p in m.banks.items()}


def info(m, checks, bank, field, expected):
    before = (m.page(), bank_snapshot(m), bytes(m.mem.r_block(STATE, 40)),
              bytes(m.mem.r_block(DB, 24)))
    result = m.call('aga bank image info', field, (bank,))
    assert result == expected, ('Info', bank, field, result, expected)
    assert before == (m.page(), bank_snapshot(m), bytes(m.mem.r_block(STATE, 40)),
                      bytes(m.mem.r_block(DB, 24)))
    checks.add('info' if expected != -1 else 'refusal')


def capture(m, checks, *, bank, x, y, w, h, version=1, legacy=False,
            transparent=0, success=True):
    before, old_banks = m.page(), bank_snapshot(m)
    if legacy:
        name, last, arguments = 'aga image capture', transparent, (h, w, y, x, bank)
        assert version == 1
    else:
        name, last, arguments = 'aga bank image capture', version, (transparent, h, w, y, x, bank)
    result = m.call(name, last, arguments)
    assert result == int(success), (name, m.layout, m.width, m.height, m.depth,
                                    (x, y, w, h), version, result, m.calls[-12:])
    assert m.page() == before and not m.buffers, ('capture mutation/leak', name)
    assert all(bank_snapshot(m)[n] == data for n, data in old_banks.items())
    if not success:
        # A concurrent foreign bank is an explicitly injected AMOS event.
        if m.late_collision:
            assert m.bank_bytes(11) == b'FOREIGN!'
        else:
            assert bank_snapshot(m) == old_banks
        checks.add('refusal')
        return None
    raw = m.bank_bytes(bank)
    parsed = decode_image(raw)
    original = plane_pixels(before, m.width, m.height, m.stride)
    expected = b''.join(original[(y + iy) * m.width + x:(y + iy) * m.width + x + w]
                        for iy in range(h))
    assert (parsed.version, parsed.width, parsed.height, parsed.depth) == (version, w, h, m.depth)
    assert parsed.pixels == expected, ('native capture pixels', name, version, m.depth)
    assert parsed.mask == (None if transparent == -1 else bytes(c != transparent for c in expected))
    assert parsed.palette == (None if version == 1 else m.palette)
    assert parsed.mode_id == (None if version == 1 else m.mode_id)
    checks.add('capture')
    return parsed


def draw(m, checks, bank, *, x=5, y=7, mode=1, raw=False,
         region=None, success=True, source_start=None, source_length=None):
    before, banks = m.page(), bank_snapshot(m)
    payload = m.bank_bytes(bank)
    if region is not None:
        sx, sy, w, h = region
        name, args = 'aga image region', (y, x, h, w, sy, sx, bank)
    elif raw:
        name = 'aga image draw'
        args = (y, x, len(payload) if source_length is None else source_length,
                m.banks[bank] if source_start is None else source_start)
    else:
        name, args = 'aga bank image draw', (y, x, bank)
    result = m.call(name, mode, args)
    assert result == int(success), (name, m.layout, x, y, mode, region, result, m.calls[-12:])
    if success:
        parsed = decode_image(payload)
        kwargs = dict(sx=region[0], sy=region[1], w=region[2], h=region[3]) if region else {}
        expected = paint(before, parsed, x=x, y=y, mode=mode,
                         width=m.width, height=m.height, stride=m.stride, **kwargs)
        assert m.page() == expected, ('public pixels/padding', name, m.layout, x, y, region)
        # Positive test patterns and intersecting destinations must do work.
        assert expected != before, ('vacuous successful draw', name, x, y, region)
        checks.add('region' if region else 'draw')
    else:
        assert m.page() == before, ('rejected command wrote page', name)
        checks.add('refusal')
    assert bank_snapshot(m) == banks and not m.buffers


def large_cycles(image, checks):
    cases = ((4113, 17, 4, 5, 3, 4097, 9),
             (49, 4113, 8, 3, 5, 17, 4097))
    for layout in ('runtime', 'direct'):
        for width, height, depth, x, y, w, h in cases:
            m = PublicMachine(image, layout, width=width, height=height, depth=depth)
            try:
                # All three capture entry paths run on exactly the same page.
                old = capture(m, checks, bank=10, x=x, y=y, w=w, h=h, legacy=True)
                v1 = capture(m, checks, bank=11, x=x, y=y, w=w, h=h, version=1)
                v2 = capture(m, checks, bank=12, x=x, y=y, w=w, h=h, version=2)
                assert old == v1
                assert (v1.pixels, v1.mask) == (v2.pixels, v2.mask)
                raw1, raw2 = m.bank_bytes(11), m.bank_bytes(12)
                assert raw1[unpack_from('>I', raw1, 24)[0]:] == raw2[unpack_from('>I', raw2, 24)[0]:]
                for bank, version in ((10, 1), (12, 2)):
                    for field, expected in enumerate((w, h, depth,
                            0 if version == 1 else 1 << depth,
                            0 if version == 1 else MODE), 1):
                        info(m, checks, bank, field, expected)
                # The scanline helper must accept an origin beyond4095 too.
                cx, cy = (4096, 1) if width > 4096 else (1, 4096)
                capture(m, checks, bank=13, x=cx, y=cy, w=9, h=3, legacy=True)
                capture(m, checks, bank=14, x=cx, y=cy, w=9, h=3, version=2)
                draw(m, checks, 10, x=1, y=1, mode=0, raw=True)
                draw(m, checks, 12, x=7, y=7, mode=1)
                region = (4090, 0, 7, 3) if w > 4096 else (0, 4090, 9, 7)
                draw(m, checks, 11, x=2, y=2, region=region, mode=0)
                assert m.alloc_count == m.free_count and m.reserve_count == m.change_count == 5
                assert m.erase_count == 0
                print('G5_AGAPIC_PUBLIC_CYCLE_PASS', layout, (width, height, depth),
                      (w, h), m.memory_counts, flush=True)
            finally:
                checks.close(m)


def depth_matrix(image, checks):
    for layout in ('runtime', 'direct'):
        for depth in range(1, 9):
            for version in (1, 2):
                m = PublicMachine(image, layout, depth=depth, front=depth & 1)
                try:
                    w, h = 17, 9
                    pixels = bytes((x * 7 + y * 3) % (1 << depth)
                                   for y in range(h) for x in range(w))
                    mask = bytes((x + y) % 3 != 0 for y in range(h) for x in range(w))
                    payload = encode_image(w, h, depth, pixels, mask, version=version)
                    assert decode_image(payload).pixels == pixels
                    m.bank(10, payload, flags=0)
                    for field, expected in enumerate((w, h, depth,
                            0 if version == 1 else 1 << depth,
                            0 if version == 1 else MODE), 1):
                        info(m, checks, 10, field, expected)
                    draw(m, checks, 10, x=-5, y=-3, mode=1, raw=True)
                    draw(m, checks, 10, x=59, y=43, mode=0)
                    draw(m, checks, 10, x=21, y=5, mode=1, region=(3, 2, 11, 6))
                    capture(m, checks, bank=11, x=3, y=4, w=19, h=11,
                            version=version, legacy=version == 1,
                            transparent=(1 << depth) - 1)
                finally:
                    checks.close(m)


def source_boundaries(image, checks):
    for layout in ('runtime', 'direct'):
        for side in (32767, 32768, 65535):
            for tall in (False, True):
                w, h = (1, side) if tall else (side, 1)
                for version in (1, 2):
                    m = PublicMachine(image, layout, width=33, height=19, depth=4)
                    try:
                        pixels = bytearray((i * 7 + (i >> 3)) & 15 for i in range(side))
                        # The last source pixel is used by Region; force its
                        # value to differ from the untouched destination.
                        original = plane_pixels(m.page(), m.width, m.height, m.stride)
                        pixels[-1] = original[13 * m.width + 17] ^ 15
                        mask = bytes(i % 3 != 0 for i in range(side))
                        m.bank(10, encode_image(w, h, 4, bytes(pixels), mask, version=version))
                        info(m, checks, 10, 1, w)
                        info(m, checks, 10, 2, h)
                        shift = -min(side - 17, 32768)
                        draw(m, checks, 10, x=3 if tall else shift,
                             y=shift if tall else 3, mode=0, raw=True)
                        draw(m, checks, 10, x=7 if tall else shift,
                             y=shift if tall else 7, mode=1)
                        region = (0, side - 1, 1, 1) if tall else (side - 1, 0, 1, 1)
                        draw(m, checks, 10, x=17, y=13, mode=0, region=region)
                    finally:
                        checks.close(m)


def refusals(image, checks):
    sample = encode_image(17, 9, 4, bytes(i & 15 for i in range(153)),
                          bytes(i % 3 != 0 for i in range(153)))
    sample2 = encode_image(17, 9, 4, bytes(i & 15 for i in range(153)),
                           bytes(i % 3 != 0 for i in range(153)), version=2)
    for layout in ('runtime', 'direct'):
        m = PublicMachine(image, layout)
        try:
            m.bank(10, sample)
            for field in (0, 6, -1):
                info(m, checks, 10, field, -1)
            info(m, checks, 999, 1, -1)
            for args in ((-1, 0, 1, 1), (0, -1, 1, 1), (0, 0, 0, 1),
                         (0, 0, 1, 0), (0, 0, 32768, 1), (0, 0, 1, 32768),
                         (64, 46, 2, 2), (0x7fffffff, 0, 1, 1)):
                capture(m, checks, bank=11, x=args[0], y=args[1], w=args[2], h=args[3], success=False)
            for kw in (dict(bank=4), dict(transparent=-2), dict(transparent=16), dict(version=0), dict(version=3)):
                args = dict(bank=11, x=1, y=1, w=7, h=3)
                args.update(kw)
                capture(m, checks, **args, success=False)
            for kw in (dict(x=-32769), dict(y=32768), dict(mode=2),
                       dict(raw=True, source_start=m.banks[10] + 1),
                       dict(raw=True, source_start=0xfffffff0),
                       dict(raw=True, source_length=len(sample) - 1),
                       dict(region=(16, 0, 2, 1)), dict(region=(0, 8, 1, 2)),
                       dict(region=(-1, 0, 1, 1)), dict(region=(0, 0, 0, 1))):
                draw(m, checks, 10, **kw, success=False)
        finally:
            checks.close(m)
        # Metadata/table errors precede all pixel writes and Safe consumption.
        for raw, mutations in ((sample, ((12, 'H', 0), (14, 'H', 0),
                (16, 'H', 9), (18, 'H', 2), (20, 'I', 0), (24, 'I', 0xffffffff),
                (28, 'I', len(sample) + 1), (32, 'I', 0))),
                (sample2, ((32, 'I', 0), (32, 'I', 0xffffffff),
                (36, 'H', 4), (38, 'H', 2), (40, 'I', 65), (52, 'I', 1)))):
            for offset, fmt, value in mutations:
                m = PublicMachine(image, layout, pending=1, safe_ready=True)
                try:
                    broken = bytearray(raw)
                    pack_into('>' + fmt, broken, offset, value)
                    m.bank(10, bytes(broken))
                    info(m, checks, 10, 1, -1)
                    draw(m, checks, 10, success=False)
                    assert m.getmsg_calls == 0 and m.mem.r32(DB + 20) == 1
                finally:
                    checks.close(m)
        # RLE is deliberately outside Info's contract; Draw must validate it
        # before Safe or paint, even if the damaged packet is the final row.
        m = PublicMachine(image, layout, pending=1)
        try:
            broken = bytearray(sample)
            table = unpack_from('>I', sample, 20)[0]
            last_row = unpack_from('>I', sample, table + 8 * 4)[0]
            broken[last_row] = 127
            m.bank(10, bytes(broken))
            info(m, checks, 10, 1, 17)
            draw(m, checks, 10, success=False)
            draw(m, checks, 10, region=(0, 0, 1, 1), success=False)
            assert not m.getmsg_calls
        finally:
            checks.close(m)
        for config in ('alloc_fail', 'reserve_fail', 'reserve_overflow', 'late_collision', 'occupied', 'safe'):
            m = PublicMachine(image, layout, pending=1 if config == 'safe' else 0,
                              safe_ready=config != 'safe')
            try:
                if config == 'occupied':
                    m.bank(11, b'FOREIGN!', name=b'FOREIGN ')
                elif config != 'safe':
                    setattr(m, config, True)
                capture(m, checks, bank=11, x=3, y=4, w=19, h=11, version=2, success=False)
                assert not m.buffers
            finally:
                checks.close(m)
        for malformed in ('area', 'identity', 'flags', 'memory'):
            m = PublicMachine(image, layout, pending=1)
            try:
                broken = bytearray(sample2)
                if malformed == 'area':
                    pack_into('>HH', broken, 12, 2049, 2049)
                pointer = m.bank(10, bytes(broken))
                if malformed == 'identity':
                    m.mem.w32(pointer - 16, 9)
                elif malformed == 'flags':
                    m.mem.w16(pointer - 12, 2)
                elif malformed == 'memory':
                    m.invalid_mem_at = 1
                info(m, checks, 10, 1, -1)
                if malformed != 'identity':
                    # The historic bank Draw wrapper delegates Start/Length;
                    # its envelope check does not compare the queried ID.
                    if malformed == 'memory':
                        m.invalid_mem_at = m.type_calls + 1
                    draw(m, checks, 10, success=False)
                assert m.getmsg_calls == 0
            finally:
                checks.close(m)
        for mutate in ('pitch_odd', 'pitch_short', 'rows_short', 'depth', 'missing_plane', 'mode'):
            m = PublicMachine(image, layout)
            try:
                m.bank(10, sample2)
                if mutate == 'pitch_odd':
                    m.mem.w16(BITMAP1, m.stride - 1)
                elif mutate == 'pitch_short':
                    m.mem.w16(BITMAP1, 2)
                elif mutate == 'rows_short':
                    m.mem.w16(BITMAP1 + 2, m.height - 1)
                elif mutate == 'depth':
                    m.mem.w8(BITMAP1 + 5, 3)
                elif mutate == 'missing_plane':
                    m.mem.w32(BITMAP1 + 8, 0)
                else:
                    m.mode_id = MODE + 1
                if mutate == 'pitch_odd':
                    # Only Capture has the documented even-pitch guard.
                    # CPU Draw/Region retain their existing nonzero/width-fit
                    # contract; positive fixtures always use valid bitmaps.
                    capture(m, checks, bank=11, x=3, y=4, w=19, h=11,
                            version=2, success=False)
                else:
                    draw(m, checks, 10, success=False)
            finally:
                checks.close(m)


def physical_extents(image, checks):
    for layout in ('runtime', 'direct'):
        for stride, rows in ((65534, 3), (2, 65535)):
            m = PublicMachine(image, layout, width=1, height=1, depth=1,
                              stride=stride, rows=rows)
            try:
                capture(m, checks, bank=10, x=0, y=0, w=1, h=1, version=2)
                # Use the complement of the source pixel, to require a write.
                old_pixel = plane_pixels(m.page(), 1, 1, stride)[0]
                m.bank(11, encode_image(1, 1, 1, bytes((old_pixel ^ 1,))))
                draw(m, checks, 11, x=0, y=0, mode=0)
                if stride == 65534:
                    m.mem.w16(BITMAP1, 65535)
                    capture(m, checks, bank=12, x=0, y=0, w=1, h=1,
                            version=2, success=False)
            finally:
                checks.close(m)
        for tall in (False, True):
            width, height = (1, 32767) if tall else (32767, 1)
            m = PublicMachine(image, layout, width=width, height=height, depth=1)
            try:
                x, y = (0, 32766) if tall else (32766, 0)
                capture(m, checks, bank=10, x=x, y=y, w=1, h=1, legacy=True)
                capture(m, checks, bank=11, x=x, y=y, w=1, h=1, version=2)
                # The physical backing is large enough; rejection must come
                # from the logical screen/capture contract, not our allocator.
                m.mem.w32(STATE + (16 if tall else 12), 32768)
                capture(m, checks, bank=12, x=0, y=0,
                        w=1 if tall else 32768, h=32768 if tall else 1,
                        version=2, success=False)
            finally:
                checks.close(m)


def run(image, info_report=None):
    checks = Checks()
    large_cycles(image, checks)
    depth_matrix(image, checks)
    source_boundaries(image, checks)
    refusals(image, checks)
    physical_extents(image, checks)
    count = sum(checks.counts.values())
    assert checks.memory['page_reads'] > 0 and checks.memory['page_writes'] > 0
    assert checks.memory['bank_reads'] > 0 and checks.memory['bank_writes'] > 0
    print('G5_AGAPIC_PUBLIC_CPU_PASS', count, checks.counts, checks.memory,
          'MC68020; AMOS/OS MODELED; LOGICAL OPERAND SPANS; B/C/D NOT RUN', flush=True)
    return count
