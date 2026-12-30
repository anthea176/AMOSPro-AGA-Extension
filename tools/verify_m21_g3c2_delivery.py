#!/usr/bin/env python3
"""Verify approved G3C2 active TEST pair and exact G3C1 ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack,unpack_from
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g3c2_in_memory import G3C2_SHA, ROUTES, OLD_TARGETS, NEW_TARGETS
from verify_m21_g3c1_delivery import verify_pair as verify_g3c1

ROOT=Path(__file__).resolve().parents[1]
G3C1_BLOB='889854420a51a8c26ed95d3ad56297479b5c3724'
ASC_PATH='tests/current/M21_G3C2_CACHE.asc'
ASC_SHA='522b9610c9cd6aa752d24c2c877ed406ec8901b50900769b4b6af4221be57ded'
def verify_campaign(root=ROOT):
    root=Path(root)
    assert sorted(p.name for p in (root/'tests/current').glob('*.asc'))==[Path(ASC_PATH).name]
    raw=(root/ASC_PATH).read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    assert not list((root/'tests/current').glob('G3B_*.IFF'))

def verify_bc_evidence(root=ROOT):
    """Authenticate submitted logs, not a fresh AMOS execution."""
    evidence=Path(root)/'docs/evidence'
    for mode,state,size,digest in (
        ('RUNTIME',1,313,'788c6df3c0f9ccad1736d497e23461352e8ecc3a842d2ac688526bda0976fa4c'),
        ('COMPILED',-1,314,'9a97c25a16fbac3868dd1cbd1ce7a79e1e3675926e9c3f5fce9527fe50a62f2c'),
    ):
        raw=(evidence/f'M21_G3C2_{mode}_2026-12-30.TXT').read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        assert [' '.join(l.split()) for l in raw.decode('ascii').splitlines()]==[
            'SOURCE_TAG M21_G3C2_V1','VERSION 0.15.0-alpha.46G3C2',
            f'RUN_MODE {mode} PRG_STATE {state}','CPU_ATTNFLAGS 32823',
            'RESULT 1 ERR 0 STAGE 60 PASS 4 PF 0','PIXELS 126 REFUSALS 39 SWAPS 6',
            'CAPTURES 6 DRAWS 57 CASES 6 CLOSE_RETURNED 3',
            'LAST PIXEL 319, 254 GOT 1 WANT 1','VERDICT PASS','CHIP_DELTA 0 FAST_DELTA 0',
        ]

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',G3C1_BLOB],cwd=root)
    verify_g3c1(parent,good,root,archived=True)
    assert len(image)==259348 and sha256(image).hexdigest()==G3C2_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b'',b'']
    assert p[:280]==pp[:280] and len(p[280])==41456 and len(pp[280])==38702
    assert n==pn.replace(b'alpha.45G3C1',b'alpha.46G3C2')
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
        assert sha256((root/"tests/passed/M21_G3C2_CACHE.asc").read_bytes()).hexdigest()==ASC_SHA
    else:
        verify_campaign(root)
    verify_bc_evidence(root)
    return parent

if __name__=='__main__':
    verify_pair((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    print('M21_G3C2_DELIVERY_PASS',G3C2_SHA,ASC_SHA)
