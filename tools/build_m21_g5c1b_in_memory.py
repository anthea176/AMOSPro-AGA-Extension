#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Append the DPF capture bridge to the reproducible alpha61 source."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import argparse
from build_m21_g5c1a_in_memory import build as build_parent
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from build_quad_compiler_alpha35 import compiler_source_index

PARENT_SHA="1dd83f629b5ff580071df691f68d60fe3edcbb22c8a6e08041bcf25c192b94da"
def build(vasm, parent=None):
    if parent is None: parent=build_parent(vasm)
    assert sha256(parent).hexdigest()==PARENT_SHA
    t,p,n=unpack_ap20(parent)
    old=p[280]; assert len(old)==55490
    assert sha256(old).hexdigest()=="acdf4c59e2e54f2467d520ab8fea9e671e990d1df7d7f07d7f5409862abf5ace"
    assert old[42:46].hex()=="41fa054a"
    assert old[2022:2030].hex()=="00cb0008fffffff4"
    expanded=unpack_ap20(build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True,g3b1=True,g3b2=True,g3c1=True,g3c2=True,g3d=True,g4a=True,g4b1=True,g4b2=True,g5a1=True,g5a2=True,g5b1=True,g5b2=True,g5b3a=True,g5b3b1=True,g5b3b2=True,g5b3c1=True,g5b3c2=True,g5b4=True,g5c1b=True))[1][-3]
    assert len(old)<len(expanded)<=MAX_UNIT_BYTES and expanded[:len(old)]==old
    b=unpack_ap20(build_parent(vasm,capture_delta=len(old)-42))[1][203]
    a=p[203];assert len(a)==38326 and sha256(a).hexdigest()=="0c9958393063937af8467528c469b461e31869fba55df52eb733b7d3c63db4b1"
    assert b[:20]==a[:20] and b[24:len(a)]==a[24:] and len(a)<len(b)<=MAX_UNIT_BYTES
    assert 20+unpack_from('>i',b,20)[0]==len(a)
    q=p.copy();q[203]=b;q[280]=expanded
    assert q[-2:]==[b'',b''] and len(q)==283
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    for r in rows:
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.61G5C1A',b'alpha.62G5C1B');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    x=inspect(parse(image));assert not x['issues'] and not token_role_issues(x['tokens'])
    print('M21_G5C1B_BUILD',len(image),sha256(image).hexdigest(),'groups',len(b),len(expanded),flush=True)
    return image

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--vasm',required=True,type=Path);args=cli.parse_args()
    image=build(args.vasm);assert image==build(args.vasm)
    print('M21_G5C1B_BUILD_PASS',len(image),sha256(image).hexdigest())
