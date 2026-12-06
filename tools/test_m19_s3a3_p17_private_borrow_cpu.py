#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P17 actual MC68020 same-task guard with real v15 Enter/Leave and Exec mocks.

P11's source-derived Enter/Leave runs in the SAME Unicorn instance as P17.
The helper itself has no OS calls and no memory side effects. An AP20 RBSR
pseudo-instruction is not executed by Unicorn; P17's true AP20 relocation is
audited independently by the authenticated in-memory P17 builder.
"""
import argparse
import tempfile
from pathlib import Path
from struct import pack

from unicorn.m68k_const import UC_M68K_REG_A7, UC_M68K_REG_PC, UC_M68K_REG_SR

from build_m19_s3a3_p17_private_borrow_ap20_in_memory import (
    SOURCE, standalone, verified_source
)
from test_m19_s3a3_v15_root_lifecycle_cpu import (
    RootMachine, native, ROOT, ANCHOR, OTHER, TASK, STACK, STOP, D, A
)

GUARD_BASE = 0x2a000
CASES = (
    "valid", "valid_owner_pinned", "not_entered", "root_null", "root_odd",
    "task_null", "task_odd", "foreign_task_argument", "borrow_task_changed",
    "os_owner_changed", "borrow_count_zero", "borrow_count_two",
    "foreign_waiter", "bad_magic", "v14_tag", "after_leave_pinned",
)


def guard_call(machine, code, mode, root_arg, task_arg):
    u = machine.u
    u.mem_write(GUARD_BASE, code)
    before_memory = bytes(u.mem_read(ANCHOR, 2136))
    before_guard = bytes(u.mem_read(GUARD_BASE, len(code)))
    before_calls = tuple(machine.calls)
    u.mem_write(STACK, pack(">I", STOP))
    for i,reg in enumerate(D):
        u.reg_write(reg, 0x11220000 + i * 0x10102)
    for i,reg in enumerate(A):
        u.reg_write(reg, 0x90000 + i * 0x1010)
    u.reg_write(A[0], root_arg)
    u.reg_write(A[1], task_arg)
    u.reg_write(UC_M68K_REG_SR, 0x2000)
    u.reg_write(UC_M68K_REG_A7, STACK)
    preserved_d = tuple(u.reg_read(reg) for reg in D[1:])
    preserved_a = tuple(u.reg_read(reg) for reg in A)
    u.emu_start(GUARD_BASE, STOP, count=256)
    assert u.reg_read(UC_M68K_REG_PC) == STOP, (mode, "PC")
    assert u.reg_read(UC_M68K_REG_A7) == STACK+4, (mode, "RTS stack")
    assert tuple(u.reg_read(reg) for reg in D[1:]) == preserved_d
    assert tuple(u.reg_read(reg) for reg in A) == preserved_a
    assert bytes(u.mem_read(ANCHOR, 2136)) == before_memory
    assert bytes(u.mem_read(GUARD_BASE, len(code))) == before_guard
    assert tuple(machine.calls) == before_calls, ("unexpected OS LVO", mode)
    expected = int(mode in ("valid", "valid_owner_pinned"))
    actual = u.reg_read(D[0])
    assert actual == expected, (hex(machine.base), mode, actual, expected)
    return 1


def exercise(root_code, guard_code, base, mode):
    machine = RootMachine(root_code, base, "clean")
    a0, a1 = ROOT, TASK
    if mode != "not_entered":
        result, reason = machine.invoke(0)
        assert (result, reason) == (ROOT, 0)
        assert machine.allocated and machine.registered
        assert machine.u.reg_read(UC_M68K_REG_A7) == STACK+4
    if mode in ("valid_owner_pinned", "after_leave_pinned"):
        machine.setl(ROOT+2076, 0xb0000)
    if mode == "root_null":
        a0 = 0
    elif mode == "root_odd":
        a0 = ROOT + 1
    elif mode == "task_null":
        a1 = 0
    elif mode == "task_odd":
        a1 = TASK + 1
    elif mode == "foreign_task_argument":
        a1 = OTHER
    elif mode == "borrow_task_changed":
        machine.setl(ANCHOR+72, OTHER)
    elif mode == "os_owner_changed":
        machine.setl(ANCHOR+40, OTHER)
    elif mode == "borrow_count_zero":
        machine.setw(ANCHOR+14, 0)
    elif mode == "borrow_count_two":
        machine.setw(ANCHOR+14, 2)
    elif mode == "foreign_waiter":
        machine.setw(ANCHOR+44, 1)
    elif mode == "bad_magic":
        machine.setl(ANCHOR+48, 0x41475351)
    elif mode == "v14_tag":
        machine.setl(ANCHOR+52, 0x000e0854)
    elif mode == "after_leave_pinned":
        assert machine.invoke(1) == (1,0)
        assert machine.registered and machine.allocated and not machine.freed
        assert bytes(machine.u.mem_read(ANCHOR+52,4)) == pack(">I",0x000f0858)
    return guard_call(machine,guard_code,mode,a0,a1)


def negative_provenance(native_dir):
    raw = verified_source(native_dir)
    with tempfile.TemporaryDirectory(prefix="m19_p17_negative_") as folder:
        folder = Path(folder)
        for previous,changed in (
            (b"$000f0858",b"$000e0854"),
            (b"cmpa.l 16(a0),a1",b"cmpa.l 20(a0),a1"),
            (b"moveq #1,d0",b"moveq #2,d0"),
        ):
            assert previous in raw
            (folder/SOURCE).write_bytes(raw.replace(previous,changed))
            try:
                verified_source(folder)
            except AssertionError:
                continue
            raise AssertionError("altered P17 guard source accepted")
    return 3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", required=True, type=Path)
    parser.add_argument("--source-dir", type=Path,
                        default=Path("src/native/m19_s3"))
    a = parser.parse_args()
    root_code = native(a.vasm.resolve())
    guard_code = standalone(a.vasm.resolve(), a.source_dir.resolve())
    n = 0
    for base in (0x10000, 0x18000):
        for case in CASES:
            n += exercise(root_code,guard_code,base,case)
    assert n == 32
    assert negative_provenance(a.source_dir.resolve()) == 3
    print("M19_P17_V15_BORROW_GUARD_CPU_MC68020_PASS",n,
          "real Enter/Leave + 3 source mutations refused")
    print("P17_SOURCE_ONLY_NO_PUBLIC_CALL_NO_DMA_OR_AMOS_RUNTIME")


if __name__ == "__main__":
    main()
