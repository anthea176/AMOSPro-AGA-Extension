#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact S2h Gate A identity and authenticated alpha.5 ancestry. Read-only."""
from hashlib import sha256, sha1
from pathlib import Path
from struct import pack, unpack_from
from subprocess import check_output
from audit_ap20 import inspect, parse, token, walk_tokens, token_role_issues
from compiler_relocation import unpack_ap20, repack_ap20, GETP, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements

ROOT=Path(__file__).resolve().parents[1]
PARENT_REF='570b4570ee6dd6a98cabfea4c62945f6830fceab'
SOURCE_REF='739da59e73bd561398162e12a773b95ed16fcbf2'
S2H_SHA='c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87'
S2H_BLOB='b4cb6dae279ba3fafa361484f8d4f5802eeaba4e'
S2H_ASC_SHA='719318ea100a028afdc6a2c689d61854e19a8e08dd05c9af2b49594d0c9dbcef'
S2H_ASC_BLOB='398573c75a9d4577e41d1d5998ace430640594d1'
APIS=(('aga x sprite','00'),('aga y sprite','00'),('aga i sprite','00'),
      ('aga sprite layer','00'),('aga sprite hotspot','00,0,0'))
def blob(raw):
    return sha1(f'blob {len(raw)}'.encode()+b'\0'+raw).hexdigest()
def historical(path,ref=PARENT_REF):
    return check_output(['git','show',ref+':'+path],cwd=ROOT)
def shifted(i):
    return i+10 if i>=215 else i

def verify_library(candidate,good):
    from verify_m19_s2g_playfield_delivery import verify_library as verify_pf
    assert len(candidate)==164988 and sha256(candidate).hexdigest()==S2H_SHA
    assert blob(candidate)==S2H_BLOB
    parent=historical('dist/AMOSPro_AGA.Lib')
    verify_pf(parent,good)
    ot,old,oz=unpack_ap20(parent)
    tok,parts,title=unpack_ap20(candidate)
    assert len(old)==224 and len(parts)==234
    assert len(parts[142])==len(old[142])==65062
    assert len(parts[225])==20616 and parts[225].startswith(DISPATCH_V2)
    assert parts[225][:len(DISPATCH_V2)+6368]==old[215][:len(DISPATCH_V2)+6368]
    assert title==oz.replace(b'0.15.0-alpha.5',b'0.15.0-alpha.6')
    for i,p in enumerate(old):
        if i in (142,215):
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
        entry=216+2*i
        assert parts[entry-1]==GETP
        assert parts[entry]==RBSR+pack('>HH',225,6384+4*i)+b'\x4e\x75'
        additions+=token(name,1,entry,sig)
    assert tok==bytes(expected[:-6])+additions+bytes(expected[-6:])
    assert repack_ap20(parent,tok,parts,title)==candidate
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert max(map(abs,pc16_displacements(parts).values()))==3658
    trial=list(parts);trial[225]+=bytes(16384)
    assert len(trial[225])<=MAX_UNIT_BYTES
    assert max(map(abs,pc16_displacements(trial).values()))==3658
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(tok) if r['signature']]
    assert len(rows)==112 and len({r['name'] for r in rows})==111
    assert [(r['name'],r['signature']) for r in rows[-5:]]==list(APIS)
    return True

def verify_asc(asc,bank=None):
    from verify_m19_s2e_delivery import verify_abk
    assert len(asc)==19800 and sha256(asc).hexdigest()==S2H_ASC_SHA
    assert blob(asc)==S2H_ASC_BLOB
    assert asc==historical('tests/proto/sprite_s2h_ergonomics/SPRITE_PUBLIC.asc',SOURCE_REF)
    if bank is None:
        from verify_m19_sprite_pointer_delivery import legacy_hotspot_bank
        bank=legacy_hotspot_bank()
    verify_abk(bank)
    assert bank==historical('tests/proto/sprite_s2h_ergonomics/AGSP_HOTSPOT_TEST.ABK',SOURCE_REF)
    assert b'SOURCE_TAG M19_S2H_ERGONOMICS_V1' in asc
    return True

def pre_s2h_library(candidate,good):
    from verify_m19_s2i_delivery import pre_s2i_library
    candidate=pre_s2i_library(candidate,good)
    if sha256(candidate).hexdigest()!=S2H_SHA:
        return candidate
    verify_library(candidate,good)
    return historical('dist/AMOSPro_AGA.Lib')

def pre_s2h_pair(original):
    from verify_m19_s2i_delivery import pre_s2i_pair
    candidate,good,asc,legacy_bank=pre_s2i_pair(original)
    if sha256(candidate).hexdigest()!=S2H_SHA:
        return original
    from verify_m19_s2g_playfield_delivery import verify_asc as verify_parent_asc
    verify_asc(asc)
    parent=pre_s2h_library(candidate,good)
    oldasc=historical('tests/current/SPRITE_PUBLIC.asc')
    verify_parent_asc(oldasc)
    return parent,good,oldasc,legacy_bank

if __name__=='__main__':
    from verify_m19_s2i_delivery import pre_s2i_pair
    candidate,good,asc,_=pre_s2i_pair(((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes(),(ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes(),b''))
    verify_library(candidate,good)
    verify_asc(asc)
    print('S2H EXACT ACTIVE PAIR PASS',S2H_SHA,S2H_ASC_SHA)
