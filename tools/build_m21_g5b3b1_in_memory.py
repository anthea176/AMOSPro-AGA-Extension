#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Build G5B3b1 strictly from exact source alpha.55; never write dist or tests/current."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import argparse
from build_m21_g5b3a_in_memory import build as build_parent,G5B3A_SHA,KEYS as G5B3A_KEYS
from build_m21_g5b2_in_memory import G5B2_KEYS
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from build_quad_compiler_alpha35 import compiler_source_index

G5B3B1_SHA="ea63b6698a48799a608ce3f082a8e28f65379cc9b6b7a59bc45a21522195eb78"
KEYS={0xfabc52}
PREFIX=46386


def build(vasm):
    parent=build_parent(vasm)
    assert sha256(parent).hexdigest()==G5B3A_SHA
    t,p,n=unpack_ap20(parent)
    old=p[280]
    native=unpack_ap20(build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True,g3b1=True,g3b2=True,g3c1=True,g3c2=True,g3d=True,g4a=True,g4b1=True,g4b2=True,g5a1=True,g5a2=True,g5b1=True,g5b2=True,g5b3a=True,g5b3b1=True))[1][-3]
    assert len(old)==51894 and len(old)<len(native)<=MAX_UNIT_BYTES
    # All pre-G5B2 code remains byte-exact except the two owner sizes,
    # and route targets to re-emitted G5B2/G5B3a routines.
    patched=bytearray(old[:PREFIX]);changed=set()
    for i in range(1398,1398+123*8,8):
        assert old[i:i+4]==native[i:i+4]
        key=unpack_from('>I',old,i)[0]
        if old[i+4:i+8]!=native[i+4:i+8]:
            assert key in G5B2_KEYS|G5B3A_KEYS|KEYS
            assert PREFIX<=1398+unpack_from('>i',native,i+4)[0]<len(native)
            patched[i+4:i+8]=native[i+4:i+8];changed.add(key)
    assert KEYS<=changed
    for i in (248,982):
        assert old[i:i+6]==bytes.fromhex('203c00001004')
        assert native[i:i+6]==bytes.fromhex('203c00001044')
        patched[i:i+6]=native[i:i+6]
    # G5B2 free helper is before modified composition; location preserved.
    assert bytes(patched)==native[:PREFIX]
    q=p.copy();q[280]=native
    assert len(q)==283 and q[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    for r in rows:
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.55G5B3A',b'alpha.56G5B3B1');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    a=inspect(parse(image));assert not a['issues'] and not token_role_issues(a['tokens'])
    assert len(image)==269924 and sha256(image).hexdigest()==G5B3B1_SHA
    print('M21_G5B3B1_BUILD',len(image),sha256(image).hexdigest(),'group',len(native),'delta',len(native)-len(old),'changed',sorted(changed),flush=True)
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    image=build(a.vasm.resolve());assert image==build(a.vasm.resolve())
    print('M21_G5B3B1_BUILD_PASS',len(image),sha256(image).hexdigest())
