#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact read-only M19 S3a.3 alpha.15 verification.
Qualified source ceb10eb4df15079e39fcce9c43a0ffcaa4178cd6, Gate A 47542253861.
Authorized exact receipt 47544516058, job 145750003455. No B/C/D inferred.
"""
from pathlib import Path
from hashlib import sha256
from subprocess import check_output
from struct import unpack_from
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_relocation import unpack_ap20, repack_ap20, GETP, RBSR
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from verify_m19_sprite_channels_delivery import exact

ROOT = Path(__file__).resolve().parents[1]
QUALIFIED_REF = 'ceb10eb4df15079e39fcce9c43a0ffcaa4178cd6'
S3A3_SHA = 'c7f0bd6ebaa159a9e051cb600bbf32be981f8dba937696c233a368c265fbe6eb'
S3A3_BLOB = '97f58878f6531250d540e4e6927e86e30796a8a0'
S3A3_ALPHA16_SHA = 'c95734ae2f61c20e68450400b5d4d20eb7cd1f3f3694d6bfc703ba473c452f78'
S3A3_ALPHA16_BLOB = '4105f0aee8220a3985ab02154ff36e1f1e365529'
S3A3_ALPHA16_REF = '6546bee8997dd47f1f5b10aca56522ba0a4288a9'
S3A3_ALPHA17_SHA = '5469476eee75b7b36a6104de333beb2392b74dcf3cf1c0638ee736f1085e4d94'
S3A3_ALPHA17_BLOB = '485356fd41953b158ded197bcb79280a0a01ca87'
S3A3_ALPHA17_PARENT_REF = '8b8ef1bb0c7a5b9f9605c6f246aecd714edcec9a'
S3A3_ACTIVE_SHAS = (S3A3_SHA, S3A3_ALPHA16_SHA, S3A3_ALPHA17_SHA)
S3A3_ASC_SHA = 'acbb5930875e6a9128b309049a39005b53e148b1f50e75b5313efb11c212918f'
S3A3_FULL_ASC_SHA = '6d0ed6148ea0a656c80070f6c174c2fac2b8159a57d6daeafc803f7c520a1b37'
S3A3_ASC_BLOB = 'a38997d5ae9c03374bca2fda833983a9f7e7701e'
S3A3_FULL_ASC_BLOB = 'cd10cd285ad857bae5b9bd2bc74169213b510c4b'
S3A3_ABK_SHA = 'b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0'
S3A3_ABK_BLOB = '5ad12021ff9dda32dd23b1ffe15695dc1abd43b6'
LAST_GOOD_SHA = 'a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc'
LAST_GOOD_BLOB = '2809b4b409eea9e234df1b96bf2b08bd393d8c85'


def historical(path):
    return check_output(['git', 'show', QUALIFIED_REF + ':' + path], cwd=ROOT)


def verify_library(candidate, protected):
    version = b'alpha.15'
    if sha256(candidate).hexdigest() == S3A3_ALPHA17_SHA:
        exact(candidate, 245660, S3A3_ALPHA17_SHA, S3A3_ALPHA17_BLOB)
        previous = check_output(['git', 'show', S3A3_ALPHA17_PARENT_REF + ':dist/AMOSPro_AGA.Lib'], cwd=ROOT)
        exact(previous, 244848, S3A3_ALPHA16_SHA, S3A3_ALPHA16_BLOB)
        verify_library(previous, protected)
        pt, pp, pv = unpack_ap20(previous)
        ct, cp, cv = unpack_ap20(candidate)
        assert pt == ct and cv == pv.replace(b'alpha.16', b'alpha.17')
        assert len(pp) == len(cp) == 252
        assert [i for i,(a,b) in enumerate(zip(pp,cp)) if a!=b] == [145]
        assert len(cp[144]) == len(pp[144]) == 65528
        assert len(pp[145]) == 55782 and len(cp[145]) == 56596
        spans=[(at,at+12) for at in (7960,10864,18236,21214,28608,31582)]+[(51662,51668)]
        changed={i for i,(a,b) in enumerate(zip(pp[145],cp[145])) if a!=b}
        assert changed <= {i for a,b in spans for i in range(a,b)}
        assert all(changed.intersection(range(a,b)) for a,b in spans)
        assert MAX_UNIT_BYTES-len(cp[145]) == 8938
        version = b'alpha.17'
    elif sha256(candidate).hexdigest() == S3A3_ALPHA16_SHA:
        exact(candidate, 244848, S3A3_ALPHA16_SHA, S3A3_ALPHA16_BLOB)
        previous = check_output(['git', 'show', S3A3_ALPHA16_REF + ':dist/AMOSPro_AGA.Lib'], cwd=ROOT)
        exact(previous, 244288, S3A3_SHA, S3A3_BLOB)
        verify_library(previous, protected)
        pt, pp, pv = unpack_ap20(previous)
        ct, cp, cv = unpack_ap20(candidate)
        assert pt == ct and cv == pv.replace(b'alpha.15', b'alpha.16')
        # Production AP20 has two extra token entries relative to CPU view.
        # Exact native units in the delivered image: CORE144 / LIFE145.
        assert [i for i,(a,b) in enumerate(zip(pp,cp)) if a!=b] == [144,145]
        assert len(cp[144]) == len(pp[144]) == 65528
        assert len(cp[145]) == len(pp[145])+560 == 55782
        assert MAX_UNIT_BYTES-len(cp[145]) == 9752
        version = b'alpha.16'
    else:
        exact(candidate, 244288, S3A3_SHA, S3A3_BLOB)
    exact(protected, 136708, LAST_GOOD_SHA, LAST_GOOD_BLOB)
    from verify_m19_sprite_pointer_delivery import S3A2_CHAIN_SHA, S3A2_CHAIN_BLOB
    parent = historical('dist/AMOSPro_AGA.Lib')
    exact(parent, 180636, S3A2_CHAIN_SHA, S3A2_CHAIN_BLOB)
    old_tokens, _, old_title = unpack_ap20(parent)
    tokens, parts, title = unpack_ap20(candidate)
    assert title == old_title.replace(b'alpha.14', version)
    assert b'$VER: AGSP 0.15.0-'+version+b'  L2b non-distributed' in title
    rows = list(walk_tokens(tokens))
    base = list(walk_tokens(old_tokens))
    def signatures(rs):
        return [(r['name'], r['signature']) for r in rs]
    assert signatures(rows) == signatures(base) + [('aga sprite exclusive', '00')]
    assert len([r for r in rows if r['signature']]) == 120
    assert len({r['name'] for r in rows if r['signature']}) == 119
    assert len(parts) == 252 and all(len(p) <= MAX_UNIT_BYTES for p in parts)
    entry = next(r['function'] for r in rows if r['name'] == 'aga sprite exclusive')
    stub = parts[entry]
    assert parts[entry - 1] == GETP and stub[:2] == RBSR
    core = unpack_from('>H', stub, 2)[0]
    assert MAX_UNIT_BYTES - len(parts[core]) == 6
    pc16_displacements(parts)
    assert repack_ap20(candidate, tokens, parts, title) == candidate
    audit = inspect(parse(candidate))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    return True


def verify_asc(source, bank):
    exact(source, 19942, S3A3_ASC_SHA, S3A3_ASC_BLOB)
    exact(bank, 8308, S3A3_ABK_SHA, S3A3_ABK_BLOB)
    from verify_m19_sprite_pointer_delivery import verify_abk
    from m19_s3a3_alpha15_receipt import campaign
    from test_current_ram_log import verify
    verify_abk(bank)
    # Full failed campaign remains immutable in history; the active
    # diagnostic is a different test, not a new qualified receipt.
    full = check_output(['git', 'show', '0f4293de8bbb67027ba7e5e1364dc0a45d77cff6:tests/current/SPRITE_PUBLIC.asc'], cwd=ROOT)
    exact(full, 31418, S3A3_FULL_ASC_SHA, S3A3_FULL_ASC_BLOB)
    assert full == campaign(historical('tests/current/SPRITE_PUBLIC.asc'))
    # The qualified original receipt is immutable; only its literal escaped
    # newline between the two log Print instructions was defective.
    original = check_output(['git', 'show', 'a533997b9ca9e549b22141e6080b92cb00bb394e:tests/current/SPRITE_PUBLIC.asc'], cwd=ROOT)
    exact(original, 31419, '1aa3a2e40fb4856dc2fefacd52d7854ed9271ba5c2ba3216215e28c5c68df880', 'cc368a5c3fb1f64a6a1e17bfc7fd0a7b4507472e')
    bad = b'_EX_VIS\\nPrint #1,"CHANNEL_OK ";_CHAN_OK'
    assert original.count(bad) == 1
    assert full == original.replace(bad, b'_EX_VIS\nPrint #1,"CHANNEL_OK ";_CHAN_OK')
    assert bad not in full and bad not in source
    assert b'M19_S3A3_EXCLUSIVE_V1' in full
    verify(full.decode('ascii'))
    assert b'M19_S3A3_DIAG_V2' in source
    assert b'_DRAW_PAGE' not in source and b'Aga Text(' not in source
    assert b'CLASSIC FIRST GETTERS' in source and b'GETTER_FAIL' in source
    assert b'FIRST_FAIL OP' in source
    assert b'For _CY=1 To 100' in source
    assert source.index(b'_RC=Aga Sprite(7,_XX,200,_IM)') < source.index(b'_CLASS_FRAMES=_CLASS_FRAMES+1')
    moving = source[source.index(b'For _CY=1 To 100'):source.index(b'Next _CY')]
    assert b'Aga Sprite Off(7)' not in moving and b'_RC=Aga Swap' in moving
    assert b'CLEAN BANK_FREE RC' in source and b'POST_FAILURE 1' in source
    assert b'_UNCERTAIN=0 and _CLEAN_ERR=0 and _OPEN=0 and _SELECTED=0' in source
    verify(source.decode('ascii'))
    return True


if __name__ == '__main__':
    candidate = (ROOT / 'dist/AMOSPro_AGA.Lib').read_bytes()
    protected = (ROOT / 'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()
    assert sorted(p.name for p in (ROOT / 'tests/current').glob('*.asc')) == ['SPRITE_PUBLIC.asc']
    verify_library(candidate, protected)
    verify_asc((ROOT / 'tests/current/SPRITE_PUBLIC.asc').read_bytes(),
               (ROOT / 'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes())
    print('S3A3 EXACT ACTIVE PAIR PASS', sha256(candidate).hexdigest(), S3A3_ASC_SHA, S3A3_ABK_SHA)
