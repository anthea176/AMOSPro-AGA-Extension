#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise real MC68020 OS-merged Copper readback opcodes with pinned streams.

This is read-only CPU-visible LOF evidence, NOT hardware DMA proof,
AP20 qualification, public RC1, or an installable library.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into
from subprocess import run
from tempfile import TemporaryDirectory

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import *

BASES = (0x10000, 0x18000)
CTX = 0x70000
GFX = 0x80000
VP = 0x90000
UCL = 0x91000
VIEW = 0xa0000
CPR = 0xa1000
LOF = 0xb0000
OLD_LOF = 0xc0000
STREAM0 = 0xd0000
STREAM1 = 0xe0000
STACK = 0x1e0000
STOP = 0x30000
D = (UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2,
     UC_M68K_REG_D3, UC_M68K_REG_D4, UC_M68K_REG_D5,
     UC_M68K_REG_D6, UC_M68K_REG_D7)
A = (UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2,
     UC_M68K_REG_A3, UC_M68K_REG_A4, UC_M68K_REG_A5,
     UC_M68K_REG_A6)


def fixtures(case):
    ctx = bytearray(60)
    gfx = bytearray(64)
    vp = bytearray(64)
    view = bytearray(16)
    cpr = bytearray(16)
    pairs = [
        (0x0e41, 0xfffe),
        (0x0120, STREAM0 >> 16),
        (0x0122, STREAM0 & 0xffff),
        (0x0124, STREAM1 >> 16),
        (0x0126, STREAM1 & 0xffff),
        (0xffff, 0xfffe),
    ]
    pack_into(">I", ctx, 0, 0x50324832)
    pack_into(">I", ctx, 4, 3)  # P2_REQUESTED
    pack_into(">I", ctx, 12, VP)
    pack_into(">I", ctx, 20, UCL)
    pack_into(">I", ctx, 32, STREAM0)
    pack_into(">I", ctx, 36, STREAM1)
    pack_into(">I", ctx, 40, 1)  # HELD, never permission to free
    pack_into(">I", ctx, 44, VIEW)
    pack_into(">I", ctx, 48, OLD_LOF)
    pack_into(">I", ctx, 56, 1)
    pack_into(">H", gfx, 20, 40)
    pack_into(">I", gfx, 34, VIEW)
    pack_into(">I", gfx, 50, LOF)
    pack_into(">I", gfx, 54, 0)
    pack_into(">I", vp, 20, UCL)
    pack_into(">I", view, 4, CPR)
    pack_into(">I", cpr, 4, LOF)
    pack_into(">H", cpr, 8, 64)

    if case == "pending":
        pack_into(">I", ctx, 4, 1)
    elif case == "same_lof":
        pack_into(">I", gfx, 50, OLD_LOF)
    elif case == "missing":
        pairs[4] = (0x0180, 0x0000)
    elif case == "override":
        pairs.insert(-1, (0x0122, 0x1234))
    elif case == "prior_os_move":
        pairs.insert(0, (0x0122, 0x9876))
    elif case == "wrong_pointer":
        pack_into(">I", ctx, 32, STREAM0 + 2)
    elif case == "foreign_view":
        pack_into(">I", gfx, 34, VIEW + 4)
    elif case == "foreign_ucl":
        pack_into(">I", vp, 20, UCL + 12)
    elif case == "interlaced":
        pack_into(">I", gfx, 54, LOF + 0x200)
    elif case == "wrong_cpr":
        pack_into(">I", cpr, 4, LOF + 4)
    elif case == "no_cend":
        pairs[-1] = (0x0180, 0x1111)
    elif case == "truncated":
        pack_into(">H", cpr, 8, 4)
    elif case != "valid":
        raise ValueError(case)
    raw = b"".join(pack(">HH", *p) for p in pairs)
    return ((CTX, bytes(ctx)), (GFX, bytes(gfx)), (VP, bytes(vp)),
            (VIEW, bytes(view)), (CPR, bytes(cpr)), (LOF, raw))


def real_cpu(blob, base, case, expected):
    u = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0, 0x200000)
    u.mem_write(base, blob)
    chunks = fixtures(case)
    for addr, data in chunks:
        u.mem_write(addr, data)
    u.mem_write(STACK, pack(">I", STOP))
    u.reg_write(UC_M68K_REG_SR, 0x2000)
    for i, reg in enumerate(D + A):
        u.reg_write(reg, (0x33000000 + i * 0x01010101) & 0xffffffff)
    u.reg_write(A[0], CTX)
    u.reg_write(A[1], GFX)
    before_d = [u.reg_read(reg) for reg in D[1:]]
    before_a = [u.reg_read(reg) for reg in A]
    u.reg_write(UC_M68K_REG_A7, STACK)
    u.emu_start(base, STOP, count=20000)
    assert u.reg_read(UC_M68K_REG_PC) == STOP, (base, case, "PC")
    assert u.reg_read(UC_M68K_REG_A7) == STACK + 4, (base, case, "SP")
    assert [u.reg_read(reg) for reg in D[1:]] == before_d, (base, case, "D")
    assert [u.reg_read(reg) for reg in A] == before_a, (base, case, "A")
    for addr, data in chunks:
        assert bytes(u.mem_read(addr, len(data))) == data, (base, case, "WRITE")
    assert bytes(u.mem_read(base, len(blob))) == blob, (base, case, "CODE")
    got = u.reg_read(D[0])
    want = expected & 0xffffffff
    assert got == want, (base, case, got, want)
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    args = parser.parse_args()
    src = args.source_root.resolve() / "src/native/m19_s3/M19_S3A3_OS_LOF_CONFIRM_MC68020.s"
    assert b"AGA_NATIVE_MIN_CPU: MC68020" in src.read_bytes()
    with TemporaryDirectory(prefix="m19_lof_confirm_") as folder:
        folder = Path(folder)
        binaries = []
        for i in range(2):
            dest = folder / ("confirm%d.bin" % i)
            run([str(args.vasm.resolve()), "-m68020", "-no-opt", "-Fbin",
                 "-quiet", "-o", str(dest), str(src)], check=True)
            binaries.append(dest.read_bytes())
        assert binaries[0] == binaries[1]
        cases = {
            "valid": 1, "pending": 0, "same_lof": 0,
            "missing": 0, "override": 0, "prior_os_move": 1,
            "wrong_pointer": 0, "foreign_view": -211,
            "foreign_ucl": -211, "interlaced": -211,
            "wrong_cpr": -211, "no_cend": 0, "truncated": 0,
        }
        total = sum(real_cpu(binaries[0], base, case, rc)
                    for base in BASES for case, rc in cases.items())
        assert total == 26
        print("M19_OS_LOF_CONFIRM_MC68020_CPU_PASS", total,
              "bytes", len(binaries[0]),
              "sha256", sha256(binaries[0]).hexdigest(), flush=True)
        print("M19_CPU_LOF_ONLY_NOT_DMA_NOT_PUBLIC_NOT_INSTALLABLE", flush=True)


if __name__ == "__main__":
    main()
