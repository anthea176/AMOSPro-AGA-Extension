#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""BANK SWAP: exact alpha.26 native MC68020 binding semantics, MOCK AMOS.

This source-backed fixture tests EXPLICIT per-Bob re-registration after two
valid AMOS AGBO banks exchange their numbers. It intentionally does NOT
change the engine, AMOS public API, installed Lib, or true WinUAE B/C.
Two variants distinguish "follow logical bank number" from
"stay with the original physical image": both require new identity stamps.
Unrebound objects MUST continue to fail closed (tested in the event suite).
"""
from __future__ import annotations

import argparse
from pathlib import Path
from hashlib import sha256

from test_m19_g5_aba_p2f_64_bobs_exact_cpu import (
    fixture, machine, images, picture, paint_events, TOTAL, HALF,
)
from test_m19_p0a_r88_bank_gate_a import HEAD
from test_m19_p0j_swap_barrier_gate_a import DB, READY


def exchange_numbers(m):
    n10, n11 = m.find(10), m.find(11)
    assert n10 and n11 and n10 != n11
    assert m.get(HEAD) == n11 and m.get(n11) == n10
    size10, size11 = m.get(n10 + 4), m.get(n11 + 4)
    gen10, gen11 = m.get(n10 + 24 + 24), m.get(n11 + 24 + 24)
    source10, source11 = m.bank_payload(10), m.bank_payload(11)
    m.put(n10 + 8, 11)
    m.put(n11 + 8, 10)
    assert m.find(10) == n11 and m.find(11) == n10
    assert m.get(n10 + 4) == size10 and m.get(n11 + 4) == size11
    assert m.get(n10 + 24 + 24) == gen10
    assert m.get(n11 + 24 + 24) == gen11
    assert m.bank_payload(11) == source10
    assert m.bank_payload(10) == source11
    m.notify()  # Native BankChange callback; AMOS BANK SWAP is simulated.


def one(native: bytes, labels: dict, layout: str, mode: str):
    assert mode in ("logical", "source")
    m = machine(native, labels, layout)
    previous = images(m)
    assert previous[10] != previous[11]
    assert m.frame() == 1 and m.status() == READY
    assert m.invoke_guard("swap") == 1
    m.put(DB + 20, 0)  # R88 Safe/Disp mock ack.
    assert len(m.chip_live) == 2 and len(m.metadata) == 2
    old_allocs = m.chip_allocs
    old_binding = m.selected_triple()
    exchange_numbers(m)
    swapped = images(m)
    assert swapped[10] == previous[11] and swapped[11] == previous[10]
    assert m.selected_triple() == old_binding

    # Rebind same 64 Bob slots from current valid sources, no Bob65,
    # no undocumented native mutators and no implicit source-bank guess.
    # mode=logical: original Bob bank number is retained, images swap.
    # mode=source: original physical image remains, bank numbers switch.
    for ident in range(1, TOTAL + 1):
        bank = 10 if ident <= HALF else 11
        if mode == "source":
            bank = 21 - bank
        if ident in (1, HALF + 1):
            assert m.run_select(bank) == 1, (layout, mode, "reselect", bank)
        assert m.public("bob", ident=ident, image=1,
                        x=(ident * 7) % 65,
                        y=(ident * 11) % 45) == 1, (
                            layout, mode, "rebind Bob", ident, bank)
    selected_after_rebind = m.selected_triple()
    before = m.read_back()
    before_paints = len(paint_events(m))
    expected = picture(before, swapped if mode == "logical" else previous)
    rc = m.frame()
    rendered = m.read_back()
    if rc != 1 or rendered != expected:
        first_diff = next((i for i, (a, b) in enumerate(zip(rendered, expected))
                           if a != b), -1)
        print("G5_ALPHA26_BANK_SWAP_REBIND_DIAGNOSTIC", layout, mode, {
            "frame_rc": rc, "state": m.status(),
            "pixel_match": rendered == expected,
            "first_pixel_difference": first_diff,
            "paint_delta": len(paint_events(m)) - before_paints,
            "chip_alloc_delta": m.chip_allocs - old_allocs,
            "chip_live": len(m.chip_live),
            "metadata": len(m.metadata),
            "source_selected_untouched": m.selected_triple()
                                         == selected_after_rebind,
        }, flush=True)
    assert rc == 1, "registered Bob IDs should render after BANK SWAP"
    assert rendered == expected, "No stale source Chip after rebind"
    assert len(paint_events(m)) - before_paints == TOTAL
    assert m.status() == READY
    assert m.selected_triple() == selected_after_rebind
    assert len(m.chip_live) == 2 and len(m.metadata) == 2
    assert m.chip_allocs - old_allocs <= 4, "restage per bank, not per Bob"
    assert m.invoke_guard("swap") == 1
    # R88 Safe/Disp mock: acknowledge the last successful presentation.
    # A pending Swap intentionally keeps End/Close's BankChange hook alive.
    m.put(DB + 20, 0)
    assert m.invoke_guard("close") == 1
    assert m.event() == 0
    assert not m.chip_live and not m.metadata
    assert m.invoke_guard("close") == 1
    print("G5_ALPHA26_BANK_SWAP_REBIND_PIXEL_EXACT_PASS", layout, mode, {
        "bob_slots": TOTAL,
        "original_banks": 2,
        "rebound": TOTAL,
        "painted": TOTAL,
        "cache_alloc_delta": m.chip_allocs - old_allocs,
        "pixel_sha256": sha256(b"".join(rendered)).hexdigest(),
        "native_alpha26": True,
        "AMOS_OS": "MOCKED",
        "B_C_D": "NOT EXECUTED",
    }, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture-dir", type=Path, required=True)
    args = parser.parse_args()
    native, labels = fixture(args.fixture_dir)
    assert {"relay_checked_read_entry", "image_frame_preflight_entry",
            "p2b_resolve_entry", "notify_entry"} <= set(labels)
    for layout in ("interpreted", "compiled"):
        for mode in ("logical", "source"):
            one(native, labels, layout, mode)
    print("G5_ALPHA26_BANK_SWAP_EXPLICIT_REBIND_MC68020_CPU_GATE_A_PASS",
          "2 variants x 2 placements, 64 Bobs each, exact native source, AMOS mocked",
          flush=True)


if __name__ == "__main__":
    main()
