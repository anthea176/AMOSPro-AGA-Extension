#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE AutoUpdate 0/1 mode, in the existing 128-Bob owner.

Aga Bob Auto Update(Mode) is a ONE-ARGUMENT numeric FUNCTION, but its
public token is NOT redirected here. This only establishes the source
P5lb/B8-epoch-bound configuration needed by a FUTURE guarded Aga Swap.
It is independent of Bob Priority 0..3 and allocates no Bob/Chip cache.

SET requires the original P5lc/P5k fully IDLE consumer, as authenticated
by the ALREADY-LINKED source Priority-mode-live helper. It only stores
0/1, owner, epoch; no drawing or swap and no AMOS End interception.

READ uses the already-linked 48-byte Limit-context service to validate
the genuine physical screen, P5lb/B8 owner/epoch and B5 guard.
IDLE and READY are read-only; DIRTY refuses (-1) and never enables a
Swap. Unset/stale source epoch defaults to mode0; corrupt mode refuses.
D3=0/1 (SET success) or 0/1/-1 (READ); D2=0. Other AMOS D/A including
A3 and SP preserved. No additional public route, End hook, or .Lib.

Caution: the READY-safe reader is NOT the existing strict B7 paint
reader. These routines are MC68020/68EC020 private CPU model targets;
real AMOS Runtime B, true Compiler C, OS/DMA and physical D not tested.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M
from m19_g5_015_limit_context_128_emit import CONTEXT_BYTES
from m19_p0j_swap_barrier_emit import DIRTY,READY

SET="g5_015_auto_mode_set_128_private_entry"
READ="g5_015_auto_mode_read_128_private_entry"
ROOT="g5_015_auto_mode_epoch_root"
R=dict(owner=0,epoch=4,enabled=8)
F=dict(input=0,epoch=4,result=8)
FRAME=96
CONTEXT=32
assert CONTEXT+CONTEXT_BYTES<=FRAME and FRAME%4==0
assert (DIRTY,READY)==(1,2)


def emit(base:bytes, *, source_prefix:bytes, priority_live_entry:int,
         context_entry:int, with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    shift=len(dispatch)
    if (not source_prefix or not base.startswith(dispatch+source_prefix)
        or len(base)&1 or len(base)>=65534
        or any(not len(source_prefix)<=v<len(base)-shift or v&1
               for v in (priority_live_entry,context_entry))
        or priority_live_entry==context_entry):
        raise ValueError("G5 Auto mode requires same source P5lb/B8 and B7 root")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label

    def G(key,dst):c.move(M(2,F[key]),dst)
    def S(src,key):c.move(src,M(2,F[key]))
    def call(offset):
        at=len(c.b);delta=shift+offset-(at+2)
        if not -(1<<31)<=delta<(1<<31):
            raise ValueError("G5 Auto mode PC32 offset overflow")
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def start(name):
        L(name)
        c.raw("48e7effe")     # same AMOS numeric frame as Priority mode
        c.word(0x4fef);c.word(-FRAME)
        c.move(A(7),A(2))
    def ret():
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf7ff774004e75") # except D3; D2=0, RTS

    start(SET)
    S(D(3),"input")
    G("input",D(0));c.imm("cmp",1,D(0))
    B(2,"auto_mode_set_refuse") # BHI covers negatives and >1
    # This source helper checks B5 fully IDLE and both P5lb/B8 epochs.
    # It stores the authenticated epoch at A2+4 (our same FRAME slot).
    call(priority_live_entry)
    c.move(A(7),A(2));c.tst(D(0))
    B(7,"auto_mode_set_refuse")
    c.lea(0,ROOT)
    c.move(A(5),M(0,R["owner"]))
    G("epoch",D(0));c.move(D(0),M(0,R["epoch"]))
    G("input",D(0));c.move(D(0),M(0,R["enabled"]))
    c.move(I(1),D(3));ret()
    L("auto_mode_set_refuse")
    c.move(I(0),D(3));ret()

    start(READ)
    S(I(-1),"result")
    # Only an authenticated real screen/physical B8 page may read mode.
    c.word(0x43ea);c.word(CONTEXT) # LEA CONTEXT(A2),A1
    call(context_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"auto_mode_read_return")
    c.move(M(2,CONTEXT+40),D(0)) # source status (IDLE=0,DIRTY=1,READY=2)
    c.imm("cmp",DIRTY,D(0));B(7,"auto_mode_read_return")
    c.imm("cmp",READY,D(0));B(2,"auto_mode_read_return")
    S(I(0),"result") # unconfigured/current epoch defaults OFF
    c.lea(0,ROOT)
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"auto_mode_read_return")
    c.move(M(0,R["epoch"]),D(0))
    c.alu("cmp",M(2,CONTEXT+12),0)
    B(6,"auto_mode_read_return")
    c.move(M(0,R["enabled"]),D(0))
    c.imm("cmp",1,D(0));B(2,"auto_mode_read_invalid")
    S(D(0),"result")
    B(0,"auto_mode_read_return")
    L("auto_mode_read_invalid")
    S(I(-1),"result")
    L("auto_mode_read_return")
    G("result",D(3));ret()

    L(ROOT);c.raw("00"*12)
    native=c.out()
    if (not native.startswith(base) or c.labels[SET]!=len(base)
        or c.labels[SET]&1 or c.labels[ROOT]+12!=len(native)
        or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 Auto mode root exceeds AP20 single-unit bound")
    return native,c.labels,dict(
        capacity=128,entry_set=c.labels[SET]-shift,
        entry_read=c.labels[READ]-shift,
        mode_root=c.labels[ROOT]-shift,
        added_bytes=len(native)-len(base),
        native_sha256=sha256(native).hexdigest(),
        source_prefix_sha256=sha256(source_prefix).hexdigest(),
        priority_live_entry=priority_live_entry,
        limit_context_entry=context_entry,
        modes=(0,1),source_owner="P5d/P5lb/B8 P5lc same epoch",
        set_requires_idle=True,read_allows_ready=True,dirty_refuses=True,
        stale_epoch_default_off=True,changed_bob_cache=False,
        no_chip_mutation=True,no_swap=True,
        no_public_token=True,no_end_hook=True,installable=False,
        gates="RAM source/MC68020 CPU only; not A integral, B/C/D/DMA")
