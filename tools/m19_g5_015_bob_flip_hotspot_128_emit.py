#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE Flip 128 hotspot/origin geometry on source P5d anchor.

Aga Bob Flip keeps the logical X/Y fixed but mirrors image hotspot:
 horizontal: Hx' = Width-1-Hx, vertical: Hy'=Height-1-Hy.
The screen origin is (X-Hx', Y-Hy'), which is algebraically identical
to the historical P2b source adjustment 2*Hx-Width+1 / 2*Hy-Height+1.
No width/depth/screen-size fixed to 320x256x8.

D3=active P5d Bob ID 1..128. A0 -> caller-verified 16-byte geometry
{Width,Height,HotX,HotY} as signed LONGs; A1 -> 16-byte output
{OriginX,OriginY,MirroredHotX,MirroredHotY}. D3=1 success, D3=0
refusal, D2=0, other AMOS registers preserved, no A3 pops. Reject
invalid endpoints, dimensions <=0 and signed overflow, WITHOUT output
mutation. Source P5d record and original P5h bank check are obtained
through the screen-epoch Flip-mode private reader.

The caller-provided geometry MUST come from a separately verified AGBO
image directory; this routine DOES NOT prove its provenance or actually
flip Chip pixels/masks. No public AP20 token or WinUAE/Compiler/DMA proof.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M
from m19_g5_015_bob_flip_128_emit import READ as FLIP_READ

ENTRY="g5_015_bob_flip_hotspot_128_private_entry"
FRAME=128
F=dict(ident=0,src=4,dst=8,mode=12,
       width=16,height=20,hx=24,hy=28,
       newhx=32,newhy=36,originx=40,originy=44)

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         flip_labels:dict[str,int],with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=("object_root",)
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=64000
        or any(k not in source_labels for k in required)
        or any(not 0<=source_labels[k]<len(source_prefix) for k in required)
        or FLIP_READ not in flip_labels
        or not len(dispatch)+len(source_prefix)<=flip_labels[FLIP_READ]<len(base)
        or flip_labels[FLIP_READ]&1):
        raise ValueError("G5 Flip geometry requires source P5d and Flip mode reader")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call_native(off):
        at=len(c.b);delta=off-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    def pc_lea_source(key):
        at=len(c.b);delta=len(dispatch)+source_labels[key]-(at+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("41fb0170"+pack(">i",delta).hex())
    def mapped(k):
        G(k,D(0));c.tst(D(0));B(7,"flip_hotspot_refuse")
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"flip_hotspot_refuse")
        for extra in (0,15):
            G(k,D(0))
            if extra:c.imm("add",extra,D(0));B(5,"flip_hotspot_refuse")
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,"flip_hotspot_refuse")

    L(ENTRY)
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(3),"ident");S(A(0),"src");S(A(1),"dst")
    G("ident",D(0));c.imm("cmp",1,D(0));B(5,"flip_hotspot_refuse")
    c.imm("cmp",128,D(0));B(2,"flip_hotspot_refuse")
    mapped("src");mapped("dst")

    # Exact P5d/P5h/B8 source owner and current orientation.
    G("ident",D(3));pc_call_native(flip_labels[FLIP_READ])
    c.move(A(7),A(2))
    c.imm("cmp",3,D(3));B(2,"flip_hotspot_refuse")
    S(D(3),"mode")
    pc_lea_source("object_root")
    c.move(M(0,4),D(0));c.tst(D(0));B(7,"flip_hotspot_refuse")
    c.move(D(0),A(4))
    G("ident",D(0));c.quick(1,D(0),sub=True)
    c.move(D(0),D(1))
    c.shift(0,4,left=True);c.shift(1,3,left=True)
    c.alu("add",D(1),0)
    c.raw("d9c0") # ADDA.L (ID-1)*24,A4
    c.imm("cmp",1,M(4,16));B(6,"flip_hotspot_refuse")

    G("src",A(0))
    for k,off in (("width",0),("height",4),("hx",8),("hy",12)):
        c.move(M(0,off),D(0));S(D(0),k)
    for k in ("width","height"):
        G(k,D(0));c.tst(D(0));B(15,"flip_hotspot_refuse")

    # Mirrors are computed from full signed 32-bit AGBO geometry,
    # matching P2b exactly (no forced image/hotspot clipping).
    for bit,extent,hot,newhot in ((1,"width","hx","newhx"),
                                  (2,"height","hy","newhy")):
        G(hot,D(0));S(D(0),newhot)
        G("mode",D(1));c.imm("and",bit,D(1))
        B(7,"flip_hotspot_not_"+newhot)
        G(extent,D(0));c.quick(1,D(0),sub=True)
        G(hot,D(1));c.alu("sub",D(1),0)
        B(9,"flip_hotspot_refuse") # signed overflow
        S(D(0),newhot)
        L("flip_hotspot_not_"+newhot)
    for source,newhot,dst in ((8,"newhx","originx"),(12,"newhy","originy")):
        c.move(M(4,source),D(0))
        G(newhot,D(1));c.alu("sub",D(1),0)
        B(9,"flip_hotspot_refuse")
        S(D(0),dst)

    G("dst",A(1))
    for key in ("originx","originy","newhx","newhy"):
        G(key,D(0));c.move(D(0),M(1,0))
        c.raw("d3fc00000004") # ADDA.L #4,A1
    L("flip_hotspot_accept")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f7760174004e75")
    L("flip_hotspot_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f7760074004e75")
    native=c.out()
    if not native.startswith(base) or c.labels[ENTRY]!=len(base) or len(native)&1 or len(native)>=65534:
        raise ValueError("G5 Flip hotspot geometry must append to one P5d owner")
    return native,c.labels,dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        slots=128,geometry_bytes=16,output_bytes=16,
        transform="P2b exact: hot mirror width-1-Hx / height-1-Hy",
        provenance="Caller MUST verify AGBO width/height/hotspot source first",
        source="original P5d anchor and current screen-epoch Flip reader",
        no_chip_or_dma=True,public="PENDING; pixels/masks not transformed",
        installable=False,gates="CPU OS model only; true B/C/D/DMA untested")
