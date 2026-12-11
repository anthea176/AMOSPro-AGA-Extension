#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private G5 P2a mask kernel with exact source-image Flip bit addressing.

D0=collision mode 0 rectangle/1 pixel, D1=Flip A 0..3, D4=Flip B
0..3, A0/A1=two PRIVATE, source-authenticated 40-byte P2a descriptors.
Their clipped geometry and origin MUST use the MIRRORED hotspot already
verified against the original AGBO directory. The mask pointers still
refer to the ORIGINAL source P0j Chip bits: this kernel reverses the
local pixel X/Y indices at read time, without allocating a second mask.
Returns D3=-1/0/1 and D2=0, preserving the remaining AMOS registers.

NOT a second Bob table, new AP20 candidate or public Col implementation.
This independent source stage MUST later be bound to P5d/P0f/P0j/AGBO,
Limit, B8 epoch and the current Flip table before public activation.
No Runtime/Compiler, OS/Blitter, physical DMA or installation claim.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path

from m19_g5_015_bob_col_wide_mask_128_emit import (
    HISTORICAL_EMITTER_SHA256, HISTORICAL_BYTES, HISTORICAL_SHA256,
    source_verified_wide_variant,
)
from m19_p2a_collision020_emit import emit_collision020

ROOT=Path(__file__).resolve().parents[1]
HISTORICAL="m19_p2a_collision020_emit.py"
ENTRY="g5_015_col_flip_bit_kernel_128_private_entry"


def _once(source:str,old:str,new:str)->str:
    if source.count(old)!=1:
        raise ValueError(f"G5 Col Flip source anchor drift {old[:80]!r}")
    return source.replace(old,new,1)


def source_verified_variant():
    path=ROOT/"tools"/HISTORICAL
    original=path.read_bytes()
    if sha256(original).hexdigest()!=HISTORICAL_EMITTER_SHA256:
        raise ValueError("G5 Col Flip must use pinned historical P2a emitter")
    old_native,old_labels=emit_collision020()
    if (len(old_native)!=HISTORICAL_BYTES or
            sha256(old_native).hexdigest()!=HISTORICAL_SHA256 or
            old_labels.get("p2a_pair_entry")!=0):
        raise ValueError("G5 Col Flip historical P2a byte provenance drift")
    source=original.decode("utf-8")
    source=_once(source,"MAX_SIDE = 4096","MAX_SIDE = 65535")
    source=_once(source,
        "            c.alu('add',M(4,extent),4)\n"
        "            c.alu('cmp',M(4,offset+8),4)",
        "            c.alu('add',M(4,extent),4)\n"
        "            B(9,'p2a_invalid') # signed exclusive extent overflow\n"
        "            c.alu('cmp',M(4,offset+8),4)")
    source=_once(source,
        "right=20, bottom=24, x=28, y=32)",
        "right=20, bottom=24, x=28, y=32, flip_a=36, flip_b=40)")
    source=_once(source,
        "    setv(D(0),'mode');setv(A(0),'first');setv(A(1),'second')",
        "    setv(D(0),'mode');setv(A(0),'first');setv(A(1),'second')\n"
        "    setv(D(1),'flip_a');setv(D(4),'flip_b')")
    source=_once(source,
        "    c.imm('cmp',1,D(0));B(2,'p2a_invalid')   # unsigned >1 rejects also negative",
        "    c.imm('cmp',1,D(0));B(2,'p2a_invalid')   # unsigned >1 rejects also negative\n"
        "    for key in ('flip_a','flip_b'):\n"
        "        getv(key,D(4));c.imm('cmp',3,D(4));B(2,'p2a_invalid')")
    source=_once(source,
        "        getv('x',D(5));c.alu('sub',M(4,16),5)\n"
        "        getv('y',D(6));c.alu('sub',M(4,20),6)\n"
        "        c.move(M(4,32),D(7))",
        "        getv('x',D(5));c.alu('sub',M(4,16),5)\n"
        "        getv('y',D(6));c.alu('sub',M(4,20),6)\n"
        "        # Descriptor origin is the MIRRORED source hotspot. Its\n"
        "        # 40-byte geometry is validated above. Read the ORIGINAL\n"
        "        # Chip mask at inverse local coordinates, without copying.\n"
        "        flip='flip_a' if index==0 else 'flip_b'\n"
        "        getv(flip,D(7));c.imm('and',1,D(7))\n"
        "        B(7,f'p2a_f{index}_no_x')\n"
        "        c.move(M(4,24),D(7));c.quick(1,D(7),sub=True)\n"
        "        c.alu('sub',D(5),7);c.move(D(7),D(5))\n"
        "        L(f'p2a_f{index}_no_x')\n"
        "        getv(flip,D(7));c.imm('and',2,D(7))\n"
        "        B(7,f'p2a_f{index}_no_y')\n"
        "        c.move(M(4,28),D(7));c.quick(1,D(7),sub=True)\n"
        "        c.alu('sub',D(6),7);c.move(D(7),D(6))\n"
        "        L(f'p2a_f{index}_no_y')\n"
        "        c.move(M(4,32),D(7))")
    ns={"__name__":"_g5_015_source_proven_flip_mask",
        "__file__":str(path)}
    exec(compile(source,str(path),"exec"),ns)
    native,labels=ns["emit_collision020"]()
    wide,_=source_verified_wide_variant()
    if (labels.get("p2a_pair_entry")!=0 or len(native)%2 or
            len(native)>=32766 or native==wide or
            len(native)<=len(wide)):
        raise ValueError("G5 Col Flip must extend source P2a, not rewrite it")
    return native,labels,dict(
        original_source_sha256=HISTORICAL_EMITTER_SHA256,
        historical_native_sha256=HISTORICAL_SHA256,
        native_sha256=sha256(native).hexdigest(),
        source_variant_sha256=sha256(source.encode()).hexdigest(),
        original_wide_bytes=len(wide),bytes=len(native),
        added_vs_wide=len(native)-len(wide),
        capacity=128,geometry_max_side=65535,
        original_mask_addressing=True,mirror_modes=(0,1,2,3),
        color_masks_and_missing_mask="original P2a pen-zero/opaque semantics",
        no_allocation=True,source_chip_owner="CALLER MUST AUTHENTICATE",
        installable=False,
        gates="PURE SOURCE/MC68020 ONLY; no B/C/D/real DMA")


def emit():
    raw,labels,meta=source_verified_variant()
    return raw,{ENTRY:labels["p2a_pair_entry"]},meta


if __name__=="__main__":
    print("G5_015_COL_FLIP_BIT_KERNEL_SOURCE_ONLY",emit()[2],flush=True)
