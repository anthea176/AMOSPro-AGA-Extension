#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 B8 two-page 2MiB CPU snapshot budget; no real AmigaOS or DMA.

Run the original B8 source on Unicorn with deterministic Exec allocations
placed safely apart. Does NOT modify the historical source or active library.
"""
from __future__ import annotations

from unittest.mock import patch

from m19_b8_snapshot_pool_emit import (
    MAX_PAGE_BYTES, MEMF_PUBLIC_CLEAR, emit_b8_snapshot_pool,
)
import test_m19_b8_snapshot_pool_gate_a as support

SLOTS = [0x500000, 0x800000]  # 2 MiB each, separated, inside 16 MiB map


def main() -> None:
    assert MAX_PAGE_BYTES == 2097152
    raw,labels = emit_b8_snapshot_pool()
    checks=0
    with patch.object(support,"ALLOCATIONS",SLOTS):
        for base in (0x20000,0x30000):
            m=support.PoolMachine(base,raw,labels)
            assert m.call("bind",bytes_per_page=MAX_PAGE_BYTES)==(1,0)
            assert m.alloc_calls==[(MAX_PAGE_BYTES,MEMF_PUBLIC_CLEAR)]*2
            assert m.read_root()[4] == MAX_PAGE_BYTES
            assert m.read_root()[7] == MAX_PAGE_BYTES
            assert sorted(m.allocations)==SLOTS
            assert m.call("get",bitmap0=support.BMP0)==(1,SLOTS[0])
            assert m.call("get",bitmap0=support.BMP1)==(1,SLOTS[1])
            assert m.call("bind",bytes_per_page=MAX_PAGE_BYTES)==(1,0)
            assert len(m.alloc_calls)==2
            assert m.call("close")== (1,0)
            assert m.read_root()==(0,)*8
            assert not m.allocations and len(m.free_calls)==2
            assert m.call("close")== (1,0)
            checks+=12

            for size in (0,1,3,MAX_PAGE_BYTES+1,MAX_PAGE_BYTES+2):
                m=support.PoolMachine(base,raw,labels)
                assert m.call("bind",bytes_per_page=size)==(0,0),size
                assert not m.alloc_calls and not m.allocations
                assert m.read_root()==(0,)*8
                checks+=3

            for fail in (1,2):
                m=support.PoolMachine(base,raw,labels)
                m.fail_on_alloc=fail
                assert m.call("bind",bytes_per_page=MAX_PAGE_BYTES)==(0,0)
                assert m.read_root()==(0,)*8 and not m.allocations
                assert len(m.alloc_calls)==fail
                assert len(m.free_calls)==fail-1
                checks+=4

    print("G5_B8_PAGE_2MIB_MC68020_CPU_PASS",checks,
          "assertion groups; exact 2MiB per page accepted, +2 rejected;",
          "two CPU snapshot buffers allocated or rolled back atomically;",
          "NO hardware RAM / WinUAE / AMOS Compiler",flush=True)


if __name__=="__main__":
    main()
