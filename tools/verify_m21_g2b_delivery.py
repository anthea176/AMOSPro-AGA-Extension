#!/usr/bin/env python3
"""Verify the exact author-approved G2B test activation, not a promotion."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack, unpack_from
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from verify_hwarf_scroll50_delivery import SCROLL50R2_BLOB, SCROLL50R2_SHA, verify_pair as verify_r2

ROOT=Path(__file__).resolve().parents[1]
G2B_SHA='d27ef301884dba8148b7057601abfd134adecd5a26070c6618ae69d758f33194'
G2B_BLOB='3dc5a4e7da49be94952f774c37f6def732ca2e51'
ASC_SHA='bc302cd57a65d109576b11d12e93adb6d70dfce47153e4ca4d04794b4890a7de'
ASC_PATH='tests/current/M21_G2_PALETTE.asc'
MIXED_SHA='78b4250cf1f7e2667d35dbc518905b317c3197bd9b1131270dba69e591945d6a'

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',SCROLL50R2_BLOB],cwd=root)
    assert sha256(parent).hexdigest()==SCROLL50R2_SHA
    verify_r2(parent,good,root)
    assert len(image)==248384 and sha256(image).hexdigest()==G2B_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b'',b'']
    assert p[:280]==pp[:280] and len(p[280])==30554 and len(pp[280])==27074
    assert n==pn.replace(b'alpha.38SCROLL50R2',b'alpha.40G2B')
    names={'aga palette bank apply','aga fade to bank','aga fade to black',
           'aga fade to white','aga bank palette apply','aga bank palette fade',
           'aga bank palette init','aga palette bank init','aga bank palette capture',
           'aga palette bank capture','aga palette cycle','aga palette load','aga palette save'}
    keys={unpack_from('>I',p[r['function']],2)[0] for r in walk_tokens(t) if r['name'] in names}
    assert len(keys)==13
    permitted=set()
    for key in keys:
        indices=[i for i in range(1398,1398+123*8,8) if pp[280][i:i+4]==pack('>I',key)]
        assert len(indices)==1
        i=indices[0]+4
        assert p[280][i:i+4]!=pp[280][i:i+4]
        permitted.update(range(i,i+4))
    assert all(i in permitted for i,(a,b) in enumerate(zip(pp[280],p[280])) if a!=b)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    assert sha256(good).hexdigest()=='393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9'
    assert sha256((root/'tests/passed/MIXED_DEPTH_ALPHA34.asc').read_bytes()).hexdigest()==MIXED_SHA
    if not archived:
        assert [p.name for p in (root/'tests/current').glob('*.asc')]==[Path(ASC_PATH).name]
    path='tests/passed/M21_G2_PALETTE.asc' if archived else ASC_PATH
    assert sha256((root/path).read_bytes()).hexdigest()==ASC_SHA
    return parent
