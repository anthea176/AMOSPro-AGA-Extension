#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Repair exact CORE->LIFE embedded RBSR groups in source-only G2384 AP20.

G2/G23 insert native AP20 islands and remap public RBSR stubs, but the
two already source-proven embedded S3a.2 CORE lifecycle links are inside
the native CORE group. A public-stub audit cannot see those operands.
Map the *unchanged exact alpha.14 CORE and LIFE groups* by bytes before
editing precisely the two embedded unsigned 16-bit target indices.
No code synthesis, no disassembly, no AP20 token modification, no disk write.
"""
from __future__ import annotations

from struct import pack,unpack_from
from hashlib import sha256
from compiler_relocation import RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES

ACTIVE_SHA="e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7"
CORE=142
LIFE=143
ROOT_AT=63334
TAIL=ROOT_AT+16
SIGNATURE=bytes.fromhex("00000000414753490001001000000000")
RTS=bytes.fromhex("4e75")
SITES=(TAIL,TAIL+8)
assert len(SIGNATURE)==16


def repair(canonical:bytes, old:list[bytes], grouped:list[bytes]):
    """Return amended AP20 groups and the strictly checked relocation receipt."""
    if sha256(canonical).hexdigest()!=ACTIVE_SHA:
        raise ValueError("G2384 CORE/LIFE repair requires exact alpha.14")
    if len(old)!=249 or len(grouped)!=257:
        raise ValueError("G2384 expected precisely 249 -> 257 AP20 entries")
    old_core=old[CORE]
    old_life=old[LIFE]
    if not (len(old_core)==64042 and len(old_life)==2194 and
            old_life.startswith(DISPATCH_V2) and
            old_core[ROOT_AT:TAIL]==SIGNATURE):
        raise ValueError("alpha.14 native source CORE/LIFE identity lost")
    for site,entry in zip(SITES,(0,4)):
        if old_core[site:site+8]!=RBSR+pack(">HH",LIFE,entry)+RTS:
            raise ValueError(("S3a.2 embedded link changed",site))
    candidates=[i for i,p in enumerate(grouped) if p==old_core]
    children=[i for i,p in enumerate(grouped) if p==old_life]
    if len(candidates)!=1 or len(children)!=1:
        raise ValueError(("source-proven CORE/LIFE not unique",candidates,children))
    dest_core,dest_life=candidates[0],children[0]
    if not CORE<dest_core<dest_life<len(grouped):
        raise ValueError(("unexpected grouped CORE/LIFE order",dest_core,dest_life))
    # Exactly two RBSR group operands change; offsets (0/4), suffixes
    # and all other bytes remain bit-exact to qualified alpha.14.
    patched=bytearray(old_core)
    for site in SITES:
        patched[site+2:site+4]=pack(">H",dest_life)
    diffs=[i for i,(a,b) in enumerate(zip(old_core,patched)) if a!=b]
    permitted={i for site in SITES for i in (site+2,site+3)}
    if not diffs or any(i not in permitted for i in diffs):
        raise ValueError(("unexpected source changes",diffs))
    for site,entry in zip(SITES,(0,4)):
        if bytes(patched[site:site+8])!=RBSR+pack(">HH",dest_life,entry)+RTS:
            raise ValueError(("lifecycle rewrite failed",site))
    result=list(grouped)
    result[dest_core]=bytes(patched)
    assert sum(a!=b for a,b in zip(result,grouped))==1
    assert all(result[i]==grouped[i] for i in range(len(grouped))
               if i!=dest_core)
    assert len(result[dest_core])==len(old_core)<=MAX_UNIT_BYTES
    links=[]
    for site,entry in zip(SITES,(0,4)):
        # RBSR BSR.W reaches the LIFE V2 dispatch entry at group base;
        # its inline offset field selects entry 0/4, NOT extra PC16 bytes.
        disp=sum(map(len,result[dest_core:dest_life]))-site-2
        if not (disp%2==0 and 0<disp<32766):
            raise ValueError(("CORE/LIFE BSR.W offset overflows",site,disp))
        links.append(disp)
    return result,dict(core_group=dest_core,life_group=dest_life,
                       group_operands_changed=diffs,life_offsets=(0,4),
                       core_life_pc16=links,core_bytes=len(old_core),
                       life_bytes=len(old_life),source="alpha.14 byte exact",
                       active_unchanged=True)
