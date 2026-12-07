#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4: exact candidate Bob bridge/resolver/kernel at two CPU relocations.

The Bob service callbacks are explicit models so this focused gate can
inject geometry/identity drift. It does not claim public Bob rendering or
an AGBO pipeline supporting images beyond the old P0d limits. All bridge,
snapshot, geometry, clipping, descriptor validation and collision bytes
are executed from the supplied linked candidate, without a rebuild.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from struct import pack, unpack

from unicorn import (Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE,
                     UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE)
from unicorn.m68k_const import (UC_CPU_M68K_M68020, UC_M68K_REG_PC,
                               UC_M68K_REG_SR, UC_M68K_REG_A7)

from test_m19_s2k_native_collision_gate_a import D, A, descriptor
from test_m19_g4_collision_dynamic import Mask, World, mask, world, oracle
from test_m19_g4_sprite_bob_cpu import authenticate


MASK = 0xffffffff
MIN, MAX = -0x80000000, 0x7fffffff
EMPTY = (0, 0, 0, 0)
AMOS, STATE, SCREEN = 0x200000, 0x210000, 0x240000
OUT, SPRITE_DESC = 0x250000, 0x250100
STACK, STOP = 0x280000, 0x290000
BOB_DATA, SPRITE_DATA = 0x300000, 0x500000
CANARY, GUARD = b'\xa7' * 56, b'\x9c' * 16


@dataclass(frozen=True)
class Case:
    name: str
    screen: tuple[int, int] = (352, 288)
    image: Mask = Mask(17, 9, 0, b'')
    position: tuple[int, int] = (330, 270)
    hotspot: tuple[int, int] = (0, 0)
    mode: int = 0
    global_limit: tuple[int, int, int, int] = EMPTY
    local_limit: tuple[int, int, int, int] = EMPTY
    ident: int = 17
    image_id: int = 1
    bank: int = 10
    active: int = 1
    error: int = 0
    owner: int = AMOS
    context_owner: int = AMOS
    out: int = OUT
    mutation: str = ''
    bad_image: tuple[int, int] | None = None
    want: int = 1


def clipped(left, right):
    l, t = max(left[0], right[0]), max(left[1], right[1])
    r, b = min(left[2], right[2]), min(left[3], right[3])
    return (l, t, r, b) if l < r and t < b else EMPTY


def expected(case):
    """Independent unbounded-integer oracle; it never reads native output."""
    im = case.image
    hx, hy = case.hotspot
    if case.mode & 1:
        hx = im.w - 1 - hx
    if case.mode & 2:
        hy = im.h - 1 - hy
    ox, oy = case.position[0] - hx, case.position[1] - hy
    clip = (0, 0, *case.screen)
    for limit in (case.global_limit, case.local_limit):
        if limit != EMPTY:
            clip = clipped(clip, limit)
    return world(im, ox, oy, case.mode, clip)


class Machine:
    def __init__(self, group, bridge, info, base):
        self.uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(base, 0x10000)
        self.uc.mem_map(AMOS, 0x600000)
        self.uc.mem_write(base, group)
        self.group, self.base, self.bridge = group, base, bridge
        self.symbols = {name: base + off
                        for name, off in info['bob_source_symbols'].items()}
        assert self.symbols['s2k_bob_bridge'] == base + bridge
        assert all(base + bridge <= address < base + len(group)
                   for address in self.symbols.values())
        self.callbacks = {name: base + off
                          for name, off in info['bob_callbacks'].items()}
        assert all(base <= address < base + bridge
                   for address in self.callbacks.values())
        self.callbacks['IDENTITY'] = STATE + info['identity_delta']
        self.callback_names = {address: name for name, address in self.callbacks.items()}
        assert len(self.callback_names) == 6
        self.context = STATE + info['bob_context_delta']
        assert STATE + 24 <= self.callbacks['IDENTITY'] < self.context
        self.uc.hook_add(UC_HOOK_CODE, self.on_code)
        self.uc.hook_add(UC_HOOK_MEM_READ, self.on_read)
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.on_write)
        self.in_model = False
        self.phase = 'idle'

    def read(self, address, size):
        return bytes(self.uc.mem_read(address, size))

    def put(self, address, value):
        self.uc.mem_write(address, pack('>I', value & MASK))

    def on_read(self, _uc, _access, address, size, _value, _user):
        assert any(lo <= address and address + size <= hi for lo, hi in self.readable), (
            self.case.name, self.phase, 'unexpected native read', hex(address), size)

    def on_write(self, _uc, _access, address, size, _value, _user):
        if self.in_model:
            return
        private_stack = STACK - 2048 <= address and address + size <= STACK
        output = self.phase == 'resolve' and OUT <= address and address + size <= OUT + 56
        assert private_stack or output, (
            self.case.name, self.phase, 'unexpected native write', hex(address), size)

    def on_code(self, u, address, _size, _user):
        if address in self.callback_names:
            assert self.phase == 'resolve', 'collision kernel called a Bob service'
            self.in_model = True
            try:
                self.callback(self.callback_names[address])
            finally:
                self.in_model = False
            sp = u.reg_read(UC_M68K_REG_A7)
            u.reg_write(UC_M68K_REG_PC, unpack('>I', self.read(sp, 4))[0])
            u.reg_write(UC_M68K_REG_A7, sp + 4)
            return
        assert self.base + self.bridge <= address < self.base + len(self.group), (
            self.case.name, 'native execution escaped the candidate tail', hex(address))
        for name, target in self.symbols.items():
            if address == target:
                self.visits[name] += 1

    def callback(self, name):
        u, case = self.uc, self.case
        d0, a0, a1 = (u.reg_read(register) for register in (D[0], A[0], A[1]))
        frame = u.reg_read(A[2])
        assert STACK - 2048 <= frame and frame + 368 <= STACK
        assert u.reg_read(A[4]) % 2 == 0
        self.callback_visits[name] += 1
        if name == 'CONTEXT':
            if self.callback_visits[name] == 2:
                changes = {'width': (STATE + 12, 640),
                           'height': (STATE + 16, 480),
                           'screen': (STATE, SCREEN + 2),
                           'limit': (self.context + 8, 1)}
                if case.mutation in changes:
                    address, value = changes[case.mutation]
                    self.put(address, value)
                    self.host_changes.append((address, value))
            u.reg_write(A[0], self.context if u.reg_read(A[5]) == AMOS else 0)
        elif name == 'IDENTITY':
            assert d0 == (case.ident & MASK)
            assert self.callback_visits[name] in (1, 2)
            assert a1 == frame + (12 if self.callback_visits[name] == 1 else 140)
            ok = case.ident == 17
            if ok:
                x, y = case.position
                if case.mutation == 'identity' and self.callback_visits[name] == 2:
                    x += 1
                raw = (case.bank, case.image_id, x, y, case.active, case.error)
                u.mem_write(a1, pack('>6I', *(value & MASK for value in raw)))
            u.reg_write(D[3], int(ok))
        elif name == 'IMAGE':
            assert d0 == (case.image_id & MASK) and u.reg_read(D[3]) == case.bank
            assert self.callback_visits[name] in (1, 2)
            assert a1 == frame + (36 if self.callback_visits[name] == 1 else 164)
            im = case.image
            data = [BOB_DATA, BOB_DATA + 2 * im.plane if im.n else 0,
                    im.w, im.h, im.stride, 2, im.plane,
                    BOB_DATA, (2 + im.n) * im.plane]
            if case.bad_image is not None:
                index, value = case.bad_image
                data[index] = value
            if case.mutation == 'image' and self.callback_visits[name] == 2:
                data[0] += 2
            u.mem_write(a1, pack('>9I', *(value & MASK for value in data)))
            u.reg_write(D[3], 1)
        elif name == 'HOT':
            assert u.reg_read(A[4]) == self.callbacks['LOOKUP']
            assert a0 == frame + 12 and a1 == frame + 132
            assert self.read(a0, 60) == self.read(a0 + 60, 60)
            hx, hy = case.hotspot
            u.mem_write(a1, pack('>4h', hx, hy,
                                hx + int(case.mutation == 'hotspot'), hy))
            u.reg_write(D[3], 1)
        elif name == 'MODE':
            assert d0 == (case.ident & MASK)
            u.reg_write(D[3], case.mode & MASK)
        else:
            # HOT is an explicit model boundary; its nested LOOKUP is
            # qualified by the independent real-Bob coexistence fixture.
            raise AssertionError(('unexpected callback', name))

    def execute(self, entry, mode, a0, a1, owner=AMOS):
        u = self.uc
        for index, register in enumerate(D + A):
            u.reg_write(register, 0x12340000 + index * 2)
        u.reg_write(D[0], mode & MASK)
        u.reg_write(A[0], a0)
        u.reg_write(A[1], a1)
        u.reg_write(A[5], owner)
        saved = {register: u.reg_read(register) for register in D[1:] + A}
        u.reg_write(UC_M68K_REG_SR, 0x2000)
        u.reg_write(UC_M68K_REG_A7, STACK)
        self.put(STACK, STOP)
        self.uc.mem_write(STACK - 2064, GUARD)
        u.emu_start(entry, STOP, count=2000000)
        assert u.reg_read(UC_M68K_REG_PC) == STOP, (self.case.name, 'instruction budget')
        assert u.reg_read(UC_M68K_REG_A7) == STACK + 4
        assert all(u.reg_read(register) == value for register, value in saved.items())
        assert self.read(STACK - 2064, 16) == GUARD
        result = u.reg_read(D[0])
        return result if result < 0x80000000 else result - 0x100000000

    def resolve(self, case):
        self.case, self.phase = case, 'resolve'
        self.callback_visits = dict.fromkeys(self.callbacks, 0)
        self.visits = dict.fromkeys(self.symbols, 0)
        self.host_changes = []
        self.put(AMOS + 456, STATE)
        if case.owner != AMOS:
            self.put(case.owner + 456, STATE)
        self.uc.mem_write(STATE, pack('>6I', SCREEN, 0, 0,
                                     case.screen[0] & MASK, case.screen[1] & MASK, 16))
        context = bytearray(pack('>II', case.context_owner, 0) + bytes(1040))
        context[8:24] = pack('>4i', *case.global_limit)
        context[8 + 16 * 17:24 + 16 * 17] = pack('>4i', *case.local_limit)
        self.uc.mem_write(self.context, bytes(context))
        self.uc.mem_write(OUT - 16, GUARD + CANARY + GUARD)
        self.readable = [(self.base, self.base + len(self.group)),
                         (AMOS, AMOS + 460), (STATE, STATE + 24),
                         (case.owner + 456, case.owner + 460),
                         (self.context, self.context + 1048),
                         (STACK - 2048, STACK + 4)]
        result = self.execute(self.symbols['s2k_bob_bridge'], case.ident,
                              0x24680000, case.out, case.owner)
        assert result == case.want, (case.name, 'result', result, case.want)
        assert self.visits['s2k_bob_bridge'] == 1
        assert self.visits['s2k_bob_resolve'] == 1
        assert self.read(OUT - 16, 16) == GUARD and self.read(OUT + 56, 16) == GUARD
        assert self.read(self.base, len(self.group)) == self.group
        expected_state = bytearray(pack('>6I', SCREEN, 0, 0,
                                        case.screen[0] & MASK, case.screen[1] & MASK, 16))
        for address, value in self.host_changes:
            if STATE <= address < STATE + 24:
                expected_state[address - STATE:address - STATE + 4] = pack('>I', value)
            else:
                assert self.context <= address < self.context + 1048
                context[address - self.context:address - self.context + 4] = pack('>I', value)
        assert self.read(STATE, 24) == bytes(expected_state)
        assert self.read(self.context, 1048) == bytes(context)
        assert self.read(AMOS + 456, 4) == pack('>I', STATE)
        raw = self.read(OUT, 56)
        if case.want:
            want = expected(case)
            pointer = BOB_DATA + 2 * case.image.plane if case.image.n else 0
            assert unpack('>14I', raw) == tuple(value & MASK for value in descriptor(want, pointer)), (
                case.name, 'descriptor', unpack('>14I', raw), descriptor(want, pointer))
            assert self.callback_visits['CONTEXT'] == 2
            assert self.callback_visits['IDENTITY'] == self.callback_visits['IMAGE'] == 2
            assert self.visits['br_geometry'] == 1 and self.visits['br_limit'] == 2
            assert self.visits['s2k_validate'] == 1
        else:
            assert raw == CANARY, (case.name, 'refusal changed caller output')
            if case.mutation in ('width', 'height', 'screen', 'limit'):
                assert self.callback_visits['CONTEXT'] == 2
                assert self.callback_visits['IDENTITY'] == 2
                assert self.visits['br_geometry'] == 0
        return raw

    def pixels(self, case, raw, sprite):
        """Feed the real resolved descriptor to the same tail's G4 kernel."""
        self.phase = 'collision'
        im, sim = case.image, sprite.image
        bob_pointer = BOB_DATA + 2 * im.plane
        self.uc.mem_write(bob_pointer - 16, GUARD + im.data + GUARD)
        self.uc.mem_write(SPRITE_DATA - 16, GUARD + sim.data + GUARD)
        sprite_raw = pack('>14I', *(value & MASK
                                  for value in descriptor(sprite, SPRITE_DATA)))
        self.uc.mem_write(SPRITE_DESC - 16, GUARD + sprite_raw + GUARD)
        self.readable += [(OUT, OUT + 56), (SPRITE_DESC, SPRITE_DESC + 56),
                          (bob_pointer, bob_pointer + len(im.data)),
                          (SPRITE_DATA, SPRITE_DATA + len(sim.data))]
        before = dict(self.callback_visits)
        count = 0
        for mode in (0, 1):
            for a0, a1 in ((SPRITE_DESC, OUT), (OUT, SPRITE_DESC)):
                want = oracle(sprite, expected(case), mode)
                assert self.execute(self.symbols['AGSP_S2K_COLLISION'], mode, a0, a1) == want
                count += 1
        assert self.callback_visits == before
        assert self.read(OUT, 56) == raw
        assert self.read(SPRITE_DESC - 16, 88) == GUARD + sprite_raw + GUARD
        assert self.read(bob_pointer - 16, len(im.data) + 32) == GUARD + im.data + GUARD
        assert self.read(SPRITE_DATA - 16, len(sim.data) + 32) == GUARD + sim.data + GUARD
        return count


def cases():
    base = Case('352x288 beyond old bounds')
    yield base
    for screen, position in (((320, 256), (80, 80)),
                             ((640, 480), (630, 475)),
                             ((16, 1), (-1, -4)),
                             ((32767, 32766), (32760, 32764)),
                             ((32767, 32767), (32760, 32765))):
        yield replace(base, name=f'screen {screen}', screen=screen, position=position)
    for dimensions, position in (((5001, 7), (-4500, 270)),
                                 ((17, 5001), (330, -4500)),
                                 ((32767, 1), (32766, 0)),
                                 ((1, 32767), (0, -32765))):
        yield replace(base, name=f'image {dimensions}', screen=(32767, 32767),
                      image=Mask(*dimensions, 0, b''), position=position, image_id=4096)
    for position in ((MIN, 80), (MAX, 80), (80, MIN), (80, MAX),
                     (352, 80), (80, 288), (-17, 80), (80, -9)):
        yield replace(base, name=f'empty origin {position}', position=position)
    for mode in range(4):
        for hotspot in ((3, -2), (-32768, 32767)):
            yield replace(base, name=f'flip {mode} hotspot {hotspot}',
                          mode=mode, hotspot=hotspot)
    for global_limit, local_limit in (((-100, -200, 2000, 2000), (335, 275, 351, 287)),
                                      ((0, 0, 350, 285), (332, 272, 348, 282)),
                                      ((0, 0, 10, 10), EMPTY),
                                      (EMPTY, (1000, 1000, 2000, 2000))):
        yield replace(base, name=f'limits {global_limit}/{local_limit}',
                      global_limit=global_limit, local_limit=local_limit)
    for index, values in ((0, (0, 15, 32768, -1)), (1, (0, 32768, -1))):
        for value in values:
            screen = list(base.screen)
            screen[index] = value
            yield replace(base, name=f'invalid screen {index}/{value}',
                          screen=tuple(screen), want=0)
    for index in (0, 1):
        for value in (0, 32768, -1):
            dimensions = [17, 9]
            dimensions[index] = value
            yield replace(base, name=f'invalid image {index}/{value}',
                          image=Mask(*dimensions, 0, b''), want=0)
    for field, values in (('ident', (0, -1, 18, 65)), ('image_id', (0, 4097)),
                          ('bank', (4, 65536)), ('active', (0,)), ('error', (1,)),
                          ('mode', (-1, 4)), ('out', (0, OUT + 1, 0xfffffff0)),
                          ('owner', (AMOS + 0x1000,)), ('context_owner', (AMOS + 2,))):
        for value in values:
            yield replace(base, name=f'invalid {field} {value}', **{field: value}, want=0)
    for mutation in ('width', 'height', 'screen', 'limit', 'identity', 'image', 'hotspot'):
        yield replace(base, name=f'drift {mutation}', mutation=mutation, want=0)
    for field in ('global_limit', 'local_limit'):
        for limit in ((10, 0, 5, 6), (0, 9, 6, 9)):
            yield replace(base, name=f'invisible invalid {field} {limit}',
                          position=(10000, 10000), **{field: limit}, want=0)
    for position, hotspot in (((MIN, 80), (1, 0)), ((MAX, 80), (-1, 0)),
                              ((80, MIN), (0, 1)), ((80, MAX), (0, -1))):
        yield replace(base, name=f'origin overflow {position}/{hotspot}',
                      position=position, hotspot=hotspot, want=0)
    masked = replace(base, image=mask(17, 9, 1, [(0, 5, 3)]))
    for index, value in ((1, BOB_DATA - 2), (1, BOB_DATA + 71),
                         (4, 6), (6, 35), (7, 0), (8, 1), (8, 0xffffffff)):
        yield replace(masked, name=f'invalid mask descriptor {index}/{value}',
                      bad_image=(index, value), want=0)


def run(image, info):
    """Qualify the already-linked candidate; no assembly or file writes."""
    group, bridge = authenticate(image, info)
    required = {'s2k_bob_bridge', 's2k_bob_resolve', 'br_context', 'br_geometry',
                'br_limit', 'AGSP_S2K_COLLISION', 's2k_validate'}
    assert set(info['bob_source_symbols']) == required
    count = 0
    for base in (0x10000, 0x41000000):
        machine = Machine(group, bridge, info, base)
        descriptor_count = pixel_count = 0
        for case in cases():
            machine.resolve(case)
            descriptor_count += 1
        # The same native descriptor is used for rectangle and pixel
        # queries. Sparse masks discriminate transparent overlap, flips,
        # odd useful width and row padding from rectangle-only success.
        for position, screen in (((330, 270), (352, 288)),
                                  ((630, 470), (640, 480)),
                                  ((32750, 32758), (32767, 32767))):
            for flip in range(4):
                im = mask(17, 9, 1, [(0, 5, 3), (0, 16, 8)])
                hot = (3, -2)
                reflected = (im.w - 1 - hot[0] if flip & 1 else hot[0],
                             im.h - 1 - hot[1] if flip & 2 else hot[1])
                case = Case(f'pixel {position}/{flip}', screen, im,
                            (position[0] + reflected[0], position[1] + reflected[1]),
                            hot, flip)
                raw = machine.resolve(case)
                descriptor_count += 1
                opaque_x = im.w - 1 - 5 if flip & 1 else 5
                opaque_y = im.h - 1 - 3 if flip & 2 else 3
                for points in ([(1, opaque_x, opaque_y)],
                               [(0, opaque_x + 1, opaque_y)]):
                    sprite = world(mask(16, 9, 2, points), *position, 0, (0, 0, *screen))
                    pixel_count += machine.pixels(case, raw, sprite)
        count += descriptor_count + pixel_count
        assert (descriptor_count, pixel_count) == (94, 96)
        print('G4_BOB_RESOLVE_RELOCATION_MC68020_PASS', hex(base),
              'descriptors', descriptor_count, 'pixel/rectangle', pixel_count,
              'candidate bridge/resolver/kernel; Bob callbacks modeled', flush=True)
    assert count == 380
    print('G4_BOB_RESOLVE_DYNAMIC_MC68020_PASS', count,
          'ABI/canaries/signed bounds/context drift/clipping/masks/hotspots/flips;',
          'no public Bob rendering or AMOS B/C/D claim', flush=True)
    return count
