#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 Flip-to-B7 fail-closed *temporary* public Draw/Update guard.

Preserve the unique P5d/P0f/P5k/B8 owner. Before the real Priority B7
BEGIN or B8 physical-page Update, authenticate live owner and epoch,
read the ACTUAL 128 P5d active records and screen-epoch Flip settings,
and refuse a pending orientation 1/2/3 (or corrupt mode) rather than
silently painting unmirrored Chip data.

Mode zero and stale/unconfigured Flip epochs keep original B7 behavior.
No new Bob cache, allocations, pixel copy or Blitter changes. This is
NOT Flip support: the public Flip token remains unrouted; oriented Chip,
mirrored hotspot and Col masks must be linked before enabling it.
No claim of true AMOS Interpreter/Compiler, OS or physical DMA gates.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A, Code, D, I, M
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

CHECK = "g5_015_flip_b7_default_only_guard_128_private_entry"
DRAW = "g5_015_flip_b7_guarded_draw_128_private_entry"
UPDATE = "g5_015_flip_b7_guarded_update_128_private_entry"
RECORD_BYTES = 24
FLAG_OFFSET = 16
FLIP_SLOT_BYTES = 4
SLOTS = 128
PROTECTED_PROLOGUE = bytes.fromhex("48e7fffe")
SUCCESS = bytes.fromhex("4cdf7fff760174004e75")
REFUSE = bytes.fromhex("4cdf7fff760074004e75")


def emit(base: bytes, source_labels: dict[str, int], *, source_prefix: bytes,
         flip_root_entry: int, flip_table_entry: int, draw_entry: int,
         update_entry: int, with_dispatcher: bool = True):
    dispatch = DISPATCH_V2 if with_dispatcher else b""
    required = ("p5lc_consumer_guard", "frame_agbo_full_128_entry",
                "p5lb_state", "b8_service_root", "object_root")
    offsets = (flip_root_entry, flip_table_entry, draw_entry, update_entry)
    if (not base.startswith(dispatch + source_prefix) or len(base) & 1
            or not source_prefix or len(base) >= 64500
            or any(k not in source_labels or not 0 <= source_labels[k] < len(source_prefix)
                   or source_labels[k] & 1 for k in required)
            or any(not len(source_prefix) <= off < len(base)-len(dispatch)
                   or off & 1 for off in offsets)
            or flip_table_entry != flip_root_entry + 8
            or flip_table_entry + SLOTS * FLIP_SLOT_BYTES > len(base)-len(dispatch)
            or draw_entry == update_entry):
        raise ValueError("G5 Flip guard requires exact one P5d/B8 source and Flip epoch table")
    c = Code()
    c.raw(base.hex())
    B,L = c.branch,c.label

    def pc_call(off):
        at = len(c.b)
        delta = len(dispatch) + off - (at + 2)
        if not -(1<<31) <= delta < (1<<31):
            raise ValueError("G5 Flip guard PC32 call out of range")
        c.raw("4ebb0170" + pack(">i",delta).hex())

    def pc_lea(off,reg=0):
        at = len(c.b)
        delta = len(dispatch) + off - (at + 2)
        if not -(1<<31) <= delta < (1<<31):
            raise ValueError("G5 Flip guard PC32 source LEA out of range")
        c.word(0x41fb | (reg<<9))
        c.word(0x0170)
        c.raw(pack(">i",delta).hex())

    L(CHECK)
    c.raw(PROTECTED_PROLOGUE.hex())
    # Cheap zero-configuration fast path: real P5i Draw/Update will
    # perform the standard complete P5h preflight itself. Scan/stamp
    # check again ONLY when this owner+epoch has Flip settings.
    # Exact same current owner/epoch accepted by the Flip SET/READ
    # source. A stale Flip preferences table means all modes are zero.
    pc_lea(source_labels["p5lb_state"])
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1))
    c.alu("cmp",D(1),0)
    B(6,"flip_guard_refuse")
    c.tst(D(0))
    B(7,"flip_guard_refuse")
    c.move(M(0,P5LB["epoch"]),D(4))
    c.tst(D(4))
    B(7,"flip_guard_refuse")
    pc_lea(source_labels["b8_service_root"])
    c.move(M(0,B8["owner"]),D(0))
    c.move(A(5),D(1))
    c.alu("cmp",D(1),0)
    B(6,"flip_guard_refuse")
    c.move(M(0,B8["epoch"]),D(0))
    c.alu("cmp",D(4),0)
    B(6,"flip_guard_refuse")
    pc_lea(flip_root_entry)
    c.move(M(0,0),D(0))
    c.move(A(5),D(1))
    c.alu("cmp",D(1),0)
    B(6,"flip_guard_accept")  # no Flip setting for current owner
    c.move(M(0,4),D(0))
    c.alu("cmp",D(4),0)
    B(6,"flip_guard_accept")  # no Flip setting for current epoch
    pc_call(source_labels["p5lc_consumer_guard"])
    c.tst(D(0))
    B(7,"flip_guard_refuse")
    pc_call(source_labels["frame_agbo_full_128_entry"])
    c.tst(D(3))
    B(7,"flip_guard_refuse")

    # Source P5d object slots, not a 64-Bob table or a second cache.
    # Only live Bobs matter. Inactive Bobs retain their configuration.
    pc_lea(source_labels["object_root"])
    c.move(M(0,4),D(0))
    c.tst(D(0))
    B(7,"flip_guard_refuse")
    c.move(D(0),A(4))
    pc_lea(flip_table_entry,1)
    c.move(I(SLOTS),D(7))
    L("flip_guard_next")
    c.move(M(4,FLAG_OFFSET),D(0))
    c.tst(D(0))
    B(7,"flip_guard_skip_inactive")
    c.imm("cmp",1,D(0))
    B(6,"flip_guard_refuse")  # corrupt source active flag
    c.move(M(1,0),D(0))
    c.imm("cmp",3,D(0))
    B(2,"flip_guard_refuse")  # invalid mode: no paint
    c.tst(D(0))
    B(6,"flip_guard_refuse")  # mode 1/2/3 needs Chip variant
    L("flip_guard_skip_inactive")
    c.raw("d9fc00000018")  # ADDA.L #24,A4
    c.raw("d3fc00000004")  # ADDA.L #4,A1
    c.quick(1,D(7),sub=True)
    B(6,"flip_guard_next")
    L("flip_guard_accept")
    c.raw(SUCCESS.hex())
    L("flip_guard_refuse")
    c.raw(REFUSE.hex())

    # These are the only two public no-argument paths redirected.
    # Preflight executes BEFORE any B7 BEGIN, writes or physical swap.
    for name,target in ((DRAW,draw_entry),(UPDATE,update_entry)):
        L(name)
        c.raw(PROTECTED_PROLOGUE.hex())
        pc_call(c.labels[CHECK]-len(dispatch))
        c.tst(D(3))
        B(7,name+"_refuse")
        pc_call(target)
        c.tst(D(3))
        B(7,name+"_refuse")
        c.raw(SUCCESS.hex())
        L(name+"_refuse")
        c.raw(REFUSE.hex())

    native=c.out()
    if (not native.startswith(base) or c.labels[CHECK]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 Flip B7 temporary guard no longer append-only")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entries={label:c.labels[label]-len(dispatch)
                 for label in (CHECK,DRAW,UPDATE)},
        capacity=SLOTS,owner="original P5d/P0f/P5lb/B8",
        old_dispatch_entries=dict(draw=draw_entry,update=update_entry),
        role="temporary fail-closed guard before REAL public B7 Draw/Update",
        mode0="unchanged original rendering; no duplicate 128-stamp scan",
        mode123="refuse before B7 BEGIN; no unmirrored pixels",
        stale_epoch="current screen defaults to no Flip",
        no_extra_cache=True,no_chip_allocation=True,installable=False,
        gates="targeted MC68020/AP20 only; real B/C/D/DMA not tested")
