#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 AGBO P0c source-native budget / Chip rollback CPU Gate A.

Executes true source-emitted MC68020 opcodes in Unicorn on two relocated
layouts. Exec/AMOS/graphics and memory residency are MODELED, not WinUAE,
a real AMOS Compiler or physical DMA. Historical source and Lib unchanged.
"""
from __future__ import annotations

from struct import pack

from build_m19_p0b_masks_in_memory import build
from m19_p0a_multi_bob_abk import HEADER, ENTRY, _build
from test_m19_g5_agbo_payload_limits_host import image, many
from test_m19_p0c_checked_bank_stage_native import BankChipMachine, CHIP_START
from m19_p0c_chip_stage_emit import COOKIE

COUNTS = (4095, 4096)
TOO_MANY = 4097
SOURCE_MAX = 0xC00000  # metadata fixture starts here, before Chip test RAM


def machine(binary: bytes, layout: str, payload: bytes,
            *, chip_fail=False, bad_type=None) -> tuple[BankChipMachine,int]:
    m = BankChipMachine(binary, layout=layout, depth=8,
                        chip_fail=chip_fail, bad_type=bad_type)
    assert m.run_select(10) == 1
    node = m.find(10)
    assert node != 0 and node+24+len(payload) < SOURCE_MAX
    m.put(node+4, 16+len(payload))  # valid AMOS payload length
    m.uc.mem_write(node+24, payload)
    assert m.bank_payload(10) == payload
    assert m.context() == (0,0,0,0,0)
    return m, node


def verify_refusal(m: BankChipMachine, reason: str) -> None:
    old_ctx = m.context()
    old_allocs = m.chip_allocs
    old_copies = m.chip_copies
    old_live = dict(m.chip_live)
    assert m.run_checked(limit=16000000) == 0, reason
    assert m.context() == old_ctx and dict(m.chip_live) == old_live, reason
    assert (m.chip_allocs, m.chip_copies) == (old_allocs, old_copies), reason
    assert m.plane_writes == 0


def main() -> None:
    binary, report = build()
    assert report["sha256"] == (
        "f272a98a9d07eb66dc515fc4598b16f9fd64cb55d84c36ec29068f9f074a44d9")
    assert len(binary) > 0
    checks = 0
    data = {n: many(n) for n in COUNTS}
    assert [len(data[n]) for n in COUNTS] == [172022,172064]
    assert len(data[4096]) == HEADER.size + (ENTRY.size+2)*4096
    checks += 2

    for layout in ("interpreted", "compiled"):
        # Native stage scans ALL 4096 entries before a single Chip allocation.
        for count in COUNTS:
            payload = data[count]
            m, node = machine(binary, layout, payload)
            assert m.run_checked(limit=16000000) == 1, (layout,count)
            chip, length, identity, generation, cookie = m.context()
            assert length == 2*count and identity == node+24
            assert generation == 7 and cookie == COOKIE and chip in m.chip_live
            assert chip >= CHIP_START and bytes(m.uc.mem_read(chip,length)) == bytes(length)
            assert m.chip_allocs == m.chip_copies == 1 and m.chip_frees == 0
            assert m.run_checked(entry_name="checked_lookup_entry") == 1
            m.pending_dma = True
            assert m.run_checked(entry_name="checked_release_entry") == 1
            assert not m.pending_dma and not m.chip_live
            assert m.context() == (0,0,0,0,0) and m.chip_frees == 1
            checks += 8

        # On the last directory entry, reject before allocation, even though
        # 4095 preceding entries and all previous pixel/mask spans were valid.
        base = data[4096]
        last = HEADER.size+4095*ENTRY.size
        for offset, raw, label in (
            (last, pack(">H",4095), "duplicate last image ID"),
            (last+10, pack(">H",2), "bad last mask flags"),
            (last+12, pack(">I",HEADER.size), "last pixels overlap header"),
            (last+32, pack(">I",1), "last reserved field"),
            (len(base)-1, b"\x01", "last-image forbidden padding"),
        ):
            m,_ = machine(binary, layout, base)
            # All one-pixel image planes are initially zero, and this one
            # targeted edit is the only corruption of the bank.
            node = m.find(10)
            m.uc.mem_write(node+24+offset, raw)
            verify_refusal(m,label)
            assert m.chip_allocs == 0 and not m.chip_live
            checks += 2

        # Header 4097 is rejected without scanning beyond the real directory.
        m,node = machine(binary,layout,base)
        m.uc.mem_write(node+24+8,pack(">H",TOO_MANY))
        verify_refusal(m,"header count 4097")
        checks += 1

        # Oversized AMOS DATA bank header (16MiB+2) must refuse before any
        # source-end probing or Chip allocation, without mapping 16MiB RAM.
        m,node = machine(binary,layout,base)
        m.put(node+4,16+0x1000000+2)
        verify_refusal(m,"payload size 16MiB+2")
        checks += 1

        # The 4Mi-pixel area is VALID independently of color depth and screen
        # size. Use one 4096x1024x1 image (524288 Chip bytes), no fixed 320x256.
        area = _build((image(1,4096,1024,1),),3)
        m,node = machine(binary,layout,area)
        assert m.run_checked(limit=16000000) == 1
        chip,length,identity,generation,cookie = m.context()
        assert length == 524288 and cookie == COOKIE and chip >= CHIP_START
        assert bytes(m.uc.mem_read(chip,length)) == bytes(length)
        assert m.chip_allocs == 1 and m.chip_copies == 1
        assert m.run_checked(entry_name="checked_release_entry") == 1
        assert not m.chip_live and m.chip_allocs == m.chip_frees == 1
        checks += 5

        # 4Mi+4096 pixels cannot fit the 4Mi-pixel area budget, even with
        # a syntactically valid declared width/height.
        m,node = machine(binary,layout,area)
        m.uc.mem_write(node+24+HEADER.size+4,pack(">H",1025))
        verify_refusal(m,"image pixels above 4Mi")
        checks += 1

        # Failed Chip AllocVec cannot publish a context or retain resources.
        m,node = machine(binary,layout,base,chip_fail=True)
        assert m.run_checked(limit=16000000) == 0
        assert m.chip_allocs == 1 and not m.chip_live
        assert m.chip_copies == 0 and m.context() == (0,0,0,0,0)
        checks += 2

        # TypeOfMem rejects an allocated buffer with invalid first/last
        # address; its allocation must be freed, and no context published.
        for bad in ("first","last"):
            m,node = machine(binary,layout,base,bad_type=bad)
            assert m.run_checked(limit=16000000) == 0, bad
            assert m.chip_allocs == m.chip_frees == 1
            assert not m.chip_live and m.chip_copies == 0
            assert m.context() == (0,0,0,0,0)
            checks += 3

        # Failure while re-staging preserves old Chip context and buffer.
        m,node = machine(binary,layout,base)
        assert m.run_checked(limit=16000000) == 1
        old_ctx = m.context()
        m.chip_fail=True
        assert m.run_checked(limit=16000000) == 0
        assert m.context()==old_ctx and len(m.chip_live)==1
        assert m.chip_allocs == 2 and m.chip_copies == 1
        m.chip_fail=False
        m.pending_dma=True
        assert m.run_checked(entry_name="checked_release_entry") == 1
        assert not m.pending_dma and not m.chip_live
        checks += 4

    print("G5_AGBO_MC68020_CHIP_BOUNDS_PASS", checks,
          "assertion groups, two relocated CPU layouts;",
          "4095/4096 images, last-entry corruption, area 4Mi pixels,",
          "16MiB+2 header reject, Chip AllocVec and TypeOfMem rollback;",
          "NO WinUAE/real Compiler/hardware DMA",flush=True)


if __name__ == "__main__":
    main()
