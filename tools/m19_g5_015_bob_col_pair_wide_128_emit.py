#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE source P0f 128 pair -> real P2a masked collision.

Entry D0=Bob A ID, D1=Bob B ID, D4=mode 0(rect)/1(mask),
A1=trusted readable 80-byte pair of two *prepared* 40-byte P2a
descriptors. Returns D3=-1 invalid/owner/stamp, 0 no collision, 1
collision; D2=0, other AMOS registers and SP preserved, A3 untouched.

The original G5 P0f pair-read validates both active IDs, bank addresses
and generation stamps into a caller-owned 48-byte STACK scratch before
the actual original P2a MC68020 pixel-mask kernel can read descriptors.
No separate object table, cache, image bank or DMA writes. A5 original
AMOS owner, no forced ID64 ceiling. Source B5 READY/DIRTY are allowed
for read-only queries exactly like native P0f.

CRITICAL pending provenance: supplied collision descriptors and mask
addresses MUST be derived from separately checked P0j/AGBO image,
Flip orientation/hotspots, current source screen and Limit rectangles.
Checking source Bob IDs cannot by itself authenticate a foreign
descriptor; this private staging adapter is deliberately NOT a
complete or public Aga Bob Col route. Models are not Gates B/C/D.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m68k_emit import A,Code,D,I,M

ENTRY="g5_015_bob_col_pair_wide_checked_128_private_entry"
FRAME=144
SCRATCH=48
F=dict(id_a=0,id_b=4,descs=8,mode=12,result=16)
PAIR_BYTES=48
DESCRIPTORS_BYTES=80

def emit(base:bytes,*,source_prefix:bytes,pair_entry:int,
         kernel_entry:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch+source_prefix) or len(base)&1
        or len(base)>=64000
        or any(not len(source_prefix)<=v<len(base)-len(dispatch)
               or v&1 for v in (pair_entry,kernel_entry))
        or SCRATCH+PAIR_BYTES>FRAME):
        raise ValueError("G5 Col checked-kernel must reuse P0f and P2a sources")
    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def S(src,k):c.move(src,M(2,F[k]))
    def G(k,dst):c.move(M(2,F[k]),dst)
    def pc_call(offset):
        pc=len(c.b);delta=len(dispatch)+offset-(pc+2)
        assert -(1<<31)<=delta<(1<<31)
        c.raw("4ebb0170"+pack(">i",delta).hex())
    L(ENTRY)
    c.raw("48e7efee")  # preserves D0/1/4..7, A0..6
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(0),"id_a");S(D(1),"id_b")
    S(A(1),"descs");S(D(4),"mode")
    G("mode",D(0));c.imm("cmp",1,D(0));B(2,"col_compose_refuse")

    # Descriptors remain caller-owned; the source AGBO stage must prove
    # their origin and guarantee a contiguous 80-byte region. Reject
    # obviously null/odd/missing endpoints before identity resolution.
    G("descs",D(0));c.tst(D(0));B(7,"col_compose_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"col_compose_refuse")
    for extra in (0,DESCRIPTORS_BYTES-1):
        G("descs",D(0))
        if extra:c.imm("add",extra,D(0));B(5,"col_compose_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534) # Exec TypeOfMem
        c.tst(D(0));B(7,"col_compose_refuse")

    # Exact original P0f checked-read in the common G5 P5d group.
    # It atomically publishes both 24B records into this STACK frame.
    G("id_a",D(0));G("id_b",D(1))
    c.move(A(2),D(4));c.imm("add",SCRATCH,D(4))
    c.move(D(4),A(1))
    pc_call(pair_entry)
    c.move(A(7),A(2));c.tst(D(3))
    B(7,"col_compose_refuse")

    # Read-only P2a rectangle/masked pixel comparison. The future AGBO
    # resolver must prove the supplied two descriptors first.
    G("mode",D(0))
    G("descs",A(0))
    c.move(A(0),D(1));c.imm("add",40,D(1))
    c.move(D(1),A(1))
    pc_call(kernel_entry)
    c.move(A(7),A(2))
    c.imm("cmp",1,D(3));B(2,"col_compose_refuse")
    B(0,"col_compose_return")
    L("col_compose_refuse")
    c.move(I(-1),D(3))
    L("col_compose_return")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")
    native=c.out()
    if (not native.startswith(base) or c.labels[ENTRY]!=len(base)
            or len(native)&1 or len(native)>=65534):
        raise ValueError("G5 Col checked P0f/P2a must append to ONE native group")
    return native,{ENTRY:c.labels[ENTRY]},dict(
        native_sha256=sha256(native).hexdigest(),
        source_sha256=sha256(source_prefix).hexdigest(),
        bytes=len(native),added_bytes=len(native)-len(base),
        entry=c.labels[ENTRY]-len(dispatch),
        capacity=128,source_p0f=True,
        authentic="both 24-byte P5d objects rechecked BEFORE kernel call",
        kernel="actual P2a rectangle and bit-mask MC68020",
        descriptor_provenance="TRUSTED CALLER; AGBO/Flip/Limit resolver NOT BOUND",
        pending="P0j valid image/hotspots/mask spans, Flip, Limit, public Col",
        public="PENDING; not an installable Col API",
        installable=False,gates="CPU OS model only; true B/C/D/DMA untested")
