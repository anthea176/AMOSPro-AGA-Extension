#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact S2i Gate A identity and authenticated alpha.6 ancestry. Read-only."""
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
PARENT_REF='22c116b0b86a9752bd5106b1c384082d9b512fd8'
SOURCE_REF='1369e1a0ccabd01b4b7be093f8d7218ce0d031ec'
S2I_SHA='118e1217a2b6880d5c22f796a8ce207b3d01899fac5ffa4e47123c447955e0e5'
S2I_BLOB='968d219b2e8ca732780d6cebaa33b2533e8b00f8'
S2I_ASC_SHA='fcd7ed338c1c53dc3e473784a2b02f123ae9b7b52b99f957ed528a4808d0c0c2'
S2I_ASC_BLOB='57c3dd562bdd18b76949fe9dde4af367c8651ef1'
APIS=(('aga del sprite','00,0'),('aga ins sprite','00,0,0,0'),
      ('aga sprite palette','00,0'))

def historical(path,ref=PARENT_REF):
    return check_output(['git','show',ref+':'+path],cwd=ROOT)

def shifted(i):
    return i+6 if i>=225 else i

def verify_library(candidate,good):
    from verify_m19_s2h_delivery import verify_library as verify_parent
    assert len(candidate)==167308 and sha256(candidate).hexdigest()==S2I_SHA
    assert blob(candidate)==S2I_BLOB
    parent=historical('dist/AMOSPro_AGA.Lib')
    verify_parent(parent,good)
    ot,old,oz=unpack_ap20(parent)
    tok,parts,title=unpack_ap20(candidate)
    assert len(old)==234 and len(parts)==240
    assert parts[142]==old[142] and len(parts[142])==65062
    assert len(old[225])==20616 and len(parts[231])==22808
    assert parts[231].startswith(old[225]) and old[225].startswith(DISPATCH_V2)
    assert title==oz.replace(b'0.15.0-alpha.6',b'0.15.0-alpha.7')
    for i,p in enumerate(old):
        if i==225:
            continue
        if p.startswith(RBSR):
            group,off=unpack_from('>HH',p,2)
            p=RBSR+pack('>HH',shifted(group),off)+p[6:]
        assert parts[shifted(i)]==p,(i,'inherited unit changed')
    expected=bytearray(ot)
    for r in walk_tokens(ot):
        for k,role in enumerate(('instruction','function')):
            pos=r['offset']+2*k
            expected[pos:pos+2]=pack('>H',shifted(r[role]))
    additions=b''
    for i,(name,sig) in enumerate(APIS):
        entry=226+2*i
        off=20582+4*i
        assert parts[entry-1]==GETP
        assert parts[entry]==RBSR+pack('>HH',231,off)+b'\x4e\x75'
        assert parts[231][len(DISPATCH_V2)+off:len(DISPATCH_V2)+off+2]==b'\x60\x00'
        additions+=token(name,1,entry,sig)
    assert tok==bytes(expected[:-6])+additions+bytes(expected[-6:])
    assert repack_ap20(parent,tok,parts,title)==candidate
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert max(map(abs,pc16_displacements(parts).values()))==3658
    trial=list(parts);trial[231]+=bytes(16384)
    assert len(trial[231])<=MAX_UNIT_BYTES
    assert max(map(abs,pc16_displacements(trial).values()))==3658
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(tok) if r['signature']]
    assert len(rows)==115 and len({r['name'] for r in rows})==114
    assert [(r['name'],r['signature']) for r in rows[-3:]]==list(APIS)
    return True

def verify_asc(asc,bank=None):
    from verify_m19_s2e_delivery import verify_abk
    assert len(asc)==12591 and sha256(asc).hexdigest()==S2I_ASC_SHA
    assert blob(asc)==S2I_ASC_BLOB
    assert asc==historical('tests/proto/sprite_s2i_agsp_edit/SPRITE_PUBLIC.asc',SOURCE_REF)
    if bank is None:
        from verify_m19_sprite_pointer_delivery import legacy_hotspot_bank
        bank=legacy_hotspot_bank()
    verify_abk(bank)
    assert bank==historical('tests/proto/sprite_s2i_agsp_edit/AGSP_HOTSPOT_TEST.ABK',SOURCE_REF)
    assert b'SOURCE_TAG M19_S2I_AGSP_EDIT_V1' in asc
    return True

def pre_s2i_library(candidate,good):
    from verify_m19_s2j_delivery import pre_s2j_library
    candidate=pre_s2j_library(candidate,good)
    if sha256(candidate).hexdigest()!=S2I_SHA:
        return candidate
    verify_library(candidate,good)
    return historical('dist/AMOSPro_AGA.Lib')

def pre_s2i_pair(original):
    from verify_m19_s2j_delivery import pre_s2j_pair
    original=pre_s2j_pair(original)
    candidate,good,asc,legacy_bank=original
    if sha256(candidate).hexdigest()!=S2I_SHA:
        return original
    from verify_m19_s2h_delivery import verify_asc as verify_parent_asc
    verify_asc(asc)
    parent=pre_s2i_library(candidate,good)
    oldasc=historical('tests/current/SPRITE_PUBLIC.asc')
    verify_parent_asc(oldasc)
    return parent,good,oldasc,legacy_bank

if __name__=='__main__':
    from verify_m19_s2j_delivery import pre_s2j_pair
    candidate,good,asc,_=pre_s2j_pair(((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),
                   (ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes(),
                   (ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes(),b''))
    verify_library(candidate,good)
    verify_asc(asc)
    print('S2I EXACT ACTIVE PAIR PASS',S2I_SHA,S2I_ASC_SHA)
