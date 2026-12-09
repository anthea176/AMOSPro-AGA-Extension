#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ae private, source-co-located three-stage Open ABI sequencer.

The two foreign function pointers are TRUSTED PRIVATE inputs. A0 points
to the exact original AGA Open source (4 parameters: D3 + 3 LONGs on A3).
A1 points to the exact P5ad B7 callback exporter, which supplies the
relocated P5I! callback in A0. A5 is the unchanged AMOS owner.

CRITICAL ORDER: prefetch/authenticate B7 *before* opening the screen.
The exporter is pure PC-relative code. This avoids an opened screen
with no valid B7 callback if export fails. Only after original Open
returns D3=1 does the LOCAL P5aa completion run; its P5s/P5z source
owns all later rollback. The native sequence preserves A3 advancement
from original Open instead of restoring A3 (function ABI).

NO AP20 auto-relocation of the two supplied pointers is claimed.
No public token is rebound, no real Runtime/Compiler is executed.
"""
from __future__ import annotations

from hashlib import sha256
from struct import unpack_from
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from m19_g5_p5aa_colocated_open_128_emit import ENTRY as COMPLETION
from m19_g5_p5k_public_compat_128_emit import MARKER, PROLOGUE
from m68k_emit import A, Code, D, I, M

ENTRY="p5ae_private_trusted_open_b7_p5aa_transaction_128_entry"
FRAME=48
F=dict(original=0, exporter=4, arg_d3=8, callback=12)
GETP_SOURCE_OPEN_HEAD=0x4EBB0170   # pinned group145 source P4b, P5ac
SAVE="48e7efee"   # D0/D1,D4-D7,A0-A2,A4-A6; A3 intentionally LIVE
RESTORE="4cdf77f7"
assert len(DISPATCH_V2)==34 and FRAME%4==0


def emit(base:bytes, source_labels:dict[str,int])->tuple[bytes,dict[str,int],dict]:
    """Append to EXACT P5aa V2 group, without rewriting source native code."""
    if (len(base)<len(DISPATCH_V2)+37594 or
            not base.startswith(DISPATCH_V2) or
            len(base)>=MAX_UNIT_BYTES or
            COMPLETION not in source_labels):
        raise ValueError("G5-P5ae source P5aa native/dispatcher unavailable")
    local=len(DISPATCH_V2)+source_labels[COMPLETION]
    if (local!=len(DISPATCH_V2)+37594 or
            base[local:local+4]!=bytes.fromhex("48e7fffe")):
        raise ValueError("G5-P5ae qualified P5aa source entry changed")
    c=Code()
    c.raw(base.hex())
    c.labels.update({"source_"+name:len(DISPATCH_V2)+at
                     for name,at in source_labels.items()})
    B,L=c.branch,c.label
    S=lambda reg,name:c.move(reg,M(2,F[name]))
    G=lambda name,reg:c.move(M(2,F[name]),reg)

    def mapped(name,relative_end,refuse):
        G(name,D(0))
        c.tst(D(0)); B(7,refuse)
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,refuse)
        if relative_end<0:
            c.imm("cmp",-relative_end,D(0)); B(5,refuse)
            c.imm("sub",-relative_end,D(0)); B(5,refuse)
        elif relative_end>0:
            c.imm("add",relative_end,D(0)); B(5,refuse)
        c.move(D(0),A(1))
        c.raw("2c780004")          # ExecBase from 4.W
        c.call_os(-534)             # TypeOfMem(A1)
        c.tst(D(0)); B(7,refuse)

    L(ENTRY)
    c.raw(SAVE)
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(A(0),"original")
    S(A(1),"exporter")
    S(D(3),"arg_d3")
    S(I(0),"callback")

    # The caller is private, but reject unmapped, odd or changed source
    # pointers before any AGA allocation/Screen Open occurs.
    for field in ("original","exporter"):
        mapped(field,0,"p5ae_refuse")
        mapped(field,7,"p5ae_refuse")
    G("original",A(0))
    c.imm("cmp",GETP_SOURCE_OPEN_HEAD,M(0,0))
    B(6,"p5ae_refuse")
    G("exporter",A(0))
    c.imm("cmp",0x41FA,M(0,0),size="w") # LEA d16(PC),A0
    B(6,"p5ae_refuse")

    # Pure B7 pointer export first, with exact native P5ad getter in A1.
    G("exporter",A(1))
    c.raw("4e91")                  # JSR (A1), single source-native pointer
    c.move(A(7),A(2))
    c.tst(D(3)); B(7,"p5ae_refuse")
    S(A(0),"callback")
    mapped("callback",-4,"p5ae_refuse")
    mapped("callback",3,"p5ae_refuse")
    G("callback",A(0))
    c.imm("cmp",MARKER,M(0,-4))
    B(6,"p5ae_refuse")
    c.imm("cmp",PROLOGUE,M(0,0))
    B(6,"p5ae_refuse")

    # Only now call true AGA Open: D3 holds the original FIRST argument,
    # A3 points to the other THREE arguments and is advanced by Open.
    # A3 is deliberately NOT saved/restored by the outer MOVEM.
    G("arg_d3",D(3))
    G("original",A(1))
    c.raw("4e91")                  # JSR (A1), legacy Open source
    c.move(A(7),A(2))
    c.tst(D(3)); B(7,"p5ae_refuse")

    # Source P5aa completion handles P5s initialisation, P5z arm and
    # guarded rollback. Its BSR.W is WITHIN THIS SAME V2 native group.
    G("callback",A(0))
    B(1,"source_"+COMPLETION)
    c.move(A(7),A(2))
    c.tst(D(3)); B(7,"p5ae_refuse")
    L("p5ae_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw(RESTORE+"760174004e75")
    L("p5ae_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw(RESTORE+"760074004e75")

    native=c.out()
    at=c.labels[ENTRY]
    if (native[:at]!=base or
            not at%2==0 or len(native)>MAX_UNIT_BYTES or
            native[at:at+4]!=bytes.fromhex(SAVE) or
            len(native)-at>=1024):
        raise ValueError("G5-P5ae append-only native sequence violated")
    bsr_sites=[i for i in range(at,len(native)-3,2)
               if native[i:i+2]==bytes.fromhex("6100")]
    if not bsr_sites:
        raise ValueError("G5-P5ae local completion call not emitted")
    # Require exactly ONE BSR.W and its source-relative target.
    links=[i for i in bsr_sites
           if i+2+unpack_from(">h",native,i+2)[0]==local]
    if len(links)!=1:
        raise ValueError("G5-P5ae source-local P5aa completion link unresolved")
    stub_offset=at-len(DISPATCH_V2)
    if not(0<=stub_offset<65536 and stub_offset%2==0):
        raise ValueError("G5-P5ae unsigned V2 offset overflow")
    return native,c.labels,dict(
        sha256=sha256(native).hexdigest(),
        source_prefix_sha256=sha256(base).hexdigest(),
        source_prefix_bytes=len(base), added_bytes=len(native)-len(base),
        native_bytes=len(native), private_group_entry=at,
        unsigned_rbsr_offset=stub_offset,
        original_completion_group_entry=local,
        bsr_site=links[0],
        abi="private A0=verified original Open, A1=verified P5ad getter, D3+3x(A3)",
        side_effect_order="B7 getter + marker proof BEFORE original Open; P5aa after",
        a3="LIVE: original Open pops three LONGs, never restored by wrapper",
        rollback="P5aa P5s/P5z source only; CPU fixture can mock it",
        public_open="UNTOUCHED", installable=False,
    )
