#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5w: source-native P5h as 128-slot replacement for legacy P0h preflight.

The old public P0h emitter and its 64-object relay remain byte-identical.
Test the actual 128-slot native identity + full-AGBO gate, separately
from any public token rewiring or installed Lib. This is a functional
CPU check (mocked AMOS/Exec), not B/C/D or physical DMA certification.
"""
from __future__ import annotations

from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_agbo_full_128_emit import emit as emit_p5h
from m19_g5_frame_preflight_128_emit import COUNT
from m19_p0a_multi_bob_abk import empty_bank, put_image
from test_m19_g5_agbo_full_128_cpu import FullMachine
from test_m19_g5_frame_geometry_128_cpu import make_payload
from test_m19_g5_frame_preflight_128_cpu import ISLAND, ISLAND_BYTES, GUARD
from test_m5_generic import AMOS

BOUNDARIES = (1, 64, 65, 127, 128)
DEPTHS = (1, 4, 8)
LAYOUTS = ("interpreted", "compiled")
assert COUNT == 128


def check() -> int:
    lib, _ = build_p0c()
    native, labels, source = emit_p5h()
    assert native and source["slots"] == 128
    assert "frame_agbo_full_128_entry" in labels
    checks = 3

    for layout in LAYOUTS:
        for depth in DEPTHS:
            m = FullMachine(lib, layout, depth)
            assert m.full() == 0  # unopened; no stale global permission
            assert m.call("object_open_entry")[0] == 1
            assert m.full() == 1 and m.bank_scans == 0
            checks += 3

            m.install_payload(10, make_payload(depth))
            second = put_image(empty_bank(), 3, 65, 2, depth,
                               bytes((i * 3) & ((1 << depth) - 1)
                                     for i in range(130)))
            m.install_payload(11, second)
            assert m.run_select(10) == 1
            assert m.run_select(11) == 1
            for index, bank, image in (
                    (1, 10, 1), (64, 11, 3), (65, 10, 7),
                    (127, 10, 1), (128, 10, 7)):
                assert m.call("identity_bind_entry", ident=index,
                              bank=bank, image=image)[0] == 1
                checks += 1
            assert m.full() == 1 and m.bank_scans == 2
            checks += 1
            saved_records, saved_stamps = m.records(), m.stamps()
            # Mutating the selected bank never invalidates saved sources.
            assert m.run_select(11) == 1
            assert m.full() == 1 and m.bank_scans == 2
            checks += 1

            # Crossing ID64 into 65 and reaching 127/128 must never be
            # skipped. Reject an illegal active flag on each boundary.
            for index in BOUNDARIES:
                address = ISLAND + (index - 1) * 24 + 16
                previous = m.get(address)
                assert previous == 1
                m.put(address, 2)
                assert m.full() == 0, ("invalid active flag", layout, depth, index)
                m.put(address, previous)
                assert m.full() == 1 and m.bank_scans == 2
                checks += 2

            # Both distinct source banks are checked, including the
            # bank-11 object at ID64 and all objects above ID64.
            for bank in (10, 11):
                node = m.find(bank)
                assert node != 0
                address = node + 24 + 24
                generation = m.get(address)
                m.put(address, generation + 1)
                assert m.full() == 0, ("stale source generation", bank)
                m.put(address, generation)
                assert m.full() == 1 and m.bank_scans == 2
                checks += 2

            # Owner forgery, identity mismatch at the final slot,
            # and an apparently valid but absent image must refuse.
            assert m.full(owner=AMOS + 0x1000) == 0
            last = ISLAND + 127 * 24
            old_image = m.get(last + 4)
            m.put(last + 4, 4096)  # AGBO format ID valid; absent directory
            assert m.full() == 0
            m.put(last + 4, old_image)
            assert m.full() == 1 and m.bank_scans == 2
            checks += 3

            assert m.records() == saved_records
            assert m.stamps() == saved_stamps
            assert bytes(m.uc.mem_read(ISLAND - 24, 24)) == GUARD
            assert bytes(m.uc.mem_read(ISLAND + ISLAND_BYTES, 24)) == GUARD
            assert m.plane_writes == 0  # no Chip/Blitter effects in preflight
            checks += 5

            assert m.call("object_reset_entry")[0] == 1
            assert m.full() == 1 and m.bank_scans == 0
            assert m.call("object_close_entry")[0] == 1
            assert m.full() == 0
            assert m.island_frees == 1 and not m.island_live
            checks += 5

    assert checks == 3 + len(LAYOUTS) * len(DEPTHS) * (
        3 + 5 + 1 + 1 + 2 * len(BOUNDARIES) + 2 * 2 + 3 + 5 + 5)
    print("G5_P5W_P0H_128_SOURCE_PRECHECK_MC68020_CPU_PASS", checks, dict(
        native_bytes=len(native), source_sha256=source["native_sha256"],
        object_count=COUNT, boundaries=BOUNDARIES,
        layouts=LAYOUTS, depths=DEPTHS,
        checked="real P5h 128-bank identity and full AGBO preflight",
        old_P0h="64-slot historical source unchanged",
        public="NOT ROUTED; 10 BLOCKERS REMAIN",
        gates="TARGETED MC68020 CPU; A integral/B/C/D/DMA NOT EXECUTED"),
        flush=True)
    return checks


if __name__ == "__main__":
    check()
