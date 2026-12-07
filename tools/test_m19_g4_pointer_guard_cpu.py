#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Execute the exact linked G4 channel-1 guard, acquisition and receipt.

Only the AmigaOS vectors are modeled. Entry trampolines precede a byte
exact copy of the candidate Sprite unit; no native branch is replaced.
The inherited fixture checks every read/write, stack and saved register,
and leaves the foreign Intuition Sprite descriptor unmapped.
"""
from __future__ import annotations

from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import unpack_ap20
from test_m19_s3a2_pointer_guard_gate_a import (
    Machine, GFX, VP, CI, TAB, LOF, SHF, REC, POINTER, MASK,
)


ENTRIES = ('AGSP_S3A2_POINTER_PROOF', 'AGSP_S3A2_GET_ONE',
           'AGSP_S2D_ACQUIRE_BLANK_PAIR', 'AGSP_S3A2_POINTER_RECEIPT')


def linked_fixture(image, report, base):
    _, parts, _ = unpack_ap20(image)
    unit = parts[report['sprite_group']]
    assert unit.startswith(DISPATCH_V2)
    native = unit[len(DISPATCH_V2):]
    # Four four-byte entry branches, then four absolute harness jumps.
    # The complete candidate code starts at base+40 with identical bytes.
    jumps = b''
    for label in ENTRIES:
        offset = report['source_symbols'][label]
        assert 0 <= offset < len(native) and not offset & 1
        jumps += pack('>HI', 0x4ef9, base + 40 + offset)
    entries = b''.join(pack('>Hh', 0x6000, 16 + 6*i - (4*i + 2))
                       for i in range(4))
    code = entries + jumps + native
    assert len(entries + jumps) == 40 and code[40:] == native
    return code


def run(image, report):
    count = 0
    for base in (0x1000, 0x10000):
        code = linked_fixture(image, report, base)
        for version in (39, 40):
            for width, w, h in ((16, 320, 256), (32, 352, 288),
                                (64, 640, 480), (16, 16, 1),
                                (32, 352, 32767), (64, 32767, 32767)):
                m = Machine(code, base, width=width, version=version)
                m.w16(VP+24, w); m.w16(VP+26, h)
                assert m.invoke(0)[0] == 7 and not m.gets, (base, version, w, h)
                assert m.invoke(8) == (1, 0) and m.gets == 1
                assert m.get(REC+24) == 5
                assert m.invoke(12)[0] == 7
                assert m.calls == ['Forbid', 'Get1', 'Permit']
                count += 1
            for w, h in ((0, 288), (15, 288), (32768, 288), (65535, 288),
                         (352, 0), (352, 32768), (352, 65535)):
                m = Machine(code, base, width=32, version=version)
                m.w16(VP+24, w); m.w16(VP+26, h)
                assert m.invoke(0)[0] == 0, (base, version, w, h)
                assert m.invoke(4) == (MASK, 1) and not m.gets
                assert not m.get(REC+24) and m.calls == ['Forbid', 'Permit']
                count += 1
        # A wider ViewPort never excuses ownership, mode or Copper drift.
        # In particular the channel-1 mode proof remains exact $5000;
        # this patch does not advertise an additional display mode.
        for address, size, value in (
            (GFX+166, 1, 0xff), (GFX+448, 1, 3), (GFX+452, 1, 2),
            (TAB+4, 4, POINTER), (VP+32, 2, 0x5004),
            (LOF, 4, 0x01240000), (SHF+4, 4, 0x010c0021),
            (CI+30, 2, 3),
        ):
            m = Machine(code, base, width=32, version=40)
            m.w16(VP+24, 352); m.w16(VP+26, 288)
            {1:m.w8, 2:m.w16, 4:m.w32}[size](address, value)
            assert m.invoke(0)[0] == 0, (base, hex(address), value)
            assert m.invoke(4) == (MASK, 1) and not m.gets
            assert not m.get(REC+24) and m.calls == ['Forbid', 'Permit']
            count += 1
    assert count == 68
    print('G4_POINTER_DYNAMIC_LINKED_MC68020_PASS', count,
          'exact candidate; no foreign pointer dereference; OS modeled', flush=True)
    return count
