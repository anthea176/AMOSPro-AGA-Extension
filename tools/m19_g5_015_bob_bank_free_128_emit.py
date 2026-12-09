#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15: one BANK FREE public instruction on exact P5d 128 + original B7.

Append to the ONE source-built P5s/P5ah/P5d/P0f/P5k/P5li native group.
No second cache, registry, table or owner. Validate B8/P5lc quiescence,
the existing 3072-byte P5d owner and ALL 128 active slots BEFORE mutation.
Then deactivate matching bank records and invalidate the B7 selected-bank
shadow. Invoke precisely ORIGINAL B7 registry_free_entry for bank N; it
uses checked_release/WaitBlit and frees ONLY that bank's owned Chip.

Same failure boundary as historical Bank Free: if registry release refuses
after deactivation, Bobs remain safely off; no unsafe fabricated rollback.
Never erase AMOS DATA/AGBO banks. No implicit Swap or screen geometry cap.
Runtime/Compiler/OS/DMA are UNQUALIFIED; no installable Lib produced.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_p0j_swap_barrier_emit import STATE_A5

COUNT=128
SLOT_BYTES=24
FRAME=128
ENTRY="g5_015_p5d_bank_free_128_entry"
F=dict(bank=0,result=4,table=8,ptr=12,selected=16,registry=20,
       callback=24,free=28,state=32,gfx=36,left=40)
REQUIRED=("p5lc_consumer_guard","object_root","p5k_registration_state")
assert (COUNT*SLOT_BYTES,STATE_A5,FRAME)==(3072,0x1c8,128)
assert max(F.values())+4<=FRAME and P5K["callback"]==4 and P5K["bank_ptr"]==8


def emit(base:bytes, source_labels:dict[str,int], *, source_prefix:bytes,
         bank_delta:int, registry_delta:int, free_delta:int,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
            or len(base)>65000 or any(name not in source_labels for name in REQUIRED)
            or any(not 8<=d<=65534 or d&1 for d in
                   (bank_delta,registry_delta,free_delta))):
        raise ValueError("G5-015 BankFree shared source / B7 deltas unverified")
    if any(not 0<=source_labels[n]<len(source_prefix) for n in REQUIRED):
        raise ValueError("G5-015 BankFree shared P5s source entry outside prefix")

    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def wide_label(name,aregi,jsr=False):
        target=len(dispatch)+source_labels[name]
        at=len(c.b)
        disp=target-(at+2)
        assert -(1<<31)<=disp<(1<<31)
        if jsr:
            c.raw("4ebb0170"+pack(">i",disp).hex())
        else:
            c.raw(pack(">HHl",0x41fb+(aregi<<9),0x0170,disp).hex())
    def mapped(key,last=0,fail="g5_015_free_fail"):
        G(key,D(0))
        c.tst(D(0));B(7,fail)
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,fail)
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,fail)
        if last:
            G(key,D(0));c.imm("add",last,D(0));B(5,fail)
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,fail)

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"bank");S(I(0),"result")
    # EXACT source P5lc: owner, B5 IDLE and both B8 page epochs safe.
    wide_label("p5lc_consumer_guard",0,True)
    c.move(A(7),A(2))
    c.tst(D(0));B(7,"g5_015_free_fail")
    G("bank",D(0));c.imm("cmp",5,D(0));B(5,"g5_015_free_fail")
    c.imm("cmp",65535,D(0));B(2,"g5_015_free_fail")

    # P5d source-owned root+4 points at exactly ONE 128*24 external island.
    wide_label("object_root",0)
    c.move(M(0,4),D(0));S(D(0),"table")
    mapped("table",3071)

    # Authenticate P5k current A5 owner and current verified B7 callback.
    wide_label("p5k_registration_state",0)
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"g5_015_free_fail")
    c.move(M(0,P5K["callback"]),D(0));S(D(0),"callback")
    mapped("callback",7)
    G("callback",D(0));c.imm("sub",bank_delta,D(0))
    B(5,"g5_015_free_fail");S(D(0),"selected")
    G("callback",D(0));c.imm("sub",registry_delta,D(0))
    B(5,"g5_015_free_fail");S(D(0),"registry")
    G("callback",D(0));c.imm("sub",free_delta,D(0))
    B(5,"g5_015_free_fail");S(D(0),"free")
    mapped("selected",11);mapped("registry",7);mapped("free",7)
    wide_label("p5k_registration_state",0)
    c.move(M(0,P5K["bank_ptr"]),D(0))
    G("selected",D(1));c.alu("cmp",D(1),0)
    B(6,"g5_015_free_fail")
    G("free",A(0))
    for offset,value in ((0,0x48e7efee),(4,0x4fefffa0)):
        c.imm("cmp",value,M(0,offset));B(6,"g5_015_free_fail")
    # Reject corrupt/foreign registry ownership BEFORE object changes.
    G("registry",A(0))
    c.move(M(0,0),D(0));c.tst(D(0))
    B(7,"g5_015_free_reg_unowned")
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"g5_015_free_fail")
    B(0,"g5_015_free_reg_ok")
    L("g5_015_free_reg_unowned")
    c.tst(M(0,4));B(6,"g5_015_free_fail")
    L("g5_015_free_reg_ok")

    # AGA state + graphics.library GfxBase from real source A5, not a
    # fixed address. Refuse before any mutation on missing/malformed state.
    c.move(M(5,STATE_A5),D(0));S(D(0),"state")
    mapped("state",11)
    G("state",A(0));c.move(M(0,8),D(0));S(D(0),"gfx")
    mapped("gfx",3)

    # FIRST pass validates all active flags and bank IDs; no side effects.
    G("table",D(0));S(D(0),"ptr")
    S(I(COUNT),"left")
    L("g5_015_free_scan")
    G("ptr",A(4))
    c.move(M(4,16),D(0))
    c.imm("cmp",1,D(0));B(2,"g5_015_free_fail")
    c.tst(D(0));B(7,"g5_015_free_scan_next")
    c.move(M(4,0),D(0))
    c.imm("cmp",5,D(0));B(5,"g5_015_free_fail")
    c.imm("cmp",65535,D(0));B(2,"g5_015_free_fail")
    L("g5_015_free_scan_next")
    G("ptr",D(0));c.imm("add",SLOT_BYTES,D(0))
    B(5,"g5_015_free_fail")
    S(D(0),"ptr")
    G("left",D(0));c.quick(1,D(0),sub=True);S(D(0),"left")
    B(6,"g5_015_free_scan")

    # SECOND pass cannot fail; match bank, deactivate exactly those Bobs.
    G("table",D(0));S(D(0),"ptr")
    S(I(COUNT),"left")
    L("g5_015_free_disable")
    G("ptr",A(4))
    c.tst(M(4,16));B(7,"g5_015_free_disable_next")
    c.move(M(4,0),D(0));G("bank",D(1))
    c.alu("cmp",D(1),0);B(6,"g5_015_free_disable_next")
    c.move(I(0),M(4,16))
    L("g5_015_free_disable_next")
    G("ptr",D(0));c.imm("add",SLOT_BYTES,D(0))
    S(D(0),"ptr") # address range checked during first pass
    G("left",D(0));c.quick(1,D(0),sub=True);S(D(0),"left")
    B(6,"g5_015_free_disable")

    # Invalidate source selected bank metadata if it names the freed bank.
    G("selected",A(0));c.move(M(0,0),D(0))
    G("bank",D(1));c.alu("cmp",D(1),0)
    B(6,"g5_015_free_release")
    for off in (0,4,8):c.move(I(0),M(0,off))
    L("g5_015_free_release")
    G("bank",D(3));G("gfx",A(4));G("free",A(0))
    c.raw("4e90")                  # JSR original SOURCE B7 registry_free
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"g5_015_free_fail")
    S(I(1),"result")
    L("g5_015_free_fail")
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f7")
    c.raw("74004e75")

    raw=c.out()
    if (not raw.startswith(base) or len(raw)>65534 or len(raw)&1
            or c.labels[ENTRY] != len(base)
            or not 0<=c.labels[ENTRY]-len(dispatch)<65535):
        raise ValueError("G5-015 BankFree append-only native AP20 overflow")
    return raw,c.labels,dict(
        byte_length=len(raw),added_bytes=len(raw)-len(base),
        sha256=sha256(raw).hexdigest(),
        source_p5s_sha256=sha256(source_prefix).hexdigest(),
        b7_offsets=(bank_delta,registry_delta,free_delta),
        entry=c.labels[ENTRY]-len(dispatch),
        limit=COUNT,record_bytes=SLOT_BYTES,
        b7_free="Original B7 registry_free_entry / checked_release / WaitBlit",
        rollback="On B7 release refusal Bob records are already OFF, no unsafe rollback",
        gates="RAM native MC68020 MODELED only; real Runtime B/C/D/DMA untested",
    )
