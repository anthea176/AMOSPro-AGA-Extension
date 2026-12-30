#!/usr/bin/env python3
"""Verify approved G4A active TEST pair and exact G3D ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack,unpack_from
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g4a_in_memory import G4A_SHA, ROUTES, OLD_TARGETS, NEW_TARGETS
from verify_m21_g3d_delivery import verify_pair as verify_g3d

ROOT=Path(__file__).resolve().parents[1]
G3D_BLOB='05bf233aea06947b177ad9c6827fa2ed609412e7'
ASC_PATH='tests/current/M21_G4A_TEXT.asc'
ASC_SHA='88cefce636ba83a3780c1f969e0de3c721fb5490af94c48ba129a63e7797ea25'
def verify_campaign(root=ROOT):
    root=Path(root)
    assert sorted(p.name for p in (root/'tests/current').glob('*.asc'))==[Path(ASC_PATH).name]
    raw=(root/ASC_PATH).read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    assert not list((root/'tests/current').glob('G3B_*.IFF'))

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',G3D_BLOB],cwd=root)
    verify_g3d(parent,good,root,archived=True)
    assert len(image)==260868 and sha256(image).hexdigest()==G4A_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b'',b'']
    assert p[:280]==pp[:280] and len(p[280])==42976 and len(pp[280])==42118
    assert n==pn.replace(b'alpha.47G3D',b'alpha.48G4A')
    permitted=set()
    for name,(_,g,o) in ROUTES.items():
        key=pack('>HH',g,o)
        hits=[i for i in range(1398,1398+123*8,8) if pp[280][i:i+4]==key]
        assert len(hits)==1; at=hits[0]+4
        assert 1398+unpack_from('>i',pp[280],at)[0]==OLD_TARGETS[name]
        assert 1398+unpack_from('>i',p[280],at)[0]==NEW_TARGETS[name]
        permitted.update(range(at,at+4))
    assert all(i in permitted for i,(a,b) in enumerate(zip(pp[280],p[280])) if a!=b)
    a=inspect(parse(image)); assert not a['issues'] and not token_role_issues(a['tokens'])
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    if archived:
        assert sha256((root/"tests/passed/M21_G4A_TEXT.asc").read_bytes()).hexdigest()==ASC_SHA
    else:
        verify_campaign(root)
    return parent

if __name__=='__main__':
    verify_pair((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    print('M21_G4A_DELIVERY_PASS',G4A_SHA,ASC_SHA)
