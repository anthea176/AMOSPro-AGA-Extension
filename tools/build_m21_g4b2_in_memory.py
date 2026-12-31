#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Build G4B2 in memory from the exact G4B1 source. Never installs binaries."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import argparse
from build_m21_g4b1_in_memory import build as build_parent,G4B1_SHA
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from build_quad_compiler_alpha35 import compiler_source_index

G4B2_SHA='7c2d8931d94b88237d8a87a2fafc3176d2c131f74f5a44b26d397cc950fc04b0'

def build(vasm):
    parent=build_parent(vasm)
    assert sha256(parent).hexdigest()==G4B1_SHA
    t,p,n=unpack_ap20(parent)
    old=p[280]
    native=unpack_ap20(build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True,g3b1=True,g3b2=True,g3c1=True,g3c2=True,g3d=True,g4a=True,g4b1=True,g4b2=True))[1][-3]
    assert len(old)==43684 and len(native)==44782<=MAX_UNIT_BYTES
    for at,key,former in ((1782,'009252ec',1352),(1838,'00927856',1276)):
        assert old[at:at+4]==native[at:at+4]==bytes.fromhex(key)
        assert 1398+unpack_from('>i',old,at+4)[0]==former
        assert 1398+unpack_from('>i',native,at+4)[0]>=len(old)
    assert all(old[i:i+8]==native[i:i+8] for i in range(1398,1398+123*8,8) if i not in (1782,1838))
    changed=[i for i,(a,b) in enumerate(zip(old,native)) if a!=b]
    assert changed==[950,951,*range(1786,1790),*range(1842,1846),*range(43258,43262)]
    for i,before,after in ((946,'61ff0000a6bc','61ff0000aaee'),(1786,'ffffffd2','0000a52e'),(1842,'ffffff86','0000a53a'),(43258,'226a0350','60000578')):
        assert old[i:i+len(bytes.fromhex(before))]==bytes.fromhex(before)
        assert native[i:i+len(bytes.fromhex(after))]==bytes.fromhex(after)
    print('G4B2 prefix delta',changed)
    print('G4B2 length',len(native),'targets',*[1398+unpack_from('>i',native,at+4)[0] for at in (1782,1838)])
    q=p.copy();q[280]=native
    assert len(q)==283 and q[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    for r in walk_tokens(t):
        if not r['signature']:continue
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.49G4B1',b'alpha.50G4B2');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    a=inspect(parse(image));assert not a['issues'] and not token_role_issues(a['tokens'])
    assert len(image)==262676 and sha256(image).hexdigest()==G4B2_SHA
    print('M21_G4B2_BUILD',len(image),sha256(image).hexdigest())
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    image=build(a.vasm.resolve());assert image==build(a.vasm.resolve())
    print('M21_G4B2_BUILD_PASS',len(image),sha256(image).hexdigest())
