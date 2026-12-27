#!/usr/bin/env python3
"""Verify the explicitly activated exact DPF2G against frozen R3 and alpha28."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens

ROOT=Path(__file__).resolve().parents[1]
DPF2G_SHA='619c841a0cd2151819ea3615577ff6c92141052082a39319ed4de59c6f937c48'
DPF2G_BLOB='42d49def4d9871e25ed74294b82bc24ee956a4ca'
R3_BLOB='62cd6e2492a9ea22cc6e2c7480ae53e5149827e1'

def r3_reference(root=ROOT):
    from build_m21_alpha36_public_in_memory import ALPHA36_R3_SHA
    raw=(root/'dist/AMOSPro_AGA.Lib').read_bytes()
    if sha256(raw).hexdigest()!=ALPHA36_R3_SHA:
        raw=check_output(['git','cat-file','blob',R3_BLOB],cwd=root)
    assert len(raw)==231008 and sha256(raw).hexdigest()==ALPHA36_R3_SHA
    return raw

def verify_pair(image,good,root=ROOT):
    from build_m21_alpha36_public_in_memory import verify_r3_pair
    parent=r3_reference(root)
    verify_r3_pair(parent,good,root)
    assert len(image)==242952 and sha256(image).hexdigest()==DPF2G_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==277 and p[-2:]==[b'',b'']
    assert [i for i,(a,b) in enumerate(zip(p,pp)) if a!=b]==[250,274]
    assert n==pn.replace(b'alpha.36R3',b'alpha.37DPF2G')
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert sum(bool(row["signature"]) for row in walk_tokens(t))==124
    return parent
