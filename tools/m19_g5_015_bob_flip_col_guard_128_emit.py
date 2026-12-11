#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 private Bob Col fail-closed Flip-source guard.

Unlike Flip READ (which requires IDLE), collision is a read-only query
and must work while B5 is READY or DIRTY. This wrapper checks the
actual P5lb/B8 owner+epoch and source Flip modes of BOTH queried IDs
without changing P5d, Chip, B7, mode settings or the queried screen.

A current nonzero/malformed Flip mode is refused as -1 before calling
the P0f/P0j/P2a collision kernel, avoiding a false answer based on
unmirrored source masks. Mode 0 or a stale Flip epoch delegates to the
exact historical AMOS GETP ABI bridge, which still authenticates both
Bob identities, actual original Chip cache, hotspots and Limits.
Every failure consumes the two original AMOS A3 LONGs (B then A).
No public Col token or installed library is changed. Orientation Chip
variants and real OS/Compiler/DMA remain pending.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A, Code, D, M
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

ENTRY = "g5_015_bob_col_flip_guard_amos_128_private_entry"
SLOTS = 128
ARG_BYTES = 8
RETURNS = (-1, 0, 1)


def emit(base: bytes, source_labels: dict[str, int], *, source_prefix: bytes,
         flip_root_entry: int, flip_table_entry: int,
         col_amos_entry: int, with_dispatcher: bool = True):
    dispatch = DISPATCH_V2 if with_dispatcher else b""
    required = ("p5lb_state","b8_service_root")
    offsets = (flip_root_entry,flip_table_entry,col_amos_entry)
    # The exact appended native-unit bound is checked AFTER emission.
    # Do not impose an unrelated 64500-byte preflight ceiling on G5.
    if (not base.startswith(dispatch + source_prefix) or len(base)&1
            or not source_prefix or len(base)>=65534
            or any(k not in source_labels or not 0<=source_labels[k]<len(source_prefix)
                   or source_labels[k]&1 for k in required)
            or any(not len(source_prefix)<=v<len(base)-len(dispatch) or v&1
                   for v in offsets)
            or flip_table_entry!=flip_root_entry+8
            or flip_table_entry+SLOTS*4>len(base)-len(dispatch)):
        raise ValueError("G5 Col Flip source guard requires one P5d/P5lb/B8 epoch")
    c=Code()
    c.raw(base.hex())
    B,L=c.branch,c.label

    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 Col Flip PC32 call overflow")
        c.raw("4ebb0170"+pack(">i",delta).hex())

    def pc_lea(off,reg=0):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 Col Flip PC32 LEA overflow")
        c.word(0x41fb | (reg<<9))
        c.word(0x0170)
        c.raw(pack(">i",delta).hex())

    L(ENTRY)
    c.raw("48e7efee") # save D0,D1,D4..7,A0..A2,A4..A6; NEVER save A3
    # The original Col checked source is authoritative for invalid IDs,
    # bank generations, screen lifetime and historical GETP signature.
    # This additional guard only rejects mode 1/2/3 (or corrupt mode).
    pc_lea(source_labels["p5lb_state"])
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"col_flip_call_source")
    c.tst(D(0));B(7,"col_flip_call_source")
    c.move(M(0,P5LB["epoch"]),D(4))
    c.tst(D(4));B(7,"col_flip_call_source")
    pc_lea(source_labels["b8_service_root"])
    c.move(M(0,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"col_flip_call_source")
    c.move(M(0,B8["epoch"]),D(0))
    c.alu("cmp",D(4),0)
    B(6,"col_flip_call_source")
    pc_lea(flip_root_entry)
    c.move(M(0,0),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"col_flip_call_source") # unconfigured owner => normal
    c.move(M(0,4),D(0))
    c.alu("cmp",D(4),0)
    B(6,"col_flip_call_source") # stale epoch => normal
    pc_lea(flip_table_entry,1)

    # Original GETP puts B first at (A3) and A second at 4(A3).
    # ID 0/out of range delegates to the original Col refusal path.
    for index in (0,4):
        c.move(M(3,index),D(0))
        c.imm("cmp",1,D(0))
        B(5,"col_flip_call_source")
        c.imm("cmp",SLOTS,D(0))
        B(2,"col_flip_call_source")
        c.quick(1,D(0),sub=True)
        c.shift(0,2,left=True)
        c.move(A(1),A(0))
        c.raw("d1c0")  # ADDA.L D0,A0, 4B*128 mode table
        c.move(M(0,0),D(0))
        c.imm("cmp",3,D(0))
        B(2,"col_flip_refuse")
        c.tst(D(0))
        B(6,"col_flip_refuse")

    L("col_flip_call_source")
    pc_call(col_amos_entry) # consumes A3+8 even if source Col refuses
    c.raw("4cdf77f774004e75") # preserve A3+8, D3 signed -1/0/1
    L("col_flip_refuse")
    c.raw("d7fc00000008") # ADDA.L #8,A3 on guard refusal
    c.raw("4cdf77f776ff74004e75") # preserve A3+8; -1, D2=0, RTS

    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 Col Flip: AP20 group345 base=%d emitted=%d limit=65534 over=%d" % (len(base),len(native),len(native)-65534))
    return native,{ENTRY:c.labels[ENTRY]},dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        capacity=SLOTS,arguments_popped=ARG_BYTES,
        original_amos_abi_entry=col_amos_entry,
        mode0="original P0f/P0j/P2a checked Col",
        mode123="refused -1 until original Chip mirror is linked",
        ready_dirty="read-only, no IDLE-only Flip reader",
        owner="current source P5lb/B8 epoch",
        public="PENDING, no public Col route until Flip variants are live",
        installable=False,
        gates="targeted MC68020/AP20 only; real Runtime/Compiler/DMA not tested")
