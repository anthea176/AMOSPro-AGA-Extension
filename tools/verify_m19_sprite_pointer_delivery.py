#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact read-only alpha.11/alpha.13/alpha.14 delivery and frozen alpha.10 ancestry.

Gate A source 8e2ba9ba491800d51c6af8af233e4dcf16deb782,
run 46713587344, 19 suites + delivery. Corrected alpha.13: source
bb5303f434d6d239a28b78a7e8c9d5787083e989, run 46734438873, 20/20 PASS.
Alpha.14 ViewPort chain: source e337e398fa4c5c8e21a00628468072fe7a24c66f, run 46763087944, 20/20 PASS.
No native B/C inferred.
"""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from verify_m19_sprite_channels_delivery import exact

ROOT=Path(__file__).resolve().parents[1]
PARENT_REF='8e2ba9ba491800d51c6af8af233e4dcf16deb782'
S3A2_SHA='956990070b25e18fa82e8e1ec9497743d9cacf1eb6ec3d53b7a722ea3275fd29'
S3A2_BLOB='cd48e66ae9913ab8e2456af42db367ea4b109d35'
S3A2_CORRECTED_SHA='776f8419df53e3648f0a69eee0e97ea1c2c176c8d8fffe078a220aa4e586671a'
S3A2_CORRECTED_BLOB='a3a27c31fbbacdccf8d56bae269ed9a782ae6dae'
S3A2_CORRECTED_REF='bb5303f434d6d239a28b78a7e8c9d5787083e989'
S3A2_CHAIN_SHA='e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7'
S3A2_CHAIN_BLOB='ceb5dab85ae1c69c1c8aa0ac2fe38fd0d221b3ff'
S3A2_CHAIN_REF='e337e398fa4c5c8e21a00628468072fe7a24c66f'
S3A2_ACTIVE_SHAS=(S3A2_SHA,S3A2_CORRECTED_SHA,S3A2_CHAIN_SHA)
S3A2_ASC_SHA='39945dbbd6d3cb04fca693d6736f0ac6820fbee2e2345a836fb67b4b7cdb8c36'
S3A2_ASC_BLOB='55f72702725e9aabbc2182021dfc2eb20f9c6883'
S3A2_ABK_SHA='b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0'
S3A2_ABK_BLOB='5ad12021ff9dda32dd23b1ffe15695dc1abd43b6'
LAST_GOOD_SHA='a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc'


def historical(path):
    return check_output(['git','show',PARENT_REF+':'+path],cwd=ROOT)


def verify_corrected_library(candidate,good):
    """Only the exact fully qualified alpha.13 delta is admissible."""
    exact(candidate,180580,S3A2_CORRECTED_SHA,S3A2_CORRECTED_BLOB)
    previous=check_output(['git','show',S3A2_CORRECTED_REF+':dist/AMOSPro_AGA.Lib'],cwd=ROOT)
    verify_library(previous,good)
    old_tokens,old_parts,old_title=unpack_ap20(previous)
    tokens,parts,title=unpack_ap20(candidate)
    assert tokens==old_tokens and len(parts)==len(old_parts)==249
    assert title==old_title.replace(b'alpha.11',b'alpha.13')
    assert b'$VER: AGSP 0.15.0-alpha.13  L2b non-distributed' in title
    assert (len(parts[142]),len(parts[143]),len(parts[194]),len(parts[240]),len(parts[248]))==(64042,2194,32418,63322,1766)
    scope={143,194,248}
    changed={i for i,(old,new) in enumerate(zip(old_parts,parts)) if old!=new}
    assert scope.issubset(changed)
    assert all(i in scope or old_parts[i].startswith(RBSR) for i in changed)
    assert parts[142]==old_parts[142] and parts[240]==old_parts[240]
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert max(map(abs,pc16_displacements(parts).values()))==3658
    trial=list(parts)
    for i in (143,194):
        trial[i]+=bytes(16384)
        assert len(trial[i])<=MAX_UNIT_BYTES
    assert max(map(abs,pc16_displacements(trial).values()))==3658
    rows=[(r['name'],r['signature']) for r in walk_tokens(tokens) if r['signature']]
    assert len(rows)==119 and len({r[0] for r in rows})==118
    assert repack_ap20(candidate,tokens,parts,title)==candidate
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    return True


def verify_chain_library(candidate,good):
    """Authenticate alpha.14 and its exact alpha.13 ancestry."""
    exact(candidate,180636,S3A2_CHAIN_SHA,S3A2_CHAIN_BLOB)
    previous=check_output(['git','show',S3A2_CHAIN_REF+':dist/AMOSPro_AGA.Lib'],cwd=ROOT)
    verify_corrected_library(previous,good)
    old_tokens,old_parts,old_title=unpack_ap20(previous)
    tokens,parts,title=unpack_ap20(candidate)
    assert tokens==old_tokens and len(parts)==len(old_parts)==249
    assert title==old_title.replace(b'alpha.13',b'alpha.14')
    assert b'$VER: AGSP 0.15.0-alpha.14  L2b non-distributed' in title
    assert (len(parts[142]),len(parts[143]),len(parts[194]),len(parts[240]),len(parts[248]))==(64042,2194,32474,63322,1766)
    changed={i for i,(old,new) in enumerate(zip(old_parts,parts)) if old!=new}
    assert 194 in changed
    assert all(i==194 or old_parts[i].startswith(RBSR) for i in changed)
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert max(map(abs,pc16_displacements(parts).values()))==3658
    trial=list(parts)
    for i in (143,194):
        trial[i]+=bytes(16384)
        assert len(trial[i])<=MAX_UNIT_BYTES
    assert max(map(abs,pc16_displacements(trial).values()))==3658
    rows=[(r['name'],r['signature']) for r in walk_tokens(tokens) if r['signature']]
    assert len(rows)==119 and len({r[0] for r in rows})==118
    assert repack_ap20(candidate,tokens,parts,title)==candidate
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    return True


def verify_library(candidate,good):
    if sha256(candidate).hexdigest()==S3A2_CHAIN_SHA:
        return verify_chain_library(candidate,good)
    if sha256(candidate).hexdigest()==S3A2_CORRECTED_SHA:
        return verify_corrected_library(candidate,good)
    from verify_m19_sprite_channels_delivery import verify_library as parent_verify
    exact(candidate,180456,S3A2_SHA,S3A2_BLOB)
    assert len(good)==136708 and sha256(good).hexdigest()==LAST_GOOD_SHA
    parent=historical('dist/AMOSPro_AGA.Lib')
    parent_verify(parent,good)
    old_tokens,old_parts,old_title=unpack_ap20(parent)
    tokens,parts,title=unpack_ap20(candidate)
    assert tokens==old_tokens and len(parts)==len(old_parts)==249
    assert title==old_title.replace(b'alpha.10',b'alpha.11')
    assert b'$VER: AGSP 0.15.0-alpha.11  L2b non-distributed' in title
    assert (len(parts[142]),len(parts[143]),len(parts[194]),len(parts[240]))==(64042,2142,32336,63322)
    assert all(a==b for i,(a,b) in enumerate(zip(parts,old_parts))
               if i not in (142,143,194) and not a.startswith(RBSR))
    assert parts[240]==old_parts[240]
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert max(map(abs,pc16_displacements(parts).values()))==3658
    trial=list(parts)
    for i in (143,194):
        trial[i]+=bytes(16384)
        assert len(trial[i])<=MAX_UNIT_BYTES
    assert max(map(abs,pc16_displacements(trial).values()))==3658
    rows=[(r['name'],r['signature']) for r in walk_tokens(tokens) if r['signature']]
    assert len(rows)==119 and len({r[0] for r in rows})==118
    assert repack_ap20(candidate,tokens,parts,title)==candidate
    audit=inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    return True


def verify_abk(bank):
    from m19_s1_agsp_bank import parse_abk
    from m19_s2d_visual_fixture import RGB,pixels
    from verify_m19_sprite_channels_delivery import ABK_SHA,ABK_BLOB
    exact(bank,8308,S3A2_ABK_SHA,S3A2_ABK_BLOB)
    old=historical('tests/current/AGSP_HOTSPOT_TEST.ABK')
    exact(old,6836,ABK_SHA,ABK_BLOB)
    n,f,prior=parse_abk(old)
    nn,ff,new=parse_abk(bank)
    assert (n,f)==(nn,ff)==(29,1)
    assert len(prior.images)==24 and len(new.images)==30
    assert new.images[:24]==prior.images
    assert new.generation==prior.generation+6
    for i,w in enumerate((16,32,64)):
        for phase in (0,1):
            im=new.image(25+2*i+phase)
            assert (im.width,im.height,im.depth,im.opaque_count)==(w,16,2,3)
            assert im.palette[:12]==bytes(3)+RGB[:9]
            assert bytes(im.index(x,y) for y in range(16) for x in range(w))==pixels(w,16,3,phase)
    return True


def verify_asc(asc,bank=None):
    if bank is None:
        bank=(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    exact(asc,23827,S3A2_ASC_SHA,S3A2_ASC_BLOB)
    verify_abk(bank)
    from verify_m19_sprite_channels_delivery import verify_asc as parent_verify
    parent_verify(historical('tests/current/SPRITE_PUBLIC.asc'),
                  historical('tests/current/AGSP_HOTSPOT_TEST.ABK'))
    for token in (b'SOURCE_TAG M19_S3A2_POINTER_V1',b'_VIS_OK=35 and _CHAN_OK=216',
                  b'_BYTE_OK=8288',b'_PTR_REF=9',b'_PTR_OK=3 and _PTR_MIX_OK=3',
                  b'POINTER_CONTEXT_REFUSED'):
        assert token in asc,token
    return True


def legacy_hotspot_bank():
    """Historical verifiers retain the exact 24-frame bank on alpha.11/13/14.

    The new active bank must itself authenticate before selecting its
    immutable predecessor. Other versions keep their old current-bank
    check, and explicit bank arguments always retain their own checks.
    """
    bank=(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    active=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    digest=sha256(active).hexdigest()
    if digest==S3A2_SHA:
        exact(active,180456,S3A2_SHA,S3A2_BLOB)
    elif digest==S3A2_CORRECTED_SHA:
        exact(active,180580,S3A2_CORRECTED_SHA,S3A2_CORRECTED_BLOB)
    elif digest==S3A2_CHAIN_SHA:
        exact(active,180636,S3A2_CHAIN_SHA,S3A2_CHAIN_BLOB)
    else:
        from verify_m19_sprite_exclusive_delivery import S3A3_ACTIVE_SHAS, verify_library as verify_exclusive
        if digest not in S3A3_ACTIVE_SHAS:
            return bank
        verify_exclusive(active, (ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    verify_abk(bank)
    return historical('tests/current/AGSP_HOTSPOT_TEST.ABK')


def pre_s3a2_library(candidate,good):
    from verify_m19_sprite_exclusive_delivery import S3A3_ACTIVE_SHAS, verify_library as verify_exclusive
    if sha256(candidate).hexdigest() in S3A3_ACTIVE_SHAS:
        verify_exclusive(candidate, good)
        return historical('dist/AMOSPro_AGA.Lib')
    if sha256(candidate).hexdigest() not in S3A2_ACTIVE_SHAS:
        return candidate
    verify_library(candidate,good)
    return historical('dist/AMOSPro_AGA.Lib')


def pre_s3a2_pair(original):
    candidate,good,asc,legacy_bank=original
    from verify_m19_sprite_exclusive_delivery import S3A3_ACTIVE_SHAS, verify_asc as verify_exclusive_asc
    if sha256(candidate).hexdigest() in S3A3_ACTIVE_SHAS:
        verify_exclusive_asc(asc, (ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes())
        return pre_s3a2_library(candidate,good),good,historical('tests/current/SPRITE_PUBLIC.asc'),legacy_bank
    if sha256(candidate).hexdigest() not in S3A2_ACTIVE_SHAS:
        return original
    verify_asc(asc)
    parent=pre_s3a2_library(candidate,good)
    return parent,good,historical('tests/current/SPRITE_PUBLIC.asc'),legacy_bank


if __name__=='__main__':
    candidate=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    verify_library(candidate,(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    verify_asc((ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes())
    print('S3A2 EXACT ACTIVE PAIR PASS',sha256(candidate).hexdigest(),S3A2_ASC_SHA,S3A2_ABK_SHA)
