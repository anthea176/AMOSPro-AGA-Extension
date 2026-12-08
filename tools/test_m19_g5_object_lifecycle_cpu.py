#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5d: execute real emitted MC68020 with modeled Exec allocation services.

Private CPU proof only. No AMOS/WinUAE, AP20, public Close, B8 or DMA proof.
"""
from __future__ import annotations

from struct import pack, unpack
from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import (
    UC_CPU_M68K_M68020, UC_M68K_REG_D0, UC_M68K_REG_D1,
    UC_M68K_REG_A1,
)
from m19_g5_object_lifecycle_probe import emit, receipt, ISLAND_BYTES
from m19_g5_object_table_island_probe import emit as emit_p5c
from test_m19_p0e_object_table_native import (
    invoke, EXEC, STOP, OUTPUT, OWNER, OTHER, CANARY,
)

GUARD = bytes.fromhex("cafeb0bacab005ed") * 3


class ExecModel:
    def __init__(self, uc: Uc, island: int):
        self.uc = uc
        self.island = island
        self.live = False
        self.alloc_calls = 0
        self.free_calls = 0
        self.type_calls = 0
        self.fail_alloc = False
        self.fail_type_index = 0
        self.events = []
        uc.hook_add(UC_HOOK_CODE, self.hook)

    def hook(self, uc, address, _size, _user_data):
        if address == EXEC - 198:         # AllocMem
            n = uc.reg_read(UC_M68K_REG_D0)
            flags = uc.reg_read(UC_M68K_REG_D1)
            assert (n, flags) == (ISLAND_BYTES, 0x10001)
            self.alloc_calls += 1
            if self.fail_alloc:
                uc.reg_write(UC_M68K_REG_D0, 0)
                self.events.append("ALLOC_FAIL")
                return
            assert not self.live, "double allocation / leak"
            self.live = True
            uc.mem_write(self.island, bytes(ISLAND_BYTES))
            uc.reg_write(UC_M68K_REG_D0, self.island)
            self.events.append("ALLOC")
        elif address == EXEC - 534:       # TypeOfMem
            pointer = uc.reg_read(UC_M68K_REG_A1)
            self.type_calls += 1
            valid = self.live and self.island <= pointer < self.island + ISLAND_BYTES
            if self.type_calls == self.fail_type_index:
                valid = False
            uc.reg_write(UC_M68K_REG_D0, 1 if valid else 0)
            self.events.append("TYPE")
        elif address == EXEC - 210:       # FreeMem
            pointer = uc.reg_read(UC_M68K_REG_A1)
            n = uc.reg_read(UC_M68K_REG_D0)
            assert self.live and (pointer, n) == (self.island, ISLAND_BYTES), (
                "invalid FreeMem", pointer, n, self.live
            )
            self.live = False
            self.free_calls += 1
            self.events.append("FREE")


def machine(code: bytes, labels: dict, base: int, island: int):
    uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
    uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    uc.mem_map(0, 0x1000000)
    uc.mem_write(base, code)
    uc.mem_write(4, pack(">I", EXEC))
    uc.mem_write(EXEC + 0x128, pack(">H", 2))
    uc.mem_write(STOP, bytes.fromhex("4e71"))
    uc.mem_write(OUTPUT, CANARY)
    for offset in (-198, -210, -534):
        uc.mem_write(EXEC + offset, bytes.fromhex("4e75"))  # RTS
    uc.mem_write(island - 24, GUARD)
    uc.mem_write(island + ISLAND_BYTES, GUARD)
    model = ExecModel(uc, island)
    return uc, model, base + labels["object_root"], base + labels["object_lifecycle_state"]


def check():
    code, labels = emit()
    prefix, prior_labels = emit_p5c()
    assert code == emit()[0] and code.startswith(prefix)
    for name in ("put", "off", "read", "reset"):
        assert labels["object_" + name + "_raw_entry"] == prior_labels[
            "object_" + name + "_entry"
        ]
        assert labels["object_" + name + "_entry"] >= len(prefix)
    assert code[labels["object_lifecycle_state"]:] == bytes(8)
    disasm = list(Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020).
                  disasm(code[len(prefix):labels["object_lifecycle_state"]],
                         len(prefix)))
    assert sum(i.size for i in disasm) == (
        labels["object_lifecycle_state"] - len(prefix)
    )
    cases = 0
    for base, island in ((0x10000, 0x520000), (0x21000, 0x620000)):
        uc, os, root, state = machine(code, labels, base, island)
        assert bytes(uc.mem_read(root, 8)) == bytes(8)
        assert bytes(uc.mem_read(state, 8)) == bytes(8)

        # Nothing can touch P0e before an authorized private allocation.
        for which in ("put", "read", "off", "reset", "close"):
            assert invoke(uc, base, labels, which, ident=128)[0] == 0
            cases += 1

        # No 020, no allocation, no published pointer.
        uc.mem_write(EXEC + 0x128, pack(">H", 0))
        assert invoke(uc, base, labels, "open")[0] == 0
        assert os.alloc_calls == 0
        uc.mem_write(EXEC + 0x128, pack(">H", 2))
        cases += 1

        os.fail_alloc = True
        assert invoke(uc, base, labels, "open")[0] == 0
        assert not os.live and os.free_calls == 0
        os.fail_alloc = False
        cases += 1

        # Fail at either end of TypeOfMem -> exactly one rollback FreeMem.
        for fail_index in (1, 2):
            os.type_calls = 0
            os.fail_type_index = fail_index
            before_free = os.free_calls
            assert invoke(uc, base, labels, "open")[0] == 0
            assert os.free_calls == before_free + 1 and not os.live
            assert bytes(uc.mem_read(root, 8)) == bytes(8)
            assert bytes(uc.mem_read(state, 8)) == bytes(8)
            cases += 1
        os.fail_type_index = 0

        os.type_calls = 0
        assert invoke(uc, base, labels, "open")[0] == 1
        assert os.live
        assert unpack(">II", uc.mem_read(root, 8)) == (OWNER, island)
        assert unpack(">II", uc.mem_read(state, 8)) == (OWNER, island)
        assert bytes(uc.mem_read(island, ISLAND_BYTES)) == bytes(ISLAND_BYTES)
        cases += 1

        n_alloc = os.alloc_calls
        assert invoke(uc, base, labels, "open")[0] == 0
        assert invoke(uc, base, labels, "open", owner=OTHER)[0] == 0
        assert os.alloc_calls == n_alloc
        cases += 2

        for ident in (1, 64, 65, 127, 128):
            assert invoke(uc, base, labels, "put", ident=ident,
                          bank=10, image=3, x=ident-90, y=100-ident)[0] == 1
            status, record = invoke(uc, base, labels, "read", ident=ident)
            assert status == 1
            assert unpack(">IIIIII", record) == (
                10, 3, (ident-90) & 0xffffffff,
                (100-ident) & 0xffffffff, 1, 0
            )
            cases += 2
        assert invoke(uc, base, labels, "put", ident=129)[0] == 0
        cases += 1

        snapshot = bytes(uc.mem_read(island, ISLAND_BYTES))
        for which in ("put", "off", "read", "reset", "close"):
            assert invoke(uc, base, labels, which, ident=128, owner=OTHER)[0] == 0
            assert bytes(uc.mem_read(island, ISLAND_BYTES)) == snapshot
            assert os.live
            cases += 1

        # A pointer to valid RAM is NOT accepted if not the one we allocated.
        uc.mem_write(root + 4, pack(">I", island + 8))
        assert invoke(uc, base, labels, "put", ident=128)[0] == 0
        assert invoke(uc, base, labels, "close")[0] == 0
        uc.mem_write(root + 4, pack(">I", island))
        uc.mem_write(state + 4, pack(">I", island + 16))
        assert invoke(uc, base, labels, "reset")[0] == 0
        uc.mem_write(state + 4, pack(">I", island))
        assert bytes(uc.mem_read(island, ISLAND_BYTES)) == snapshot
        cases += 3

        os.type_calls = 0
        os.fail_type_index = 1
        assert invoke(uc, base, labels, "off", ident=128)[0] == 0
        assert bytes(uc.mem_read(island, ISLAND_BYTES)) == snapshot
        os.fail_type_index = 0
        cases += 1

        assert invoke(uc, base, labels, "off", ident=128)[0] == 1
        assert invoke(uc, base, labels, "read", ident=128)[0] == 0
        assert invoke(uc, base, labels, "reset")[0] == 1
        assert bytes(uc.mem_read(island, ISLAND_BYTES)) == bytes(ISLAND_BYTES)
        assert unpack(">II", uc.mem_read(root, 8)) == (OWNER, island)
        cases += 3

        n_free = os.free_calls
        assert invoke(uc, base, labels, "close")[0] == 1
        assert os.free_calls == n_free + 1 and not os.live
        assert bytes(uc.mem_read(root, 8)) == bytes(8)
        assert bytes(uc.mem_read(state, 8)) == bytes(8)
        assert invoke(uc, base, labels, "close")[0] == 0
        assert invoke(uc, base, labels, "put", ident=128)[0] == 0
        cases += 3

        assert invoke(uc, base, labels, "open", owner=OTHER)[0] == 1
        assert invoke(uc, base, labels, "put", ident=128, owner=OTHER)[0] == 1
        assert invoke(uc, base, labels, "close", owner=OTHER)[0] == 1
        assert not os.live
        cases += 3

        assert bytes(uc.mem_read(island - 24, 24)) == GUARD
        assert bytes(uc.mem_read(island + ISLAND_BYTES, 24)) == GUARD
        cases += 2

    assert cases == 2 * (5+1+1+2+1+2+10+1+5+3+1+3+3+3+2)
    print("G5_P5D_PRIVATE_EXEC_LIFECYCLE_MC68020_CPU_PASS", cases,
          "source bytes", len(code), receipt(), flush=True)


if __name__ == "__main__":
    check()
