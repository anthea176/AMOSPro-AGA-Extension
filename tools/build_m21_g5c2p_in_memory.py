#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Rebuild alpha62 source, opt-in owner palette lifecycle. No DMA routes."""
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from
from build_m21_g5c1b_in_memory import build as parent_build
from build_m21_g5c1a_in_memory import build as group_build
from build_hwarf_dpf1_in_memory import build as owner_build
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_quad_compiler_alpha35 import compiler_source_index

PARENT_SHA="a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c"
def relocate_scroll_entries(table,old,parts):
    """Emit the three AP20 stubs against the relocated source branch table.

    The parent builder emitted the ordered BRA.W trio after scroll source.
    Authenticate its complete unique signature in the freshly assembled owner,
    not an arbitrary matching opcode or guessed delta. No native body patch.
    """
    prefix=len(DISPATCH_V2)
    names=("aga scroll start","aga scroll position","aga scroll stop")
    rows={r["name"]:r for r in walk_tokens(table)}
    indices=[rows[name]["function"] for name in names]
    assert indices==[275,277,279]
    offsets=[]
    for i in indices:
        stub=old[i]
        assert stub.startswith(RBSR) and len(stub)==8 and stub[6:]==b"\x4e\x75"
        group,off=unpack_from(">HH",stub,2)
        assert group==280
        offsets.append(off)
    assert offsets==[0x6994,0x6998,0x699c]
    origin=prefix+offsets[0]
    signature=old[280][origin:origin+12]
    assert all(signature[i:i+2]==b"\x60\x00" for i in (0,4,8))
    assert old[280].count(signature)==parts[280].count(signature)==1
    target=parts[280].index(signature)
    delta=target-origin
    assert delta>0 and delta%2==0
    assert target+12<=len(parts[280])
    for i,off,calloff in zip(indices,offsets,(12,6,6)):
        relocated=off+delta
        assert 0<=relocated<=0xffff
        pos=prefix+relocated
        dest=pos+2+unpack_from(">h",parts[280],pos+2)[0]
        prev=prefix+off+2+unpack_from(">h",old[280],prefix+off+2)[0]
        assert dest==prev+delta and 0<=dest<len(parts[280])
        assert parts[280][dest:dest+calloff+2]==old[280][prev:prev+calloff+2]
        # The first BSR.W enters the earlier common routine; source
        # assembler has already adjusted its displacement.
        assert old[280][prev+calloff:prev+calloff+2]==b"\x61\x00"
        assert dest+calloff+2+unpack_from(">h",parts[280],dest+calloff+2)[0]==prev+calloff+2+unpack_from(">h",old[280],prev+calloff+2)[0]
        parts[i]=RBSR+pack(">HH",280,relocated)+b"\x4e\x75"
    print("G5C2P_SCROLL_RELOC",delta,indices,[hex(o+delta) for o in offsets])
    return delta

def build(vasm,parent=None,*,r2=False):
    if parent is None:parent=parent_build(vasm)
    assert sha256(parent).hexdigest()==PARENT_SHA
    t,p,n=unpack_ap20(parent)
    old=p[280]; assert len(old)==55922
    expanded=unpack_ap20(owner_build(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True,g3b1=True,g3b2=True,g3c1=True,g3c2=True,g3d=True,g4a=True,g4b1=True,g4b2=True,g5a1=True,g5a2=True,g5b1=True,g5b2=True,g5b3a=True,g5b3b1=True,g5b3b2=True,g5b3c1=True,g5b3c2=True,g5b4=True,g5c1b=True,g5c2p=True))[1][-3]
    assert len(old)<len(expanded)<=MAX_UNIT_BYTES
    # Last, unchanged source include: capture façade. Position anchor
    # from alpha62 source build, length 432; branches are fixed-width.
    oldstart=55490; newstart=len(expanded)-(len(old)-oldstart)
    assert expanded[newstart:newstart+8]==old[oldstart:oldstart+8]
    a=p[203]
    assert len(a)==42086
    b=unpack_ap20(group_build(vasm,capture_delta=newstart-42))[1][203]
    assert len(a)==len(b) and a[:38326]==b[:38326]
    q=p.copy();q[203]=b;q[280]=expanded
    if r2: relocate_scroll_entries(t,p,q)
    assert len(q)==283 and q[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    for r in rows:
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.62G5C1B',b'alpha.64G5C2PR2' if r2 else b'alpha.63G5C2P');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    x=inspect(parse(image));assert not x['issues'] and not token_role_issues(x['tokens'])
    print('M21_G5C2P_BUILD',len(image),sha256(image).hexdigest(),'groups',len(b),len(expanded),'facade',newstart,flush=True)
    return image

if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser();cli.add_argument('--vasm',required=True,type=Path);cli.add_argument('--r2',action='store_true');args=cli.parse_args()
    image=build(args.vasm,r2=args.r2);assert image==build(args.vasm,r2=args.r2)
    print('M21_G5C2P_BUILD_PASS',len(image),sha256(image).hexdigest())
