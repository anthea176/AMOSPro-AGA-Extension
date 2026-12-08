#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5e: private P1e/P2d 128-record consumer guards, source-only.

A single relocatable MC68020 prototype combines the source-pinned P5d
object lifecycle, original AGA bridge and P5d-b 128 P0f stamps. This
composition is NOT a full AP20 candidate: only two new read-only entry
points are provided. It never writes to the AMOS bank or triggers Swap.

P2d scan return D2=0, D3=0 refused, 1 valid/empty, 2 valid/active.
P1e guard inputs D1=target bank, D4=bank payload pointer,
D5=generation, D6=bank head, D7=payload size, A5=AMOS owner;
return D2=0, D3=1 if all matching *active* stamps are coherent,
otherwise 0. Full P1e image checks and commit remain unmodified.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M
from m19_g5_object_lifecycle_probe import emit as emit_lifecycle, ISLAND_BYTES
from m19_g5_object_identity_128_source import emit as emit_identity
from m19_p0e_split_bridge_emit import AGA_CORE

COUNT = 128
SLOT_BYTES = 24
STAMP_BYTES = 16
assert COUNT * SLOT_BYTES == ISLAND_BYTES

def emit():
    obj, obj_lab = emit_lifecycle()
    identity, id_lab, id_report = emit_identity()
    assert len(obj) == 1446 and len(identity) == 3246
    assert sha256(obj).hexdigest() == "8cf9e89cc05df10289353a752450314debcec5710df3314f9d234535d250301c"
    assert sha256(identity).hexdigest() == id_report["p0f_sha256"]

    c = Code()
    c.raw(obj.hex())
    c.labels.update(obj_lab)
    bridge_start = len(c.b)
    c.raw(AGA_CORE.hex())
    identity_start = len(c.b)
    c.raw(identity.hex())
    for name, offset in id_lab.items():
        # Earlier P0f source emits a pair of negative relative labels;
        # anchor them to the *actual* private placement in this module.
        c.labels[name] = identity_start + offset
    B, L = c.branch, c.label

    def prologue(name):
        L(name)
        c.raw("48e7fffe")             # save D0-D7/A0-A6, original A5 owner
        B(1, "life_preflight")        # real P5d-a guard, Exec TypeOfMem
        c.tst(D(0))
        B(7, name + "_refuse")
        c.lea(0, "object_root")
        c.move(M(0, 4), A(4))         # validated external table
        c.lea(6, "identity_stamp_table")
        c.move(I(COUNT), D(7))

    prologue("p2d_scan_128_entry")
    c.move(I(0), D(6))                # has active object
    L("p2d_scan_128_loop")
    c.move(M(4, 16), D(0))
    c.imm("cmp", 1, D(0))
    B(2, "p2d_scan_128_entry_refuse") # BHI: invalid active=2/-1
    c.tst(D(0))
    B(7, "p2d_scan_128_next")
    c.move(I(1), D(6))
    L("p2d_scan_128_next")
    c.raw("d9fc00000018")            # ADDA.L #24,A4
    c.raw("ddfc00000010")            # ADDA.L #16,A6
    c.quick(1, D(7), sub=True)
    B(6, "p2d_scan_128_loop")
    c.tst(D(6))
    B(6, "p2d_scan_128_has_active")
    c.raw("4cdf7fff760174004e75")   # valid + empty: D3=1
    L("p2d_scan_128_has_active")
    c.raw("4cdf7fff760274004e75")   # valid + active: D3=2
    L("p2d_scan_128_entry_refuse")
    c.raw("4cdf7fff760074004e75")

    # Check every active object, not just the first 64 IDs. An inactive
    # object's stamp is deliberately not consulted, as in historical P1e.
    prologue("p1e_preflight_128_entry")
    L("p1e_preflight_128_loop")
    c.move(M(4, 16), D(0))
    c.imm("cmp", 1, D(0))
    B(2, "p1e_preflight_128_entry_refuse")
    c.tst(D(0))
    B(7, "p1e_preflight_128_next")
    c.move(M(4, 0), D(0))
    c.alu("cmp", M(7, 4), 0)          # saved D1 target bank at SP+4
    B(6, "p1e_preflight_128_next")
    for saved_register_offset, stamp_offset in ((16, 0), (20, 4),
                                                (24, 8), (28, 12)):
        c.move(M(7, saved_register_offset), D(0))
        c.alu("cmp", M(6, stamp_offset), 0)
        B(6, "p1e_preflight_128_entry_refuse")
    L("p1e_preflight_128_next")
    c.raw("d9fc00000018")           # ADDA.L #24,A4
    c.raw("ddfc00000010")           # ADDA.L #16,A6
    c.quick(1, D(7), sub=True)
    B(6, "p1e_preflight_128_loop")
    c.raw("4cdf7fff760174004e75")
    L("p1e_preflight_128_entry_refuse")
    c.raw("4cdf7fff760074004e75")

    result = c.out()
    assert result[:len(obj)] == obj
    assert result[bridge_start:identity_start] == AGA_CORE
    assert result[identity_start:identity_start + len(identity)] == identity
    assert c.labels["identity_stamp_table"] == identity_start + id_lab["identity_stamp_table"]
    assert c.labels["p1e_preflight_128_entry"] > c.labels["p2d_scan_128_entry"]
    assert len(result) < 32766 and not len(result) & 1
    return result, c.labels, dict(
        native_bytes=len(result),
        native_sha256=sha256(result).hexdigest(),
        source_p5d_a=sha256(obj).hexdigest(),
        source_p5d_b=sha256(identity).hexdigest(),
        bridge_bytes=len(AGA_CORE),
        record_slots=COUNT,
        stamp_slots=COUNT,
        p2d_read_only="VALIDATED TRI_STATE 0/1/2",
        p1e_read_only="MATCHING ACTIVE BANK STAMPS ONLY",
        public_ap20="NOT LINKED; B8/P1e/P2d/Close unchanged",
        gates="CPU TARGETED ONLY; B/C/D NOT EXECUTED",
    )

if __name__ == "__main__":
    print("G5_P5E_PRIVATE_CONSUMERS_SOURCE", emit()[2], flush=True)
