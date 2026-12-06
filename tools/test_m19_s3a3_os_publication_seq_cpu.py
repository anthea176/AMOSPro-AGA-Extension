#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""True MC68020 exercise of P19 OS 3/4/5 sequence with mocked OWNER.

The source is really assembled twice via pinned VASM and run in Unicorn
M68020 at two addresses; OWNER effects are injected through an assembly
stub. It is not evidence that Intuition made DMA execute or any public RC1.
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
ROOT = 0x90000
FLAGS = 0xa0000
STACK = 0x1e0000
STOP = 0x30000
S3X_SWAP = 1796
S3X_READY = 1836
S3X_ALLOC_JOURNAL = 1844
D = (UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2,
     UC_M68K_REG_D3, UC_M68K_REG_D4, UC_M68K_REG_D5,
     UC_M68K_REG_D6, UC_M68K_REG_D7)
A = (UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2,
     UC_M68K_REG_A3, UC_M68K_REG_A4, UC_M68K_REG_A5,
     UC_M68K_REG_A6)

PREFIX = """
S3X_SWAP equ 1796
S3X_READY equ 1836
S3X_ALLOC_JOURNAL equ 1844
FLAGS equ $a0000
"""

OWNER_STUB = """
AGSP_S3A3_OWNER:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l #FLAGS,a0
    move.l (a0),d1
    cmpi.l #3,d1
    bhi.s osp_mock_bad
    addq.l #1,(a0)
    move.l d0,20(a0,d1.l*4)
    cmpi.l #3,d0
    beq.s osp_mock_build
    cmpi.l #4,d0
    beq.s osp_mock_request
    cmpi.l #5,d0
    beq.s osp_mock_confirm
osp_mock_bad:
    moveq #0,d0
    bra.s osp_mock_out
osp_mock_build:
    move.l 4(a0),d0
    bra.s osp_mock_out
osp_mock_request:
    move.l 8(a0),d0
    cmpi.l #1,d0
    bne.s osp_mock_out
    bset #7,S3X_ALLOC_JOURNAL(a4)
    bra.s osp_mock_out
osp_mock_confirm:
    move.l 12(a0),d0
osp_mock_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
"""

CASES = (
    ("success", (1, 1, 1), 3, 1, 16, 0, 2, (3, 4, 5), True),
    ("build_no", (0, 1, 1), 3, 1, 16, 0, -211, (3,), True),
    ("build_pending", (-211, 1, 1), 3, 1, 16, 0, -211, (3,), True),
    ("request_no", (1, 0, 1), 3, 1, 16, 0, -211, (3, 4), True),
    ("request_pending", (1, -211, 1), 3, 1, 16, 0, -211, (3, 4), True),
    ("confirm_no", (1, 1, 0), 3, 1, 16, 0, -211, (3, 4, 5), True),
    ("confirm_pending", (1, 1, -211), 3, 1, 16, 0, -211, (3, 4, 5), True),
    ("ready_not_packed", (1, 1, 1), 2, 1, 16, 0, 0, (), False),
    ("swap_not_unpublished", (1, 1, 1), 3, 2, 16, 0, 0, (), False),
    ("old_journal_uncertain", (1, 1, 1), 3, 1, 0x80000010, 0, -211, (), True),
    ("width64", (1, 1, 1), 3, 1, 64, 0x000000fc, 2, (3, 4, 5), True),
)


def real_cpu(blob, base, case):
    (name, returns, ready, swap, journal, mask, result, calls, sticky) = case
    u = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0, 0x200000)
    u.mem_write(base, blob)
    root = bytearray(2048)
    pack_into(">I", root, S3X_READY, ready)
    pack_into(">I", root, S3X_SWAP, swap)
    pack_into(">I", root, S3X_ALLOC_JOURNAL, journal)
    u.mem_write(ROOT, bytes(root))
    flags = bytearray(64)
    for i, rc in enumerate(returns):
        pack_into(">I", flags, 4 + 4*i, rc & 0xffffffff)
    u.mem_write(FLAGS, bytes(flags))
    u.mem_write(STACK, pack(">I", STOP))
    u.reg_write(UC_M68K_REG_SR, 0x2000)
    for i, reg in enumerate(D + A):
        u.reg_write(reg, (0x33000000 + i * 0x01010101) & 0xffffffff)
    u.reg_write(UC_M68K_REG_A4, ROOT)
    u.reg_write(UC_M68K_REG_D7, 64 if name == "width64" else 16)
    u.reg_write(UC_M68K_REG_D5, mask)
    original_d = [u.reg_read(reg) for reg in D[1:]]
    original_a = [u.reg_read(reg) for reg in A]
    u.reg_write(UC_M68K_REG_A7, STACK)
    u.emu_start(base, STOP, count=5000)
    assert u.reg_read(UC_M68K_REG_PC) == STOP, (name, "PC")
    assert u.reg_read(UC_M68K_REG_A7) == STACK + 4, (name, "SP")
    assert [u.reg_read(reg) for reg in D[1:]] == original_d, (name, "D")
    assert [u.reg_read(reg) for reg in A] == original_a, (name, "A")
    got = u.reg_read(D[0])
    assert got == (result & 0xffffffff), (name, got, result)
    observed = u.mem_read(FLAGS, len(flags))
    count = int.from_bytes(observed[:4], "big")
    assert count == len(calls), (name, count, calls)
    received = tuple(int.from_bytes(observed[20+4*i:24+4*i], "big")
                     for i in range(count))
    assert received == calls, (name, received, calls)
    after = u.mem_read(ROOT, len(root))
    expected_j = journal | (0x80000000 if sticky else 0)
    assert int.from_bytes(after[S3X_ALLOC_JOURNAL:S3X_ALLOC_JOURNAL+4], "big") == expected_j
    assert int.from_bytes(after[S3X_READY:S3X_READY+4], "big") == ready
    assert int.from_bytes(after[S3X_SWAP:S3X_SWAP+4], "big") == swap
    for i in range(0, len(root), 4):
        if i not in (S3X_ALLOC_JOURNAL,):
            assert after[i:i+4] == root[i:i+4], (name, "unallowed root edit", i)
    assert bytes(u.mem_read(base, len(blob))) == blob
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    args = parser.parse_args()
    import sys
    root = args.source_root.resolve()
    sys.path.insert(0, str(root / "tools"))
    import m19_s3a3_os_frame_source as frame
    native = frame.verified(root, frame.SEQ, frame.SEQ_BLOB)
    assert "AGSP_S3A3_OS_PUBLICATION_SEQ:" in native
    assert "bsr.l AGSP_S3A3_OWNER" in native
    assert "jsr -270(a6)" not in native
    assert "s3x_ow_swap_call" not in native
    with TemporaryDirectory(prefix="m19_p19_os_seq_cpu_") as folder:
        folder = Path(folder)
        source = folder / "test.s"
        source.write_text(PREFIX + native + "\n" + OWNER_STUB,
                          encoding="ascii")
        bins = []
        for i in range(2):
            dest = folder / ("seq%d.bin" % i)
            run([str(args.vasm.resolve()), "-m68020", "-no-opt", "-Fbin",
                 "-quiet", "-o", str(dest), str(source)], check=True)
            bins.append(dest.read_bytes())
        assert bins[0] == bins[1]
        cases = sum(real_cpu(bins[0], b, c)
                    for b in BASES for c in CASES)
        assert cases == 22
        print("M19_P19_OS_SEQUENCE_REAL_MC68020_CPU_PASS", cases,
              "bytes", len(bins[0]), "sha256", sha256(bins[0]).hexdigest(),
              flush=True)
        print("M19_P19_OS_FRAME_NO_PUBLIC_RC1_NO_DMA_RECLAIM", flush=True)


if __name__ == "__main__":
    main()
