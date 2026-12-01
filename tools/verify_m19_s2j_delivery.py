#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact S2j alpha.8 delivery, authenticated alpha.7 ancestry; read-only."""
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from subprocess import check_output
from audit_ap20 import inspect, parse, token, walk_tokens, token_role_issues
from compiler_relocation import unpack_ap20, repack_ap20, GETP, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from verify_m19_s2h_delivery import blob

ROOT=Path(__file__).resolve().parents[1]
PARENT_REF='35d83a626d3c3400312ea64a88ccbea5b6ee90e4'
SOURCE_REF='862935e43a7a6bae0bde19acf9f764aa043dc298'
S2J_SHA='6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760'
S2J_BLOB='8f13225decc9db06d4788453b5f6c9799549a12a'
S2J_ASC_SHA='fee3d370473258caebeab10101cec650904664971f0acd0530f565d92a8a1d8a'
S2J_ASC_BLOB='d7cbbb6e76bb02f3da92ae676b659740e87febf9'
APIS=(('aga sprite flip','00,0'),('aga limit sprite','00,0,0,0,0'))


def historical(path,ref=PARENT_REF):
    return check_output(['git','show',ref+':'+path],cwd=ROOT)


def shifted(i):
    return i+4 if i>=231 else i


def verify_library(candidate,good):
    from verify_m19_s2i_delivery import verify_library as verify_parent
    from build_m19_s2r_in_memory import START, END, PATCHES, RECLAIM_PATCHES
    assert len(candidate)==170824 and sha256(candidate).hexdigest()==S2J_SHA
    assert blob(candidate)==S2J_BLOB
    parent=historical('dist/AMOSPro_AGA.Lib')
    verify_parent(parent,good)
    ot,old,oz=unpack_ap20(parent)
    tok,parts,title=unpack_ap20(candidate)
    assert len(old)==240 and len(parts)==244
    assert len(parts[142])==len(old[142])==65062
    norm=bytearray(parts[142])
    norm[START:END]=old[142][START:END]
    for off,span in PATCHES+RECLAIM_PATCHES:
        norm[off:off+len(span)]=old[142][off:off+len(span)]
    assert bytes(norm)==old[142]
    assert len(parts[235])==26234 and len(old[231])==22808
    prefix=len(DISPATCH_V2)+6368
    assert parts[235][:prefix]==old[231][:prefix]
    assert title==oz.replace(b'0.15.0-alpha.7',b'0.15.0-alpha.8')
    for i,p in enumerate(old):
        if i in (142,231):
            continue
        if p.startswith(RBSR):
            group,off=unpack_from('>HH',p,2)
            if group==231 and off in (20582,20586,20590):
                off+=24000-20582
            p=RBSR+pack('>HH',shifted(group),off)+p[6:]
        assert parts[shifted(i)]==p,(i,'inherited unit changed')
    expected=bytearray(ot)
    for r in walk_tokens(ot):
        for k,role in enumerate(('instruction','function')):
            pos=r['offset']+2*k
            expected[pos:pos+2]=pack('>H',shifted(r[role]))
    additions=b''
    for i,(name,sig) in enumerate(APIS):
        entry=232+2*i
        off=26192+4*i
        assert parts[entry-1]==GETP
        assert parts[entry]==RBSR+pack('>HH',235,off)+b'\x4e\x75'
        assert parts[235][len(DISPATCH_V2)+off:len(DISPATCH_V2)+off+2]==b'\x60\x00'
        additions+=token(name,1,entry,sig)
    assert tok==bytes(expected[:-6])+additions+bytes(expected[-6:])
    assert repack_ap20(parent,tok,parts,title)==candidate
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert max(map(abs,pc16_displacements(parts).values()))==3658
    trial=list(parts);trial[235]+=bytes(16384)
    assert len(trial[235])<=MAX_UNIT_BYTES
    assert max(map(abs,pc16_displacements(trial).values()))==3658
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(tok) if r['signature']]
    assert len(rows)==117 and len({r['name'] for r in rows})==116
    assert [(r['name'],r['signature']) for r in rows[-2:]]==list(APIS)
    return True


def verify_asc(asc,bank=None):
    from verify_m19_s2e_delivery import verify_abk
    assert len(asc)==12562 and sha256(asc).hexdigest()==S2J_ASC_SHA
    assert blob(asc)==S2J_ASC_BLOB
    assert asc==historical('tests/proto/sprite_s2j_geometry/SPRITE_PUBLIC.asc',SOURCE_REF)
    if bank is None:
        from verify_m19_sprite_pointer_delivery import legacy_hotspot_bank
        bank=legacy_hotspot_bank()
    verify_abk(bank)
    assert bank==historical('tests/proto/sprite_s2j_geometry/AGSP_HOTSPOT_TEST.ABK',SOURCE_REF)
    assert b'SOURCE_TAG M19_S2J_GEOMETRY_V1' in asc
    return True


def pre_s2j_library(candidate,good):
    from verify_m19_s2k_delivery import pre_s2k_library
    candidate=pre_s2k_library(candidate,good)
    if sha256(candidate).hexdigest()!=S2J_SHA:
        return candidate
    verify_library(candidate,good)
    return historical('dist/AMOSPro_AGA.Lib')


def pre_s2j_pair(original):
    from verify_m19_s2k_delivery import pre_s2k_pair
    original=pre_s2k_pair(original)
    candidate,good,asc,legacy_bank=original
    if sha256(candidate).hexdigest()!=S2J_SHA:
        return original
    from verify_m19_s2i_delivery import verify_asc as verify_parent_asc
    verify_asc(asc)
    parent=pre_s2j_library(candidate,good)
    oldasc=historical('tests/current/SPRITE_PUBLIC.asc')
    verify_parent_asc(oldasc)
    return parent,good,oldasc,legacy_bank


if __name__=='__main__':
    from verify_m19_s2k_delivery import pre_s2k_pair
    candidate,good,asc,_=pre_s2k_pair(((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),
                   (ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes(),
                   (ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes(),b''))
    verify_library(candidate,good)
    verify_asc(asc)
    print('S2J EXACT ACTIVE PAIR PASS',S2J_SHA,S2J_ASC_SHA)
