#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5q: private guarded 128 Close, source-pinned to P5lo BUSY r2.

This APPEND-ONLY wrapper refuses B5 BUSY=3 (the in-progress P5lo SafePort
restore), unknown statuses and stale/non-owner frame identities BEFORE
calling the original P5lk guarded B7 Screen Close -> B8/P5d/P5k retirement.

No public Close or End route, no artificial reset, no independent OS Close.
The sole-task AMOS dispatcher must serialize callers; checking BUSY does
NOT itself provide a lock or prove real DMA quiescence. CPU MC68020 only.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import (
    emit as emit_p5lo,BUSY,
)
from m19_g5_p5k_public_compat_128_emit import (
    R as P5K,MARKER,PROLOGUE,
)
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY

P5LO_GIT_BLOB="3eb234cdd2da1815b804835401a992d6f675fd1a"
ENTRY="p5q_checked_close_128_entry"
FRAME=80
F=dict(state=0,db=4,front=8,screen=12,callback=16,guard=20)
MATCH=(("owner",None),("state","state"),("db","db"),
       ("front","front"),("screen","screen"))
assert DIRTY==1 and READY==2 and BUSY==3
assert max(F.values())+4<=FRAME

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         registry_close_delta:int,swap_delta:int,close_delta:int):
    src=Path(__file__).with_name(
        "m19_g5_p5lo_b8_clear_guard_recover_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()
    if blob!=P5LO_GIT_BLOB:
        raise ValueError(f"G5-P5q exact P5lo BUSY source drift: {blob}")
    if not 8<=guard_delta<=65534 or guard_delta&1:
        raise ValueError("G5-P5q source B7 guard delta invalid")
    previous,labels,_=emit_p5lo(
        bank_delta,guard_delta,registry_delta,
        registry_close_delta,swap_delta,close_delta)
    required=("p5lk_close_then_retire_128_entry","life_preflight",
              "p5k_registration_state","p5lo_clear_recover_back_128_entry")
    if any(key not in labels for key in required):
        raise ValueError("G5-P5q missing source-native Close preconditions")
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label

    def mapped(ptr,*,extra=0):
        c.move(ptr,D(0))
        c.tst(D(0));B(7,"p5q_refuse")
        c.move(D(0),D(1));c.imm("and",1,D(1))
        B(6,"p5q_refuse")
        if extra:
            c.imm("add",extra,D(0));B(5,"p5q_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534) # Exec TypeOfMem
        c.tst(D(0));B(7,"p5q_refuse")

    L(ENTRY)
    c.raw("48e7fffe") # Save AMOS D0-D7/A0-A6 except numeric D2/D3 result.
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(4))
    # P5d must be live, owned and source-mapped before reading B5/Screen.
    B(1,"life_preflight")
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5q_refuse")
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5q_refuse");c.tst(D(0));B(7,"p5q_refuse")

    # Exact B7 P5i callback identity (the B7 unit is external to this AP20
    # native group). TypeOfMem BOTH endpoints before examining code bytes.
    c.move(M(0,P5K["callback"]),D(0))
    c.imm("cmp",8,D(0));B(5,"p5q_refuse")
    c.move(D(0),M(4,F["callback"]))
    for extra in (-4,3):
        c.move(M(4,F["callback"]),D(0))
        if extra<0:
            c.imm("sub",-extra,D(0));B(5,"p5q_refuse")
        else:
            c.imm("add",extra,D(0));B(5,"p5q_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5q_refuse")
    c.move(M(4,F["callback"]),A(0))
    c.imm("cmp",MARKER,M(0,-4));B(6,"p5q_refuse")
    c.imm("cmp",PROLOGUE,M(0,0));B(6,"p5q_refuse")

    # B5 is identified by the original source callback delta, never by
    # trusting a user-provided absolute address or a stale P5k pointer.
    c.move(M(4,F["callback"]),D(0))
    c.imm("sub",guard_delta,D(0));B(5,"p5q_refuse")
    c.lea(1,"p5k_registration_state")
    c.alu("cmp",M(1,P5K["guard_ptr"]),0);B(6,"p5q_refuse")
    c.move(D(0),M(4,F["guard"]))
    mapped(M(4,F["guard"]))
    mapped(M(4,F["guard"]),extra=23)
    c.move(M(4,F["guard"]),A(0))
    c.move(M(0,B5["status"]),D(0))
    # Refuse BUSY/unknown *before* OS Close, B8 free, or P5d teardown.
    c.imm("cmp",READY,D(0));B(2,"p5q_refuse")
    c.tst(D(0));B(7,"p5q_idle")

    # DIRTY/READY are permitted by original B7 guarded Close, but their
    # owner/state/db/front/screen identity must still match the live AGA
    # context. No forged or stale latch can trigger retirement.
    mapped(A(5),extra=0x1c8)
    c.move(M(5,0x1c8),D(0))
    c.move(D(0),M(4,F["state"]))
    mapped(M(4,F["state"]),extra=35)
    c.move(M(4,F["state"]),A(0))
    c.move(M(0,0),D(0))
    c.move(D(0),M(4,F["screen"]))
    c.tst(D(0));B(7,"p5q_refuse")
    c.move(M(0,32),D(0))
    c.move(D(0),M(4,F["db"]))
    mapped(M(4,F["db"]),extra=11)
    c.move(M(4,F["db"]),A(0))
    c.move(M(0,8),D(0))
    c.imm("cmp",1,D(0));B(2,"p5q_refuse")
    c.move(D(0),M(4,F["front"]))
    c.move(M(4,F["guard"]),A(0))
    for key,field in MATCH:
        c.move(M(0,B5[key]),D(0))
        source=A(5) if field is None else M(4,F[field])
        c.move(source,D(1));c.alu("cmp",D(1),0)
        B(6,"p5q_refuse")
    B(0,"p5q_delegate")

    L("p5q_idle")
    # IDLE is valid only when the complete B5 guard has been disarmed;
    # reject partially cleared guard without any Close side effect.
    for off in range(4,24,4):
        c.tst(M(0,off));B(6,"p5q_refuse")

    L("p5q_delegate")
    # Preserve the ORIGINAL B7 Close -> verified P5lb B8 two-page
    # postclose -> P5d/P5k retirement, including DIRTY/READY teardown.
    B(1,"p5lk_close_then_retire_128_entry")
    c.move(A(7),A(4))
    c.tst(D(3));B(7,"p5q_refuse")
    L("p5q_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5q_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")

    native=c.out()
    assert native.startswith(previous)
    assert c.labels[ENTRY]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5lo_source_blob=blob,
        native_bytes=len(native),added_bytes=len(native)-len(previous),
        sha256=sha256(native).hexdigest(),slots=128,
        refuses="B5 BUSY, unknown/stale guard, wrong owner, missing P5d",
        allows="IDLE/valid DIRTY/READY -> original P5lk guarded Close",
        retirement="original B7 Close then verified 2x B8/P5d/P5k free",
        serialized="single AMOS owner REQUIRED; not a lock",
        public="PRIVATE; NO OPEN/CLOSE/END TOKEN REBIND",
        os_dma="MODELED ONLY",gates="TARGETED CPU/AP20, B/C/D NOT RUN")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7();cb=b7["p5i_b7_callback_entry"]
    print("G5_P5Q_PRIVATE_128_GUARDED_CLOSE_MC68020_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"],cb-b7["guarded_close_entry"])[2],
          flush=True)
