#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact read-only alpha.10 delivery identity and frozen alpha.9 ancestry.

Gate A source: 77923dce0fc6f30b1fcc70a4afad53d1a70b5672; run 46525044058, 19 suites + delivery.
The exact qualified payload is accepted, not a title or a rebuilt approximation.
"""
from hashlib import sha1, sha256
from pathlib import Path
from subprocess import check_output
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_relocation import unpack_ap20, repack_ap20
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements

ROOT = Path(__file__).resolve().parents[1]
PARENT_REF = '77923dce0fc6f30b1fcc70a4afad53d1a70b5672'
S3A1_SHA = '53307d958554be08d8cb399291d02aeade542d45873bf028234701b9a9253ecf'
S3A1_BLOB = '33bc89a2b8a6a44cf2e8f0ab323fd57e730cc324'
S3A1_ASC_SHA = '1192f2d873b772579f94c4d9226d4f4583f894565f0b38288b0a8673f21945f1'
S3A1_ASC_BLOB = '418585af17cc5d6e7c0715d70850ab12d4ad9347'
ABK_SHA = 'df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a'
ABK_BLOB = 'fcc7f978aa73ae755d8028905f8e4a84c001214e'
LAST_GOOD_SHA = 'a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc'


def exact(data, size, digest, blob):
    assert len(data) == size and sha256(data).hexdigest() == digest
    assert sha1(f'blob {len(data)}'.encode() + b'\0' + data).hexdigest() == blob


def historical(path):
    return check_output(['git', 'show', PARENT_REF + ':' + path], cwd=ROOT)


def verify_library(candidate, good):
    from verify_m19_s2k_delivery import verify_library as parent_verify
    exact(candidate, 178228, S3A1_SHA, S3A1_BLOB)
    assert len(good) == 136708 and sha256(good).hexdigest() == LAST_GOOD_SHA
    parent = historical('dist/AMOSPro_AGA.Lib')
    parent_verify(parent, good)
    old_tokens, old_parts, _ = unpack_ap20(parent)
    tokens, parts, title = unpack_ap20(candidate)
    assert b'$VER: AGSP 0.15.0-alpha.10  L2b non-distributed' in title
    assert len(parts) == 249 and len(old_parts) == 248
    assert (len(parts[142]), len(parts[143]), len(parts[194]), len(parts[240])) == (64042, 2142, 30108, 63322)
    assert all(len(p) <= MAX_UNIT_BYTES for p in parts)
    assert max(map(abs, pc16_displacements(parts).values())) == 3658
    trial = list(parts)
    for i in (143, 194):
        trial[i] += bytes(16384)
        assert len(trial[i]) <= MAX_UNIT_BYTES
    assert max(map(abs, pc16_displacements(trial).values())) == 3658
    rows = [(r['name'], r['signature']) for r in walk_tokens(tokens) if r['signature']]
    prior = [(r['name'], r['signature']) for r in walk_tokens(old_tokens) if r['signature']]
    assert rows == prior and len(rows) == 119 and len({r[0] for r in rows}) == 118
    assert repack_ap20(candidate, tokens, parts, title) == candidate
    audit = inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    return True


def verify_asc(asc, bank=None):
    if bank is None:
        from verify_m19_sprite_pointer_delivery import legacy_hotspot_bank
        bank=legacy_hotspot_bank()
    exact(asc, 20326, S3A1_ASC_SHA, S3A1_ASC_BLOB)
    exact(bank, 6836, ABK_SHA, ABK_BLOB)
    assert bank == historical('tests/current/AGSP_HOTSPOT_TEST.ABK')
    assert b'SOURCE_TAG M19_S3A1_CHANNELS_V1' in asc
    assert b'_VIS_OK=32 and _CHAN_OK=216' in asc
    return True


def pre_s3a1_library(candidate, good):
    from verify_m19_sprite_pointer_delivery import pre_s3a2_library
    candidate=pre_s3a2_library(candidate,good)
    if sha256(candidate).hexdigest() != S3A1_SHA:
        return candidate
    verify_library(candidate, good)
    return historical('dist/AMOSPro_AGA.Lib')


def pre_s3a1_pair(original):
    from verify_m19_sprite_pointer_delivery import pre_s3a2_pair
    original=pre_s3a2_pair(original)
    candidate, good, asc, legacy_bank = original
    if sha256(candidate).hexdigest() != S3A1_SHA:
        return original
    verify_asc(asc)
    parent = pre_s3a1_library(candidate, good)
    oldasc = historical('tests/current/SPRITE_PUBLIC.asc')
    from verify_m19_s2k_delivery import verify_asc as verify_parent_asc
    verify_parent_asc(oldasc)
    return parent, good, oldasc, legacy_bank


if __name__ == '__main__':
    from verify_m19_sprite_pointer_delivery import pre_s3a2_pair
    candidate,good,asc,_=pre_s3a2_pair(((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),
        (ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes(),
        (ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes(),b''))
    verify_library(candidate,good)
    verify_asc(asc)
    print('S3A1 EXACT ACTIVE PAIR PASS', S3A1_SHA, S3A1_ASC_SHA)
