#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE pair checked-read for Bob Col groundwork, IDs 1..128.

D0=Bob A ID, D1=Bob B ID, A1=caller-owned writable 48-byte output.
D3=1 ONLY when two distinct live P5d objects pass the exact original
P0f identity_check_entry (owner, selected AGBO bank, generation/stamp).
D3=0 refusal; D2=0; original AMOS register file and SP preserved.

The output contains the two original 24-byte P5d records, published
atomically AFTER both separate checked reads pass; a failure never
exposes a partial pair. Output endpoints checked by Exec TypeOfMem.
No new Bob table, no AGBO state/cache, no Chip/graphics/DMA mutations.
This is ONLY the source-authenticated PAIR READ for future Col: true
Bob collision still requires source-validated hotspot, mask geometry,
Flip orientation and global/local Limit clipping. No public token.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST

ENTRY="g5_015_bob_col_pair_checked_128_private_entry"
COUNT=128
SLOT_BYTES=24
PAIR_BYTES=48
FRAME=128
SCRATCH_A=32
SCRATCH_B=SCRATCH_A+SLOT_BYTES
F=dict(id_a=0,id_b=4,output=8,result=12)
assert SCRATCH_B+SLOT_BYTES<=FRAME

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("life_preflight","identity_check_entry",
              "p5k_registration_state")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=64000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)):
        raise ValueError("G5 Col checked pair requires exact P5d/P0f/P5k source")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(key):
        at=len(c.b);delta=len(dispatch)+source_labels[key]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(key):
        at=len(c.b);delta=len(dispatch)+source_labels[key]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("41fb0170"+pack(">i",delta).hex())
    L(ENTRY)
    c.raw("48e7efee")   # preserve D0,D1,D4..7 and A0..A6; D2/D3 result
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(0),"id_a");S(D(1),"id_b");S(A(1),"output")
    S(I(0),"result")
    for field in ("id_a","id_b"):
        G(field,D(0))
        c.imm("cmp",1,D(0));B(5,"pair_refuse")
        c.imm("cmp",COUNT,D(0));B(2,"pair_refuse")
    G("id_a",D(0));G("id_b",D(1))
    c.alu("cmp",D(1),0);B(7,"pair_refuse")

    # The output is a trusted caller-owned buffer. Check mapped ends
    # before any 24-byte scratch is populated or any public memory copy.
    G("output",D(0));c.tst(D(0));B(7,"pair_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"pair_refuse")
    for extra in (0,PAIR_BYTES-1):
        G("output",D(0))
        if extra:c.imm("add",extra,D(0));B(5,"pair_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534) # Exec TypeOfMem
        c.tst(D(0));B(7,"pair_refuse")

    # P5d owner/3072B island, source P5k callback and exact A5 owner.
    # This read-only guard does NOT reject B5 READY/DIRTY, matching
    # original P0f getters and collision queries. No graphics writes.
    pc_call("life_preflight")
    c.move(A(7),A(2))
    c.tst(D(0));B(7,"pair_refuse")
    pc_lea("p5k_registration_state")
    c.move(M(0,0),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"pair_refuse");c.tst(D(0));B(7,"pair_refuse")
    c.tst(M(0,4));B(7,"pair_refuse")

    # Run EXACT P0f checked-read twice; commit both only on full success.
    for field,scratch in (("id_a",SCRATCH_A),("id_b",SCRATCH_B)):
        G(field,D(0))
        c.move(A(2),D(1));c.imm("add",scratch,D(1))
        c.move(D(1),A(1))
        pc_call("identity_check_entry")
        c.move(A(7),A(2))
        c.tst(D(3));B(7,"pair_refuse")
    G("output",A(0))
    for scratch in (SCRATCH_A,SCRATCH_B):
        for off in range(0,SLOT_BYTES,4):
            c.move(M(2,scratch+off),D(1))
            c.move(D(1),POST(0))
    S(I(1),"result")
    L("pair_refuse")
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if not native.startswith(base) or c.labels[ENTRY]!=len(base) or len(native)&1 or len(native)>=65534:
        raise ValueError("G5 Col pair checked-read must append on one P5d root")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        slots=COUNT,record_bytes=SLOT_BYTES,pair_bytes=PAIR_BYTES,
        validation="EXACT P0f identity_check twice + P5d owner, no stale bank",
        atomic="No output written unless BOTH independent checked reads pass",
        status="1 pair valid, 0 refused; no collision computed",
        public="PENDING; real hotspot/mask/Flip/Limit Col kernel unlinked",
        installable=False,gates="MC68020 CPU only; B/C/D/DMA untested")
