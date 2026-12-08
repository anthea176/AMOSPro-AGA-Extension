#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5d: source-pinned, private 128-object allocation/ownership lifecycle.

Builds on the exact G5-P5c native bytes. The old entries remain private,
while the exported labels point to guarded wrappers. Allocation is owned by
this module (Exec AllocMem/FreeMem, 3072 bytes MEMF_PUBLIC|MEMF_CLEAR).
Checks include CPU, A5 owner, duplicated private allocation identity,
overflow and TypeOfMem at both ends. No public AP20 or .Lib is built.

IMPORTANT: object_close_entry is ONLY callable after the caller has retired
all page snapshots, Blitter work and references to this table. It must not be
wired to public Close/End until B8/P1e/P2d cleanup is integrated.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M
from m19_g5_object_table_island_probe import emit as emit_p5c, COUNT, ISLAND_BYTES

P5C_SHA256 = "b42c2f2c0d1c18a30205cc33ed9e4587d6533f0932e21640a5ce3b0d6f6677b3"
MEMF_PUBLIC_CLEAR = 0x10001
OPERATIONS = ("put", "off", "read", "reset")
assert COUNT == 128 and ISLAND_BYTES == 3072


def emit() -> tuple[bytes, dict[str, int]]:
    prefix, old_labels = emit_p5c()
    assert len(prefix) == 876
    assert sha256(prefix).hexdigest() == P5C_SHA256
    assert old_labels["object_table"] == len(prefix)

    c = Code()
    c.raw(prefix.hex())
    c.labels.update(old_labels)
    for kind in OPERATIONS:
        c.labels["object_" + kind + "_raw_entry"] = c.labels.pop(
            "object_" + kind + "_entry"
        )
    B, L = c.branch, c.label

    # These are the only P0e operation labels that a later bridge may use.
    # Preserve the old P5c instructions byte-for-byte, but never enter them
    # without validating the owner and the still-live external allocation.
    for kind in OPERATIONS:
        L("object_" + kind + "_entry")
        c.raw("48e7fffe")                  # save all AMOS-visible registers
        B(1, "life_preflight")
        c.tst(D(0))
        B(7, "life_wrapper_reject")
        c.raw("4cdf7fff")
        B(0, "object_" + kind + "_raw_entry")

    L("life_wrapper_reject")
    c.raw("4cdf7fff760074004e75")       # D3=0, D2=0; RTS

    # Owner must be a non-null, even A5, and Exec must report AFF_68020.
    L("life_cpu_owner")
    c.move(A(5), D(0))
    c.tst(D(0))
    B(7, "life_bad")
    c.imm("and", 1, D(0))
    B(6, "life_bad")
    B(1, "object_cpu_guard")             # original source-pinned P0e code
    c.raw("4e75")

    # Guard for all operations AND eventual private release.
    # The shadow owner/pointer is written only by successful private open.
    L("life_preflight")
    B(1, "life_cpu_owner")
    c.tst(D(0))
    B(7, "life_bad")
    c.lea(0, "object_root")
    c.move(M(0, 0), D(0))
    c.move(A(5), D(1))
    c.alu("cmp", D(1), 0)
    B(6, "life_bad")
    c.move(M(0, 4), D(4))
    c.tst(D(4))
    B(7, "life_bad")
    c.move(D(4), D(0))
    c.imm("and", 1, D(0))
    B(6, "life_bad")
    c.lea(0, "object_lifecycle_state")
    c.move(M(0, 0), D(0))
    c.alu("cmp", D(1), 0)
    B(6, "life_bad")
    c.move(M(0, 4), D(0))
    c.alu("cmp", D(4), 0)
    B(6, "life_bad")
    c.move(D(4), D(5))
    c.imm("add", ISLAND_BYTES - 1, D(5))
    B(5, "life_bad")                     # refuse 32-bit end overflow
    c.raw("2c780004")                    # MOVEA.L 4.W,A6, ExecBase
    c.move(D(4), A(1))
    c.call_os(-534)                      # TypeOfMem(start)
    c.tst(D(0))
    B(7, "life_bad")
    c.raw("2c780004")
    c.move(D(5), A(1))
    c.call_os(-534)                      # TypeOfMem(last byte)
    c.tst(D(0))
    B(7, "life_bad")
    c.move(I(1), D(0))
    c.raw("4e75")
    L("life_bad")
    c.move(I(0), D(0))
    c.raw("4e75")

    # A caller cannot supply an arbitrary pointer. This is the ONLY
    # allocation entry, and the table is published only after both checks.
    L("object_open_entry")
    c.raw("48e7fffe")
    B(1, "life_cpu_owner")
    c.tst(D(0))
    B(7, "life_open_fail")
    c.lea(0, "object_root")
    c.tst(M(0, 0))
    B(6, "life_open_fail")
    c.tst(M(0, 4))
    B(6, "life_open_fail")
    c.lea(0, "object_lifecycle_state")
    c.tst(M(0, 0))
    B(6, "life_open_fail")
    c.tst(M(0, 4))
    B(6, "life_open_fail")

    c.raw("2c780004")
    c.move(I(ISLAND_BYTES), D(0))
    c.move(I(MEMF_PUBLIC_CLEAR), D(1))
    c.call_os(-198)                      # AllocMem(3072, PUBLIC|CLEAR)
    c.tst(D(0))
    B(7, "life_open_fail")
    c.move(D(0), D(4))                   # OS preserves D4/D5
    c.move(D(4), D(0))
    c.imm("and", 1, D(0))
    B(6, "life_open_fail")               # invalid OS return; never FreeMem odd
    c.move(D(4), D(5))
    c.imm("add", ISLAND_BYTES - 1, D(5))
    B(5, "life_open_rollback")
    c.raw("2c780004")
    c.move(D(4), A(1))
    c.call_os(-534)
    c.tst(D(0))
    B(7, "life_open_rollback")
    c.raw("2c780004")
    c.move(D(5), A(1))
    c.call_os(-534)
    c.tst(D(0))
    B(7, "life_open_rollback")

    # No state is ever published if another private owner appeared during
    # allocation. The public integration must serialize its Open lifecycle.
    c.lea(0, "object_root")
    c.tst(M(0, 0))
    B(6, "life_open_rollback")
    c.tst(M(0, 4))
    B(6, "life_open_rollback")
    c.lea(0, "object_lifecycle_state")
    c.tst(M(0, 0))
    B(6, "life_open_rollback")
    c.tst(M(0, 4))
    B(6, "life_open_rollback")
    c.move(A(5), M(0, 0))
    c.move(D(4), M(0, 4))
    c.lea(0, "object_root")
    c.move(A(5), M(0, 0))
    c.move(D(4), M(0, 4))
    c.raw("4cdf7fff760174004e75")       # success

    L("life_open_rollback")
    c.raw("2c780004")
    c.move(D(4), A(1))
    c.move(I(ISLAND_BYTES), D(0))
    c.call_os(-210)                      # precise matching FreeMem
    L("life_open_fail")
    c.raw("4cdf7fff760074004e75")       # no published state

    # PRIVATE teardown only: B8 pages and other readers must be quiescent.
    # Do not publish this label to Close/End before those consumers are safe.
    L("object_close_entry")
    c.raw("48e7fffe")
    B(1, "life_preflight")
    c.tst(D(0))
    B(7, "life_close_fail")
    c.lea(0, "object_root")
    c.move(M(0, 4), D(4))
    c.move(I(0), M(0, 0))
    c.move(I(0), M(0, 4))
    c.lea(0, "object_lifecycle_state")
    c.move(I(0), M(0, 0))
    c.move(I(0), M(0, 4))
    c.raw("2c780004")
    c.move(D(4), A(1))
    c.move(I(ISLAND_BYTES), D(0))
    c.call_os(-210)
    c.raw("4cdf7fff760174004e75")
    L("life_close_fail")
    c.raw("4cdf7fff760074004e75")

    L("object_lifecycle_state")         # owner A5 + original AllocMem ptr
    c.raw("00" * 8)
    raw = c.out()
    assert raw.startswith(prefix)
    assert raw[old_labels["object_root"]:old_labels["object_table"]] == bytes(8)
    assert raw[c.labels["object_lifecycle_state"]:] == bytes(8)
    assert all(c.labels["object_" + kind + "_entry"] > len(prefix) - 1
               for kind in OPERATIONS + ("open", "close"))
    assert not len(raw) & 1 and len(raw) < 32766
    return raw, c.labels


def receipt() -> dict:
    raw, lab = emit()
    return dict(p5c_sha256=P5C_SHA256, native_bytes=len(raw),
                sha256=sha256(raw).hexdigest(), id_max=COUNT,
                allocation_bytes=ISLAND_BYTES,
                open_entry=lab["object_open_entry"],
                close_entry=lab["object_close_entry"],
                guarded_operations=OPERATIONS,
                validation="CPU 020, owner, shadow identity, overflow, TypeOfMem ends",
                lifecycle="PRIVATE, NOT LINKED; requires B8/P1e/P2d quiescence",
                ap20="NOT LINKED", B_C_D="NOT EXECUTED")


if __name__ == "__main__":
    print("G5_P5D_PRIVATE_LIFECYCLE_SOURCE", receipt(), flush=True)
