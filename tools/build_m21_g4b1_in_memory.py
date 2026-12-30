#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-only DPF AmigaOS font continuation; never installs a candidate."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import argparse
from build_m21_g4a_in_memory import build as build_parent,G4A_SHA
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from build_quad_compiler_alpha35 import compiler_source_index

G4B1_SHA='35013fab64ecf37dabbaea549fa673a5fc40e326ecb3725d2ee0393e84d45e3d'

def build(vasm):
    parent=build_parent(vasm)
    assert sha256(parent).hexdigest()==G4A_SHA
    t,p,n=unpack_ap20(parent)
    native=unpack_ap20(build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True,g3b1=True,g3b2=True,g3c1=True,g3c2=True,g3d=True,g4a=True,g4b1=True))[1][-3]
    assert len(p[280])==42976 and len(p[280])<len(native)<=MAX_UNIT_BYTES
    old=p[280]
    # Route table keys and all existing target offsets remain exact except Font Select.
    assert old[1774:1778]==bytes.fromhex('0092512e')
    assert 1398+unpack_from('>i',old,1778)[0]==1352
    assert 1398+unpack_from('>i',native,1778)[0]==len(old)
    assert all(old[i:i+8]==native[i:i+8] for i in range(1398,1398+123*8,8) if i!=1774)
    changed=[i for i,(a,b) in enumerate(zip(old,native)) if a!=b]
    assert changed==[253,*range(946,952),987,*range(1778,1782),*range(42390,42394)]
    for i,before,after in ((250,'00000350','0000035c'),(946,'24482c780004','61ff0000a6bc'),(984,'00000350','0000035c'),(1778,'ffffffd2','0000a26a'),(42390,'4eaeff3a','610004bc')):
        assert old[i:i+len(bytes.fromhex(before))]==bytes.fromhex(before)
        assert native[i:i+len(bytes.fromhex(after))]==bytes.fromhex(after)
    assert len(native)==43684
    print('G4B1 prefix delta',changed)
    q=p.copy();q[280]=native
    assert len(q)==283 and q[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    for r in walk_tokens(t):
        if not r['signature']:continue
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.48G4A',b'alpha.49G4B1');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    a=inspect(parse(image));assert not a['issues'] and not token_role_issues(a['tokens'])
    assert len(image)==261576 and sha256(image).hexdigest()==G4B1_SHA
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    image=build(a.vasm.resolve());assert image==build(a.vasm.resolve())
    print('M21_G4B1_BUILD_PASS',len(image),sha256(image).hexdigest())
