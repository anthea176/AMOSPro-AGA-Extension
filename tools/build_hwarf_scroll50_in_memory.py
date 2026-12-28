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

def build(vasm, *, palette_g2=False, palette_g2b=False):
    assert not palette_g2b or palette_g2
    parent=build_parent(vasm)
    image=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True)
    t,p,n=unpack_ap20(image)
    pt,pp,pn=unpack_ap20(parent)
    assert t==pt and p[:-3]==pp[:-3] and n==pn
    old=len(p)-3; group=old+6
    native=p[old]; assert len(native)<=MAX_UNIT_BYTES
    # Keep scroll entries at the original offsets. G2 only adds code after
    # all R2 entries and changes six routes; parent regeneration remains exact.
    offsets=[len(native)-len(DISPATCH_V2)-12+i*4 for i in range(3)]
    assert all(native[len(DISPATCH_V2)+x:len(DISPATCH_V2)+x+2]==b'\x60\x00' for x in offsets)
    if palette_g2:
        assert sha256(build(vasm)).hexdigest()=="7997d863911f71294eed797669f59d94b9bf54008233539ed0147bf286d3b49e"
        g2=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True)
        gt,gp,gn=unpack_ap20(g2)
        assert gt==t and gp[:-3]==p[:-3] and gn==n and gp[-2:]==[b'',b'']
        native=gp[old]
        assert len(native)>len(p[old]) and len(native)<=MAX_UNIT_BYTES
        # The six route values are the only changed bytes inside the old island.
        # Keys are found from the old stubs, not hardcoded offsets.
        keys={unpack_from('>I',p[r['function']],2)[0] for r in walk_tokens(t)
              if r['name'] in ('aga palette bank apply','aga fade to bank',
                 'aga fade to black','aga fade to white','aga bank palette apply',
                 'aga bank palette fade')}
        assert len(keys)==6
        permitted=set()
        for key in keys:
            needle=pack('>I',key)
            # Table starts immediately after the generated wrapper/refusals.
            # Require an exact unique key in the verified old route table.
            matches=[i for i in range(1398,1398+123*8,8) if p[old][i:i+4]==needle]
            assert len(matches)==1
            at=matches[0]+4
            assert p[old][at:at+4]!=native[at:at+4]
            permitted.update(range(at,at+4))
        assert all(i in permitted for i,(before,after) in enumerate(zip(p[old],native)) if before!=after)
        assert all(native[len(DISPATCH_V2)+x:len(DISPATCH_V2)+x+2]==b'\x60\x00' for x in offsets)
    if palette_g2b:
        # The G2A native body was rebuilt above; its prefix must remain
        # byte-identical except seven newly routed entries, with G2A unchanged.
        g2b=build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True)
        gt,gp,gn=unpack_ap20(g2b)
        assert gt==t and gp[:-3]==p[:-3] and gp[-2:]==[b'',b''] and gn==n
        prior=native
        native=gp[old]
        assert len(prior)==28460 and len(native)>len(prior) and len(native)<=MAX_UNIT_BYTES
        names=('aga bank palette init','aga palette bank init','aga bank palette capture',
               'aga palette bank capture','aga palette cycle','aga palette load','aga palette save')
        keys={unpack_from('>I',p[r['function']],2)[0] for r in walk_tokens(t) if r['name'] in names}
        assert len(keys)==7
        permitted=set()
        for key in keys:
            matches=[i for i in range(1398,1398+123*8,8) if prior[i:i+4]==pack('>I',key)]
            assert len(matches)==1
            at=matches[0]+4
            assert prior[at:at+4]!=native[at:at+4]
            permitted.update(range(at,at+4))
        assert all(i in permitted for i,(before,after) in enumerate(zip(prior,native)) if before!=after)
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
    title=n.replace(b'alpha.37DPF2G',b'alpha.40G2B' if palette_g2b else b'alpha.39G2A' if palette_g2 else b'alpha.38SCROLL50R2')
    out=repack_ap20(parent,table,new,title)
    assert unpack_ap20(out)==(table,new,title)
    a=inspect(parse(out))
    assert not a['issues'] and not token_role_issues(a['tokens'])
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);p.add_argument('--candidate',type=Path);p.add_argument('--palette-g2',action='store_true');p.add_argument('--palette-g2b',action='store_true');a=p.parse_args()
    image=build(a.vasm.resolve(),palette_g2=a.palette_g2 or a.palette_g2b,palette_g2b=a.palette_g2b);assert image==build(a.vasm.resolve(),palette_g2=a.palette_g2 or a.palette_g2b,palette_g2b=a.palette_g2b)
    if a.candidate:
        assert a.candidate.name==('AMOSPro_AGA_alpha40G2B.Lib' if a.palette_g2b else 'AMOSPro_AGA_alpha39G2A.Lib' if a.palette_g2 else 'AMOSPro_AGA_alpha38SCROLL50R2.Lib') and not a.candidate.exists()
        a.candidate.write_bytes(image)
    print('M21_G2B_BUILD_PASS' if a.palette_g2b else 'M21_G2A_BUILD_PASS' if a.palette_g2 else 'HWARF_SCROLL50_BUILD_PASS',len(image),sha256(image).hexdigest())
