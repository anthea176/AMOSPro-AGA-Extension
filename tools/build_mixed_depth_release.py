#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Reproduce the exact alpha.34 test library in RAM; never write dist."""
from hashlib import sha256
from pathlib import Path
import argparse
from build_primitives_in_memory import active, build_p2, ALPHA30_SHA
from mixed_depth_bob_in_memory import build as mixed
from compiler_relocation import unpack_ap20, repack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements

ROOT=Path(__file__).resolve().parents[1]
SOURCE_SHA='c61b05f3dbc47987aea7fdd6b1c13dfb673a78e095aed9607447e848154fffcf'
ALPHA34_SHA='9b0f23e649cc1d49fe6945137142440d2419dabe41e6e407691ae83996b74007'
ASC_SHA='93c91ee5622ced52c0d1d26c812bd98bd69412ff542400a8a17095adcc5de910'
ASC_NAME='MIXED_DEPTH_ALPHA34.asc'

def name_candidate(source):
    assert sha256(source).hexdigest()==SOURCE_SHA
    tokens,parts,title=unpack_ap20(source)
    assert title.count(b'alpha.30')==2
    new_title=title.replace(b'alpha.30',b'alpha.34')
    result=repack_ap20(source,tokens,parts,new_title)
    assert len(result)==216304 and unpack_ap20(result)==(tokens,parts,new_title)
    assert repack_ap20(result,tokens,parts,title)==source
    audit=inspect(parse(result))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert len(parts)==270
    rows=[r for r in walk_tokens(tokens) if r['signature']]
    assert len(rows)==122 and len({r['name'] for r in rows})==121
    assert max(map(abs,pc16_displacements(parts).values()))==11704
    return result

def build(vasm):
    parent=active()
    alpha30,_=build_p2(parent,vasm)
    assert sha256(alpha30).hexdigest()==ALPHA30_SHA
    candidate,receipt=mixed(alpha30)
    assert receipt['sha256']==SOURCE_SHA
    named=name_candidate(candidate)
    assert sha256(named).hexdigest()==ALPHA34_SHA
    assert active()==parent
    return named

def verify_pair(image,good,root=ROOT):
    assert sha256(good).hexdigest()=='393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9'
    assert len(image)==216304 and sha256(image).hexdigest()==ALPHA34_SHA
    tokens,parts,title=unpack_ap20(image)
    assert title.count(b'alpha.34')==2
    assert sha256(repack_ap20(image,tokens,parts,title.replace(b'alpha.34',b'alpha.30'))).hexdigest()==SOURCE_SHA
    paths=list((root/'tests/current').glob('*.asc'))
    assert [p.name for p in paths]==[ASC_NAME]
    assert sha256(paths[0].read_bytes()).hexdigest()==ASC_SHA

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    args=parser.parse_args()
    image=build(args.vasm)
    assert build(args.vasm)==image
    verify_pair(image,active())
    assert image==(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    print('ALPHA34 EXACT SOURCE LINK PASS',len(image),ALPHA34_SHA,ASC_SHA)

if __name__=='__main__':main()
