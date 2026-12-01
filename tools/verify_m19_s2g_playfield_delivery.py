#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact S2g-P2 alpha.5 identity and reversible alpha.4 lineage, read-only."""
from hashlib import sha256
from pathlib import Path
from struct import pack
from subprocess import check_output
from audit_ap20 import inspect,parse,walk_tokens,token,token_role_issues
from compiler_relocation import unpack_ap20,repack_ap20,GETP,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from verify_m19_s2g_delivery import blob,S2G_SHA,verify_library as verify_s2g,verify_asc as verify_s2g_asc
from verify_m19_s2e_delivery import verify_abk

ROOT=Path(__file__).resolve().parents[1]
PARENT_REF='2d0360f10977cd8992070429c94efb29fefd46a1'
SOURCE_REF='adb43fa7737721e9c848974285535730f1bedba6'
S2GPF_SHA='8b80ee88ec0221097972191571fab73cc80e6f2429c707cfd6c9d69e0e2544e1'
S2GPF_BLOB='a93cf9576e5ac0a233afcf60ebc2eccefd55c98d'
S2GPF_ASC_SHA='8d2d03c08a9aa729a76cf795d513f5f58cac156fc782ff287449d6db0949f9ee'
S2GPF_ASC_BLOB='5029092184db59e9c37ea2f547f072d8c4d38d96'

def historical(path,ref=PARENT_REF):
    return check_output(['git','show',ref+':'+path],cwd=ROOT)

def verify_library(candidate,good):
    assert len(candidate)==164252 and sha256(candidate).hexdigest()==S2GPF_SHA and blob(candidate)==S2GPF_BLOB
    parent=historical('dist/AMOSPro_AGA.Lib')
    assert sha256(parent).hexdigest()==S2G_SHA
    verify_s2g(parent,good)
    ot,old,oz=unpack_ap20(parent)
    tok,parts,title=unpack_ap20(candidate)
    assert len(parts)==224 and len(old)==221 and parts[:221]==old
    assert parts[221]==GETP and parts[222]==RBSR+pack('>HH',223,0)+b'\x4e\x75'
    assert parts[223].startswith(DISPATCH_V2) and len(parts[223])==1776
    assert tok==ot[:-6]+token('aga sprite playfield',1,222,'00')+ot[-6:]
    assert title==oz.replace(b'0.15.0-alpha.4',b'0.15.0-alpha.5')
    assert repack_ap20(parent,tok,parts,title)==candidate
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    links=pc16_displacements(parts)
    assert all(links[k]==v for k,v in pc16_displacements(old).items())
    assert max(map(abs,links.values()))==3658
    trial=list(parts);trial[215]+=bytes(16384)
    assert len(trial[215])<=MAX_UNIT_BYTES
    assert max(map(abs,pc16_displacements(trial).values()))==3658
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(tok) if r['signature']]
    assert len(rows)==107 and len({r['name'] for r in rows})==106
    assert rows[-1]['name']=='aga sprite playfield' and rows[-1]['function']==222
    return True

def verify_asc(asc,bank=None):
    assert len(asc)==17282 and sha256(asc).hexdigest()==S2GPF_ASC_SHA and blob(asc)==S2GPF_ASC_BLOB
    assert asc==historical('tests/proto/sprite_s2g_playfield/NATIVE_PLAYFIELD.asc',SOURCE_REF)
    if bank is None:
        from verify_m19_sprite_pointer_delivery import legacy_hotspot_bank
        bank=legacy_hotspot_bank()
    verify_abk(bank)
    assert b'SOURCE_TAG M19_PLAYFIELD_NATIVE_V1' in asc
    assert b'_DIR$=Dir$' in asc and b'Next _ORDER' in asc
    return True

def pre_playfield_library(candidate,good):
    from verify_m19_s2h_delivery import pre_s2h_library
    candidate=pre_s2h_library(candidate,good)
    if sha256(candidate).hexdigest()!=S2GPF_SHA:return candidate
    verify_library(candidate,good)
    return historical('dist/AMOSPro_AGA.Lib')

def pre_playfield_pair(original):
    from verify_m19_s2h_delivery import pre_s2h_pair
    candidate,good,asc,legacy_bank=pre_s2h_pair(original)
    if sha256(candidate).hexdigest()!=S2GPF_SHA:return original
    verify_asc(asc)
    parent=pre_playfield_library(candidate,good)
    oldasc=historical('tests/current/SPRITE_PUBLIC.asc')
    verify_s2g_asc(oldasc)
    return parent,good,oldasc,legacy_bank

if __name__=='__main__':
    from verify_m19_s2h_delivery import pre_s2h_pair
    candidate,good,asc,_=pre_s2h_pair(((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes(),(ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes(),b''))
    verify_library(candidate,good)
    verify_asc(asc)
    print('S2GPF EXACT ACTIVE PAIR PASS',S2GPF_SHA,S2GPF_ASC_SHA)
