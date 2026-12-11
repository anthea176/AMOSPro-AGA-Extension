#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 PRIVATE single-Bob in-B7-DIRTY Flip paint/retirement transaction.

One real native entry sequences the source P5d/P0f ID, the ORIGINAL P0j-b2
AGBO Chip-cache prepare (works on the FIRST frame), authenticated
P0f/P0j/AGBO->P2b 116B mirror, B7/P0d scope ARM, original P5I! PAINT,
scope CLEAR and graphics.library WaitBlit -> Exec FreeMem retirement.

Inputs: D3=live Bob ID 1..128; A0=the SAME registered P5I! callback;
A5=live AMOS owner. PRECONDITION: authentic B7 BEGIN has set B5 DIRTY.
Outputs: D3=2 for source-validated mode0 (caller paints normally),
D3=1 for successfully painted/retired mode1/2/3, D3=0 refusal.
D2=0, A3 unmodified, all other AMOS registers preserved. Never FINISH
or Swap in this entry, and never repaint the original source for Flip.

Only the original source P5d Bob table and B7 AGBO Chip cache exist.
The P2b variant has one temporary engine-owned stack receipt and
MUST be retired on success and PAINT/ARM refusal. If scope CLEAR
itself fails, deliberately keep the Chip mirror ALIVE, retain B5 DIRTY
and refuse rather than free memory while P0d may still reference it.
No public Flip/Col routes or installable Lib. OS and Blitter CPU-modeled.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M,POST
from m19_p0j_swap_barrier_emit import STATE_A5

ENTRY="g5_015_flip_b7_single_serial_paint_private_entry"
FRAME=304
REC=32
OUT=REC+24
TMP=OUT+116
F=dict(ident=0,callback=4,result=8,paint=12,gfx=16)
assert TMP+116<=FRAME and FRAME%4==0


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         draw_read_entry:int,chain_entry:int,retire_entry:int,
         b7_prepare_delta:int,b7_arm_delta:int,b7_clear_delta:int,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("p5k_registration_state","identity_check_entry")
    offsets=(draw_read_entry,chain_entry,retire_entry)
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or not source_prefix or len(base)>=65534
        or any(k not in source_labels or not 0<=source_labels[k]<len(source_prefix)
               or source_labels[k]&1 for k in required)
        or any(not len(source_prefix)<=v<len(base)-len(dispatch) or v&1
               for v in offsets)
        or len(set(offsets))!=3
        or not 0<b7_prepare_delta<65534 or b7_prepare_delta&1
        or not 0<b7_arm_delta<65534 or b7_arm_delta&1
        or not 0<b7_clear_delta<65534 or b7_clear_delta&1):
        raise ValueError("G5 one-Bob B7 paint requires exact source P5d/P0j/P2b/B7")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def pc_call(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 Flip single paint PC32 overflow")
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea(off):
        at=len(c.b);delta=len(dispatch)+off-(at+2)
        c.raw("41fb0170"+pack(">i",delta).hex())
    def local(addr,reg):
        if not -(1<<15)<=addr<(1<<15):
            raise ValueError("G5 Flip local frame offset overflow")
        c.word(0x41ea | (reg<<9))
        c.word(addr)
    def b7_call(delta,*,sub=False,reg=4):
        G("callback",D(0))
        c.imm("sub" if sub else "add",delta,D(0))
        B(5,"flip_b7_serial_refuse")  # no 32-bit pointer wrap
        c.move(D(0),A(reg))
        c.word(0x4e90 | reg)  # JSR (Areg)

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"ident");S(A(0),"callback")
    S(I(0),"result");S(I(0),"paint")
    G("ident",D(0))
    c.imm("cmp",1,D(0));B(5,"flip_b7_serial_refuse")
    c.imm("cmp",128,D(0));B(2,"flip_b7_serial_refuse")

    # Original P5k registered P5I! callback, not an arbitrary A0.
    pc_lea(source_labels["p5k_registration_state"])
    c.move(M(0,0),D(0));c.move(A(5),D(1))
    c.alu("cmp",D(1),0);B(6,"flip_b7_serial_refuse")
    c.move(M(0,4),D(0))
    c.alu("cmp",M(2,F["callback"]),0)
    B(6,"flip_b7_serial_refuse")

    # Current source P5d/P0f stamps, Flip preference, P5lb/B8 epoch
    # and B5 DIRTY owner+State are checked by the existing live reader.
    G("ident",D(3));pc_call(draw_read_entry)
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"flip_b7_serial_normal")
    c.imm("cmp",1,D(3));B(5,"flip_b7_serial_refuse")
    c.imm("cmp",3,D(3));B(2,"flip_b7_serial_refuse")

    # Confirm this single P5d Bob's authentic active bank/image/anchors.
    G("ident",D(0));local(REC,1)
    pc_call(source_labels["identity_check_entry"])
    c.move(A(7),A(2))
    c.imm("cmp",1,D(3));B(6,"flip_b7_serial_refuse")

    # From the live AGA State, obtain the real graphics.library base.
    # TypeOfMem must accept the State and gfx pointer BEFORE dereference.
    c.move(M(5,STATE_A5),D(0));c.tst(D(0))
    B(7,"flip_b7_serial_refuse")
    c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"flip_b7_serial_refuse")
    c.move(M(5,STATE_A5),A(0))
    c.move(M(0,8),D(0));c.tst(D(0))
    B(7,"flip_b7_serial_refuse")
    S(D(0),"gfx")
    c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"flip_b7_serial_refuse")

    # B7's ORIGINAL P0j-b2 cache prepare, not a P0d PAINT and not an
    # unmirrored first draw. This makes first-frame mirrors possible.
    c.move(M(2,REC),D(3))
    G("gfx",A(4))
    # P0j-b2 uses A4=GfxBase; call through A0, never overwrite A4.
    b7_call(b7_prepare_delta,sub=True,reg=0)
    c.move(A(7),A(2));c.imm("cmp",1,D(3))
    B(6,"flip_b7_serial_refuse")

    # One 116B authenticated output plus distinct 116B scratch, both
    # stack-owned by this serialized native entry, no new Bob cache.
    G("ident",D(3));local(OUT,0);local(TMP,1)
    pc_call(chain_entry)
    c.move(A(7),A(2));c.imm("cmp",1,D(3))
    B(6,"flip_b7_serial_refuse")

    # On a successful P2b allocation, only ARM may add a P0d borrower.
    # From here, always attempt retire, except after CLEAR refusal:
    # never free a buffer still potentially referenced by P0d.
    G("ident",D(3));local(OUT,0)
    b7_call(b7_arm_delta)
    c.move(A(7),A(2));c.imm("cmp",1,D(3))
    B(6,"flip_b7_serial_retire")

    # The SAME original P5I! callback uses P0c/End/P0d Safe/Blitter.
    c.move(M(2,OUT+0),D(3))
    c.move(M(2,OUT+4),D(0))
    c.move(M(2,OUT+8),D(1))
    c.move(M(2,OUT+12),D(4))
    c.move(I(1),D(5));G("callback",A(0))
    c.raw("4e90")
    c.move(A(7),A(2))
    c.imm("cmp",1,D(3));B(6,"flip_b7_serial_clear")
    S(I(1),"paint")
    L("flip_b7_serial_clear")
    b7_call(b7_clear_delta)
    c.move(A(7),A(2));c.imm("cmp",1,D(3))
    B(6,"flip_b7_serial_refuse")  # retain Chip until B7 Close/End
    L("flip_b7_serial_retire")
    local(OUT+80,0)
    pc_call(retire_entry)
    c.move(A(7),A(2));c.imm("cmp",1,D(3))
    B(6,"flip_b7_serial_refuse")
    G("paint",D(0));S(D(0),"result")
    B(0,"flip_b7_serial_return")
    L("flip_b7_serial_normal")
    S(I(2),"result")  # original B7 PAINT remains caller's operation
    L("flip_b7_serial_refuse")
    L("flip_b7_serial_return")
    G("result",D(3));c.move(I(0),D(2))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 one-Bob B7 serial paint exceeds AP20 unit345")
    return native,{ENTRY:c.labels[ENTRY]},dict(
        capacity=128,entry=c.labels[ENTRY]-len(dispatch),
        added_bytes=len(native)-len(base),
        stack_bytes=FRAME,engine_buffers=(116,116),
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        cold_cache="source P0j-b2 explicit_registry_prepare_entry",
        mode0="2 delegate normal B7 PAINT",
        mode123="1 only after P0d PAINT, CLEAR and WaitBlit/FreeMem",
        failure="0; B5 DIRTY, no FINISH or Swap, mirror retired after CLEAR",
        clear_failure="retain Chip; forbid unsafe FreeMem and Swap",
        public="PENDING; not yet linked to priority-loop/Flip/Col tokens",
        installable=False,
        gates="MC68020 CPU model; B/C/D/real DMA NOT EXECUTED")
