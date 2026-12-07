#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 P11: real public Bob creation, painting, mixed queries and teardown.

Every Bob service and B8 snapshot/restore loop executes the candidate's
MC68020 bytes. Only AMOS Main and AmigaOS library services are modeled.
The graphics Blt* model implements planar pixels; it is not DMA, scanout,
real AmigaOS, AMOS Runtime/Compiler, or a full Gate A qualification.
"""
from __future__ import annotations

import gc
from collections import Counter
from dataclasses import dataclass
from struct import pack, unpack_from

from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import (
    UC_M68K_REG_PC, UC_M68K_REG_SR,
    UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2, UC_M68K_REG_D3,
    UC_M68K_REG_D4, UC_M68K_REG_D5, UC_M68K_REG_D6, UC_M68K_REG_D7,
    UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2, UC_M68K_REG_A3,
    UC_M68K_REG_A4, UC_M68K_REG_A5, UC_M68K_REG_A6, UC_M68K_REG_A7,
)

from audit_ap20 import walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, unpack_ap20
from m19_p0a_multi_bob_abk import parse_payload
from m19_p0c_program_end_bridge_emit import AGA_END_OFF
from test_m19_g4_sprite_commands_cpu import Commands, intersection, EMPTY
from test_m19_g4_sprite_lifecycle_cpu import entry_receipt
from test_m19_s1p1c_amos_bank_commit import CODE, AMOS, EXEC, STACK, HEAD
from test_m19_s1p1c_pipeline import GFX, SCREEN
from test_m19_s1p2i_gate_a import GROUP, STATE, INTUI


DR = (UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2, UC_M68K_REG_D3,
      UC_M68K_REG_D4, UC_M68K_REG_D5, UC_M68K_REG_D6, UC_M68K_REG_D7)
AR = (UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2, UC_M68K_REG_A3,
      UC_M68K_REG_A4, UC_M68K_REG_A5, UC_M68K_REG_A6, UC_M68K_REG_A7)
DB, SB0, SB1, BM0, BM1 = 0x143000, 0x144000, 0x145000, 0x146000, 0x147000
SAFE, DISP, ARGS, STUBS, STOP = 0x148000, 0x149000, 0x18f000, 0x190000, 0x1f0000
WINDOW = 0x14a000
CANARY = bytes.fromhex('a55a73c19d82460f')
BOB_BANK = 30
BOB_NAMES = (
    'aga bob bank', 'get aga bob', 'make aga bob mask', 'aga bob',
    'aga bob off', 'aga bob update', 'aga bob clear', 'aga bob flip',
    'aga limit bob', 'aga x bob', 'aga y bob', 'aga i bob',
    'aga bob bank free', 'aga swap', 'aga screen close',
)


@dataclass(frozen=True)
class BobView:
    image: object
    x: int
    y: int
    mode: int = 0
    clip: tuple | None = None

    @property
    def origin(self):
        im = self.image
        hx = im.width - 1 - im.hotspot_x if self.mode & 1 else im.hotspot_x
        hy = im.height - 1 - im.hotspot_y if self.mode & 2 else im.hotspot_y
        return self.x - hx, self.y - hy

    def rectangle(self, screen):
        ox, oy = self.origin
        r = (ox, oy, ox + self.image.width, oy + self.image.height)
        return intersection(r, intersection(screen, self.clip or screen))

    def source(self, x, y):
        ox, oy = self.origin
        sx, sy = x - ox, y - oy
        if self.mode & 1:
            sx = self.image.width - 1 - sx
        if self.mode & 2:
            sy = self.image.height - 1 - sy
        return sx, sy

    def opaque(self, x, y):
        sx, sy = self.source(x, y)
        im = self.image
        return im.mask is None or bool(im.mask[sy * im.stride + sx // 8] &
                                       (128 >> (sx % 8)))

    def bit(self, x, y, plane):
        sx, sy = self.source(x, y)
        im = self.image
        pos = plane * im.stride * im.height + sy * im.stride + sx // 8
        return bool(im.planes[pos] & (128 >> (sx % 8)))


class ActiveBobs(Commands):
    """Use intact G4 native units; add OS services, not native Bob mocks."""

    def bob_setup(self):
        # Mixed's historical fixture writes fake identity/image/context.
        # Real public Bob commands must establish all of that themselves.
        pass

    def bob_callback(self, _uc, _address, _size, name):
        # Hooks inherited from Mixed now only observe real instructions.
        if hasattr(self, 'bob_native_visits'):
            self.bob_native_visits[name] += 1

    def __init__(self, image, info, placement, width, height, colors):
        self.active_model_ready = False
        self.SOURCE_SYMBOLS = info['source_symbols']
        layout = 'runtime' if placement == 'runtime' else 'compiled'
        super().__init__(image, info, layout, 16, 40, placement)
        self.info = info
        self.bob_native_visits = Counter()
        self.bob_os = []
        self.bob_allocations = {}
        self.bob_frees = []
        self.fast_next = 0xb00000
        self.chip_next = 0xa00000
        self.queue = {SAFE: 0, DISP: 0}
        self.pending_blit = False
        self.allow_safe = True
        self.fail_alloc = False
        self.swap_accept = True
        self.closed_buffers = []
        self.closed_ports = []
        self.db_live = False
        self.paint_blits = []
        self.bob_main_calls = []
        self.native_page_writes = 0
        self.native_page_reads = 0
        self.uc.mem_map(0x400000, 0xc00000)
        self.put16(EXEC + 0x128, self.word(EXEC + 0x128) | 2)
        # R88 Open uses graphics ChipRevBits0, as does its established OS fixture.
        self.uc.mem_write(GFX + 236, b'\x0c')
        tokens, parts, _ = unpack_ap20(image)
        group = info['bob_group']
        assert self.read(self.bob_base, len(parts[group])) == parts[group]
        self.bob_end = self.bob_base + len(parts[group])
        self.bob_pseudos = {}
        for base, unit in ((self.bob_base, parts[group]),
                           (GROUP, parts[info['core_group']])):
            for at in range(0, len(unit) - 5, 2):
                if unit[at:at + 4] == bytes.fromhex('fe11f700'):
                    ident = unpack_from('>H', unit, at + 4)[0]
                    self.bob_pseudos[base + at] = ident
        assert self.bob_pseudos
        self.bob_entries = {}
        rows = list(walk_tokens(tokens))
        for n, name in enumerate(BOB_NAMES):
            row, = [r for r in rows if r['name'] == name]
            role = 'instruction' if row['signature'].startswith('I') else 'function'
            index = row[role]
            stub = parts[index]
            assert stub[:2] == RBSR and unpack_from('>H', stub, 2)[0] == group
            offset = unpack_from('>H', stub, 4)[0]
            assert 0 <= offset < len(parts[group]) - len(DISPATCH_V2)
            if layout == 'runtime':
                pc = self.bob_base - sum(map(len, parts[index:group]))
                delta = self.bob_base - (pc + 2)
                assert index < group and -32768 <= delta <= 32767
                raw = pack('>Hh', 0x6100, delta) + stub[4:]
            else:
                pc = STUBS + 0x20 * n
                raw = pack('>HIH', 0x4eb9, self.bob_base, offset) + b'\x4e\x75'
            self.uc.mem_write(pc, raw)
            self.bob_entries[name] = pc
        for n, name in enumerate(('aga screen open', 'aga double buffer')):
            row, = [r for r in rows if r['name'] == name]
            index = row['function']
            stub = parts[index]
            core_group, offset = unpack_from('>HH', stub, 2)
            assert stub[:2] == RBSR and core_group == info['core_group']
            if layout == 'runtime':
                pc = GROUP - sum(map(len, parts[index:core_group]))
                delta = GROUP - (pc + 2)
                assert -32768 <= delta <= 32767
                raw = pack('>Hh', 0x6100, delta) + stub[4:]
            else:
                pc = STUBS + 0x800 + n * 0x20
                raw = pack('>HIH', 0x4eb9, GROUP, offset) + b'\x4e\x75'
            self.uc.mem_write(pc, raw)
            self.bob_entries[name] = pc
        self.uc.ctl_remove_cache(0, 0x400000)
        # Real, source-authenticated CORE initializer sets State/End/Break.
        entry_receipt(image, info)
        self.uc.reg_write(UC_M68K_REG_A5, AMOS)
        self.uc.reg_write(UC_M68K_REG_D1, 0x41506578)
        self.uc.reg_write(UC_M68K_REG_SR, 0x2000)
        self.uc.reg_write(UC_M68K_REG_A7, STACK)
        self.put32(STACK, STOP)
        self.uc.emu_start(GROUP + 0x22, STOP, count=5000)
        assert self.uc.reg_read(UC_M68K_REG_PC) == STOP
        assert self.uc.reg_read(UC_M68K_REG_A7) == STACK + 4
        assert self.get(AMOS + 0x1c8) == STATE
        assert self.callbacks() == (GROUP + AGA_END_OFF,) * 2
        # OS screen structures will be returned by native public Open.
        # Geometry here defines those OS structures, not Bob's owner/reset.
        self.screen_geometry(width, height, colors)
        self.nplanes = 4 if colors == 16 else 8
        # Deliberately padded, even BytesPerRow: never infer pitch from W.
        self.stride = 2 * ((width + 15) // 16) + 2
        self.plane_bytes = self.stride * height
        assert self.plane_bytes + len(CANARY) < 0x20000
        self.pages = [tuple(0x600000 + (page * 8 + p) * 0x20000
                            for p in range(self.nplanes)) for page in range(2)]
        self.put32(DB, SB0)
        self.put32(DB + 4, SB1)
        self.put32(DB + 8, 0)
        self.put32(DB + 12, SAFE)
        self.put32(DB + 16, DISP)
        self.put32(DB + 20, 0)
        for page, (sb, bitmap) in enumerate(((SB0, BM0), (SB1, BM1))):
            self.put32(sb, bitmap)
            self.uc.mem_write(bitmap, pack('>HHBBH', self.stride, height,
                                          0, self.nplanes, 0) + bytes(32))
            for p, pointer in enumerate(self.pages[page]):
                self.put32(bitmap + 8 + 4 * p, pointer)
                self.uc.mem_write(pointer, bytes(self.plane_bytes) + CANARY)
        self.open_calls = []
        self.buffer_calls = 0
        self.port_calls = 0
        for base, offsets in ((EXEC, (198, 210, 372, 378, 624, 666, 672, 684, 690)),
                              (GFX, (198, 228, 606, 636)),
                              (INTUI, (72, 204, 612, 768, 774, 780))):
            for offset in offsets:
                self.uc.mem_write(base - offset, b'\x4e\x75')
        self.active_model_ready = True
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.native_page_write,
                         begin=0x600000, end=0x800000 - 1)
        self.uc.hook_add(UC_HOOK_MEM_READ, self.native_page_read,
                         begin=0x600000, end=0x800000 - 1)
        # screen_geometry also sets private State in the Sprite fixture.
        # Clear those fields so the true public Open must establish them.
        for offset in (12, 16, 20, 28):
            self.put32(STATE + offset, 0)
        assert self.bob_token('aga screen open', 0x21000,
                              (colors, height, width)) == 1
        assert self.get(STATE) == SCREEN and self.get(STATE + 36) == WINDOW
        assert tuple(self.get(STATE + off) for off in (12, 16, 20, 28)) == (
            width, height, colors, self.nplanes)
        assert self.read(self.bob_ctx, 8) == pack('>II', AMOS, 0)
        assert self.bob_token('aga double buffer') == 1
        assert self.get(STATE + 32) == DB
        assert self.read(DB, 24) == pack('>6I', SB0, SB1, 0, SAFE, DISP, 0)
        # Initial video contents are an OS/test fixture, as in the older
        # painter benches. Seed distinct backgrounds after the real Open/
        # DoubleBuffer sequence, without changing any Bob context or data.
        for page in range(2):
            for p, pointer in enumerate(self.pages[page]):
                raw = bytearray((page * 43 + p * 37 + y * 13 + x * 11) & 255
                                for y in range(height) for x in range(self.stride))
                raw[9 * self.stride] &= 255 ^ (128 >> 4)
                raw[9 * self.stride] |= 128 >> 5
                self.uc.mem_write(pointer, bytes(raw))

    def native_page_read(self, _uc, _access, address, count, _value, _user):
        # Get Bob capture and B8 snapshot loops read actual Safe BACK.
        # Immediate modeled Blt* completion must not conceal a missing wait.
        assert any(p <= address and address + count <= p + self.plane_bytes
                   for p in self.pages[self.back()]), ('native read outside BACK', hex(address))
        assert self.get(DB + 20) & 1 == 0, 'native read before Safe reply'
        assert not self.pending_blit, 'native read before WaitBlit'
        self.native_page_reads += 1

    def native_page_write(self, _uc, _access, address, count, _value, _user):
        """B8 CPU restoration must observe the same Safe/WaitBlit contract."""
        page = self.back()
        assert any(p <= address and address + count <= p + self.plane_bytes
                   for p in self.pages[page]), ('native write outside BACK', hex(address))
        assert self.get(DB + 20) & 1 == 0, 'native write before Safe reply'
        assert not self.pending_blit, 'native write before WaitBlit'
        self.native_page_writes += 1

    def callbacks(self):
        return self.get(AMOS + 0x1cc), self.get(AMOS + 0x1d0)

    def a(self, n):
        return self.uc.reg_read(AR[n])

    def d(self, n):
        return self.uc.reg_read(DR[n])

    def page(self, index):
        return tuple(self.read(p, self.plane_bytes) for p in self.pages[index])

    def back(self):
        return 1 - self.get(DB + 8)

    def bank_image(self, bank, ident=1):
        node = self.bynum(bank)
        assert node and self.read(node + 16, 8) == b'AGABOBS '
        return parse_payload(self.read(node + 24, self.get(node + 4) - 16)).image(ident)

    def native_call(self, pc, last=0, rest=(), preserve_all=False):
        for n, reg in enumerate(DR + AR[:7]):
            self.uc.reg_write(reg, 0x55004000 + n)
        self.uc.reg_write(UC_M68K_REG_A5, AMOS)
        self.uc.reg_write(UC_M68K_REG_A3, ARGS)
        self.uc.reg_write(UC_M68K_REG_D3, last & 0xffffffff)
        for i, value in enumerate(rest):
            self.put32(ARGS + i * 4, value & 0xffffffff)
        keep = {reg: self.uc.reg_read(reg) for reg in DR + AR[:7]
                if preserve_all or reg not in (DR[2], DR[3], AR[3])}
        self.uc.reg_write(UC_M68K_REG_SR, 0x2000)
        self.uc.reg_write(UC_M68K_REG_A7, STACK)
        self.put32(STACK, STOP)
        try:
            self.uc.emu_start(pc, STOP, count=40_000_000)
        except Exception as exc:
            raise AssertionError(('active Bob native call', hex(pc), last, rest,
                                  hex(self.uc.reg_read(UC_M68K_REG_PC)),
                                  self.bob_os[-12:], self.bob_main_calls[-8:])) from exc
        assert self.uc.reg_read(UC_M68K_REG_PC) == STOP
        assert self.a(7) == STACK + 4
        assert all(self.uc.reg_read(reg) == value for reg, value in keep.items()), (
            'native ABI', hex(pc), [(reg, value, self.uc.reg_read(reg))
                                  for reg, value in keep.items()
                                  if self.uc.reg_read(reg) != value])
        if not preserve_all:
            assert self.a(3) == ARGS + 4 * len(rest)
            assert self.d(2) == 0
        assert self.depth == 0
        for page in self.pages:
            for pointer in page:
                assert self.read(pointer + self.plane_bytes, len(CANARY)) == CANARY
        value = self.d(3)
        return value if value < 0x80000000 else value - 0x100000000

    def bob_token(self, name, last=0, rest=()):
        return self.native_call(self.bob_entries[name], last, rest,
                                preserve_all=name == 'aga screen close')

    def set_bob(self, ident, x, y, image=1):
        return self.bob_token('aga bob', image, (y, x, ident))

    def mixed(self, sprite, bob, mode):
        before = (self.page(0), self.page(1), dict(self.bob_allocations),
                  self.witness(), self.read(self.bob_ctx, 1048))
        value = self.native_call(self.mixed_pc, mode, (bob, sprite))
        assert before == (self.page(0), self.page(1), dict(self.bob_allocations),
                          self.witness(), self.read(self.bob_ctx, 1048))
        return value

    def _allocate_bob(self, count, flags, kind):
        assert 0 < count <= 2 * 1024 * 1024
        assert flags in (2, 3, 0x10001)
        if self.fail_alloc:
            return 0
        attr = 'chip_next' if flags & 2 else 'fast_next'
        pointer = getattr(self, attr)
        setattr(self, attr, pointer + ((count + 15) & -16) + 32)
        assert getattr(self, attr) < (0xb00000 if flags & 2 else 0xeff000)
        self.bob_allocations[pointer] = (count, flags, kind)
        self.uc.mem_write(pointer, (bytes(count) if flags & 0x10000
                                   else b'\xcc' * count) + CANARY)
        return pointer

    def _free_bob(self, pointer, kind, count=None):
        size, flags, actual = self.bob_allocations.pop(pointer)
        assert actual == kind and (count is None or count == size)
        assert self.read(pointer + size, len(CANARY)) == CANARY
        assert not self.pending_blit
        self.bob_frees.append((pointer, size, flags, kind))
        self.uc.mem_write(pointer, b'\xa5' * size)

    def _amos_bob(self, address, ident):
        self.bob_main_calls.append(ident)
        assert ident in (91, 93, 797, 819), ('unmodeled AMOS Main service', ident)
        assert self.a(5) == AMOS
        if ident == 797:
            node = self.bynum(self.d(0))
            pointer = node + 24 if node else 0
            self.uc.reg_write(AR[0], pointer)
            self.uc.reg_write(AR[1], pointer)
            self.uc.reg_write(DR[0], self.word(node + 12) if node else 0)
            self.uc.reg_write(DR[1], 0xdeadbeef)
        elif ident == 91:
            length, head = self.d(0), self.a(0)
            assert 16 <= length <= 0x1000010 and self.d(1) == 0x10001
            pointer = 0 if self.fail_alloc else self.allocate(length + 8)
            if pointer:
                self.put32(pointer, self.get(head))
                self.put32(pointer + 4, length)
                self.put32(head, pointer)
            self.uc.reg_write(DR[0], pointer)
            self.uc.reg_write(AR[1], pointer)
        elif ident == 819:
            assert any(self.read(node + 16, 8) == b'AGABOBS ' for node in self.nodes())
        elif ident == 93:
            head, node = self.a(0), self.a(1)
            assert node in self.allocations
            current = head
            while self.get(current) != node:
                current = self.get(current)
                assert current, 'Lst.Del foreign node'
            self.put32(current, self.get(node))
            self.allocations.pop(node)
            self.freed.append(node)
        self.uc.reg_write(UC_M68K_REG_PC, address + 6)

    def _blit(self, masked):
        source, rp = self.a(0), self.a(1)
        bitmap = self.get(rp + 4)
        page = self.back()
        assert bitmap == (BM0, BM1)[page]
        assert self.read(bitmap, 8) == pack('>HHBBH', self.stride,
                                           self.screen_h, 0, self.nplanes, 0)
        assert tuple(self.get(bitmap + 8 + 4 * p) for p in range(8)) == (
            self.pages[page] + (0,) * (8 - self.nplanes))
        assert self.get(DB + 20) & 1 == 0
        stride, rows, _, depth, _ = unpack_from('>HHBBH', self.read(source, 8))
        assert depth == self.nplanes
        sx, sy, dx, dy, width, height, term = (self.d(i) for i in range(7))
        assert term == (0xe0 if masked else 0xc0)
        assert 0 <= sx < sx + width <= stride * 8 and 0 <= sy < sy + height <= rows
        assert 0 <= dx < dx + width <= self.screen_w
        assert 0 <= dy < dy + height <= self.screen_h
        pointers = [self.get(source + 8 + 4 * p) for p in range(depth)]
        maskptr = self.a(2) if masked else 0
        for pointer in pointers + ([maskptr] if masked else []):
            assert any(a <= pointer and pointer + stride * rows <= a + n
                       and flags & 2 for a, (n, flags, _) in self.bob_allocations.items())
        planes = [self.read(pointer, stride * rows) for pointer in pointers]
        mask = self.read(maskptr, stride * rows) if masked else None
        target = [bytearray(data) for data in self.page(page)]
        write_mask = self.read(rp + 24, 1)[0]
        # RKM Graphics Primitives / Copying Rectangular Areas:
        # https://wiki.amigaos.net/wiki/Graphics_Primitives
        # BltMaskBitMapRastPort ignores RastPort.Mask; opaque Blt respects it.
        # This bench exercises all planes and does not qualify Bob Planes.
        if masked:
            assert write_mask == 255
            write_mask = 255
        for y in range(height):
            for x in range(width):
                ix, iy, ox, oy = sx + x, sy + y, dx + x, dy + y
                src_at, src_bit = iy * stride + ix // 8, 128 >> (ix % 8)
                if mask is not None and not mask[src_at] & src_bit:
                    continue
                at, bit = oy * self.stride + ox // 8, 128 >> (ox % 8)
                for p in range(depth):
                    if write_mask & (1 << p):
                        target[p][at] = ((target[p][at] | bit) if planes[p][src_at] & src_bit
                                         else (target[p][at] & (255 ^ bit)))
        for pointer, raw in zip(self.pages[page], target):
            self.uc.mem_write(pointer, bytes(raw))
        self.paint_blits.append((page, masked, dx, dy, width, height))
        self.pending_blit = True

    def on_code(self, uc, address, size, user):
        if not getattr(self, 'active_model_ready', False):
            return super().on_code(uc, address, size, user)
        if address in self.bob_pseudos:
            return self._amos_bob(address, self.bob_pseudos[address])
        if self.bob_base <= address < self.bob_end:
            return  # Actual Bob/B8 instructions, never synthetic returns.
        result = 0
        if address == EXEC - 534:
            pointer = self.a(1)
            for page in self.pages:
                if any(p <= pointer < p + self.plane_bytes for p in page):
                    self.volatile(uc, 3)
                    return
            for p, (n, flags, _) in self.bob_allocations.items():
                if p <= pointer < p + n:
                    self.volatile(uc, 3 if flags & 2 else 1)
                    return
            if self.bob_base <= pointer < self.bob_end:
                self.volatile(uc, 1)
                return
            return super().on_code(uc, address, size, user)
        if address == EXEC - 684 and self.bob_base <= self.get(self.a(7)) < self.bob_end:
            result = self._allocate_bob(self.d(0), self.d(1), 'vec')
        elif address == EXEC - 684 and GROUP <= self.get(self.a(7)) < GROUP + self.unit142:
            assert self.d(0) == 48 and self.d(1) == 0x10001 and not self.db_live
            self.db_live = True
            self.uc.mem_write(DB, bytes(48))
            result = DB
        elif address == EXEC - 552:
            name = self.read(self.a(1), 32).split(b'\0', 1)[0]
            assert name in (b'graphics.library', b'intuition.library')
            assert self.d(0) <= 40
            result = GFX if name == b'graphics.library' else INTUI
        elif address == EXEC - 666:
            assert self.port_calls < 2
            result = (SAFE, DISP)[self.port_calls]
            self.port_calls += 1
        elif address == EXEC - 198:
            result = self._allocate_bob(self.d(0), self.d(1), 'mem')
        elif address == EXEC - 690 and self.a(1) in self.bob_allocations:
            self._free_bob(self.a(1), 'vec')
        elif address == EXEC - 210:
            self._free_bob(self.a(1), 'mem', self.d(0))
        elif address == EXEC - 690 and self.a(1) == DB:
            assert self.db_live and self.get(DB + 20) == 0
            self.db_live = False
        elif address == EXEC - 624:
            source, dest, count = self.a(0), self.a(1), self.d(0)
            assert any(p <= dest and dest + count <= p + n
                       for p, (n, _, _) in self.bob_allocations.items())
            self.uc.mem_write(dest, self.read(source, count))
        elif address == EXEC - 372:
            port = self.a(0)
            assert port in self.queue, ('unknown message port', hex(port))
            if self.queue[port] and (port != SAFE or self.allow_safe):
                self.queue[port] -= 1
                result = port + 0x100
        elif address == EXEC - 378:
            raise AssertionError('Safe/Disp messages are already OS replies')
        elif address == EXEC - 672:
            assert self.get(DB + 20) == 0 and self.a(0) in (SAFE, DISP)
            assert self.a(0) not in self.closed_ports
            self.closed_ports.append(self.a(0))
        elif address == GFX - 198:
            rp = self.a(1)
            self.uc.mem_write(rp, bytes(128))
            self.uc.mem_write(rp + 24, b'\xff')
        elif address in (GFX - 606, GFX - 636):
            self._blit(address == GFX - 636)
        elif address == GFX - 228:
            self.pending_blit = False
        elif address == INTUI - 780:
            assert self.a(0) == SCREEN and self.a(1) in (SB0, SB1)
            result = int(self.swap_accept)
            if result:
                self.queue[SAFE] += 1
                self.queue[DISP] += 1
        elif address == INTUI - 612:
            tags = {}
            at = self.a(1)
            for _ in range(64):
                tag, value = self.get(at), self.get(at + 4)
                if tag == 0:
                    break
                assert tag not in tags
                tags[tag] = value
                at += 8
            else:
                raise AssertionError('unterminated Intuition tags')
            self.open_calls.append((address, tags))
            assert tags[0x80000023] == self.screen_w
            assert tags[0x80000024] == self.screen_h
            assert tags[0x80000025] == self.nplanes
            result = SCREEN
        elif address == INTUI - 204:
            # Source R88 L_AGA_0060A builds the 48-byte NewWindow record.
            record = self.a(0)
            assert (self.word(record + 4), self.word(record + 6)) == (
                self.screen_w, self.screen_h)
            assert self.get(record + 30) == SCREEN and self.word(record + 46) == 15
            self.uc.mem_write(WINDOW, bytes(128))
            result = WINDOW
        elif address == INTUI - 768:
            assert self.a(0) == SCREEN and self.buffer_calls < 2
            assert self.a(1) == 0 and self.d(0) == (1, 2)[self.buffer_calls]
            result = (SB0, SB1)[self.buffer_calls]
            self.put32(result, (BM0, BM1)[self.buffer_calls])
            self.put32(result + 4, result + 0x40)
            if self.d(0) == 2:
                # SB_COPY_BITMAP: synchronous completion is an explicit OS
                # startup fixture; Bob Blt* retains its pending/wait checks.
                for src, dst in zip(self.pages[0], self.pages[1]):
                    self.uc.mem_write(dst, self.read(src, self.plane_bytes))
            self.buffer_calls += 1
        elif address == INTUI - 774:
            assert self.a(0) == SCREEN and self.a(1) in (SB0, SB1)
            assert self.get(DB + 20) == 0 and not self.pending_blit
            assert self.a(1) not in self.closed_buffers
            self.closed_buffers.append(self.a(1))
        elif address == INTUI - 72:
            assert self.a(0) == WINDOW and not self.pending_blit
        else:
            parent_vectors = (
                {EXEC - off for off in (132, 138, 294, 594, 600, 576, 606, 570,
                                       534, 684, 690, 552, 414)} |
                {GFX - off for off in (708, 900, 408, 420, 426, 414, 270, 390,
                                      930, 1020, 1026, 1032)} | {INTUI - 66})
            if any(base - 1100 <= address < base for base in (EXEC, GFX, INTUI)):
                assert address in parent_vectors, ('unmodeled OS vector', hex(address))
            return super().on_code(uc, address, size, user)
        self.bob_os.append((hex(address), self.d(0), self.d(1), self.a(0), self.a(1), result))
        self.volatile(uc, result)


def painted(background, views, stride, screen):
    result = [bytearray(p) for p in background]
    for view in views:
        left, top, right, bottom = view.rectangle(screen)
        for y in range(top, bottom):
            for x in range(left, right):
                if not view.opaque(x, y):
                    continue
                at, bit = y * stride + x // 8, 128 >> (x % 8)
                for p in range(view.image.depth):
                    result[p][at] = ((result[p][at] | bit) if view.bit(x, y, p)
                                     else (result[p][at] & (255 ^ bit)))
    return tuple(map(bytes, result))


def prepare(image, info, placement='runtime', width=352, height=288, colors=16):
    """First discriminating stage: actual public bank/capture/mask/SET/Update."""
    m = ActiveBobs(image, info, placement, width, height, colors)
    before = m.page(0), m.page(1)
    assert m.bynum(BOB_BANK) == 0
    assert m.bob_token('aga bob bank', BOB_BANK) == 1
    assert m.bob_token('get aga bob', 17, (20, 9, 4, 1)) == 1
    assert m.bob_token('make aga bob mask', 0, (1,)) == 1
    im = m.bank_image(BOB_BANK)
    assert (im.width, im.height, im.depth) == (17, 9, m.nplanes)
    assert im.mask is not None
    assert not im.mask[0] & 128 and im.mask[0] & 64
    # Independent byte/bit extraction from the actual original Safe BACK.
    # The host AGBO parser supplies layout only; no native capture helper.
    for yy in range(im.height):
        for xx in range(im.width):
            color = 0
            for plane in range(m.nplanes):
                original_bit = bool(before[1][plane][(9 + yy) * m.stride +
                                                    (4 + xx) // 8] &
                                    (128 >> ((4 + xx) % 8)))
                got = bool(im.planes[plane * im.stride * im.height +
                                     yy * im.stride + xx // 8] & (128 >> (xx % 8)))
                assert got == original_bit
                color |= int(original_bit) << plane
            assert bool(im.mask[yy * im.stride + xx // 8] &
                        (128 >> (xx % 8))) == bool(color)
    x, y = width - 25, height - 23
    assert m.set_bob(17, x, y) == 1
    assert m.callbacks()[0] == m.callbacks()[1]
    assert m.bob_base <= m.callbacks()[0] < m.bob_end
    assert (m.page(0), m.page(1)) == before and not m.paint_blits
    assert m.bob_token('aga x bob', 17) == x
    assert m.bob_token('aga y bob', 17) == y
    assert m.bob_token('aga i bob', 17) == 1
    view = BobView(im, x, y)
    assert m.bob_token('aga bob update') == 1
    assert m.page(0) == before[0]
    assert m.page(1) == painted(before[1], (view,), m.stride, m.screen)
    assert m.paint_blits and not m.pending_blit
    print('G4_ACTIVE_BOB_FIRST_UPDATE_PASS', placement, width, height, colors,
          'allocations', len(m.bob_allocations), flush=True)
    return m, before, view


def run(image, info):
    count = cycle(image, info, 'runtime', 352, 288, 16, end=False)
    count += cycle(image, info, 'direct', 640, 480, 256, end=True)
    print('G4_PUBLIC_SPRITE_BOB_ACTIVE_MC68020_PASS', count,
          'NATIVE BOB+B8; AMOS/OS/BLITTER MODELED; AMOS B/C/D NOT RUN', flush=True)
    return count


def compare(m, sprite_view, bob_view, want=None):
    overlap = intersection(sprite_view.rect, bob_view.rectangle(m.screen))
    expected = (int(overlap != EMPTY),
                int(any(sprite_view.opaque(x, y) and bob_view.opaque(x, y)
                        for y in range(overlap[1], overlap[3])
                        for x in range(overlap[0], overlap[2]))))
    if want is not None:
        assert expected == want
    before = m.bob_native_visits.copy()
    for mode, value in enumerate(expected):
        assert m.mixed(17, 17, mode) == value, ('real mixed collision', mode, value)
    assert m.bob_native_visits['IDENTITY'] - before['IDENTITY'] == 4
    assert m.bob_native_visits['HOT'] - before['HOT'] == 2
    return expected


def cycle(image, info, placement, width, height, colors, *, end):
    m, backgrounds, view = prepare(image, info, placement, width, height, colors)
    pointer = m.os_pointer()
    banks = {n: m.bank(n) for n in (29, BOB_BANK)}
    current = m.page(0), m.page(1)
    assert m.sprite(n=17, image=1, x=view.x, y=view.y) == 1
    sv = m.check_sprite(17, 1, view.x, view.y)
    assert m.sprite(n=42, image=1, x=40, y=40) == 1
    m.check_sprite(42, 1, 40, 40)
    peer_channel = m.channel(42)
    peer = m.peer(peer_channel)
    assert (m.page(0), m.page(1)) == current, 'Sprite publication painted bitmap'
    compare(m, sv, view, (1, 1))
    for arguments in ((17, 0, 0), (17, 65, 1), (17, 18, 0), (17, 17, 2)):
        assert m.mixed(*arguments) == -1

    # A captured zero pen and a captured opaque pen are proved separately
    # through one-pixel public limits, native render, and native queries.
    original = sv.image
    solid = next((x, y) for y in range(original.height) for x in range(original.width)
                 if any(original.planes[p * original.stride * original.height +
                                        y * original.stride + x // 8] &
                        (128 >> (x % 8)) for p in range(original.depth)))
    for sx, pixel in ((0, 0), (1, 1)):
        px, py = view.x + sx, view.y
        clip = (px, py, px + 1, py + 1)
        assert m.bob_token('aga limit bob', 1, (1, py, px, 17)) == 1
        assert m.limits(17, px, py, 1, 1) == 1
        x, y = px - solid[0] + original.hotspot_x, py - solid[1] + original.hotspot_y
        assert m.sprite(n=17, image=1, x=x, y=y) == 1
        sv = m.check_sprite(17, 1, x, y, clip=clip)
        clipped = BobView(view.image, view.x, view.y, 0, clip)
        assert m.bob_token('aga bob update') == 1
        assert m.page(1) == painted(backgrounds[1], (clipped,), m.stride, m.screen)
        assert m.page(0) == backgrounds[0]
        compare(m, sv, clipped, (1, pixel))
        assert m.peer(peer_channel) == peer
    assert m.bob_token('aga limit bob', 0, (0, 0, 0, 17)) == 1
    assert m.limits(17, 0, 0, 0, 0) == 1
    assert m.bob_token('aga bob flip', 3, (17,)) == 1
    flipped = BobView(view.image, view.x, view.y, 3)
    x, y = flipped.origin
    assert m.sprite(n=17, image=1, x=x, y=y) == 1
    sv = m.check_sprite(17, 1, x, y)
    assert m.bob_token('aga bob update') == 1
    first_frame = painted(backgrounds[1], (flipped,), m.stride, m.screen)
    assert m.page(1) == first_frame and m.page(0) == backgrounds[0]
    compare(m, sv, flipped)
    stable = (m.page(0), m.page(1), m.read(m.bob_ctx, 1048), dict(m.bob_allocations))
    assert m.set_bob(65, x, y) == 0
    assert stable == (m.page(0), m.page(1), m.read(m.bob_ctx, 1048), dict(m.bob_allocations))

    # Present explicitly, consume the Safe reply and capture the second
    # physical background through the native B8 transaction.
    assert m.bob_token('aga swap') == 1 and m.back() == 0
    assert m.get(DB + 20) == 3
    assert m.bob_token('aga bob update') == 1
    assert m.page(0) == painted(backgrounds[0], (flipped,), m.stride, m.screen)
    assert m.page(1) == first_frame
    compare(m, sv, flipped)
    # Native B8 buffers must contain both exact physical backgrounds.
    snapshots = [m.read(p, size) for p, (size, flags, kind) in m.bob_allocations.items()
                 if kind == 'mem' and flags == 0x10001 and
                 size == m.plane_bytes * m.nplanes]
    assert sorted(snapshots) == sorted(b''.join(page) for page in backgrounds)
    writes = m.native_page_writes
    assert m.bob_token('aga bob clear') == 1
    assert m.native_page_writes > writes and m.page(0) == backgrounds[0]
    assert m.bob_token('aga swap') == 1 and m.back() == 1
    # Refuse without Safe on a previously captured page. B8 deliberately
    # sets DIRTY: only a successful Clear can authorize a subsequent Update.
    m.allow_safe = False
    refusal = (m.page(0), m.page(1), len(m.paint_blits), m.native_page_writes,
               m.native_page_reads, dict(m.bob_allocations))
    assert m.bob_token('aga bob update') == 0
    assert refusal == (m.page(0), m.page(1), len(m.paint_blits), m.native_page_writes,
                       m.native_page_reads, dict(m.bob_allocations))
    m.allow_safe = True
    assert m.bob_token('aga bob update') == 0  # DIRTY remains explicit.
    assert m.bob_token('aga bob clear') == 1
    assert (m.page(0), m.page(1)) == backgrounds
    assert m.bob_token('aga bob update') == 1
    assert m.page(1) == first_frame
    assert m.bob_token('aga bob off', 17) == 1
    assert m.bob_token('aga bob update') == 1
    assert (m.page(0), m.page(1)) == backgrounds, 'both physical backgrounds not restored'
    assert m.peer(peer_channel) == peer and m.os_pointer() == pointer

    # Leave a genuine Bob rendered and both Sprites live for teardown.
    assert m.set_bob(17, view.x, view.y) == 1
    assert m.bob_token('aga bob flip', 0, (17,)) == 1
    assert m.bob_token('aga bob update') == 1
    assert m.page(1) == painted(backgrounds[1], (view,), m.stride, m.screen)
    callback = m.callbacks()[0]
    assert callback == m.callbacks()[1] and m.bob_base <= callback < m.bob_end
    if end:
        m.native_call(callback, preserve_all=True)
    else:
        m.bob_token('aga screen close')
    assert m.get(STATE) == 0 and not m.bob_allocations and not m.db_live
    assert sorted(m.closed_buffers) == [SB0, SB1]
    assert sorted(m.closed_ports) == [SAFE, DISP]
    assert m.life_visits == [0, 4, 0, 4]
    m.empty_wide()
    assert m.os_pointer() == pointer and {n: m.bank(n) for n in banks} == banks
    freed = len(m.bob_frees), tuple(m.closed_buffers), tuple(m.closed_ports), tuple(m.life_visits)
    m.bob_token('aga screen close')
    assert freed == (len(m.bob_frees), tuple(m.closed_buffers), tuple(m.closed_ports), tuple(m.life_visits))
    print('G4_PUBLIC_SPRITE_BOB_ACTIVE_CASE_PASS', placement, width, height, colors,
          'End' if end else 'Close', 'two physical pages; native masks/flip/limits;',
          'CPU page reads', m.native_page_reads, 'writes', m.native_page_writes,
          'native callbacks', dict(m.bob_native_visits), flush=True)
    del m
    gc.collect()
    return 1
