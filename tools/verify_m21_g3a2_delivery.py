#!/usr/bin/env python3
"""Verify the exact author-approved G3A2 test activation and protected ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from verify_m21_g2b_delivery import G2B_BLOB, verify_pair as verify_g2b
from build_m21_g3a2_in_memory import G3A2_SHA, ROUTES

ROOT=Path(__file__).resolve().parents[1]
ASC_PATH='tests/current/M21_G3A_AGAPIC.asc'
ASC_SHA='1dd8ca7ddc20e84f0177e6b458499f98dc19329143b80ca7345ba0ad0da85536'

def verify_pair(image, good, root=ROOT):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',G2B_BLOB],cwd=root)
    verify_g2b(parent,good,root,archived=True)
    assert len(image)==251192 and sha256(image).hexdigest()==G3A2_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b'',b'']
    assert [i for i,(a,b) in enumerate(zip(p,pp)) if a!=b]==[146,251,280]
    assert [len(p[i]) for i in (146,251,280)]==[65504,3716,33300]
    assert n==pn.replace(b'alpha.40G2B',b'alpha.42G3A2')
    permitted=set()
    for _,g,o in ROUTES.values():
        key=pack('>HH',g,o)
        matches=[i for i in range(1398,1398+123*8,8) if pp[280][i:i+4]==key]
        assert len(matches)==1
        at=matches[0]+4
        assert p[280][at:at+4]!=pp[280][at:at+4]
        permitted.update(range(at,at+4))
    assert all(i in permitted for i,(a,b) in enumerate(zip(pp[280],p[280])) if a!=b)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    assert [p.name for p in (root/'tests/current').glob('*.asc')]==[Path(ASC_PATH).name]
    assert sha256((root/ASC_PATH).read_bytes()).hexdigest()==ASC_SHA
    return parent
