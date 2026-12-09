#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15: three PUBLIC-ABI 128-Bob getters on the ONE P5d/P0f owner.

Append only to the single existing source-built P5ah native AP20 group.
Read-only getters work even with B5 READY/DIRTY: they do not mutate a
frame or memory. Preserve AMOS register ABI, A3 and stack. Return the
historical -32769 sentinel for invalid/inactive/stale Bob, D2=0.

The P5d life_preflight checks CPU, owner, 3072-byte island and endpoints;
P5k root is checked for its live shared owner; the SAME native P0f
identity_check validates each bank/stamp and writes the 24-byte record
to our owned stack. No independent table, bank shadow, Chip or DMA.

A native MC68020 JSR with 32-bit PC base displacement reaches early
P5d/P0f source labels from the P5ah suffix without a PC16 overflow.
The original non-executed P5ah Rjsr marker remains byte-exact IN the
prefix; new entry points follow it without ever executing it.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from m68k_emit import A, Code, D, I, M
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_p5ah_rjsr_witness_b7_getter_emit import RJSR

INVALID = -32769
COUNT = 128
FRAME = 64
OUTPUT = 16
F = dict(ident=0, result=4)
FIELDS = (
    ("aga x bob", "g5_015_get_x_128_entry", 8),
    ("aga y bob", "g5_015_get_y_128_entry", 12),
    ("aga i bob", "g5_015_get_i_128_entry", 4),
)
OWNER_LABEL = "p5k_registration_state"
READ_LABEL = "identity_check_entry"
LIFE_LABEL = "life_preflight"
assert (len(FIELDS),COUNT,OUTPUT,P5K["owner"],P5K["callback"]) == (3,128,16,0,4)


def emit(base: bytes, source_labels: dict[str, int],
         *, source_prefix: bytes, require_p5ah_marker: bool = True
         ) -> tuple[bytes, dict[str, int], dict]:
    """Append to existing group, using SOURCE-emitted original label offsets.

    source_prefix is the exact P5s native prefix of P5aa/P5ah; it
    authenticates labels without interpreting an installed .Lib image.
    The standalone P5k native CPU fixture has no P5ah suffix and may
    explicitly disable the marker precondition; production never does.
    """
    if (not base.startswith(DISPATCH_V2 + source_prefix) or
            (require_p5ah_marker and not base.endswith(RJSR)) or
            len(base) >= 65000 or
            not all(k in source_labels for k in
                    (OWNER_LABEL,READ_LABEL,LIFE_LABEL))):
        raise ValueError("G5-015 getter source prefix/P5ah marker/labels missing")
    if (not 0 < source_labels[LIFE_LABEL] < len(source_prefix) or
            not 0 < source_labels[READ_LABEL] < len(source_prefix) or
            not 0 < source_labels[OWNER_LABEL] < len(source_prefix)):
        raise ValueError("G5-015 P5s source-label range invalid")

    c = Code()
    c.raw(base.hex())
    for name in (OWNER_LABEL, READ_LABEL, LIFE_LABEL):
        c.labels["source_" + name] = len(DISPATCH_V2) + source_labels[name]
    B,L = c.branch,c.label

    def wide_source_call(name: str):
        at = len(c.b)
        displacement = c.labels["source_" + name] - (at + 2)
        assert -(1<<31) <= displacement < (1<<31)
        c.raw("4ebb0170" + pack(">i", displacement).hex())

    for public_name, entry, field_offset in FIELDS:
        L(entry)
        # Exact verified P5k/P1a-style save/restore set, A3 unchanged.
        c.raw("48e7efee4fefffc0")
        c.move(A(7), A(2))
        c.move(D(3), M(2,F["ident"]))
        c.move(I(INVALID), M(2,F["result"]))
        B(1,"g5_015_get_checked_read")
        c.tst(D(0));B(7,entry+"_done")
        c.move(M(2,OUTPUT+field_offset),D(0))
        c.move(D(0),M(2,F["result"]))
        L(entry+"_done")
        c.move(M(2,F["result"]),D(3))
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf77f774004e75")

    # Read-only owner: do NOT forbid READY/DIRTY, unlike the mutating
    # P5k owner_idle gate. Full source P5d checks A5+020/AllocMem bounds.
    L("g5_015_get_checked_read")
    wide_source_call(LIFE_LABEL)
    c.tst(D(0));B(7,"g5_015_read_refuse")
    c.lea(0,"source_"+OWNER_LABEL)
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"g5_015_read_refuse")
    c.move(M(0,P5K["callback"]),D(0));c.tst(D(0))
    B(7,"g5_015_read_refuse")
    c.move(M(2,F["ident"]),D(0))
    c.imm("cmp",1,D(0));B(5,"g5_015_read_refuse")
    c.imm("cmp",COUNT,D(0));B(2,"g5_015_read_refuse")
    c.move(A(2),D(0));c.imm("add",OUTPUT,D(0))
    c.move(D(0),A(1))
    c.move(M(2,F["ident"]),D(0))
    wide_source_call(READ_LABEL)
    c.tst(D(3));B(7,"g5_015_read_refuse")
    c.move(I(1),D(0));c.raw("4e75")
    L("g5_015_read_refuse")
    c.move(I(0),D(0));c.raw("4e75")

    raw=c.out()
    if (raw[:len(base)] != base or len(raw)>65534 or len(raw)&1 or
            not all(0<=c.labels[entry]-len(DISPATCH_V2)<=65535
                    for _,entry,_ in FIELDS)):
        raise ValueError("G5-015 getter append-only AP20 offset/code size failure")
    return raw,c.labels,dict(
        byte_length=len(raw),added_bytes=len(raw)-len(base),
        sha256=sha256(raw).hexdigest(),
        source_prefix_sha256=sha256(source_prefix).hexdigest(),
        source_original_offsets={n:source_labels[n]
                                 for n in (OWNER_LABEL,READ_LABEL,LIFE_LABEL)},
        entries={name:c.labels[label]-len(DISPATCH_V2)
                 for name,label,_ in FIELDS},
        limit=COUNT, invalid=INVALID, sentinel=(RJSR.hex() if require_p5ah_marker else "standalone source fixture"),
        owner="ONE P5d/P0f 128; P5k root; source identity_check",
        gates="RAM MC68020 model only; true B/C/D/DMA not tested",
    )
