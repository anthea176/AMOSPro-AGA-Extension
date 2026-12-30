#!/usr/bin/env python3
"""Verify approved G3D active TEST pair and exact G3C2 ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack,unpack_from
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g3d_in_memory import G3D_SHA, ROUTES, OLD_TARGETS, NEW_TARGETS
from verify_m21_g3c2_delivery import verify_pair as verify_g3c2

ROOT=Path(__file__).resolve().parents[1]
G3C2_BLOB='b42c833862e6adbd444e7f81e11cea6b2096a971'
ASC_PATH='tests/current/M21_G3D_BATCH.asc'
ASC_SHA='6706720e9e4c7275040c2d5690bbb98f2983f34fccec587ab12590fa5a0ef9bf'
def verify_campaign(root=ROOT):
    root=Path(root)
    assert sorted(p.name for p in (root/'tests/current').glob('*.asc'))==[Path(ASC_PATH).name]
    raw=(root/ASC_PATH).read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    assert not list((root/'tests/current').glob('G3B_*.IFF'))

def verify_bc_evidence(root=ROOT):
    """Authenticate author-submitted Runtime and Compiler logs, not a fresh execution."""
    evidence=Path(root)/'docs/evidence'
    for mode,state,size,digest in (
        ('RUNTIME',1,297,'cba90ad90241a7d4204de0cf148dd37f8497f28437f5b97b45edca615611b10a'),
        ('COMPILED',-1,298,'9594e7a0b0d6013b11f8bb720f9bb7d7296b0923eba2a36e171fd65a8ce81f1a'),
    ):
        raw=(evidence/f'M21_G3D_{mode}_2026-12-30.TXT').read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        assert [' '.join(l.split()) for l in raw.decode('ascii').splitlines()]==[
            'SOURCE_TAG M21_G3D_V1','VERSION 0.15.0-alpha.47G3D',
            f'RUN_MODE {mode} PRG_STATE {state}','CPU_ATTNFLAGS 32823',
            'RESULT 1 ERR 0 STAGE 60 PASS 4 PF 0','PIXELS 54 REFUSALS 36 SWAPS 6',
            'BATCHES 9 CASES 6 CLOSE_RETURNED 3',
            'LAST PIXEL 4, 200 GOT 2 WANT 2','VERDICT PASS','CHIP_DELTA 0 FAST_DELTA 0',
        ]

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',G3C2_BLOB],cwd=root)
    verify_g3c2(parent,good,root,archived=True)
    assert len(image)==260008 and sha256(image).hexdigest()==G3D_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b'',b'']
    assert p[:280]==pp[:280] and len(p[280])==42118 and len(pp[280])==41456
    assert n==pn.replace(b'alpha.46G3C2',b'alpha.47G3D')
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
        assert sha256((root/"tests/passed/M21_G3D_BATCH.asc").read_bytes()).hexdigest()==ASC_SHA
    else:
        verify_campaign(root)
    verify_bc_evidence(root)
    return parent

if __name__=='__main__':
    verify_pair((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    print('M21_G3D_DELIVERY_PASS',G3D_SHA,ASC_SHA)
