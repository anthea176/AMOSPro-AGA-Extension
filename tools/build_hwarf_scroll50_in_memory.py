#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact DPF2G parent plus three experimental scrolling functions.
Never writes active or LAST_GOOD. AP20 preserves old token indices, moves
public island past six new stubs, retains both final empty units.
"""
from pathlib import Path
from struct import pack,unpack_from
from hashlib import sha256
import argparse
from build_hwarf_dpf2g_in_memory import build as build_parent
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20,GETP,RBSR
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from audit_ap20 import token,walk_tokens,inspect,parse,token_role_issues
from build_quad_compiler_alpha35 import compiler_source_index

def build(vasm):
    parent=build_parent(vasm)
    image=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True)
    t,p,n=unpack_ap20(image)
    pt,pp,pn=unpack_ap20(parent)
    assert t==pt and p[:-3]==pp[:-3] and n==pn
    old=len(p)-3; group=old+6
    native=p[old]; assert len(native)<=MAX_UNIT_BYTES
    offsets=[len(native)-len(DISPATCH_V2)-12+i*4 for i in range(3)]
    assert all(native[len(DISPATCH_V2)+x:len(DISPATCH_V2)+x+2]==b'\x60\x00' for x in offsets)
    new=p[:old]
    for i,part in enumerate(new):
        if part.startswith(RBSR) and unpack_from('>H',part,2)[0]==old:
            new[i]=part[:2]+pack('>H',group)+part[4:]
    table=t[:-6]
    for (name,sig),off in zip((('aga scroll start','00,0,0'),('aga scroll position','0'),('aga scroll stop','0')),offsets):
        new.append(GETP); entry=len(new)
        new.append(RBSR+pack('>HH',group,off)+b'\x4e\x75')
        table+=token(name,1,entry,sig)
    assert len(new)==group
    new += [native,b'',b'']
    table+=bytes(6)
    assert list(walk_tokens(table))[:-3]==list(walk_tokens(t))
    assert new[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in new]
    pc16_displacements(shape)
    for row in walk_tokens(table):
        for errors in (True,False):
            for field in ('instruction','function'):
                assert compiler_source_index(row[field],len(new),errors)==row[field]
    out=repack_ap20(parent,table,new,n.replace(b'alpha.37DPF2G',b'alpha.38SCROLL50R2'))
    assert unpack_ap20(out)==(table,new,n.replace(b'alpha.37DPF2G',b'alpha.38SCROLL50R2'))
    a=inspect(parse(out))
    assert not a['issues'] and not token_role_issues(a['tokens'])
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);p.add_argument('--candidate',type=Path);a=p.parse_args()
    image=build(a.vasm.resolve());assert image==build(a.vasm.resolve())
    if a.candidate:
        assert a.candidate.name=='AMOSPro_AGA_alpha38SCROLL50R2.Lib' and not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('HWARF_SCROLL50_BUILD_PASS',len(image),sha256(image).hexdigest())
