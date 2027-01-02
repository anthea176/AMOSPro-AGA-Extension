#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private unreferenced probe. Never write a library or promote a build."""
from hashlib import sha256
from pathlib import Path
from compiler_relocation import unpack_ap20,repack_ap20
from build_m21_g5c1a_in_memory import build as group_build
from build_m21_g5c1b_in_memory import build as parent_build
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES

PARENT_SHA="a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c"
ENTRY=42086
def build(vasm,parent=None):
    if parent is None:parent=parent_build(vasm)
    assert sha256(parent).hexdigest()==PARENT_SHA
    t,p,n=unpack_ap20(parent)
    old=p[203]
    assert len(old)==ENTRY and len(p)==283 and p[-2:]==[b'',b'']
    q=p.copy()
    q[203]=unpack_ap20(group_build(vasm,capture_delta=55490-42,qualification=True))[1][203]
    assert q[203][:ENTRY]==old and ENTRY<len(q[203])<=MAX_UNIT_BYTES
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and
        part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    title=n.replace(b'alpha.62G5C1B',b'G5C2A-PROBE__')
    assert title!=n
    image=repack_ap20(parent,t,q,title)
    assert unpack_ap20(image)==(t,q,title)
    print("G5C2A_PRIVATE_PROBE",len(image),sha256(image).hexdigest(),
          "delta",len(q[203])-ENTRY,flush=True)
    return image

if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument('--vasm',required=True,type=Path)
    args=cli.parse_args()
    p=parent_build(args.vasm)
    assert build(args.vasm,p)==build(args.vasm,p)
