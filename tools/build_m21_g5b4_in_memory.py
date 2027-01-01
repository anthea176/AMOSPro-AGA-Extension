#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Build G5B4 strictly from exact source alpha.59; never write dist or tests/current."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import argparse
from build_m21_g5b3c2_in_memory import build as build_parent

G5B3C2_SHA="fd0775cf134623001756c5fbd77d53d940d3c3e7d7b71323a6fb109b4f935481"
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from build_quad_compiler_alpha35 import compiler_source_index




def build(vasm):
    parent=build_parent(vasm)
    assert sha256(parent).hexdigest()==G5B3C2_SHA
    t,p,n=unpack_ap20(parent)
    old=p[280]
    native=unpack_ap20(build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True,g3b1=True,g3b2=True,g3c1=True,g3c2=True,g3d=True,g4a=True,g4b1=True,g4b2=True,g5a1=True,g5a2=True,g5b1=True,g5b2=True,g5b3a=True,g5b3b1=True,g5b3b2=True,g5b3c1=True,g5b3c2=True,g5b4=True))[1][-3]
    assert len(old)==54442 and len(old)<len(native)<=MAX_UNIT_BYTES
    patched=bytearray(old)
    routes={2238:(0xfa868e,1362),2246:(0xfa86bc,1292)}
    targets={}
    for off,(key,previous) in routes.items():
        assert old[off:off+4]==native[off:off+4]==key.to_bytes(4,"big")
        assert 1398+unpack_from(">i",old,off+4)[0]==previous
        target=1398+unpack_from(">i",native,off+4)[0]
        assert len(old)<=target<len(native)
        targets[key]=target
        patched[off+4:off+8]=native[off+4:off+8]
    assert len(set(targets.values()))==2
    assert bytes(patched)==native[:len(old)]
    q=p.copy();q[280]=native
    assert len(q)==283 and q[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    for r in rows:
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.59G5B3C2',b'alpha.60G5B4');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    a=inspect(parse(image));assert not a['issues'] and not token_role_issues(a['tokens'])
    assert len(image)>len(parent)
    print('M21_G5B4_BUILD',len(image),sha256(image).hexdigest(),'group',len(native),'delta',len(native)-len(old),'targets',targets,flush=True)
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    image=build(a.vasm.resolve());assert image==build(a.vasm.resolve())
    print('M21_G5B4_BUILD_PASS',len(image),sha256(image).hexdigest())
