#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Independent G5 AGAPIC fixture codec and complete public MC68020 machine.

Musashi executes the supplied AP20 image, including its real dispatchers and
RLE/BFINS bodies. Only AMOS bank and AmigaOS services are modeled. The direct
layout places JSR.L public callers separately; neither layout runs AMOS Compiler.
No production emitter, historical parser, library or bank file is modified.
"""
from __future__ import annotations

from dataclasses import dataclass
from struct import pack, unpack_from

from machine68k import CPUType, Machine, Register

from amos_link_test_support import main_table, relocate
from amos_main_abi import declarations
from audit_ap20 import walk_tokens
from compiler_relocation import RBSR, unpack_ap20


EXEC, GFX = 0x20000, 0x24000
STATE, AMOS, DB, SB0, SB1 = 0x50000, 0x51000, 0x53000, 0x54000, 0x54100
BITMAP0, BITMAP1, SCREEN, COLORMAP = 0x55000, 0x55100, 0x56000, 0x57000
ARGS, SAFE, SAFE_MSG, STOP, STACK = 0x58000, 0x59000, 0x59100, 0x1800, 0xF00000
MODE = 0x00021000
CANARY = bytes.fromhex('e31d72a64fb980c55aa503966cc63ff0')
HEADER = '>6s7H3I'
MAX_PIXELS, MAX_BYTES = 4 * 1024 * 1024, 16 * 1024 * 1024
PUBLIC_NAMES = (
    'aga image draw', 'aga image capture', 'aga bank image draw',
    'aga image region', 'aga bank image info', 'aga bank image capture',
    'aga bob batch', 'aga bank palette apply', 'aga bank palette fade',
)


@dataclass(frozen=True)
class Image:
    version: int
    width: int
    height: int
    depth: int
    pixels: bytes
    mask: bytes | None
    palette: bytes | None
    mode_id: int | None


def encode_image(width, height, depth, pixels, mask=None, *, version=1,
                 mode_id=MODE, palette=None):
    """Literal-packet fixture writer, independent of production/native codecs."""
    assert 1 <= width <= 65535 and 1 <= height <= 65535
    assert 1 <= depth <= 8 and width * height <= MAX_PIXELS
    assert len(pixels) == width * height and max(pixels) < 1 << depth
    assert mask is None or (len(mask) == len(pixels) and set(mask) <= {0, 1})
    assert version in (1, 2)
    group_bytes = 2 * (depth + (mask is not None))
    if version == 2:
        assert 0 < mode_id < 0xffffffff
        if palette is None:
            palette = bytes((n * 11 + 7) & 255 for n in range(3 * (1 << depth)))
        assert len(palette) == 3 * (1 << depth)
        table = (64 + len(palette) + 3) & -4
        extra = (pack('>IHHIII3I', mode_id, 1 << depth, 1, 64,
                      len(palette), 64, 0, 0, 0) + palette
                 + bytes(table - 64 - len(palette)))
    else:
        table, extra = 32, b''
    stream = table + 4 * (height + 1)
    offsets, rows = [stream], []
    for y in range(height):
        groups = []
        for x0 in range(0, width, 16):
            words = [0] * (depth + (mask is not None))
            for bit in range(min(16, width - x0)):
                at = y * width + x0 + bit
                if mask is not None and mask[at]:
                    words[0] |= 0x8000 >> bit
                for plane in range(depth):
                    if pixels[at] & (1 << plane):
                        words[plane + (mask is not None)] |= 0x8000 >> bit
            groups.append(pack('>' + 'H' * len(words), *words))
        row = b''.join(bytes((len(groups[pos:pos + 128]) - 1,))
                       + b''.join(groups[pos:pos + 128])
                       for pos in range(0, len(groups), 128))
        rows.append(row)
        offsets.append(offsets[-1] + len(row))
    assert offsets[-1] <= MAX_BYTES
    return (pack(HEADER, b'AGAPIC', version,
                 int(mask is not None) | (2 if version == 2 else 0), 1,
                 width, height, depth, group_bytes, table, stream, offsets[-1])
            + extra + pack('>' + 'I' * len(offsets), *offsets) + b''.join(rows))


def decode_image(raw):
    """Strict fixture reader for native capture results, including RLE repeats."""
    assert 32 <= len(raw) <= MAX_BYTES
    magic, version, flags, codec, width, height, depth, group_bytes, table, stream, total = (
        unpack_from(HEADER, raw))
    assert magic == b'AGAPIC' and version in (1, 2) and codec == 1
    assert flags in ((0, 1) if version == 1 else (2, 3))
    assert 1 <= width <= 65535 and 1 <= height <= 65535
    assert 1 <= depth <= 8 and width * height <= MAX_PIXELS
    masked = flags & 1
    assert group_bytes == 2 * (depth + masked) and total == len(raw)
    palette = mode_id = None
    if version == 2:
        mode_id, count, fmt, poff, pbytes, hbytes, r0, r1, r2 = unpack_from('>IHHIII3I', raw, 32)
        assert 0 < mode_id < 0xffffffff
        assert (count, fmt, poff, pbytes, hbytes, r0, r1, r2) == (
            1 << depth, 1, 64, 3 * (1 << depth), 64, 0, 0, 0)
        assert table == (64 + pbytes + 3) & -4
        palette = raw[64:64 + pbytes]
        assert not any(raw[64 + pbytes:table])
    else:
        assert table == 32
    assert stream == table + 4 * (height + 1) and stream < total
    offsets = unpack_from('>' + 'I' * (height + 1), raw, table)
    assert offsets[0] == stream and offsets[-1] == total
    assert all(a < b for a, b in zip(offsets, offsets[1:]))
    pixels = bytearray(width * height)
    mask = bytearray(width * height) if masked else None
    groups_per_row = (width + 15) // 16
    for y in range(height):
        at, end, groups = offsets[y], offsets[y + 1], []
        while at < end:
            control = raw[at]
            at += 1
            count = (control & 127) + 1
            assert len(groups) + count <= groups_per_row
            if control & 128:
                assert at + group_bytes <= end
                groups.extend([raw[at:at + group_bytes]] * count)
                at += group_bytes
            else:
                assert at + count * group_bytes <= end
                groups.extend(raw[p:p + group_bytes] for p in
                              range(at, at + count * group_bytes, group_bytes))
                at += count * group_bytes
        assert at == end and len(groups) == groups_per_row
        for group, encoded in enumerate(groups):
            words = unpack_from('>' + 'H' * (depth + masked), encoded)
            for bit in range(16):
                x = 16 * group + bit
                values = [(word >> (15 - bit)) & 1 for word in words]
                if x >= width:
                    assert not any(values), ('nonzero row padding', y, x)
                    continue
                pixels[y * width + x] = sum(v << p for p, v in enumerate(values[masked:]))
                if mask is not None:
                    mask[y * width + x] = values[0]
    return Image(version, width, height, depth, bytes(pixels),
                 None if mask is None else bytes(mask), palette, mode_id)


def plane_pixels(planes, width, height, stride):
    return bytes(sum(((data[y * stride + x // 8] >> (7 - x % 8)) & 1) << p
                     for p, data in enumerate(planes))
                 for y in range(height) for x in range(width))


def paint(original, image, *, x, y, mode, width, height, stride,
          sx=0, sy=0, w=None, h=None):
    """Pixel oracle, preserving every physical padding bit and byte."""
    w, h = image.width if w is None else w, image.height if h is None else h
    assert 0 <= sx < image.width and 0 <= sy < image.height
    assert 0 < w <= image.width - sx and 0 < h <= image.height - sy
    assert not mode or image.mask is not None
    result = [bytearray(data) for data in original]
    for iy in range(max(0, -y), min(h, height - y)):
        for ix in range(max(0, -x), min(w, width - x)):
            source = (sy + iy) * image.width + sx + ix
            if mode and not image.mask[source]:
                continue
            pixel = image.pixels[source]
            offset, bit = (y + iy) * stride + (x + ix) // 8, 128 >> ((x + ix) % 8)
            for plane, data in enumerate(result):
                data[offset] = ((data[offset] | bit) if pixel & (1 << plane)
                                else (data[offset] & (255 ^ bit)))
    return tuple(bytes(data) for data in result)


class _MemoryAdapter:
    """Only adapt established AP20 relocation fixture memory access."""
    def __init__(self, mem):
        self.mem = mem

    def mem_write(self, address, data):
        self.mem.w_block(address, data)

    def mem_read(self, address, size):
        return self.mem.r_block(address, size)


class PublicMachine:
    def __init__(self, image, layout='runtime', *, width=65, height=47,
                 depth=4, stride=None, rows=None, pending=0, safe_ready=True,
                 mode_id=MODE, front=0):
        assert layout in ('runtime', 'direct')
        assert 1 <= width <= 32767 and 1 <= height <= 32767 and 1 <= depth <= 8
        self.width, self.height, self.depth = width, height, depth
        self.stride = ((width + 15) // 16) * 2 + 4 if stride is None else stride
        self.rows = height + 2 if rows is None else rows
        self.plane_size = self.stride * self.rows
        assert self.stride % 2 == 0 and self.stride >= 2 * ((width + 15) // 16)
        assert height <= self.rows <= 65535 and self.plane_size * depth < 0x400000 - 4096
        self.layout, self.mode_id = layout, mode_id
        self.palette = bytes((n * 11 + 7) & 255 for n in range(3 * (1 << depth)))
        self.safe_ready, self.front = safe_ready, front
        self.m = Machine(CPUType.M68020, 32 * 1024)
        self.mem, self.cpu = self.m.mem, self.m.cpu
        self.mem.w32(0, STACK)
        self.mem.w32(4, 0x100000)
        self.cpu.execute(self.cpu.pulse_reset())
        self.mem.w32(4, EXEC)
        self.mem.w16(EXEC + 0x128, 2)
        self.end = self.m.create_execute_end('g5-public-return')
        self._trap(STOP, lambda _op, _pc: self.end)
        self.banks, self.bank_sizes, self.buffers = {}, {}, {}
        self.bank_next, self.buffer_next = 0x1000000, 0xD00000
        self.bank_guards, self.buffer_guards = [], []
        self.alloc_fail = self.reserve_fail = self.late_collision = False
        self.reserve_overflow = False
        self.invalid_mem_at = 0
        self.calls = []
        self.alloc_count = self.free_count = self.reserve_count = 0
        self.change_count = self.erase_count = self.type_calls = self.getmsg_calls = 0
        self.mode_calls = self.rgb_calls = 0
        adapter = _MemoryAdapter(self.mem)
        table, names = main_table(adapter)
        for index, name, *_ in declarations():
            if name in ('Bnk.GetAdr', 'Bnk.Reserve', 'Bnk.Eff', 'Bnk.Change'):
                self._trap(table[index], lambda _op, _pc, n=name: self._bank_service(n))
        for base, offset, action in (
            (EXEC, -534, 'type'), (EXEC, -372, 'safe'),
            (EXEC, -684, 'alloc'), (EXEC, -690, 'free'),
            (GFX, -792, 'mode'), (GFX, -900, 'palette'),
            (GFX, -228, 'waitblit'),
        ):
            self._trap(base + offset, lambda _op, _pc, name=action: self._os_service(name))
        tokens, parts, _ = unpack_ap20(image)
        self.parts = parts
        self.addresses = {}
        cursor = 0x100000 if layout == 'runtime' else 0x200000
        for i, part in enumerate(parts):
            self.addresses[i] = cursor
            cursor += len(part)
        for i, part in enumerate(parts):
            if part:
                self.mem.w_block(self.addresses[i], relocate(part, self.addresses[i], self.addresses, adapter))
        self.entries, self.routes = {}, {}
        rows_tokens = list(walk_tokens(tokens))
        for n, name in enumerate(PUBLIC_NAMES):
            row, = [r for r in rows_tokens if r['name'] == name]
            index = row['function']
            stub = parts[index]
            assert stub[:2] == RBSR and stub[6:8] == b'\x4e\x75'
            group, offset = unpack_from('>HH', stub, 2)
            self.routes[name] = (index, group, offset, row['signature'])
            if layout == 'runtime':
                entry = self.addresses[index]
            else:
                entry = 0x180000 + n * 0x20
                self.mem.w_block(entry, pack('>HIH', 0x4eb9, self.addresses[group], offset) + b'\x4e\x75')
            self.entries[name] = entry
        self.mem.w32(AMOS + 456, STATE)
        for offset, value in ((0, SCREEN), (8, GFX), (12, width), (16, height),
                              (20, 1 << depth), (24, mode_id), (28, depth), (32, DB)):
            self.mem.w32(STATE + offset, value)
        for offset, value in ((0, SB0), (4, SB1), (8, front), (12, SAFE), (20, pending)):
            self.mem.w32(DB + offset, value)
        self.mem.w32(SB0, BITMAP0)
        self.mem.w32(SB1, BITMAP1)
        self.mem.w32(SCREEN + 48, COLORMAP)
        self.mem.w16(COLORMAP + 2, 1 << depth)
        self.backplanes, self.frontplanes = [], []
        spacing = (self.plane_size + 63) & -16
        for p in range(depth):
            back, shown = 0x400020 + p * spacing, 0x800020 + p * spacing
            self.backplanes.append(back)
            self.frontplanes.append(shown)
            self.mem.w_block(back, bytes((p * 29 + i * 17 + 0xa5) & 255
                                         for i in range(self.plane_size)))
            self.mem.w_block(shown, b'\x33' * self.plane_size)
            for pointer in (back, shown):
                self.mem.w_block(pointer - 16, CANARY)
                self.mem.w_block(pointer + self.plane_size, CANARY)
        for bitmap, pointers in ((BITMAP0, self.frontplanes if front == 0 else self.backplanes),
                                 (BITMAP1, self.backplanes if front == 0 else self.frontplanes)):
            self.mem.w_block(bitmap, pack('>HHBBH', self.stride, self.rows, 0, depth, 0))
            for p, pointer in enumerate(pointers):
                self.mem.w32(bitmap + 8 + 4 * p, pointer)
        self.front_before = self.page(front=True)
        self.memory_counts = {'page_reads': 0, 'page_writes': 0,
                              'bank_reads': 0, 'bank_writes': 0,
                              'temp_reads': 0, 'temp_writes': 0,
                              'bfextu_model_overfetch': 0,
                              'bfins_model_overread': 0,
                              'bfins_model_overwrite': 0}
        # Musashi's CPU memory trace excludes host fixture writes. Watch the
        # entire data zones, including canaries and gaps, not just allocations.
        self.mem.set_trace_func(self._memory_access)
        self.mem.set_trace_mode(1)

    def _memory_access(self, access, size_code, address, value):
        size = 1 << size_code
        if 0x400000 <= address < 0xC00000:
            allowed = self.backplanes + ([] if access == 'W' else self.frontplanes)
            spans = [(pointer, self.plane_size) for pointer in allowed]
            self._assert_span(access, address, size, value, spans, 'page')
            self.memory_counts['page_writes' if access == 'W' else 'page_reads'] += 1
        elif 0xD00000 <= address < 0xE00000:
            self._assert_span(access, address, size, value, self.buffers.items(), 'temporary')
            self.memory_counts['temp_writes' if access == 'W' else 'temp_reads'] += 1
        elif 0x1000000 <= address < 0x2000000:
            spans = [(pointer - 24, count + 24) for pointer, count in self.bank_sizes.items()]
            self._assert_span(access, address, size, value, spans, 'bank')
            self.memory_counts['bank_writes' if access == 'W' else 'bank_reads'] += 1

    def _assert_span(self, access, address, size, value, spans, zone):
        spans = tuple(spans)
        if any(pointer <= address and address + size <= pointer + count
               for pointer, count in spans):
            return
        # Pinned machine68k0.4.0/Musashi m68k_in.c: BFEXTU memory
        # (2732-2776) always calls read_32(ea); BFINS memory (2910-2981)
        # always reads/writes32, even for a one-bit field. Validate the
        # *logical operand* extent for these two register-indirect opcodes.
        # This is explicitly not a statement about physical68020 bus cycles.
        pc = self.cpu.r_pc() - 4
        opcode, extension = self.mem.r16(pc), self.mem.r16(pc + 2)
        kind = opcode & 0xfff8
        native_pc = any(start <= pc and pc + 4 <= start + len(self.parts[i])
                        for i, start in self.addresses.items())
        eligible = (size == 4 and native_pc and
                    ((kind == 0xe9d0 and access == 'R') or
                     (kind == 0xefd0 and zone == 'page')))
        if eligible:
            offset = (extension >> 6) & 31
            if extension & 0x800:
                offset = self.d(offset & 7)
                if offset & 0x80000000:
                    offset -= 0x100000000
            width = self.d(extension & 7) if extension & 0x20 else extension & 31
            width = ((width - 1) & 31) + 1
            effective = self.a(opcode & 7) + offset // 8
            logical_bytes = ((offset & 7) + width + 7) // 8
            if address == effective and logical_bytes < size and any(
                    pointer <= address and address + logical_bytes <= pointer + count
                    for pointer, count in spans):
                if access == 'W':
                    before = bytes(self.mem.r_block(address, size))
                    after = value.to_bytes(size, 'big')
                    assert after[logical_bytes:] == before[logical_bytes:], (
                        'BFINS model changed bytes beyond logical field', hex(pc))
                counter = ('bfextu_model_overfetch' if kind == 0xe9d0 else
                           'bfins_model_overwrite' if access == 'W' else 'bfins_model_overread')
                self.memory_counts[counter] += 1
                return
        raise AssertionError((zone, 'CPU span', access, hex(address), size, hex(pc)))

    def _trap(self, address, callback):
        ident = self.m.traps.alloc(callback)
        self.mem.w16(address, 0xa000 | ident)

    def d(self, n):
        return self.cpu.r_reg(getattr(Register, 'D' + str(n)))

    def a(self, n):
        return self.cpu.r_reg(getattr(Register, 'A' + str(n)))

    def _return(self, value=0, pointer=None):
        sp = self.cpu.r_sp()
        self.cpu.w_sp(sp + 4)
        self.cpu.w_pc(self.mem.r32(sp))
        self.cpu.w_reg(Register.D0, value & 0xffffffff)
        self.cpu.w_reg(Register.D1, 0xdeadbeef)
        self.cpu.w_reg(Register.A0, 0xbad000 if pointer is None else pointer)
        self.cpu.w_reg(Register.A1, 0xbad100 if pointer is None else pointer)

    def bank(self, number, payload, name=b'AGAPIC  ', flags=1):
        assert number not in self.banks and len(name) == 8
        size = len(payload)
        node = self.bank_next + 16
        self.bank_next += (size + 24 + 63) & -16
        assert self.bank_next < 0x2000000
        pointer = node + 24
        self.mem.w_block(node - 16, CANARY)
        self.mem.w_block(node, pack('>IIIHH8s', 0, size + 16, number, flags, 0, name))
        self.mem.w_block(pointer, payload)
        self.mem.w_block(pointer + size, CANARY)
        self.banks[number], self.bank_sizes[pointer] = pointer, size
        self.bank_guards.append((node - 16, pointer + size))
        return pointer

    def bank_bytes(self, number):
        pointer = self.banks[number]
        return bytes(self.mem.r_block(pointer, self.bank_sizes[pointer]))

    def _bank_service(self, name):
        assert self.a(5) == AMOS
        self.calls.append((name, self.d(0)))
        if name == 'Bnk.GetAdr':
            pointer = self.banks.get(self.d(0), 0)
            self._return(self.mem.r16(pointer - 12) if pointer else self.d(0), pointer=pointer)
        elif name == 'Bnk.Reserve':
            self.reserve_count += 1
            number, size, flags = self.d(0), self.d(2), self.d(1)
            assert number not in self.banks, ('destructive Reserve', number)
            assert 32 <= size <= MAX_BYTES and flags == 1
            assert bytes(self.mem.r_block(self.a(0), 8)) == b'AGAPIC  '
            if self.reserve_fail:
                pointer = 0
            elif self.reserve_overflow:
                pointer = 0xfffffff0
                self.banks[number] = pointer
            else:
                pointer = self.bank(number, bytes(size))
            self._return(pointer, pointer=pointer)
        elif name == 'Bnk.Eff':
            self.erase_count += 1
            pointer = self.banks.pop(self.d(0))
            self.bank_sizes.pop(pointer, None)
            self._return()
        elif name == 'Bnk.Change':
            self.change_count += 1
            self._return()

    def _os_service(self, name):
        self.calls.append((name, self.d(0)))
        if name == 'type':
            self.type_calls += 1
            address = self.a(1)
            valid = any(pointer - 24 <= address < pointer + size
                        for pointer, size in self.bank_sizes.items())
            if self.type_calls == self.invalid_mem_at:
                valid = False
            self._return(int(valid))
        elif name == 'safe':
            self.getmsg_calls += 1
            assert self.a(0) == SAFE
            self._return(SAFE_MSG if self.safe_ready else 0)
        elif name == 'alloc':
            self.alloc_count += 1
            size = self.d(0)
            assert 0 < size < 0x40000 and self.d(1) == 1
            pointer = 0
            if not self.alloc_fail:
                pointer = self.buffer_next + 16
                self.buffer_next += (size + 47) & -16
                assert self.buffer_next < 0xE00000
                self.buffers[pointer] = size
                self.mem.w_block(pointer - 16, CANARY)
                self.mem.w_block(pointer, bytes(size))
                self.mem.w_block(pointer + size, CANARY)
                self.buffer_guards.append((pointer - 16, pointer + size))
            if self.late_collision and 11 not in self.banks:
                self.bank(11, b'FOREIGN!', name=b'FOREIGN ')
            self._return(pointer)
        elif name == 'free':
            self.free_count += 1
            assert self.a(1) in self.buffers, ('unknown FreeVec', hex(self.a(1)))
            self.buffers.pop(self.a(1))
            self._return()
        elif name == 'mode':
            self.mode_calls += 1
            assert self.a(0) == SCREEN + 44 and self.a(6) == GFX
            self._return(self.mode_id)
        elif name == 'palette':
            self.rgb_calls += 1
            assert self.a(0) == COLORMAP and self.a(6) == GFX
            assert self.d(0) == 0 and self.d(1) == 1 << self.depth
            pointer = self.a(1)
            assert any(p <= pointer and pointer + 4 * len(self.palette) <= p + size
                       for p, size in self.buffers.items())
            self.mem.w_block(pointer, b''.join(pack('>I', value * 0x01010101)
                                             for value in self.palette))
            self._return()
        elif name == 'waitblit':
            self._return()
        else:
            raise AssertionError(name)

    def page(self, front=False):
        return tuple(bytes(self.mem.r_block(pointer, self.plane_size))
                     for pointer in (self.frontplanes if front else self.backplanes))

    def guard_ok(self):
        for pointer in self.backplanes + self.frontplanes:
            assert bytes(self.mem.r_block(pointer - 16, 16)) == CANARY
            assert bytes(self.mem.r_block(pointer + self.plane_size, 16)) == CANARY
        for first, last in self.bank_guards + self.buffer_guards:
            assert bytes(self.mem.r_block(first, 16)) == CANARY
            assert bytes(self.mem.r_block(last, 16)) == CANARY
        assert self.page(front=True) == self.front_before, 'displayed front page changed'

    def call(self, name, last, stack_args=(), *, cycles=250_000_000):
        for i, value in enumerate(stack_args):
            self.mem.w32(ARGS + i * 4, value & 0xffffffff)
        preserved = {getattr(Register, 'D' + str(i)): 0x11220000 + i
                     for i in (0, 1, 4, 5, 6, 7)}
        preserved.update({getattr(Register, 'A' + str(i)): 0x37000 + i * 256
                          for i in (0, 1, 2, 4, 6)})
        preserved[Register.A5] = AMOS
        for reg, value in preserved.items():
            self.cpu.w_reg(reg, value)
        self.cpu.w_reg(Register.A3, ARGS)
        self.cpu.w_reg(Register.D2, 0xfeed1234)
        self.cpu.w_reg(Register.D3, last & 0xffffffff)
        self.mem.w32(STACK, STOP)
        self.cpu.w_sp(STACK)
        self.cpu.w_pc(self.entries[name])
        result = self.m.execute(cycles)
        assert result.result is self.end, (name, hex(self.cpu.r_pc()), result, self.calls[-12:])
        assert self.cpu.r_sp() == STACK + 4, (name, 'A7')
        assert self.a(3) == ARGS + 4 * len(stack_args), (name, 'A3', hex(self.a(3)))
        assert self.d(2) == 0, (name, 'integer return')
        for reg, value in preserved.items():
            assert self.cpu.r_reg(reg) == value, (name, 'ABI', reg, hex(self.cpu.r_reg(reg)), hex(value))
        self.guard_ok()
        value = self.d(3)
        return value if value < 0x80000000 else value - 0x100000000

    def close(self):
        self.m.cleanup()
