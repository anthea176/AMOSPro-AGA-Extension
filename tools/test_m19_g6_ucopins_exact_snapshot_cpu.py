#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact CopIns snapshot in a *standalone* private 68020 CPU component.

No AMOS/AP20 link, no OS, no actual DMA, no Lib, no background work.
The caller supplies stable, disjoint owned buffers. The tests verify
exact content identity and a sticky refusal; they also demonstrate the
unresolved race BETWEEN a successful comparison and Sprite publication.
"""
import argparse
from pathlib import Path
from struct import pack, unpack
from hashlib import sha256

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import (
    UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_A7,
    UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2,
    UC_M68K_REG_A3, UC_M68K_REG_A4, UC_M68K_REG_A5,
    UC_M68K_REG_A6, UC_M68K_REG_D0, UC_M68K_REG_D1,
    UC_M68K_REG_D2, UC_M68K_REG_D3, UC_M68K_REG_D4,
    UC_M68K_REG_D5, UC_M68K_REG_D6, UC_M68K_REG_D7,
)

CODE = 0x20000
STOP = 0x30000
SOURCE = 0x150000
COPY = 0x170000
META = 0x190000
STACK = 0x2c0000
MAX_COUNT = 1023
DATA_MAX = 6 * MAX_COUNT
REGS = {
    UC_M68K_REG_D1: 0x11223344,
    UC_M68K_REG_D2: 0x22334455,
    UC_M68K_REG_D3: 0x33445566,
    UC_M68K_REG_D4: 0x44556677,
    UC_M68K_REG_D5: 0x55667788,
    UC_M68K_REG_D6: 0x66778899,
    UC_M68K_REG_D7: 0x778899AA,
    UC_M68K_REG_A3: 0x182000,
    UC_M68K_REG_A4: 0x183000,
    UC_M68K_REG_A5: 0x184000,
    UC_M68K_REG_A6: 0x185000,
}


def payload(count):
    assert 2 <= count <= MAX_COUNT
    items = ((0, 0x180, 0xF00 if i == 0 else (i * 13 + 0x100) & 0x0FFF)
             for i in range(count - 1))
    return b"".join(pack(">HHH", *x) for x in
                    [*items, (1, 10000, 255)])


class NativeCPU:
    def __init__(self, binary):
        assert binary[:2] == b"\x60\x00"
        assert 64 < len(binary) < 2048, ("unexpected standalone code bytes", len(binary))
        self.raw = binary
        self.uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0, 0x400000)
        self.uc.mem_write(CODE, binary)
        self.count = None
        self.data = b""

    def load(self, count):
        self.count = count
        self.data = payload(count)
        self.uc.mem_write(SOURCE - 8, bytes([0xA7])*8)
        self.uc.mem_write(COPY - 8, bytes([0xC7])*8)
        self.uc.mem_write(SOURCE, self.data)
        self.uc.mem_write(COPY, bytes([0xCF])*len(self.data))
        self.uc.mem_write(SOURCE + len(self.data), bytes([0xA8])*8)
        self.uc.mem_write(COPY + len(self.data), bytes([0xC8])*8)
        self.uc.mem_write(META, bytes(12))

    def metadata(self):
        return unpack(">HHII", self.uc.mem_read(META, 12))

    def call(self, entry, count=None, *, source=SOURCE, target=COPY):
        assert entry in ("capture", "verify", "retire")
        pc = CODE + {"capture": 0, "verify": 4, "retire": 8}[entry]
        args = {
            UC_M68K_REG_A0: source,
            UC_M68K_REG_A1: target,
            UC_M68K_REG_A2: META,
            UC_M68K_REG_D0: self.count if count is None else count,
            UC_M68K_REG_A7: STACK,
        }
        original = dict(REGS)
        original.update(args)
        for reg, value in original.items():
            self.uc.reg_write(reg, value)
        self.uc.mem_write(STACK, pack(">I", STOP))
        self.uc.reg_write(UC_M68K_REG_PC, pc)
        self.uc.emu_start(pc, STOP, count=80000)
        assert self.uc.reg_read(UC_M68K_REG_PC) == STOP, entry
        assert self.uc.reg_read(UC_M68K_REG_A7) == STACK + 4, entry
        for reg, expected in REGs_except_d0(original):
            actual = self.uc.reg_read(reg)
            assert actual == expected, (entry, reg, hex(actual), hex(expected))
        return self.uc.reg_read(UC_M68K_REG_D0)

    def verify_guards(self):
        n = len(self.data)
        assert bytes(self.uc.mem_read(SOURCE - 8, 8)) == bytes([0xA7])*8
        assert bytes(self.uc.mem_read(COPY - 8, 8)) == bytes([0xC7])*8
        assert bytes(self.uc.mem_read(SOURCE + n, 8)) == bytes([0xA8])*8
        assert bytes(self.uc.mem_read(COPY + n, 8)) == bytes([0xC8])*8


def REGs_except_d0(original):
    return [(reg, val) for reg, val in original.items()
            if reg not in (UC_M68K_REG_D0, UC_M68K_REG_A7)]


def run_tests(binary):
    cases = 0
    m = NativeCPU(binary)
    m.load(9)
    assert m.call("verify") == 0
    assert m.call("capture") == 1
    assert m.metadata() == (1, 9, SOURCE, COPY)
    assert bytes(m.uc.mem_read(COPY, 54)) == m.data
    assert m.call("verify") == 1
    assert m.call("verify") == 1
    assert m.call("capture") == 0 and m.metadata()[0] == 0  # cannot republish live
    assert m.call("verify") == 0
    assert m.call("retire") == 1 and m.metadata() == (0, 0, 0, 0)
    assert m.call("retire") == 1
    m.verify_guards()
    cases += 1
    print("G6_EXACT_SNAPSHOT_LIFECYCLE_PASS 9 instructions, sticky revoke, idempotent retire",
          flush=True)

    for count in (2, 9, MAX_COUNT):
        m.load(count)
        assert m.call("capture") == 1 and m.call("verify") == 1
        assert m.metadata() == (1, count, SOURCE, COPY)
        assert m.call("retire") == 1 and m.metadata() == (0, 0, 0, 0)
        m.verify_guards()
        cases += 1
    print("G6_EXACT_SNAPSHOT_BOUNDS_PASS 2,9,1023 instructions; bytes 12..6138",
          flush=True)

    for n in (0, 1, 1024, 65536):
        m.load(9)
        assert m.call("capture", n) == 0 and not m.metadata()[0]
        m.verify_guards()
        cases += 1
    print("G6_EXACT_SNAPSHOT_BOUNDS_REFUSED_PASS 0,1,1024,65536", flush=True)

    # A two-word change with the same elementary sum must be detected,
    # unlike a naive arithmetic checksum.
    m.load(9)
    assert m.call("capture") == 1
    a = 4
    b = 10
    left = int.from_bytes(m.uc.mem_read(SOURCE+a,2), "big")
    right = int.from_bytes(m.uc.mem_read(SOURCE+b,2), "big")
    m.uc.mem_write(SOURCE+a, pack(">H", left+1))
    m.uc.mem_write(SOURCE+b, pack(">H", right-1))
    assert m.call("verify") == 0 and m.metadata()[0] == 0
    m.uc.mem_write(SOURCE+a,pack(">H",left))
    m.uc.mem_write(SOURCE+b,pack(">H",right))
    assert m.call("verify") == 0  # restore cannot rearm
    m.verify_guards()
    cases += 1
    print("G6_EXACT_SNAPSHOT_EQUAL_SUM_DRIFT_REFUSED_PASS sticky", flush=True)

    # Valid RGB4 F00 -> F01, the exact defect in the previous G6 prototype.
    m.load(9)
    assert m.call("capture") == 1
    offset = 4
    old = bytes(m.uc.mem_read(SOURCE+offset,2))
    m.uc.mem_write(SOURCE+offset,pack(">H",(int.from_bytes(old,"big")+1)&0xfff))
    assert m.call("verify") == 0 and m.metadata()[0] == 0
    m.uc.mem_write(SOURCE+offset,old)
    assert m.call("verify") == 0
    cases += 1
    print("G6_EXACT_SNAPSHOT_VALID_RGB4_DRIFT_REFUSED_PASS", flush=True)

    # Moving identical contents to a different address does not represent
    # the same acquired source identity, even with an equal byte sequence.
    m.load(9)
    assert m.call("capture") == 1
    relocated = SOURCE + 0x4000
    m.uc.mem_write(relocated,m.data)
    assert m.call("verify", source=relocated) == 0
    assert m.metadata()[0] == 0 and m.call("verify") == 0
    cases += 1
    print("G6_EXACT_SNAPSHOT_POINTER_RELOCATION_REFUSED_PASS", flush=True)

    m.load(9)
    assert m.call("capture") == 1
    assert m.call("verify", count=8) == 0
    assert m.call("verify") == 0
    cases += 1
    print("G6_EXACT_SNAPSHOT_COUNT_RELOCATION_REFUSED_PASS", flush=True)

    m.load(9)
    assert m.call("capture", source=SOURCE, target=SOURCE+6) == 0
    assert m.metadata()[0] == 0
    cases += 1
    print("G6_EXACT_SNAPSHOT_BUFFER_OVERLAP_REFUSED_PASS", flush=True)

    # Fundamental TOCTOU witness. The comparator cannot prevent a write
    # AFTER return. A Sprite call following this is NOT certified safe.
    m.load(9)
    assert m.call("capture") == 1
    assert m.call("verify") == 1
    m.uc.mem_write(SOURCE+4,pack(">H",0x0123))
    assert m.metadata()[0] == 1
    cases += 1
    print("G6_EXACT_SNAPSHOT_AFTER_VERIFY_RACE_UNSAFE_WITNESS",
          "published metadata still live; no OS synchronization; NOT a pass",
          flush=True)
    assert m.call("verify") == 0 and not m.metadata()[0]
    assert m.call("retire") == 1
    m.verify_guards()

    print("G6_EXACT_SNAPSHOT_CPU_TESTS", cases,
          "contained native cases; compare exact but NOT atomic OS acquisition",
          flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    args = parser.parse_args()
    binary = args.binary.read_bytes()
    print("G6_EXACT_SNAPSHOT_PRIVATE_CODE",len(binary),sha256(binary).hexdigest(),
          "data max 6138 + 12 bytes per live Copper",flush=True)
    run_tests(binary)


if __name__ == "__main__":
    main()
