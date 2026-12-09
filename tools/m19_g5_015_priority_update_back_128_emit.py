#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 private priority-ordered B8 two-physical-page BACK Update.

Reuses the original P5ld P5d/P0f/P5k/B8 owner, B8 pool and source
P5lc/P5h guards verbatim by PC32 source references. The only change
to the *operation* is calling the private ordered real-B7 painter
after original B8 capture/restore instead of the old ID-only P5i.
No extra object table, bank/cache, implicit Swap or public token.
D3 input mode 0..3, D3 return 1/0; D2=0, AMOS ABI preserved.

Before any BACK write: owner/active flags, ALL AGBO geometry, B8
physical page and owner/epoch. Restore only a previously captured
page, otherwise capture once. If a later painter/restore can have
written pixels, re-enter source B7 BEGIN to latch DIRTY on failure.
Real graphics.library, SafePort and DMA are CPU-modelled, not Gates B/C/D.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from m68k_emit import A,Code,D,I,M
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8

ENTRY="g5_015_priority_update_back_128_private_entry"
FRAME=96
F=dict(mode=0,activity=4,db=8,bit=12,result=16)

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         painter_entry:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5lc_p2d_scan_128_entry","frame_agbo_full_128_entry",
        "p5lb_state","b8_service_root","p5lb_b8_bind_entry",
        "p5lc_consumer_guard","p5lc_p2d_capture_once_128_entry",
        "p5lb_b8_restore_entry","p5k_registration_state")
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=65000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)
        or not len(source_prefix)<=painter_entry<len(base)-len(dispatch)
        or painter_entry&1):
        raise ValueError("G5-015 ordered Update requires one P5d/B8 source owner")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,field):c.move(src,M(2,F[field]))
    def G(field,dst):c.move(M(2,F[field]),dst)
    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        if not -(1<<31)<=delta<(1<<31):raise ValueError("G5 Priority Update PC32 call out of range")
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(off,reg=0):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        if not -(1<<31)<=delta<(1<<31):raise ValueError("G5 Priority Update PC32 LEA out of range")
        c.word(0x41fb|(reg<<9));c.word(0x0170)
        c.raw(pack(">i",delta).hex())
    def call_source(key):pc_call(source_labels[key])
    def lea_source(key,reg=0):pc_lea(source_labels[key],reg)

    L(ENTRY)
    c.raw("48e7fffe") # Full AMOS register save, D2/D3 numeric returns.
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"mode");S(I(0),"result")
    G("mode",D(0));c.imm("cmp",3,D(0))
    B(2,"priority_update_refuse") # reject 4+ and signed negative

    call_source("p5lc_p2d_scan_128_entry")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"priority_update_refuse")
    S(D(3),"activity") # 1 empty, 2 at least one active
    c.imm("cmp",2,D(3));B(6,"priority_update_checked_images")
    # Identical P5h all-active full AGBO source preflight BEFORE B8.
    call_source("frame_agbo_full_128_entry")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"priority_update_refuse")

    L("priority_update_checked_images")
    lea_source("p5lb_state")
    c.tst(M(0,P5LB["owner"]));B(6,"priority_update_bound")
    lea_source("b8_service_root")
    c.tst(M(0,B8["owner"]));B(6,"priority_update_refuse")
    G("activity",D(0));c.imm("cmp",2,D(0))
    B(6,"priority_update_success") # no Bob, no B8 snapshot ever.
    call_source("p5lb_b8_bind_entry")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"priority_update_refuse")

    L("priority_update_bound")
    call_source("p5lc_consumer_guard")
    c.move(A(7),A(2))
    c.tst(D(0));B(7,"priority_update_refuse")

    # Actual source B8 DBState front is a LONG index 0 / 1.
    lea_source("b8_service_root",1)
    c.move(M(1,B8["db"]),D(0))
    c.tst(D(0));B(7,"priority_update_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"priority_update_refuse")
    S(D(0),"db")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"priority_update_refuse")
    G("db",D(0));c.imm("add",11,D(0));B(5,"priority_update_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"priority_update_refuse")
    G("db",A(0));c.move(M(0,8),D(0))
    c.tst(D(0));B(7,"priority_update_front_zero")
    c.imm("cmp",1,D(0));B(6,"priority_update_refuse")
    S(I(1),"bit") # front1 -> physical back0
    B(0,"priority_update_back_chosen")
    L("priority_update_front_zero")
    S(I(2),"bit") # front0 -> physical back1

    L("priority_update_back_chosen")
    lea_source("b8_service_root",1)
    c.move(M(1,B8["valid"]),D(0))
    c.imm("cmp",3,D(0));B(2,"priority_update_refuse")
    G("bit",D(1));c.alu("and",D(1),0)
    c.tst(D(0));B(6,"priority_update_restore")
    G("activity",D(0));c.imm("cmp",2,D(0))
    B(6,"priority_update_success") # empty back, no old capture
    call_source("p5lc_p2d_capture_once_128_entry")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"priority_update_refuse")
    B(0,"priority_update_draw")

    L("priority_update_restore")
    # B8 SafePort/WaitBlit owns the physical BACK restore.
    call_source("p5lb_b8_restore_entry")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"priority_update_poison")
    G("activity",D(0));c.imm("cmp",2,D(0))
    B(6,"priority_update_success") # all Bobs off, original background

    L("priority_update_draw")
    G("mode",D(3))
    pc_call(painter_entry) # source-proven P5h + real B7 ordered painter
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"priority_update_poison")
    # Only the genuine B7 FINISH may set READY.
    lea_source("p5k_registration_state")
    c.move(M(0,12),D(0))
    c.tst(D(0));B(7,"priority_update_poison")
    c.move(D(0),A(0))
    c.move(M(0,0),D(0))
    c.imm("cmp",2,D(0));B(6,"priority_update_poison")
    B(0,"priority_update_success")

    L("priority_update_poison")
    # P5ld compatibility: try to latch B5 DIRTY by the authenticated
    # original P5I! BEGIN, never normalize or publish a partial page.
    lea_source("p5k_registration_state")
    c.move(M(0,4),D(0));c.tst(D(0));B(7,"priority_update_refuse")
    c.move(D(0),A(0))
    c.move(I(0),D(5))
    c.raw("4e90")
    L("priority_update_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    L("priority_update_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")

    native=c.out()
    if not native.startswith(base) or c.labels[ENTRY]!=len(base) or len(native)&1 or len(native)>=65534:
        raise ValueError("G5-015 Priority Update must be append-only")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),capacity=128,physical_pages=2,
        preflight="P5lc 128 + P5h ALL AGBO before B8 capture or draw",
        page="original B8 source capture once OR Safe restore physical BACK",
        paint="private priority order through ACTUAL P5I!/B7 Safe Blitter",
        on_failure="retain DIRTY/never Swap after possible write",
        implicit_swap=False,public="PENDING; no tokens rebound",
        installable=False,gates="CPU/OS modeled only, true B/C/D/DMA untested")
