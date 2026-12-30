#!/usr/bin/env python3
"""Verify approved G3C1 active TEST pair and exact G3B2 ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack,unpack_from
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g3c1_in_memory import G3C1_SHA, ROUTES, OLD_TARGETS, NEW_TARGETS
from verify_m21_g3b2_delivery import G3B2_BLOB, verify_pair as verify_g3b2

ROOT=Path(__file__).resolve().parents[1]
ASC_PATH='tests/current/M21_G3C1_CBLOCK.asc'
ASC_SHA='a3d30e3c2490e2a47b30681f239534e2c2a62baa338dac30479774acd9b18808'

def verify_campaign(root=ROOT):
    root=Path(root)
    assert sorted(p.name for p in (root/'tests/current').glob('*.asc'))==[Path(ASC_PATH).name]
    raw=(root/ASC_PATH).read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    assert not list((root/'tests/current').glob('G3B_*.IFF'))

def verify_bc_evidence(root=ROOT):
    """Authenticate the two submitted AMOS logs (not a new execution)."""
    evidence=Path(root)/'docs/evidence'
    for mode,state,size,digest in (
        ('RUNTIME',1,391,'aaa23dbb70c2d0846577447645efdf2e80bdba942ae5123c2b1ab307ba4a671e'),
        ('COMPILED',-1,392,'d3dd232b3bbb1044a06987dfd1f22959811554c69d35d627db321e1c8ad22679'),
    ):
        raw=(evidence/f'M21_G3C1_{mode}_2026-12-29.TXT').read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        assert [' '.join(l.split()) for l in raw.decode('ascii').splitlines()]==[
            'SOURCE_TAG M21_G3C1_V1','VERSION 0.15.0-alpha.45G3C1',
            f'RUN_MODE {mode} PRG_STATE {state}','CPU_ATTNFLAGS 32823',
            'RESULT 1 ERR 0 STAGE 80 PASS 4 PF 0 METHOD 3',
            'PIXELS 477 PALETTE 48 REFUSALS 86 SWAPS 6',
            'CAPTURES 39 RECAPTURES 18 DRAWS 21 RESTORES 19',
            'PADDING 192 CROSS_PF 1','LAST PIXEL 16, 100 GOT 3 WANT 3',
            'CASES 18 CLOSE_RETURNED 3','VERDICT PASS','CHIP_DELTA 0 FAST_DELTA 0',
        ]

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',G3B2_BLOB],cwd=root)
    verify_g3b2(parent,good,root,archived=True)
    assert len(image)==256596 and sha256(image).hexdigest()==G3C1_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b'',b'']
    assert p[:280]==pp[:280] and len(p[280])==38702 and len(pp[280])==36254
    assert n==pn.replace(b'alpha.44G3B2',b'alpha.45G3C1')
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
        assert sha256((root/"tests/passed/M21_G3C1_CBLOCK.asc").read_bytes()).hexdigest()==ASC_SHA
    else:
        verify_campaign(root)
    verify_bc_evidence(root)
    return parent

if __name__=='__main__':
    verify_pair((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    print('M21_G3C1_DELIVERY_PASS',G3C1_SHA,ASC_SHA)
