#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15: PUBLIC-ABI Del/Ins Bob using EXISTING P5li 128 transaction.

Append to the very SAME 0.15 P5s/P5ah/P5d/P5k/P5li native owner after
the X/Y/I getters. No duplicate P1e implementation or object table.
The qualified P5li native implementation retires the original B7 Chip
cache via WaitBlit, then validates/repacks/commits AGBO, refreshing
all relevant 128 stamps. P5li refuses READY and foreign A5 before retire.

AMOS v365 public functions:
  Del(Bank,First,Last): D3=Last, A3 pops First, Bank; D1..D6 =
                      Bank,First,Last,0,0,0
  Ins(Bank,Image,W,H,Depth): D3=Depth, A3 pops H,W,Image,Bank;
                      D1..D6 = Bank,Image,0,W,H,Depth
Return D2=0, D3=1/0; preserve AMOS registers and advanced A3.
Actual B/C/D/AmigaOS DMA remain unqualified; RAM-only AP20 staging.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from m68k_emit import A,Code,D,I,M,POST
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5li_p1e_retire_then_edit_128_emit import ENTRY as P5LI

FRAME=64
F=dict(bank=0,first=4,last=8,width=12,height=16,depth=20,result=24)
API=(
    ("aga del bob","g5_015_p1e_del_128_entry","00,0,0"),
    ("aga ins bob","g5_015_p1e_ins_128_entry","00,0,0,0,0"),
)
assert len(API)==2 and max(F.values())+4<=FRAME


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True)->tuple[bytes,dict[str,int],dict]:
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch+source_prefix)
            or P5LI not in source_labels
            or source_labels[P5LI]<=0
            or source_labels[P5LI]>=len(source_prefix)
            or len(base)>65000 or len(base)&1):
        raise ValueError("G5-015 Del/Ins source P5li prefix or entry unverified")
    c=Code()
    c.raw(base.hex())
    source_pos=len(dispatch)+source_labels[P5LI]
    B,L=c.branch,c.label
    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    for name,entry,_signature in API:
        L(entry)
        c.raw("48e7efee")          # historical AMOS preserve set
        c.word(0x4fef);c.word(-FRAME)
        c.move(A(7),A(2))
        S(I(0),"result")
        if name=="aga del bob":
            S(D(3),"last")
            S(POST(3),"first")
            S(POST(3),"bank")
            for key in ("width","height","depth"):
                S(I(0),key)
        else:
            S(D(3),"depth")
            for key in ("height","width","first","bank"):
                S(POST(3),key)
            S(I(0),"last")
        B(1,"g5_015_p1e_call_128")
        G("result",D(3))
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf77f7")          # restore D0/D1/D4-D7,A0-A2/A4-A6
        c.raw("74004e75")          # numeric function, D2=0, RTS

    L("g5_015_p1e_call_128")
    for key,reg in (("bank",1),("first",2),("last",3),
                    ("width",4),("height",5),("depth",6)):
        G(key,D(reg))
    # MC68020 PC-relative LONG JSR to source-qualified P5li,
    # independent of placement and avoiding PC16 distance.
    at=len(c.b)
    displacement=source_pos-(at+2)
    if not -(1<<31)<=displacement<(1<<31):
        raise ValueError("G5-015 P5li source displacement out of LONG range")
    c.raw("4ebb0170"+pack(">i",displacement).hex())
    S(D(3),"result")
    c.raw("4e75")

    raw=c.out()
    if (not raw.startswith(base) or len(raw)>65534 or len(raw)&1
            or not all(0<=c.labels[entry]-len(dispatch)<=65535
                       for _,entry,_ in API)):
        raise ValueError("G5-015 Del/Ins not source append-only or AP20 range overflow")
    return raw,c.labels,dict(
        byte_length=len(raw),added_bytes=len(raw)-len(base),
        sha256=sha256(raw).hexdigest(),
        source_prefix_sha256=sha256(source_prefix).hexdigest(),
        source_p5li_offset=source_labels[P5LI],
        entries={name:c.labels[label]-len(dispatch) for name,label,_ in API},
        signatures={name:signature for name,_label,signature in API},
        owner="ONE P5d 128 + P0f stamps; source-native P5li B7-retire+P5lg",
        limitation="P5li bank-refusal may have already retired reconstructible Chip cache",
        gates="RAM source/HUNK/MC68020 only; real Runtime/Compiler/DMA NOT tested",
    )
