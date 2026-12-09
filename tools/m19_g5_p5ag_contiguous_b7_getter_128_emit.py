#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ag: source-guarded B7 pointer from contiguous AP20 Runtime layout.

The AMOS interpreter's +B.s Library_Load allocates all AP20 native parts
as ONE ordered block. On that exact topology, source AGA State in
A5+$1C8 and the B7 getter have a fixed source-computed positive delta.
A true Compiler may load separately: THIS IS NOT A COMPILER-SAFE LINK.
Reject any layout without source-exact B7 getter, callback marker and
prologue, before Open can execute. No public tokens or installed Lib.
"""
from __future__ import annotations

from hashlib import sha256
from struct import unpack_from
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from m19_g5_p5af_state_anchored_open_128_emit import (
    ENTRY as P5AF_ENTRY, AGA_STATE_GROUP,
)
from m19_g5_p5ae_private_open_transaction_128_emit import SAVE, RESTORE
from m19_g5_p5k_public_compat_128_emit import MARKER, PROLOGUE
from m19_p0c_program_end_bridge_emit import STATE_A5
from m68k_emit import A, Code, D, M, PRE

ENTRY="p5ag_private_contiguous_b7_getter_then_p5af_open_128_entry"
B7_GETTER_GROUP_OFFSET=63986
B7_CALLBACK_GROUP_OFFSET=63346
CALLBACK_FROM_GETTER=B7_CALLBACK_GROUP_OFFSET-B7_GETTER_GROUP_OFFSET
GETTER_SIGNATURE=bytes.fromhex("41fafd7e760174004e75")
assert CALLBACK_FROM_GETTER==-640 and len(GETTER_SIGNATURE)==10
assert len(DISPATCH_V2)==34 and STATE_A5==0x1c8
SAVED_D3=52  # 13-register MOVEM after separately pushing original D3


def emit(base:bytes, labels:dict[str,int], *,
         state_to_getter:int)->tuple[bytes,dict[str,int],dict]:
    """Append a private, fail-closed Runtime-layout probe to exact P5af."""
    if (not base.startswith(DISPATCH_V2) or P5AF_ENTRY not in labels or
            len(base)>=MAX_UNIT_BYTES or
            not (65536<state_to_getter<0x10000000) or
            state_to_getter&1):
        raise ValueError("G5-P5ag state/getter source layout not qualified")
    p5af=labels[P5AF_ENTRY]
    if (not 37594<p5af<len(base)-80 or
            base[p5af:p5af+8]!=bytes.fromhex("2f092f0348e7efee")):
        raise ValueError("G5-P5ag native P5af owner/entry drift")
    c=Code()
    c.raw(base.hex())
    c.labels.update(labels)
    B,L=c.branch,c.label

    def mapped(address:A,*,end_delta:int=0):
        c.move(address,D(0))
        if end_delta>0:
            c.imm("add",end_delta,D(0));B(5,"p5ag_refuse")
        elif end_delta<0:
            c.imm("sub",-end_delta,D(0));B(5,"p5ag_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004")           # ExecBase from address 4.W
        c.call_os(-534)             # TypeOfMem(A1)
        c.tst(D(0));B(7,"p5ag_refuse")

    L(ENTRY)
    c.move(D(3),PRE(7))          # original first Open argument
    c.raw(SAVE)                 # preserve D0,D1,D4-D7,A0-A2,A4-A6

    c.move(A(5),D(0));c.tst(D(0));B(7,"p5ag_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5ag_refuse")
    mapped(A(5),end_delta=STATE_A5+3)
    c.move(M(5,STATE_A5),D(0))
    c.tst(D(0));B(7,"p5ag_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5ag_refuse")

    # The AP20 source layout is a BUILD INPUT, never a hard-coded
    # machine address. Interpreter loads those entries contiguously.
    c.imm("add",state_to_getter,D(0));B(5,"p5ag_refuse")
    c.move(D(0),A(4))
    mapped(A(4),end_delta=0)
    mapped(A(4),end_delta=9)
    for off,value in ((0,0x41FAFD7E),(4,0x76017400)):
        c.imm("cmp",value,M(4,off));B(6,"p5ag_refuse")
    c.imm("cmp",0x4e75,M(4,8),size="w");B(6,"p5ag_refuse")

    # Check independent P5I! callback witness in the SAME B7 unit.
    c.move(A(4),D(0))
    c.imm("sub",-CALLBACK_FROM_GETTER,D(0));B(5,"p5ag_refuse")
    c.move(D(0),A(4))
    mapped(A(4),end_delta=-4)
    mapped(A(4),end_delta=3)
    c.imm("cmp",MARKER,M(4,-4));B(6,"p5ag_refuse")
    c.imm("cmp",PROLOGUE,M(4,0));B(6,"p5ag_refuse")

    # Convert the verified callback pointer back to the exact getter
    # entry and delegate ALL Open/rollback semantics to source P5af.
    c.move(A(4),D(0))
    c.imm("add",-CALLBACK_FROM_GETTER,D(0));B(5,"p5ag_refuse")
    c.move(D(0),A(1))
    c.move(M(7,SAVED_D3),D(3))
    B(1,P5AF_ENTRY)   # local, within same group315: no cross-unit BSR
    B(0,"p5ag_return")

    L("p5ag_refuse")
    c.raw("7600")     # fail closed before any Open, A3 unmodified
    L("p5ag_return")
    c.raw(RESTORE)
    c.word(0x4fef);c.word(4)      # pop original saved D3
    c.raw("74004e75")           # integer D2=0 AFTER restored D0/D1

    native=c.out()
    at=c.labels[ENTRY]
    if (native[:at]!=base or at!=len(base) or at&1 or
            len(native)>MAX_UNIT_BYTES or len(native)-at>=1024 or
            native[at:at+6]!=bytes.fromhex("2f0348e7efee")):
        raise ValueError("G5-P5ag mutated source or exceeded AP20 native unit")
    local_calls=[
        i for i in range(at,len(native)-3,2)
        if native[i:i+2]==bytes.fromhex("6100") and
        i+2+unpack_from(">h",native,i+2)[0]==p5af
    ]
    if len(local_calls)!=1:
        raise ValueError("G5-P5ag P5af local MC68020 BSR.W not unique")
    return native,c.labels,dict(
        sha256=sha256(native).hexdigest(),
        source_prefix_sha256=sha256(base).hexdigest(),
        native_bytes=len(native),appended_bytes=len(native)-len(base),
        group_entry=at,unsigned_rbsr_offset=at-len(DISPATCH_V2),
        state_to_getter=state_to_getter,
        getter_group_offset=B7_GETTER_GROUP_OFFSET,
        callback_group_offset=B7_CALLBACK_GROUP_OFFSET,
        getter_exact_hex=GETTER_SIGNATURE.hex(),
        p5af_local_entry=p5af,local_bsr_at=local_calls[0],
        interpreter_layout="contiguous AP20 native code as in AMOS +B.s Library_Load",
        compiler_layout="NOT GUARANTEED: missing mapped getter must fail closed",
        actual_compiler_gate=False,installable=False,
    )
