#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 geometry gates on the supplied, complete native Bob candidate.

IMAGE/LOOKUP, hotspot, planar orientation, collision, Safe and painter are
real candidate instructions. The bank list and staged Chip registry are
explicit fixtures; only AMOS Bnk.GetAdr and Exec/graphics are modeled.
This focused bench does not claim public bank creation, B8 coexistence,
real AmigaOS/Blitter DMA, WinUAE, or AMOS Runtime/Compiler qualification.
CPU read-span checks cover 0x400000..0xafffff; write snapshots and canaries
are checked separately.

The caller supplies the one already-built image and source-authenticated
P2d symbol offsets in geometry_report['symbols']; this module never builds
or patches a native unit. The separate public G5 bench owns Bank/Get/Mask,
frame transactions, B8 save/restore and lifecycle qualification.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from struct import pack, unpack_from

from unicorn import (Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE,
                     UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE)
from unicorn.m68k_const import (UC_CPU_M68K_M68020, UC_M68K_REG_PC,
                               UC_M68K_REG_SR)

from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from m19_p0a_multi_bob_abk import HEADER, ENTRY, BobImage
from test_m19_p0d_private_blit_native import DR, AR
from test_m19_g4_sprite_bob_cpu import authenticate


U32 = 0xffffffff
EXEC, GFX, STACK, STOP = 0x190000, 0x180000, 0x1f0000, 0x1ff000
AMOS, STATE, SCREEN = 0x200000, 0x210000, 0x230000
DB, SB0, SB1, BM0, BM1 = 0x240000, 0x241000, 0x242000, 0x243000, 0x244000
SAFE, DISP, OUT, DIMS, DESC_A, DESC_B = (
    0x245000, 0x246000, 0x250000, 0x250100, 0x250200, 0x250300)
HEAD, BANK_NODE, REG_NODE = 0x2a0000, 0x300000, 0x380000
PAYLOAD, CHIP, VARIANT = BANK_NODE + 24, 0x400000, 0x500000
BACK = (0x600000, 0x700000)
FRONT = (0x900000, 0xa00000)
BANK, GENERATION, COOKIE = 30, 7, 0x43484950
GUARD = bytes.fromhex('a55a73c19d82460f') * 2
OUTPUT_FILL = bytes.fromhex('ca91f37e') * 9
REQUIRED = (
    'registry_state', 'bank_active_state', 'explicit_image_resolve_entry',
    'explicit_bank_lookup_entry', 'private_bob_blit_entry',
    'explicit_safe_blit_entry', 'p1b_hotspot_origin_entry',
    'p2b_planar_orientation_entry', 'p2a_pair_entry',
)


def signed(value):
    return value - 0x100000000 if value & 0x80000000 else value


def make_image(width, height, *, masked=True, hot=(0, 0), depth=2):
    """Independent planar fixture; the old host parser still caps axes4096."""
    stride = 2 * ((width + 15) // 16)
    one = stride * height
    planes, mask = bytearray(one * depth), bytearray(one)
    for y in range(height):
        for x in range(width):
            colour = (3 * x + 5 * y + x // 16 + y // 7) & ((1 << depth) - 1)
            bit, at = 128 >> (x & 7), y * stride + x // 8
            for p in range(depth):
                if colour & (1 << p):
                    planes[p * one + at] |= bit
            if (x + 2 * y) % 5:
                mask[at] |= bit
    return BobImage(1, width, height, depth, stride, bytes(planes),
                    bytes(mask) if masked else None, *hot)


def agbo(image):
    """One valid AGBO entry, including spans; no relaxed legacy parser."""
    data = image.planes + (image.mask or b'')
    start = HEADER.size + ENTRY.size
    entry = ENTRY.pack(image.image_id, image.width, image.height, image.depth,
                       image.stride, int(image.mask is not None),
                       start, len(image.planes),
                       start + len(image.planes) if image.mask is not None else 0,
                       len(image.mask or b''), image.hotspot_x, image.hotspot_y, 0, 0)
    return HEADER.pack(b'AGBO', 1, 0, 1, ENTRY.size, HEADER.size, start,
                       start + len(data), GENERATION, 0) + entry + data


def transformed(image, mode):
    """Pixel oracle, independent of the native word-reversal algorithm."""
    one, out = image.plane_bytes, bytearray(len(image.planes) + len(image.mask or b''))
    for y in range(image.height):
        for x in range(image.width):
            sx = image.width - 1 - x if mode & 1 else x
            sy = image.height - 1 - y if mode & 2 else y
            colour, bit, at = image.colour(sx, sy), 128 >> (x & 7), y * image.stride + x // 8
            for p in range(image.depth):
                if colour & (1 << p):
                    out[p * one + at] |= bit
            if image.mask is not None and image.visible(sx, sy):
                out[image.depth * one + at] |= bit
    return bytes(out)


@dataclass(frozen=True)
class Destination:
    width: int = 17
    height: int = 5
    stride: int = 6
    rows: int = 5
    depth: int = 2


class Machine:
    def __init__(self, group, info, symbols, base):
        self.uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0, 0x1000000)
        self.uc.mem_map(0xfffff000, 0x1000)
        self.base, self.group, self.info = base, group, info
        self.labels = {name: base + value for name, value in symbols.items()}
        self.visited_labels = {self.labels[name]: name for name in REQUIRED}
        self.uc.mem_write(base, group)
        self.put(4, EXEC)
        self.put16(EXEC + 0x128, 2)
        self.uc.mem_write(STOP, b'\x4e\x71')
        for address in (EXEC - 534, EXEC - 372, GFX - 198, GFX - 606,
                        GFX - 636, GFX - 228):
            self.uc.mem_write(address, b'\x4e\x75')
        self.pseudos = {}
        for at in range(0, len(group) - 5, 2):
            if group[at:at + 4] == bytes.fromhex('fe11f700'):
                self.pseudos[base + at] = unpack_from('>H', group, at + 4)[0]
        assert 797 in self.pseudos.values()
        self.phase, self.in_model, self.pending_blit = 'idle', False, False
        self.uc.hook_add(UC_HOOK_CODE, self.on_code)
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.on_write)
        self.uc.hook_add(UC_HOOK_MEM_READ, self.on_read, begin=CHIP, end=0xafffff)

    def read(self, address, count):
        return bytes(self.uc.mem_read(address, count))

    def get(self, address):
        return unpack_from('>I', self.read(address, 4))[0]

    def put(self, address, value):
        self.uc.mem_write(address, pack('>I', value & U32))

    def put16(self, address, value):
        self.uc.mem_write(address, pack('>H', value & 65535))

    def a(self, n):
        return self.uc.reg_read(AR[n])

    def d(self, n):
        return self.uc.reg_read(DR[n])

    def reset(self, image, destination=Destination()):
        self.image, self.destination = image, destination
        self.raw = agbo(image)
        self.chip = image.planes + (image.mask or b'')
        self.phase, self.pending_blit, self.safe_ready = 'idle', False, True
        self.calls, self.visits = [], Counter()
        self.native_chip_reads = self.native_variant_writes = 0
        self.blocked_memory = []
        self.extra_chip = []
        self.uc.mem_write(self.base, self.group)
        self.uc.ctl_remove_cache(self.base, self.base + len(self.group))
        self.uc.mem_write(AMOS, bytes(0x800))
        self.uc.mem_write(STATE, bytes(0x10000))
        self.put(AMOS + CUR_BANKS_A5, HEAD)
        self.put(AMOS + 0x1c8, STATE)
        self.put(HEAD, BANK_NODE)
        # AMOS DATA node: next.l, size.l, bank_number.l, flags.w,
        # reserved.w, name[8]; payload starts at node+24.
        self.uc.mem_write(BANK_NODE, pack('>IIIHH8s', 0, len(self.raw) + 16,
                                        BANK, 3, 0, b'AGABOBS '))
        assert self.get(BANK_NODE + 8) == BANK, 'AMOS bank number must be a LONG'
        self.uc.mem_write(PAYLOAD, self.raw + GUARD)
        self.uc.mem_write(CHIP - len(GUARD), GUARD + self.chip + GUARD)
        self.uc.mem_write(VARIANT - len(GUARD), GUARD + b'\xa7' * len(self.chip) + GUARD)
        self.uc.mem_write(REG_NODE, pack('>7I', 0, BANK, CHIP, len(self.chip),
                                         PAYLOAD, GENERATION, COOKIE))
        self.uc.mem_write(self.labels['registry_state'], pack('>II', AMOS, REG_NODE))
        # A foreign selected-bank shadow is a witness: explicit IMAGE and
        # Safe must use the requested bank and leave all twelve bytes intact.
        self.uc.mem_write(self.labels['bank_active_state'], pack('>III', 31, 0x350002, 99))
        d = destination
        self.uc.mem_write(STATE, pack('>9I', SCREEN, 0, GFX, d.width, d.height,
                                      1 << d.depth, 0, d.depth, DB))
        self.uc.mem_write(STATE + self.info['bob_context_delta'], pack('>II', AMOS, 0))
        self.uc.mem_write(DB, pack('>6I', SB0, SB1, 0, SAFE, DISP, 0))
        self.put(SB0, BM0)
        self.put(SB1, BM1)
        self.uc.mem_write(DIMS, pack('>II', d.width, d.height))
        self.physical_bytes = d.stride * d.rows
        assert 0 < self.physical_bytes < 0x100000 - len(GUARD)
        self.initial = tuple(bytes((p * 73 + i * 19 + i // d.stride) & 255
                                   for i in range(self.physical_bytes))
                             for p in range(d.depth))
        for bitmap, pointers, fill in ((BM0, FRONT, b'\x6b'), (BM1, BACK, None)):
            self.uc.mem_write(bitmap, pack('>HHBBH', d.stride, d.rows, 0, d.depth, 0)
                              + b''.join(pack('>I', p) for p in pointers[:d.depth])
                              + bytes(4 * (8 - d.depth)) + GUARD)
            for p, pointer in enumerate(pointers[:d.depth]):
                data = self.initial[p] if fill is None else fill * self.physical_bytes
                self.uc.mem_write(pointer - len(GUARD), GUARD + data + GUARD)
        self.uc.mem_write(OUT - len(GUARD), GUARD + OUTPUT_FILL + GUARD)
        self.fast_regions = [
            (self.base, self.base + len(self.group)),
            (STACK - 4096, STACK + 4 + len(GUARD)),
            (AMOS, AMOS + 0x800), (STATE, STATE + 0x10000),
            (SCREEN, SCREEN + 256), (DB, DISP + 256),
            (OUT - len(GUARD), DESC_B + 64), (HEAD, HEAD + 4),
            (BANK_NODE, PAYLOAD + len(self.raw)), (REG_NODE, REG_NODE + 28),
        ]
        self.chip_regions = [(CHIP, CHIP + len(self.chip))]
        for pointers in (BACK, FRONT):
            self.chip_regions.extend((p, p + self.physical_bytes) for p in pointers[:d.depth])

    def on_read(self, _uc, _access, address, count, _value, _user):
        # This hook covers 0x400000..0xafffff only. Within that area every
        # CPU read must fit completely in an allocation used by this phase;
        # starting directly in a canary or an allocation gap fails.
        if self.in_model or self.phase == 'idle':
            return
        end = address + count
        if CHIP <= address and end <= CHIP + len(self.chip):
            self.native_chip_reads += 1
            return
        if self.phase == 'flip' and VARIANT <= address and end <= VARIANT + len(self.chip):
            return
        if self.phase in ('paint', 'safe') and any(
                lo <= address and end <= hi for lo, hi in self.chip_regions[1:]):
            assert not self.pending_blit, 'native page read before WaitBlit'
            return
        raise AssertionError((self.case, self.phase, 'CPU read outside declared watched span',
                              hex(address), count))

    def on_write(self, _uc, _access, address, count, _value, _user):
        if self.in_model or self.phase == 'idle':
            return
        stack = STACK - 4096 <= address and address + count <= STACK
        output = self.phase == 'image' and OUT <= address and address + count <= OUT + 36
        variant = self.phase == 'flip' and VARIANT <= address and address + count <= VARIANT + len(self.chip)
        safe = self.phase == 'safe' and DB + 20 <= address and address + count <= DB + 24
        assert stack or output or variant or safe, (
            self.case, self.phase, 'unexpected native write', hex(address), count)
        self.native_variant_writes += int(variant)

    def memory_type(self, pointer):
        if any(lo <= pointer < hi for lo, hi in self.blocked_memory):
            return 0
        if any(lo <= pointer < hi for lo, hi in self.chip_regions + self.extra_chip):
            return 3
        return int(any(lo <= pointer < hi for lo, hi in self.fast_regions))

    def return_os(self, value=0):
        stack = self.a(7)
        self.uc.reg_write(UC_M68K_REG_PC, self.get(stack))
        self.uc.reg_write(AR[7], stack + 4)
        for register in (DR[1], AR[0], AR[1]):
            self.uc.reg_write(register, 0xdeadbeee)
        self.uc.reg_write(DR[0], value & U32)

    def on_code(self, _uc, address, _size, _user):
        name = self.visited_labels.get(address)
        if name is not None:
            self.visits[name] += 1
        if address in self.pseudos:
            assert self.pseudos[address] == 797, ('unexpected AMOS service', self.pseudos[address])
            assert self.a(5) == AMOS
            self.calls.append(('GetAdr', self.d(0)))
            payload = PAYLOAD if self.d(0) == BANK else 0
            self.uc.reg_write(AR[0], payload)
            self.uc.reg_write(AR[1], payload)
            self.uc.reg_write(DR[0], 3 if payload else 0)
            self.uc.reg_write(DR[1], 0xdeadbeef)
            self.uc.reg_write(UC_M68K_REG_PC, address + 6)
            return
        if self.base <= address < self.base + len(self.group):
            return
        self.in_model = True
        try:
            if address == EXEC - 534:
                self.return_os(self.memory_type(self.a(1)))
            elif address == EXEC - 372:
                assert self.a(0) == SAFE
                self.calls.append(('GetMsg', SAFE))
                self.return_os(SAFE + 64 if self.safe_ready else 0)
            elif address == GFX - 198:
                rp = self.a(1)
                assert STACK - 4096 <= rp and rp + 128 <= STACK
                self.uc.mem_write(rp, bytes(128))
                self.uc.mem_write(rp + 24, b'\xff')
                self.calls.append(('InitRastPort', rp))
                self.return_os()
            elif address in (GFX - 606, GFX - 636):
                self.blit(address == GFX - 636)
                self.return_os()
            elif address == GFX - 228:
                assert self.pending_blit and self.calls[-1][0] == 'Blt'
                self.pending_blit = False
                self.calls.append(('WaitBlit',))
                self.return_os()
            else:
                raise AssertionError((self.case, 'execution escaped candidate/services', hex(address)))
        finally:
            self.in_model = False

    def blit(self, masked):
        d, image = self.destination, self.image
        source, rp = self.a(0), self.a(1)
        assert not self.pending_blit and self.get(DB + 20) & 1 == 0
        assert self.get(rp) == 0 and self.get(rp + 4) == BM1
        assert self.read(source, 8) == pack('>HHBBH', image.stride, image.height, 0, image.depth, 0)
        pointers = tuple(self.get(source + 8 + 4 * p) for p in range(8))
        assert pointers == tuple(CHIP + p * image.plane_bytes for p in range(image.depth)) + (0,) * (8 - image.depth)
        sx, sy, dx, dy, width, height, term = (self.d(i) for i in range(7))
        assert all(0 <= value <= 32767 for value in (sx, sy, dx, dy, width, height))
        assert 0 < width and 0 < height
        assert sx + width <= image.width and sy + height <= image.height
        assert dx + width <= d.width and dy + height <= d.height
        assert image.depth == d.depth and d.stride % 2 == 0
        assert term == (0xe0 if masked else 0xc0)
        assert masked == (image.mask is not None)
        if masked:
            assert self.a(2) == CHIP + len(image.planes)
        assert self.read(rp + 24, 1) == b'\xff'
        target = [bytearray(self.read(p, self.physical_bytes)) for p in BACK[:d.depth]]
        source_data = [self.read(p, image.plane_bytes) for p in pointers[:image.depth]]
        visibility = self.read(self.a(2), image.plane_bytes) if masked else None
        for row in range(height):
            for col in range(width):
                ix, iy, ox, oy = sx + col, sy + row, dx + col, dy + row
                src_at, src_bit = iy * image.stride + ix // 8, 128 >> (ix & 7)
                if visibility is not None and not visibility[src_at] & src_bit:
                    continue
                dst_at, dst_bit = oy * d.stride + ox // 8, 128 >> (ox & 7)
                for p in range(d.depth):
                    if source_data[p][src_at] & src_bit:
                        target[p][dst_at] |= dst_bit
                    else:
                        target[p][dst_at] &= 255 ^ dst_bit
        for pointer, raw in zip(BACK, target):
            self.uc.mem_write(pointer, bytes(raw))
        self.calls.append(('Blt', masked, sx, sy, dx, dy, width, height))
        self.pending_blit = True

    def invoke(self, name, registers, *, phase, outputs=()):
        self.phase = phase
        self.uc.mem_write(STACK - 4096 - len(GUARD), GUARD)
        self.uc.mem_write(STACK, pack('>I', STOP) + GUARD)
        for n, register in enumerate(DR + AR[:7]):
            self.uc.reg_write(register, 0x12340000 + n * 2)
        self.uc.reg_write(AR[5], AMOS)
        for register, value in registers.items():
            self.uc.reg_write(register, value & U32)
        saved = {register: self.uc.reg_read(register) for register in DR + AR[:7]
                 if register not in (DR[2], DR[3], *outputs)}
        before_code = self.read(self.base, len(self.group))
        before_bank, before_node = self.read(PAYLOAD, len(self.raw)), self.read(REG_NODE, 28)
        before_chip = self.read(CHIP - len(GUARD), len(self.chip) + 2 * len(GUARD))
        self.uc.reg_write(UC_M68K_REG_SR, 0x2000)
        self.uc.reg_write(AR[7], STACK)
        try:
            self.uc.emu_start(self.labels[name], STOP, count=20_000_000)
        except Exception as exc:
            raise AssertionError((self.case, name, hex(self.uc.reg_read(UC_M68K_REG_PC)),
                                  self.calls[-8:], dict(self.visits))) from exc
        finally:
            self.phase = 'idle'
        assert self.uc.reg_read(UC_M68K_REG_PC) == STOP, (self.case, 'instruction budget')
        assert self.a(7) == STACK + 4 and self.d(2) == 0
        assert all(self.uc.reg_read(r) == value for r, value in saved.items()), (
            self.case, 'ABI', [(r, value, self.uc.reg_read(r)) for r, value in saved.items()
                              if self.uc.reg_read(r) != value])
        assert self.read(STACK - 4096 - len(GUARD), len(GUARD)) == GUARD
        assert self.read(STACK + 4, len(GUARD)) == GUARD
        assert self.read(self.base, len(self.group)) == before_code
        assert self.read(PAYLOAD, len(self.raw)) == before_bank
        assert self.read(REG_NODE, 28) == before_node
        assert self.read(CHIP - len(GUARD), len(self.chip) + 2 * len(GUARD)) == before_chip
        for pointers in (BACK, FRONT):
            for pointer in pointers[:self.destination.depth]:
                assert self.read(pointer - len(GUARD), len(GUARD)) == GUARD
                assert self.read(pointer + self.physical_bytes, len(GUARD)) == GUARD
        assert all(self.read(p, self.physical_bytes) == b'\x6b' * self.physical_bytes
                   for p in FRONT[:self.destination.depth])
        assert self.read(OUT - len(GUARD), len(GUARD)) == GUARD
        assert self.read(OUT + 36, len(GUARD)) == GUARD
        assert not self.pending_blit, 'native painter returned before WaitBlit'
        return signed(self.d(3))

    def resolve(self, want=1):
        self.uc.mem_write(OUT, OUTPUT_FILL)
        assert self.invoke('explicit_image_resolve_entry',
                           {DR[0]: 1, DR[3]: BANK, AR[1]: OUT}, phase='image') == want
        assert self.visits['explicit_image_resolve_entry'] == 1
        if want:
            im = self.image
            expected = (CHIP, CHIP + len(im.planes) if im.mask is not None else 0,
                        im.width, im.height, im.stride, im.depth, im.plane_bytes,
                        CHIP, len(self.chip))
            assert unpack_from('>9I', self.read(OUT, 36)) == expected
            assert self.visits['explicit_bank_lookup_entry'] == 1
        else:
            assert self.read(OUT, 36) == OUTPUT_FILL
        assert not any(c[0] in ('Blt', 'WaitBlit') for c in self.calls)
        assert tuple(self.read(p, self.physical_bytes)
                     for p in BACK[:self.destination.depth]) == self.initial

    def expected_page(self, x, y):
        image, d = self.image, self.destination
        out = [bytearray(data) for data in self.initial]
        # Visit destination coordinates; the OS model instead visits its
        # explicit source/destination rectangle and reads native pointers.
        for ty in range(d.height):
            for tx in range(d.width):
                sx, sy = tx - x, ty - y
                if not (0 <= sx < image.width and 0 <= sy < image.height
                        and image.visible(sx, sy)):
                    continue
                colour, bit = image.colour(sx, sy), 128 >> (tx & 7)
                at = ty * d.stride + tx // 8
                for p in range(d.depth):
                    out[p][at] = ((out[p][at] | bit) if colour & (1 << p)
                                  else (out[p][at] & (255 ^ bit)))
        return tuple(bytes(data) for data in out)

    def paint(self, x, y, *, want=1, safe=False, overrides=None, visible=True):
        im = self.image
        before_flags = self.get(DB + 20)
        registers = ({DR[0]: 1, DR[1]: x, DR[4]: y, DR[3]: BANK}
                     if safe else
                     {AR[0]: CHIP, AR[1]: CHIP + len(im.planes) if im.mask is not None else 0,
                      AR[2]: BM1, AR[3]: DIMS, AR[6]: GFX,
                      DR[0]: x, DR[1]: y, DR[3]: im.stride,
                      DR[4]: im.width, DR[5]: im.height, DR[6]: im.depth,
                      DR[7]: im.plane_bytes})
        registers.update(overrides or {})
        name = 'explicit_safe_blit_entry' if safe else 'private_bob_blit_entry'
        assert self.invoke(name, registers, phase='safe' if safe else 'paint') == want
        paints = [call for call in self.calls if call[0] == 'Blt']
        waits = [call for call in self.calls if call[0] == 'WaitBlit']
        assert len(paints) == len(waits) == int(bool(want and visible)), self.calls
        if want:
            ox = x - im.hotspot_x if safe else x
            oy = y - im.hotspot_y if safe else y
            expected = self.expected_page(ox, oy)
            assert tuple(self.read(p, self.physical_bytes) for p in BACK[:self.destination.depth]) == expected
            if visible:
                assert expected != self.initial, 'fixture needs a changed pixel witness'
        else:
            assert tuple(self.read(p, self.physical_bytes) for p in BACK[:self.destination.depth]) == self.initial
            assert self.get(DB + 20) == before_flags


def image_cases(machine):
    count = 0
    for width, height in ((4097, 3), (32767, 3), (17, 4097), (17, 32767), (17, 5)):
        machine.case = f'IMAGE {width}x{height}'
        machine.reset(make_image(width, height))
        machine.resolve()
        count += 1
    for width, height in ((32768, 3), (17, 32768)):
        machine.case = f'IMAGE refuses signed axis {width}x{height}'
        machine.reset(make_image(width, height))
        machine.resolve(0)
        count += 1
    # Each mutation has an independently valid fixture and no native
    # write permission outside the private stack and output descriptor.
    mutations = (
        ('stride mismatch', lambda m: m.put16(PAYLOAD + 32 + 8, m.image.stride + 2)),
        ('pixel length mismatch', lambda m: m.put(PAYLOAD + 32 + 16, len(m.image.planes) - 2)),
        ('pixel offset underflow', lambda m: m.put(PAYLOAD + 32 + 12, 70)),
        ('pixel offset outside allocation', lambda m: m.put(PAYLOAD + 32 + 12, 72 + len(m.chip))),
        ('mask offset underflow', lambda m: m.put(PAYLOAD + 32 + 20, 70)),
        ('mask end outside allocation', lambda m: m.put(PAYLOAD + 32 + 20, 74 + len(m.image.planes))),
        ('mask length mismatch', lambda m: m.put(PAYLOAD + 32 + 24, m.image.plane_bytes - 2)),
        ('generation drift', lambda m: m.put(PAYLOAD + 24, GENERATION + 1)),
        ('short staged span', lambda m: m.put(REG_NODE + 12, len(m.chip) - 2)),
        ('stale staged identity', lambda m: m.put(REG_NODE + 16, PAYLOAD + 2)),
        ('bad ownership cookie', lambda m: m.put(REG_NODE + 24, COOKIE ^ 1)),
        ('missing Chip last byte', lambda m: m.blocked_memory.append((CHIP + len(m.chip) - 1, CHIP + len(m.chip)))),
        ('Chip address carry', lambda m: (m.put(REG_NODE + 8, 0xfffffff0),
                                          m.extra_chip.append((0xfffffff0, 0x100000000)))),
    )
    for name, mutation in mutations:
        machine.case = 'IMAGE atomic refusal: ' + name
        machine.reset(make_image(4097, 3))
        mutation(machine)
        machine.resolve(0)
        count += 1
    return count


def hotspot_flip_collision_cases(machine):
    count = 0
    for width, height in ((4097, 3), (32767, 3), (17, 4097), (17, 32767)):
        hot = (width - 1, 0) if width > 4096 else (0, height - 1)
        im = make_image(width, height, hot=hot)
        machine.case = f'hotspot last pixel {width}x{height}'
        machine.reset(im)
        assert machine.invoke('p1b_hotspot_origin_entry',
                              {AR[0]: PAYLOAD + 32, AR[3]: DIMS, DR[1]: 0, DR[4]: 0},
                              phase='hotspot', outputs=(DR[1], DR[4])) == 1
        assert (signed(machine.d(1)), signed(machine.d(4))) == (-hot[0], -hot[1])
        count += 1
        # Collision samples the last column/row of the actual Chip mask.
        px, py = width - 1, height - 1
        first = pack('>6i4I', px, py, px + 1, py + 1, 0, 0,
                     width, height, im.stride, CHIP + len(im.planes))
        second = pack('>6i4I', px, py, px + 1, py + 1, px, py, 1, 1, 2, 0)
        machine.uc.mem_write(DESC_A, first)
        machine.uc.mem_write(DESC_B, second)
        for mode, want in ((0, 1), (1, int(im.visible(px, py)))):
            machine.case = f'collision last pixel {width}x{height} mode{mode}'
            before_reads = machine.native_chip_reads
            assert machine.invoke('p2a_pair_entry', {AR[0]: DESC_A, AR[1]: DESC_B, DR[0]: mode},
                                  phase='collision') == want
            assert machine.read(DESC_A, 40) == first and machine.read(DESC_B, 40) == second
            assert (machine.native_chip_reads > before_reads) == bool(mode)
            count += 1
    for width, height in ((32768, 3), (17, 32768)):
        machine.reset(make_image(width, height))
        first = pack('>6i4I', 0, 0, 1, 1, 0, 0, width, height,
                     machine.image.stride, CHIP + len(machine.image.planes))
        second = pack('>6i4I', 0, 0, 1, 1, 0, 0, 1, 1, 2, 0)
        machine.uc.mem_write(DESC_A, first)
        machine.uc.mem_write(DESC_B, second)
        for mode in (0, 1):
            machine.case = f'collision refuses signed axis {width}x{height} mode{mode}'
            assert machine.invoke('p2a_pair_entry',
                                  {AR[0]: DESC_A, AR[1]: DESC_B, DR[0]: mode},
                                  phase='collision') == -1
            assert machine.native_chip_reads == 0
            assert machine.read(DESC_A, 40) == first and machine.read(DESC_B, 40) == second
            count += 1
    for width, height in ((4097, 3), (17, 4097), (32767, 1)):
        im = make_image(width, height)
        for mode in (1, 2, 3):
            machine.case = f'flip {width}x{height} mode{mode}'
            machine.reset(im)
            assert machine.invoke('p2b_planar_orientation_entry',
                                  {AR[0]: CHIP, AR[1]: VARIANT, DR[0]: width,
                                   DR[1]: height, DR[4]: im.depth + 1, DR[5]: mode,
                                   DR[6]: len(machine.chip), DR[7]: len(machine.chip)},
                                  phase='flip') == 1
            assert machine.native_variant_writes > 0 and machine.native_chip_reads > 0
            assert machine.read(VARIANT, len(machine.chip)) == transformed(im, mode)
            assert machine.read(VARIANT - len(GUARD), len(GUARD)) == GUARD
            assert machine.read(VARIANT + len(machine.chip), len(GUARD)) == GUARD
            count += 1
    for width, height in ((32768, 1), (17, 32768)):
        machine.case = f'flip refuses signed axis {width}x{height}'
        im = make_image(width, height)
        machine.reset(im)
        assert machine.invoke('p2b_planar_orientation_entry',
                              {AR[0]: CHIP, AR[1]: VARIANT, DR[0]: width,
                               DR[1]: height, DR[4]: im.depth + 1, DR[5]: 3,
                               DR[6]: len(machine.chip), DR[7]: len(machine.chip)},
                              phase='flip') == 0
        assert machine.native_variant_writes == machine.native_chip_reads == 0
        assert machine.read(VARIANT, len(machine.chip)) == b'\xa7' * len(machine.chip)
        count += 1
    return count


def painter_cases(machine):
    count = 0
    cases = (
        ('image width4097', make_image(4097, 3), Destination(), -4088, 1),
        ('image width32767', make_image(32767, 3), Destination(), -32760, 1),
        ('image height4097', make_image(17, 4097), Destination(), 0, -4094),
        ('image height32767', make_image(17, 32767), Destination(), 0, -32764),
        ('logical width4097', make_image(17, 3), Destination(4097, 5, 518, 5), 4090, 1),
        ('logical height4097', make_image(17, 5), Destination(17, 4097, 6, 4097), 0, 4094),
        ('logical width32767', make_image(17, 3), Destination(32767, 3, 4096, 3), 32760, 0),
        ('logical height32767', make_image(17, 5), Destination(17, 32767, 6, 32767), 0, 32764),
        ('maximum padded stride', make_image(17, 3), Destination(17, 3, 28670, 3), 1, 0),
        ('physical Rows65535', make_image(17, 3), Destination(17, 3, 6, 65535), 1, 0),
        ('opaque clipping', make_image(31, 9, masked=False), Destination(), -7, -3),
    )
    for name, im, destination, x, y in cases:
        machine.case = 'painter: ' + name
        machine.reset(im, destination)
        machine.paint(x, y)
        count += 1
    for name, destination, overrides in (
        ('stride28672', Destination(17, 3, 28672, 3), {}),
        ('odd stride28669', Destination(17, 3, 28669, 3), {}),
        ('odd stride7', Destination(17, 3, 7, 3), {}),
        ('depth mismatch', Destination(17, 5, 6, 5, 1), {}),
        ('logical width32768', Destination(32768, 3, 4096, 3), {}),
        ('logical height32768', Destination(17, 32768, 6, 32768), {}),
        ('source stride mismatch', Destination(), {DR[3]: 6}),
        ('source plane span mismatch', Destination(), {DR[7]: 22}),
        ('source width32768', Destination(), {DR[4]: 32768}),
        ('source height32768', Destination(), {DR[5]: 32768}),
    ):
        machine.case = 'painter atomic refusal: ' + name
        machine.reset(make_image(17, 5), destination)
        machine.paint(0, 0, want=0, overrides=overrides)
        count += 1
    for ready in (False, True):
        machine.case = 'Safe pending, reply=' + str(ready)
        machine.reset(make_image(4097, 3, hot=(4094, 0)))
        machine.safe_ready = ready
        machine.put(DB + 20, 3)
        machine.paint(0, 1, safe=True, want=int(ready))
        assert [c for c in machine.calls if c[0] == 'GetMsg'] == [('GetMsg', SAFE)]
        assert machine.get(DB + 20) == (2 if ready else 3), 'Safe must preserve Disp'
        count += 1
    machine.case = 'Safe depth mismatch before message consumption'
    machine.reset(make_image(17, 5), Destination(depth=1))
    machine.put(DB + 20, 3)
    machine.paint(0, 0, safe=True, want=0)
    assert not any(c[0] == 'GetMsg' for c in machine.calls)
    count += 1
    return count


def run(image: bytes, info: dict, geometry_report: dict) -> int:
    group, _bridge = authenticate(image, info)
    assert sha256(group).hexdigest() == geometry_report['bob_sha256']
    assert (geometry_report['max_axis'], geometry_report['compact_stride'],
            geometry_report['destination_stride'], geometry_report['physical_rows']) == (
                32767, 4096, 28670, 65535)
    assert geometry_report['destination_stride_even'] is True
    symbols = geometry_report['symbols']
    assert all(name in symbols for name in REQUIRED), set(REQUIRED) - symbols.keys()
    assert all(isinstance(symbols[name], int) and symbols[name] % 2 == 0
               and 0 <= symbols[name] < len(group) for name in REQUIRED)
    assert symbols['explicit_image_resolve_entry'] == info['bob_callbacks']['IMAGE']
    assert symbols['explicit_bank_lookup_entry'] == info['bob_callbacks']['LOOKUP']
    assert len(group) == info['bob_unit_bytes']
    counts = []
    for base in (0x10000, 0x50000):
        machine = Machine(group, info, symbols, base)
        parts = (image_cases(machine), hotspot_flip_collision_cases(machine), painter_cases(machine))
        counts.append(parts)
        print('G5_BOB_GEOMETRY_LIMITS_PLACEMENT_PASS', hex(base),
              'IMAGE', parts[0], 'hotspot_flip_collision', parts[1],
              'painter_safe', parts[2], flush=True)
        del machine
    assert counts == [(20, 27, 24), (20, 27, 24)], counts
    total = sum(map(sum, counts))
    assert total == 142
    print('G5_BOB_GEOMETRY_LIMITS_MC68020_PASS', total,
          'candidate_sha256', sha256(image).hexdigest(),
          'real native entries; AMOS/Exec/graphics models; no rebuild', flush=True)
    return total
