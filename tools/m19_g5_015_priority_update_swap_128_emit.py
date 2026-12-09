#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 private Priority Update -> source original B7 guarded Swap.

ONE P5d/B8/B7 owner. The new private B8 Update performs full 128
preflight, physical BACK capture/restore, sorted B7 Safe paint and READY.
Only on Update success does this wrapper invoke source-pinned guarded
Swap derived from the exact P5I! callback. The B5 DIRTY latch survives
any partial failure and NO hidden retry or forced front change exists.

The P5t-b End/AutoUpdate pair and public AMOS tokens are NOT rerouted:
this source is a staged private visual/atomic regression, not a new
public installable library or proof of true Compiler/OS/DMA.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from m68k_emit import A,Code,D,I,M
from compiler_bridge_v2_probe import DISPATCH_V2

ENTRY="g5_015_priority_update_swap_128_private_entry"
FRAME=64
F=dict(mode=0,callback=4,swap=8)
SWAP_PROLOGUE=0x48e7efee

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         update_entry:int,swap_delta:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or not 8<=swap_delta<=65534 or swap_delta&1
        or "p5k_registration_state" not in source_labels
        or not 0<=source_labels["p5k_registration_state"]<len(source_prefix)
        or not len(source_prefix)<=update_entry<len(base)-len(dispatch)
        or update_entry&1):
        raise ValueError("G5 Priority Swap requires source-proven B7 P5I!/P5lj")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("41fb0170"+pack(">i",delta).hex())
    def mapped_swap(extra):
        G("swap",D(0))
        if extra:c.imm("add",extra,D(0));B(5,"priority_swap_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"priority_swap_refuse")

    L(ENTRY)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"mode")
    G("mode",D(3))
    pc_call(update_entry)
    c.move(A(7),A(2));c.tst(D(3));B(7,"priority_swap_refuse")

    # P5lj original source contract: callback -> guarded_swap_entry
    # displacement is attested by P4b B7 labels, not guessed Runtime PC.
    pc_lea(source_labels["p5k_registration_state"])
    c.move(M(0,4),D(0))
    c.imm("cmp",swap_delta,D(0));B(5,"priority_swap_refuse")
    c.imm("sub",swap_delta,D(0));B(5,"priority_swap_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"priority_swap_refuse")
    S(D(0),"swap")
    mapped_swap(0);mapped_swap(7)
    G("swap",A(0))
    c.imm("cmp",SWAP_PROLOGUE,M(0,0));B(6,"priority_swap_refuse")
    c.raw("4e90")  # source REAL guarded B7 Swap, never call on failed Update
    c.move(A(7),A(2));c.tst(D(3));B(7,"priority_swap_refuse")
    L("priority_swap_accept")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("priority_swap_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")

    raw=c.out()
    if not raw.startswith(base) or c.labels[ENTRY]!=len(base) or len(raw)&1 or len(raw)>=65534:
        raise ValueError("G5-015 Priority Swap must remain append-only")
    return raw,c.labels,dict(
        native_sha256=sha256(raw).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(raw),added_bytes=len(raw)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),capacity=128,
        original_guarded_swap_delta=swap_delta,
        swap="ONLY after sorted B8 Update succeeds, source exact B7",
        failure="no Swap; preserve B5 DIRTY from partial paint",
        original_B7=True,implicit_swap=False,physical_pages=2,
        public="PENDING; P5x AutoUpdate End handoff NOT replaced",
        installable=False,gates="CPU/OS modeled, real B/C/D/DMA not tested")
