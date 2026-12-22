#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Gate A of the in-memory AP20 Line/Quad bridge. Both placements are simulated."""
import argparse
from pathlib import Path
from struct import pack
from unittest.mock import patch

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.m68k_const import UC_CPU_M68K_M68020

import test_m5_generic as generic
import test_m19_g015_alpha26_g12_cpu as abi
from test_m5_generic import AR, DR, AMOS, STATE, EXEC, GFX, DB, SB, BITMAP
from test_m12_blit_safe_r27 import SafeCopyMachine
from test_primitive_line_cpu import Line, CUSTOM, raster
from test_primitive_quad_cpu import coverage
from build_primitives_in_memory import active, build_p2

W, H = 33, 23
LINE, QUAD = "aga blit line", "aga blit quad"
COORDS = {LINE: (31, 2, 1, 21), QUAD: (-2, 1, 29, -1, 35, 19, 3, 26)}


class Machine(SafeCopyMachine):
    # Reuse the independent line-mode register decoder on the actual DB planes.
    draw = Line.draw
    custom = Line.custom

    def __init__(self, image, depth, front, pending, ready):
        super().__init__(image, width=W, height=H, depth=depth, front=front,
                         pending=pending, safe_ready=ready)
        assert self.uc.ctl_get_cpu_model() == UC_CPU_M68K_M68020
        self.front_planes = abi.front_guard(self, front)
        self.m, self.w, self.h = self.uc, W, H
        self.pitch, self.size = self.stride, self.plane_size
        self.owned = self.ready = False
        self.launches = 0
        self.octants = set()
        self.fast = None
        self.attrs = {0: H, 4: depth, 8: W, 12: 10}
        for base, length in ((EXEC, 534), (GFX, 960)):
            self.uc.mem_write(base+16, pack(">HHH", length, 0, 39))
        for vector in (EXEC-534, GFX-960, GFX-456, GFX-462, GFX-228):
            self.uc.mem_write(vector, b"\x4e\x75")
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.custom, begin=CUSTOM, end=CUSTOM+4095)

    def os_call(self, uc, address, size, user):
        if address == EXEC-372:
            return super().os_call(uc, address, size, user)
        result = 0
        if address == EXEC-534:
            assert self.a(6) == EXEC
            addr = self.a(1)
            if addr != self.fast and any(p <= addr < p+self.size for p in self.planes):
                result = 2
        else:
            assert self.a(6) == GFX
            if address == GFX-960:
                assert self.a(0) == self.expected_bitmap
                result = self.attrs[self.d(1)]
            elif address == GFX-456:
                assert not self.owned and not self.get(DB+20) & 1
                self.owned = True
            elif address == GFX-228:
                self.waits += 1
                if self.pending is not None:
                    self.draw(self.pending)
                    self.pending = None
                self.ready = self.owned
            else:
                assert address == GFX-462, hex(address)
                assert self.owned and self.ready and self.pending is None
                self.owned = self.ready = False
        uc.reg_write(DR[0], result)
        for reg in (DR[1], AR[0], AR[1]):
            uc.reg_write(reg, 0xdeadbeef)


def invoke(m, pc, args, pixels, launches):
    expected = [bytearray(b) for b in m.snapshot()]
    for x, y in pixels:
        index, mask = y*m.stride+x//8, 128 >> (x % 8)
        for i, plane in enumerate(expected):
            if args[-1] & (1 << i):
                plane[index] |= mask
            else:
                plane[index] &= 255 ^ mask
    front = m.get(DB+8)
    start = abi.ARGS-4
    stack = pack(">"+"I"*(len(args)+1), 0x89abcdef,
                 *(v & 0xffffffff for v in reversed(args[:-1])), 0x12345678)
    m.uc.mem_write(start, stack)
    # Checks return PC, SP, A3 consumption, D2 integer and all saved registers.
    result = abi.call(m, pc, args)
    assert result == int(bool(pixels)), (args, result)
    assert m.uc.mem_read(start, len(stack)) == stack
    assert not m.owned and m.pending is None and m.launches == launches
    assert m.snapshot() == expected, args
    if pixels:
        assert m.waits and not m.get(DB+20) & 1
    else:
        assert m.plane_writes == 0
    abi.guard_ok(m, m.front_planes, front)


def run(image, expected_routes=((264, 267, 0), (266, 267, 4))):
    tokens, parts, _ = abi.unpack_ap20(image)
    rows = {r["name"]: r for r in abi.walk_tokens(tokens) if r["signature"]}
    assert abi.route(parts, rows, LINE) == expected_routes[0]
    assert abi.route(parts, rows, QUAD) == expected_routes[1]
    count = 0
    for layout in ("runtime", "direct"):
        for name, coords in COORDS.items():
            for depth in range(1, 9):
                for front in (0, 1):
                    pending = 3 if front else 2
                    m = Machine(image, depth, front, pending, False)
                    pc = abi.install(m, parts, rows, name, layout)
                    args = coords + (0xa5 & ((1 << depth)-1),)
                    if front:
                        invoke(m, pc, args, set(), 0)
                        assert m.safe_calls == 1 and m.get(DB+20) == 3 and not m.waits
                        m.safe_ready = True
                        count += 1
                    points = (set(raster(*coords)) if name == LINE else
                              coverage(list(zip(coords[::2], coords[1::2])), W, H))
                    assert points
                    invoke(m, pc, args, points, depth if name == LINE else 0)
                    assert m.safe_calls == 2*front and m.get(DB+20) == 2
                    count += 1
                    if name == LINE:
                        clipped = (-7, 3, 39, 19)
                        points = {(x, y) for x, y in raster(*clipped) if 0 <= x < W and 0 <= y < H}
                        invoke(m, pc, clipped+(0,), points, depth)
                        assert m.safe_calls == 2*front
                        count += 1

            invalid = [coords+(-1,), coords+(16,), (16384,)+coords[1:]+(5,),
                       (-16384,)+coords[1:]+(5,), (-5, -2)*(len(coords)//2)+(5,)]
            if name == QUAD:
                invalid.append((1, 1, 30, 2, 4, 4, 1, 20, 5))
            for args in invalid:
                m = Machine(image, 4, 0, 0, False)
                invoke(m, abi.install(m, parts, rows, name, layout), args, set(), 0)
                count += 1

            for address, value in ((AMOS+456, 0), (STATE, 0), (STATE+32, 0),
                                   (STATE+28, 3), (DB, 0), (DB+4, 0), (DB+8, 2),
                                   (SB+0x100, BITMAP), (DB+12, 0), (4, 0),
                                   (EXEC+296, 0), (EXEC+16, 532 << 16),
                                   (GFX+16, 958 << 16), (GFX+20, 38 << 16),
                                   (EXEC+20, 38 << 16), ("fast", 0), ("flags", 2)):
                pending = int(address == DB+12)
                m = Machine(image, 4, 0, pending, True)
                if address == "fast":
                    m.fast = m.planes[-1]+(H-1)*m.pitch+m.meta["row_bytes"]-1
                elif address == "flags":
                    m.attrs[12] = value
                else:
                    m.put(address, value)
                invoke(m, abi.install(m, parts, rows, name, layout), coords+(5,), set(), 0)
                assert not m.safe_calls and m.get(DB+20) == pending and not m.waits, address
                count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    args = parser.parse_args()
    parent = active()
    image, _ = build_p2(parent, args.vasm.resolve())
    with patch.object(generic, "UC_CPU_M68K_M68000", UC_CPU_M68K_M68020):
        count = run(image)
    assert active() == parent
    print("PRIMITIVE_BRIDGE_GATE_A_PASS", count, "calls, runtime/direct simulated")


if __name__ == "__main__":
    main()
