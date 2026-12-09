#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ah: source AP20 extension-Rjsr relocation WITNESS (never execute Rjsr).

AMOS +CEqu.s spells Rjsr as FE 11 F7 [extension] [routine.w].
AMOS +B.s GRouJ rewrites it to JSR.L patched absolute target and
compiler/+APComp.s LRouJ emits JSR.L Rel_Libraries and marks target
routine for loading. AMOS AGA own source Init returns extension #13.
This unit uses ONE 6-byte Rjsr marker pointing at B7 native group249,
placed BEHIND RTS and NEVER executed. The source-built wrapper reads
its PATCHED long (group base), verifies dispatcher/getter/callback,
then calls source-exact P5af -> P5ae. It does NOT rely on AP20 group
contiguity or a fixed pointer. Its behavior depends on interpreter/
Compiler relocation and is NOT B/C-qualified; keep RAM private.

Historical M16 R49/R50 Rjsr EXECUTION crashed; do NOT execute this marker.
The code rejects an unpatched or corrupted marker fail-closed.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack,unpack_from
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from m19_g5_p5af_state_anchored_open_128_emit import ENTRY as P5AF_ENTRY
from m19_g5_p5ae_private_open_transaction_128_emit import SAVE,RESTORE
from m19_g5_p5ag_contiguous_b7_getter_128_emit import (
    B7_GETTER_GROUP_OFFSET,B7_CALLBACK_GROUP_OFFSET,GETTER_SIGNATURE,
)
from m19_g5_p5k_public_compat_128_emit import MARKER,PROLOGUE
from m19_p0c_program_end_bridge_emit import STATE_A5
from m68k_emit import A,Code,D,M,PRE

ENTRY="p5ah_private_relocated_amos13_b7_getter_open_entry"
LINK="p5ah_non_executable_rjsr_relocation_witness"
EXTENSION=13                 # original group145 AGA Init returns D0=13
B7_GROUP=249                 # source B7 native V2 group in P5af HUNK
RJSR=pack(">4BH",0xfe,0x11,0xf7,EXTENSION,B7_GROUP)
LINK_RELOCATED_OPCODE=0x4eb9
B7_NATIVE_HEAD=DISPATCH_V2[:8]
CALLBACK_FROM_GETTER=B7_CALLBACK_GROUP_OFFSET-B7_GETTER_GROUP_OFFSET
SAVED_D3=52                 # source SAVE MOVEM is 13 long registers
assert RJSR==bytes.fromhex("fe11f70d00f9")
assert len(DISPATCH_V2)==34 and STATE_A5==0x1c8
assert len(GETTER_SIGNATURE)==10 and CALLBACK_FROM_GETTER==-640
assert B7_GETTER_GROUP_OFFSET==63986 and B7_CALLBACK_GROUP_OFFSET==63346


def emit(base:bytes,labels:dict[str,int])->tuple[bytes,dict[str,int],dict]:
    """Append-only source MC68020 wrapper, trailing 6-byte Rjsr as DATA."""
    if (not base.startswith(DISPATCH_V2) or P5AF_ENTRY not in labels
            or len(base)>=MAX_UNIT_BYTES):
        raise ValueError("G5-P5ah source group/pinned P5af missing")
    previous=labels[P5AF_ENTRY]
    if (not 37594<previous<len(base)-80 or
            base[previous:previous+8]!=bytes.fromhex("2f092f0348e7efee") or
            LINK in labels or ENTRY in labels):
        raise ValueError("G5-P5ah parent P5af wrapper changed")
    c=Code()
    c.raw(base.hex())
    c.labels.update(labels)
    B,L=c.branch,c.label

    def mapped(address:A,*,end_delta:int=0):
        c.move(address,D(0))
        if end_delta>0:
            c.imm("add",end_delta,D(0));B(5,"p5ah_refuse")
        elif end_delta<0:
            c.imm("sub",-end_delta,D(0));B(5,"p5ah_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004")           # ExecBase from 4.W
        c.call_os(-534)             # TypeOfMem(A1)
        c.tst(D(0));B(7,"p5ah_refuse")

    L(ENTRY)
    c.move(D(3),PRE(7))
    c.raw(SAVE)

    # A5 source owner still required (P5af consumes its State pointer).
    c.move(A(5),D(0));c.tst(D(0));B(7,"p5ah_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5ah_refuse")
    mapped(A(5),end_delta=STATE_A5+3)

    # LEA source-PC marker, inspect only after the AMOS loader/linker
    # turned FE11F70D00F9 into 4EB9 xxxxxxxx. Do NOT JSR this marker.
    c.lea(4,LINK)
    c.imm("cmp",LINK_RELOCATED_OPCODE,M(4,0),size="w")
    B(6,"p5ah_refuse")
    c.move(M(4,2),D(0))
    c.tst(D(0));B(7,"p5ah_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5ah_refuse")
    c.move(D(0),A(4))
    mapped(A(4),end_delta=0)
    mapped(A(4),end_delta=7)

    # Must be the source-qualified 34-byte AP20 B7 dispatcher.
    for off in (0,4):
        c.imm("cmp",int.from_bytes(DISPATCH_V2[off:off+4],"big"),M(4,off))
        B(6,"p5ah_refuse")

    # Group249 contains the GETTER at fixed group offset63986,
    # regardless of actual relocated address of that group.
    c.move(A(4),D(0))
    c.imm("add",B7_GETTER_GROUP_OFFSET,D(0));B(5,"p5ah_refuse")
    c.move(D(0),A(4))
    mapped(A(4),end_delta=0)
    mapped(A(4),end_delta=9)
    for off,val in ((0,0x41FAFD7E),(4,0x76017400)):
        c.imm("cmp",val,M(4,off));B(6,"p5ah_refuse")
    c.imm("cmp",0x4e75,M(4,8),size="w");B(6,"p5ah_refuse")

    # Independently pin actual B7 callback marker and prologue.
    c.move(A(4),D(0))
    c.imm("sub",-CALLBACK_FROM_GETTER,D(0));B(5,"p5ah_refuse")
    c.move(D(0),A(4))
    mapped(A(4),end_delta=-4)
    mapped(A(4),end_delta=3)
    c.imm("cmp",MARKER,M(4,-4));B(6,"p5ah_refuse")
    c.imm("cmp",PROLOGUE,M(4,0));B(6,"p5ah_refuse")

    # Return to getter and delegate original Open + End/rollback to
    # P5af/P5ae. Never introduce a second Open or change A3 on refusal.
    c.move(A(4),D(0))
    c.imm("add",-CALLBACK_FROM_GETTER,D(0));B(5,"p5ah_refuse")
    c.move(D(0),A(1))
    c.move(M(7,SAVED_D3),D(3))
    B(1,P5AF_ENTRY)   # local BSR.W, same native group315
    B(0,"p5ah_return")

    L("p5ah_refuse")
    c.raw("7600")   # D3=0, D2 set after MOVEM restore
    L("p5ah_return")
    c.raw(RESTORE)
    c.word(0x4fef);c.word(4)
    c.raw("74004e75")   # D2=0 ; RTS ; stop, marker beyond RTS

    L(LINK)
    c.raw(RJSR.hex())
    native=c.out()
    at=c.labels[ENTRY]
    link=c.labels[LINK]
    if (native[:at]!=base or at!=len(base) or
            link!=len(native)-6 or link&1 or at&1 or
            len(native)>MAX_UNIT_BYTES or len(native)-at>=1024 or
            native[at:at+6]!=bytes.fromhex("2f0348e7efee") or
            native[link:]!=RJSR or
            native[link-2:link]!=bytes.fromhex("4e75")):
        raise ValueError("G5-P5ah source append-only marker must be after RTS")
    local_calls=[
        i for i in range(at,link-3,2)
        if native[i:i+2]==bytes.fromhex("6100") and
        i+2+unpack_from(">h",native,i+2)[0]==previous
    ]
    if len(local_calls)!=1:
        raise ValueError("G5-P5ah P5af local BSR.W missing")
    pc_links=[
        i for i in range(at,link-3,2)
        if native[i:i+2]==bytes.fromhex("49fa") and
        i+2+unpack_from(">h",native,i+2)[0]==link
    ]
    if len(pc_links)!=1:
        raise ValueError("G5-P5ah PC-relative relocation witness lookup absent")
    return native,c.labels,dict(
        sha256=sha256(native).hexdigest(),
        source_prefix_sha256=sha256(base).hexdigest(),
        native_bytes=len(native),appended_bytes=len(native)-len(base),
        group_entry=at,unsigned_rbsr_offset=at-len(DISPATCH_V2),
        marker_at=link,marker_hex=RJSR.hex(),expected_patched_word="4eb9",
        marker_extension=EXTENSION,marker_native_group=B7_GROUP,
        getter_group_offset=B7_GETTER_GROUP_OFFSET,
        callback_group_offset=B7_CALLBACK_GROUP_OFFSET,
        local_p5af_entry=previous,pc_lea_at=pc_links[0],
        rjsr_execution="NEVER: marker after RTS; read patch only",
        compiler_contract="SOURCE ANALYSIS ONLY: LRouJ marks ext13 group249",
        runtime_contract="SOURCE ANALYSIS ONLY: GRouJ patches to JSR.L",
        actual_compiler_gate=False,installable=False,
    )
