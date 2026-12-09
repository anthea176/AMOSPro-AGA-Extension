#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5af: derive original Open from verified native AGA State, RAM only.

Source-proven existing AGA initializer installs the relocated State pointer
at AMOS A5+$1C8. The original Open lives in the SAME AGA V2 source group:
Open AP20 RBSR offset=62656, State GROUP offset=$1C2; the delta 62240
is invariant under both Runtime and Compiler relocation when the source
AGA group is loaded. Source End signature at State-$168 is authenticated.

This appends a private entry to P5ae SAME source group. Its sole external
parameter A1 is still the authentic relocated P5ad B7 getter pointer.
A0 is derived/verified, then the original P5ae transaction runs locally.
No cross-group BSR, no Rjsr, no new A5 field, no public Open rebind.
"""
from __future__ import annotations

from hashlib import sha256
from struct import unpack_from
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from m19_p0c_program_end_bridge_emit import (
    STATE_A5, END_STATE_DELTA, END_SIGNATURE,
)
from m19_g5_p5ae_private_open_transaction_128_emit import (
    ENTRY as P5AE_ENTRY, GETP_SOURCE_OPEN_HEAD, SAVE, RESTORE,
)
from m68k_emit import A, Code, D, I, M, PRE

ENTRY="p5af_private_state_relocated_open_128_entry"
AGA_STATE_GROUP=0x1c2  # Already includes V2 dispatcher (source Init LEA)
AGA_OPEN_RBSR=62656   # Native offset excludes V2 dispatcher
OPEN_FROM_STATE=len(DISPATCH_V2)+AGA_OPEN_RBSR-AGA_STATE_GROUP
assert OPEN_FROM_STATE==62240 and END_STATE_DELTA==-0x168
assert len(DISPATCH_V2)==34 and len(END_SIGNATURE)==3
# 13 saved registers = 52 bytes; after saving A1, then D3:
SAVED_ARGS_D3=52
SAVED_ARGS_GETTER=56


def emit(base:bytes, labels:dict[str,int])->tuple[bytes,dict[str,int],dict]:
    """Only append, keep original P5ae/P5aa bytes and entry source-exact."""
    if (not base.startswith(DISPATCH_V2) or P5AE_ENTRY not in labels or
            len(base)>=MAX_UNIT_BYTES):
        raise ValueError("G5-P5af missing original source P5ae group")
    previous=labels[P5AE_ENTRY]
    if (previous<37594 or previous+16>len(base) or
            base[previous:previous+4]!=bytes.fromhex(SAVE) or
            labels.get("p5af_private_state_relocated_open_128_entry") is not None):
        raise ValueError("G5-P5af original P5ae source drift")
    c=Code()
    c.raw(base.hex())
    c.labels.update(labels)
    B,L=c.branch,c.label

    L(ENTRY)
    # P5ae must see the ORIGINAL D3 argument, not TypeOfMem's scratch
    # value. A1 is the still-external B7 getter; retain it across Exec
    # calls. A3 is deliberately NOT saved: real Open consumes its args.
    c.move(A(1),PRE(7))
    c.move(D(3),PRE(7))
    c.raw(SAVE)

    # Guard the AMOS owner pointer BEFORE reading A5+$1C8.
    c.move(A(5),D(0));c.tst(D(0));B(7,"p5af_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5af_refuse")
    c.imm("add",STATE_A5+3,D(0));B(5,"p5af_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)   # Exec TypeOfMem, mock in CPU fixture
    c.tst(D(0));B(7,"p5af_refuse")

    # The AGA State address is emitted by the original AGA initializer;
    # reject null, odd or unmapped pointers without accessing them.
    c.move(M(5,STATE_A5),D(0))
    c.tst(D(0));B(7,"p5af_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5af_refuse")
    c.imm("cmp",-END_STATE_DELTA,D(0));B(5,"p5af_refuse")
    c.imm("sub",-END_STATE_DELTA,D(0));B(5,"p5af_refuse")
    c.move(D(0),A(4))
    # End signature spans 12 bytes, map both ends to authenticate the
    # source AGA group independently from the Open prologue check.
    for delta in (0,11):
        c.move(A(4),D(0))
        if delta:
            c.imm("add",delta,D(0));B(5,"p5af_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5af_refuse")
    for offset,word in enumerate(END_SIGNATURE):
        c.imm("cmp",word,M(4,4*offset));B(6,"p5af_refuse")

    # State + source delta points to ORIGINAL Open in the SAME relocated
    # group. This works even if P5aa and B7 live far away in memory.
    c.move(M(5,STATE_A5),D(0))
    c.imm("add",OPEN_FROM_STATE,D(0));B(5,"p5af_refuse")
    c.move(D(0),A(4))
    for delta in (0,7):
        c.move(A(4),D(0))
        if delta:
            c.imm("add",delta,D(0));B(5,"p5af_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5af_refuse")
    c.imm("cmp",GETP_SOURCE_OPEN_HEAD,M(4,0));B(6,"p5af_refuse")

    c.move(A(4),A(0))
    c.move(M(7,SAVED_ARGS_GETTER),A(1))
    c.move(M(7,SAVED_ARGS_D3),D(3))
    # Private source-local branch. P5ae owns the exact B7 preflight,
    # original Open, and P5aa End/rollback. Do NOT synthesize success.
    B(1,P5AE_ENTRY)
    B(0,"p5af_return")

    L("p5af_refuse")
    c.raw("76007400")                # D3=0, D2=0, A3 untouched
    L("p5af_return")
    c.raw(RESTORE)
    c.word(0x4fef);c.word(8)        # pop saved D3 and A1
    # MOVEM restore includes D2; force the AMOS integer return AFTER it.
    c.raw("74004e75")               # MOVEQ #0,D2 ; RTS (D3 is live result)

    native=c.out()
    at=c.labels[ENTRY]
    if (native[:at]!=base or at!=len(base) or len(native)>MAX_UNIT_BYTES or
            len(native)-at>=1024 or at&1 or
            native[at:at+4]!=bytes.fromhex("2f092f03")):
        raise ValueError("G5-P5af append-only state-anchored source altered")
    p5ae_link=any(
        native[i:i+2]==bytes.fromhex("6100") and
        i+2+unpack_from(">h",native,i+2)[0]==previous
        for i in range(at,len(native)-3,2))
    if not p5ae_link:
        raise ValueError("G5-P5af P5ae BSR.W source-local link not found")
    return native,c.labels,dict(
        sha256=sha256(native).hexdigest(),
        source_prefix_sha256=sha256(base).hexdigest(),
        original_source_bytes=len(base),
        appended_bytes=len(native)-len(base),
        native_bytes=len(native),
        group_entry=at,
        unsigned_rbsr_offset=at-len(DISPATCH_V2),
        original_p5ae_entry=previous,
        original_aga_state_group_offset=AGA_STATE_GROUP,
        original_aga_open_rbsr_offset=AGA_OPEN_RBSR,
        original_open_state_delta=OPEN_FROM_STATE,
        original_end_signature=tuple(hex(x) for x in END_SIGNATURE),
        private_abi="A1=B7 getter; A0 Open derived from A5+$1C8 source State",
        a3="Open consumes three LONGs; rejects do not advance A3",
        provenance="source AGA State+End+Open within one V2 group",
        b7_pointer="UNRESOLVED; private A1 required; NO public binding",
        installable=False,
    )
