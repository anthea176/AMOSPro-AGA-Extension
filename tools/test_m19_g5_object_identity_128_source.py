#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P0f 128-slot source-only integrity and PC16 layout checks.

Does not execute public Bob/Swap/Close or claim a full AGA candidate.
"""
from __future__ import annotations

from hashlib import sha256
from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020

from m19_g5_object_identity_128_source import emit, COUNT
from m19_p0f_object_identity_emit import emit_object_identity as old_emit
from m19_g5_object_lifecycle_probe import emit as life_emit


def main():
    source, labels, report = emit()
    source_again, labels_again, report_again = emit()
    assert source == source_again and labels == labels_again
    assert report == report_again
    old, old_labels = old_emit()
    assert len(source) == len(old) + 1024
    assert len(source[labels["identity_stamp_table"]:]) == 128 * 16
    assert source[:old_labels["identity_bind_entry"]] == (
        old[:old_labels["identity_bind_entry"]]
    )
    for name in ("identity_bind_entry", "identity_check_entry",
                 "identity_clear_entry", "identity_stamp_table"):
        assert not labels[name] & 1, (name, labels[name])
    assert labels["identity_old_object_put"] < 0
    assert labels["identity_old_object_read"] < 0
    assert report["group_CORE145_arithmetic_only"] == 64180
    assert report["margin_arithmetic_only"] == 1354

    # Decode the entire source-visible instructions, not the trailing data
    # table. The bank-stamp prefix contains original native MC68020 bytes.
    code = source[:labels["identity_stamp_table"]]
    cs = Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020)
    instructions = list(cs.disasm(code, 0x10000))
    assert sum(x.size for x in instructions) == len(code)
    assert all(not x.mnemonic.startswith("dc.") for x in instructions)

    obj, object_labels = life_emit()
    assert len(obj) == 1446
    assert object_labels["object_put_entry"] >= 876
    assert object_labels["object_read_entry"] >= 876
    assert sha256(source).hexdigest() == report["p0f_sha256"]
    assert COUNT == 128

    print("G5_P5D_P0F_128_STAMPS_SOURCE_LAYOUT_PASS",
          dict(identity_sha256=report["p0f_sha256"], identity_bytes=len(source),
               native_68020_decoded=len(instructions),
               stamp_slots=128, p0e_bytes=len(obj),
               core_theoretical=64180, margin_theoretical=1354,
               public_api="NOT LINKED; B/C/D NOT EXECUTED"), flush=True)


if __name__ == "__main__":
    main()
