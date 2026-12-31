#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Build G5A2 from the exact G5A1 source; never install binaries."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import argparse
from build_m21_g5a1_in_memory import build as build_parent,G5A1_SHA
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from build_quad_compiler_alpha35 import compiler_source_index

G5A2_SHA='e4212bd7b673cbce3e34914c4857275c820eb208f4514cafb6d3a5f7e6610100'

def build(vasm):
    parent=build_parent(vasm)
    assert sha256(parent).hexdigest()==G5A1_SHA
    t,p,n=unpack_ap20(parent)
    old=p[280]
    native=unpack_ap20(build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True,g3b1=True,g3b2=True,g3c1=True,g3c2=True,g3d=True,g4a=True,g4b1=True,g4b2=True,g5a1=True,g5a2=True))[1][-3]
    assert len(old)==44824 and len(old)<len(native)<=MAX_UNIT_BYTES
    at,= [i for i in range(1398,1398+123*8,8) if old[i:i+4]==bytes.fromhex('00faefe2')]
    assert 1398+unpack_from('>i',old,at+4)[0]==1372
    assert 1398+unpack_from('>i',native,at+4)[0]==len(old)
    assert old[:at+4]==native[:at+4] and old[at+8:]==native[at+8:len(old)]
    q=p.copy();q[280]=native
    assert len(q)==283 and q[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    for r in rows:
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.51G5A1',b'alpha.52G5A2');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    a=inspect(parse(image));assert not a['issues'] and not token_role_issues(a['tokens'])
    assert len(image)==262848 and len(native)==44954 and at==2302 and sha256(image).hexdigest()==G5A2_SHA
    print('M21_G5A2_BUILD',len(image),sha256(image).hexdigest(),'route',at,'group',len(native),flush=True)
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    image=build(a.vasm.resolve());assert image==build(a.vasm.resolve())
    print('M21_G5A2_BUILD_PASS',len(image),sha256(image).hexdigest())
