#!/usr/bin/env python3
"""Verify the explicitly authorized exact scrolling R2 and untouched LAST_GOOD."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack,unpack_from
from compiler_relocation import unpack_ap20,GETP,RBSR
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from verify_hwarf_dpf2g_delivery import DPF2G_SHA,DPF2G_BLOB,verify_pair as verify_parent

ROOT=Path(__file__).resolve().parents[1]
SCROLL50R2_SHA='7997d863911f71294eed797669f59d94b9bf54008233539ed0147bf286d3b49e'
SCROLL50R2_BLOB='9ae691b594ec3a5ef6dc6f3f6a8934d54e3d7f86'
LOG_SHA='f0ecee25759cef9f788b19341f623129e8c5cbff2de7153342a754db0022b5d6'

def verify_pair(image,good,root=ROOT):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',DPF2G_BLOB],cwd=root)
    assert sha256(parent).hexdigest()==DPF2G_SHA
    verify_parent(parent,good,root)
    assert len(image)==244920 and sha256(image).hexdigest()==SCROLL50R2_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    old=len(pp)-3; group=old+6
    assert len(p)==283 and p[-2:]==[b'',b'']
    for i,part in enumerate(pp[:old]):
        if part.startswith(RBSR) and unpack_from('>H',part,2)[0]==old:
            part=part[:2]+pack('>H',group)+part[4:]
        assert p[i]==part
    assert list(walk_tokens(t))[:-3]==list(walk_tokens(pt))
    added=list(walk_tokens(t))[-3:]
    assert [(r['name'],r['signature']) for r in added]==[('aga scroll start','00,0,0'),('aga scroll position','0'),('aga scroll stop','0')]
    assert n==pn.replace(b'alpha.37DPF2G',b'alpha.38SCROLL50R2')
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len({r['name'] for r in rows})==126 and len(rows)==127
    log=(root/'docs/evidence/HWARF_V9R2_COMPILED_2026-12-28.TXT').read_bytes()
    assert sha256(log).hexdigest()==LOG_SHA
    assert b'CUBE  561 SCROLL  1215 TICKS  1216' in log and b'ERR  0 STAGE  70' in log and b'FINISHED' in log
    return parent
