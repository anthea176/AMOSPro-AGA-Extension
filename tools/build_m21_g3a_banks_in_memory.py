#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G3A step 1: independent bank/file functions; no installable Lib written."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from struct import unpack_from
import argparse
from build_hwarf_scroll50_in_memory import build as build_parent
from build_m21_alpha36_public_in_memory import gate_group, DISPATCH_V2
from build_quad_compiler_alpha35 import alpha35_reference, compiler_source_index
from compiler_relocation import unpack_ap20, repack_ap20, RBSR
from audit_ap20 import walk_tokens, inspect, parse, token_role_issues
from ap20_v2_island_dispatch import pc16_displacements
from m19_g5_ficon_min_source import emit_pair
from mixed_depth_in_memory import emit

CANDIDATE_SHA='3a7e3ffd1095038440dceb24d6a0f469252d20fde7bed20e56db0e6ec167072f'
PARENT_SHA='d27ef301884dba8148b7057601abfd134adecd5a26070c6618ae69d758f33194'
ROUTES={'aga pic info':(26,146,0x15b6),'aga bank image info':(253,251,4),
        'aga f icon bank create':(117,146,0x9406),'aga f icon bank put':(119,146,0x9542),
        'aga f chip bank create':(121,146,0x990e),'aga f chip stage':(123,146,0x9a7c)}

def build(vasm):
    parent=build_parent(vasm,palette_g2=True,palette_g2b=True)
    assert sha256(parent).hexdigest()==PARENT_SHA
    t,p,n=unpack_ap20(parent)
    _,old,_=unpack_ap20(alpha35_reference())
    rows={r['name']:r for r in walk_tokens(t) if r['signature']}
    for name,(i,g,o) in ROUTES.items():
        assert rows[name]['function']==i and p[i][:2]==RBSR
        assert unpack_from('>HH',p[i],2)==(g,o)
        if 'f icon' in name or 'f chip' in name:
            b=emit_pair(name)[1]
        elif name=='aga bank image info':
            b=emit('m16_agapic_info_emit','emit_bank_image_info')[0]
        else:continue # Pic Info independent DOS parser; inherited exact group and historical CPU oracle.
        at=len(DISPATCH_V2)+o
        assert p[g][at:at+len(b)]==b,name
    q=p.copy()
    with TemporaryDirectory() as work:
        for g in (146,251):
            tmp=Path(work)
            assert gate_group(vasm,tmp,g,old[g])==p[g]
            q[g]=gate_group(vasm,tmp,g,old[g],g3a_bankonly=True)
            assert q[g][24:len(old[g])]==p[g][24:len(old[g])]
    assert [i for i,(a,b) in enumerate(zip(p,q)) if a!=b]==[146,251]
    assert len(q)==283 and q[-2:]==[b'',b''] and q[280]==p[280]
    shape=lambda parts:[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in parts]
    pc16_displacements(shape(q))
    for r in rows.values():
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.40G2B',b'alpha.41G3A1')
    assert title!=n
    image=repack_ap20(parent,t,q,title)
    assert unpack_ap20(image)==(t,q,title)
    a=inspect(parse(image));assert not a['issues'] and not token_role_issues(a['tokens'])
    assert sha256(image).hexdigest()==CANDIDATE_SHA
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    b=build(a.vasm.resolve());assert b==build(a.vasm.resolve())
    print('M21_G3A1_BUILD_PASS',len(b),sha256(b).hexdigest())
