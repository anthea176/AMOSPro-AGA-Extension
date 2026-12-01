#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Verify the exact full Gate A alpha.9 image and authenticate alpha.8 ancestry.

No writing, no reconstruction from disassembly, no acceptance by title alone.
The whole-image SHA and Git blob are pinned to the aggregate CI proof.
"""
from hashlib import sha256
from pathlib import Path
from struct import pack,pack_into,unpack_from
from subprocess import check_output
from audit_ap20 import inspect,parse,token,token_role_issues,walk_tokens
from compiler_relocation import GETP,RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from verify_m19_s2h_delivery import blob

ROOT=Path(__file__).resolve().parents[1]
PARENT_REF='b7be8b64cba10c2eb1741a8d5551ec5d02fda554'
SOURCE_REF='0f064ce7e433f1583a4cac6ae7ee7abebeff0496'
S2K_SHA='4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b'
S2K_BLOB='3cad03fe397d4ee3be7cdd6c386d847a03dee18c'
S2K_ASC_SHA='1ac15a0104891f0ab94ad03ff15c37a2f7204cc10a1b9091782c2ba6cd9ebb48'
S2K_ASC_BLOB='a1274c552b404fbd3e6b5fa3f881d8cd159a4afc'
APIS=(('aga sprite col','00,0,0'),('aga sprite bob col','00,0,0'))
PROTO='tests/proto/sprite_s2k_collision/SPRITE_PUBLIC.asc'


def historical(path,ref=PARENT_REF):
    return check_output(['git','show',ref+':'+path],cwd=ROOT)


def verify_library(candidate,good):
    from verify_m19_s2j_delivery import verify_library as parent_verify
    assert len(candidate)==175200 and sha256(candidate).hexdigest()==S2K_SHA
    assert blob(candidate)==S2K_BLOB
    parent=historical('dist/AMOSPro_AGA.Lib')
    parent_verify(parent,good)
    ot,old,oz=unpack_ap20(parent)
    tok,parts,title=unpack_ap20(candidate)
    assert len(old)==244 and len(parts)==248
    assert title==oz.replace(b'0.15.0-alpha.8',b'0.15.0-alpha.9')
    sg,bg=193,239
    assert len(parts[sg])==28208 and len(parts[bg])==63322
    assert parts[sg][:26234]==old[235] and parts[bg][:61008]==old[202]
    assert len(parts[142])==65062 and parts[142]==old[142]
    # Derive inherited ordering from the verified alpha.8 table.
    def island(g):
        i=g
        while i>2 and (old[i-1]==GETP or
              (old[i-1].startswith(RBSR) and unpack_from('>H',old[i-1],2)[0]==g)):
            i-=1
        assert i<g
        return list(range(i,g+1))
    a,b=island(235),island(202)
    order=[i for i in range(len(old)) if i not in a]
    i=order.index(min(b))
    order[i:i]=a
    i=order.index(235)
    order[i:i]=[-1,-2,-3,-4]
    mp={i:n for n,i in enumerate(order)}
    assert (mp[235],mp[202],mp[204],mp[206],mp[-2],mp[-4])==(193,239,158,160,190,192)
    assert mp[142]==142 and mp[153]==153 and mp[156]==156
    for i,p in enumerate(old):
        if i in (202,235):
            continue
        if p.startswith(RBSR):
            g,o=unpack_from('>HH',p,2)
            p=RBSR+pack('>HH',mp[g],o)+p[6:]
        assert parts[mp[i]]==p,(i,'inherited AP20 unit changed')
    nt=bytearray(ot)
    for row in walk_tokens(ot):
        pack_into('>HH',nt,row['offset'],mp[row['instruction']],mp[row['function']])
    additions=b''
    for (name,sig),index,offset in zip(APIS,(190,192),(26200,27916)):
        assert parts[index-1]==GETP
        assert parts[index]==RBSR+pack('>HH',sg,offset)+b'\x4e\x75'
        assert parts[sg][len(DISPATCH_V2)+offset:len(DISPATCH_V2)+offset+2]==b'\x60\x00'
        additions+=token(name,1,index,sig)
    assert tok==bytes(nt[:-6])+additions+bytes(nt[-6:])
    assert parts[sg][28200:]==RBSR+pack('>HH',bg,60974)+b'\x4e\x75'
    assert repack_ap20(parent,tok,parts,title)==candidate
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert max(map(abs,pc16_displacements(parts).values()))==3658
    trial=list(parts);trial[sg]+=bytes(16384)
    assert len(trial[sg])<=MAX_UNIT_BYTES
    assert max(map(abs,pc16_displacements(trial).values()))==3658
    assert sum(map(len,parts[sg:bg]))-28200-2==310
    assert sum(map(len,trial[sg:bg]))-28200-2==16694
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(tok) if r['signature']]
    assert len(rows)==119 and len({r['name'] for r in rows})==118
    assert [(r['name'],r['signature']) for r in rows[-2:]]==list(APIS)
    return True


def verify_asc(asc,bank=None):
    from verify_m19_s2e_delivery import verify_abk
    frozen=historical(PROTO,SOURCE_REF)
    assert len(asc)==15562 and blob(asc)==S2K_ASC_BLOB
    assert asc==frozen and sha256(asc).hexdigest()==S2K_ASC_SHA
    if bank is None:
        from verify_m19_sprite_pointer_delivery import legacy_hotspot_bank
        bank=legacy_hotspot_bank()
    verify_abk(bank)
    assert bank==historical('tests/current/AGSP_HOTSPOT_TEST.ABK')
    assert b'SOURCE_TAG M19_S2K_COLLISIONS_V1' in asc
    return True


def pre_s2k_library(candidate,good):
    from verify_m19_sprite_channels_delivery import pre_s3a1_library
    candidate=pre_s3a1_library(candidate,good)
    if sha256(candidate).hexdigest()!=S2K_SHA:
        return candidate
    verify_library(candidate,good)
    return historical('dist/AMOSPro_AGA.Lib')


def pre_s2k_pair(original):
    from verify_m19_sprite_channels_delivery import pre_s3a1_pair
    original=pre_s3a1_pair(original)
    candidate,good,asc,legacy_bank=original
    if sha256(candidate).hexdigest()!=S2K_SHA:
        return original
    from verify_m19_s2j_delivery import verify_asc as parent_verify
    verify_asc(asc)
    parent=pre_s2k_library(candidate,good)
    oldasc=historical('tests/current/SPRITE_PUBLIC.asc')
    parent_verify(oldasc)
    return parent,good,oldasc,legacy_bank


if __name__=='__main__':
    from verify_m19_sprite_channels_delivery import pre_s3a1_pair
    candidate,good,asc,_=pre_s3a1_pair(((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),
                   (ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes(),
                   (ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes(),b''))
    verify_library(candidate,good)
    verify_asc(asc)
    print('S2K EXACT ACTIVE PAIR PASS',S2K_SHA,S2K_ASC_SHA)
