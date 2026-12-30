#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-only continuation of G3C2; never installs a candidate."""
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from
import argparse
from build_m21_g3c2_in_memory import build as build_parent, G3C2_SHA as CANDIDATE_SHA
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from audit_ap20 import walk_tokens,inspect,parse,token_role_issues
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from build_quad_compiler_alpha35 import compiler_source_index

G3D_SHA='e71bd05c87c41de36219a2fa7dcb94cd478c33423d65bd6473cae9a010d5c73f'
ROUTES={'aga bob batch':(207,249,0)}
OLD_TARGETS={'aga bob batch':1352}
NEW_TARGETS={'aga bob batch':41456}

def build(vasm):
    from build_m5_generic_r2 import build as build_r2, ROOT
    r2,_=build_r2()
    assert r2==(ROOT/'dist/experimental/AMOSPro_AGA_M5_v0.5.1_GENERIC_R2.Lib').read_bytes()
    overlay=ROOT/'src/native/m19_p2d_l2b/M19_L2B_UNIT142_IFF_LOAD_BODY_MC68020.s'
    assert sha256(overlay.read_bytes()).hexdigest()=='4c5ef9ec8cb5d4923f4028b08042508900cc34f8c24e6d517f490856514174cf'
    parent=build_parent(vasm); assert sha256(parent).hexdigest()==CANDIDATE_SHA
    t,p,n=unpack_ap20(parent)
    native=unpack_ap20(build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True,g3b1=True,g3b2=True,g3c1=True,g3c2=True,g3d=True))[1][-3]
    assert len(p[280])==41456 and len(p[280])<len(native)<=MAX_UNIT_BYTES
    rows={r['name']:r for r in walk_tokens(t) if r['signature']}
    permitted=set()
    for name,(index,g,o) in ROUTES.items():
        assert rows[name]['instruction' if rows[name]['signature'].startswith('I') else 'function']==index and p[index].startswith(RBSR)
        assert unpack_from('>HH',p[index],2)==(g,o)
        key=pack('>HH',g,o)
        matches=[i for i in range(1398,1398+123*8,8) if p[280][i:i+4]==key]
        assert len(matches)==1
        at=matches[0]+4
        assert 1398+unpack_from('>i',p[280],at)[0]==OLD_TARGETS[name]
        new_at=1398+unpack_from('>i',native,at)[0]
        assert len(p[280])<=new_at<len(native)
        assert new_at==NEW_TARGETS[name]
        permitted.update(range(at,at+4))
    assert all(i in permitted for i,(a,b) in enumerate(zip(p[280],native)) if a!=b)
    q=p.copy();q[280]=native
    assert len(q)==283 and q[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    for r in rows.values():
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.46G3C2',b'alpha.47G3D');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    a=inspect(parse(image));assert not a['issues'] and not token_role_issues(a['tokens'])
    assert sha256(image).hexdigest()==G3D_SHA
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    image=build(a.vasm.resolve());assert image==build(a.vasm.resolve())
    print('M21_G3D_BUILD_PASS',len(image),sha256(image).hexdigest())
