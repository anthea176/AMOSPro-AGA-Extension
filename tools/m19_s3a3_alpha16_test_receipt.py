#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Export a CI-qualified test package ONLY after all gate suites return.

The installed alpha.15 pair and protected inputs remain untouched.
The alpha.16 title distinguishes the test binary from the failed parent.
No promotion, release, or Runtime/Compiler/DMA claim.
"""
from pathlib import Path
from hashlib import sha256
import os,json
from subprocess import check_call, check_output
import sys
from compiler_relocation import unpack_ap20,repack_ap20
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect,parse,walk_tokens,token_role_issues
from m19_s2k_gate_identity import identity

ACTIVE={
    'dist/AMOSPro_AGA.Lib':'c7f0bd6ebaa159a9e051cb600bbf32be981f8dba937696c233a368c265fbe6eb',
    'dist/AMOSPro_AGA_LAST_GOOD.Lib':'a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc',
    'tests/current/SPRITE_PUBLIC.asc':'acbb5930875e6a9128b309049a39005b53e148b1f50e75b5313efb11c212918f',
    'tests/current/AGSP_HOTSPOT_TEST.ABK':'b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0',
}


def export_test_candidate(candidate):
    output=os.environ.get('M19_TEST_OUTPUT')
    if not output:
        return
    root=Path(os.environ['GITHUB_WORKSPACE']).resolve()
    dest=Path(output).resolve()
    assert root not in dest.parents and dest!=root and not dest.exists()
    before={p:identity((root/p).read_bytes()) for p in ACTIVE}
    assert all(before[p]['sha256']==s for p,s in ACTIVE.items() if p!='dist/AMOSPro_AGA.Lib')
    assert before['dist/AMOSPro_AGA.Lib']['sha256'] in (ACTIVE['dist/AMOSPro_AGA.Lib'], 'c95734ae2f61c20e68450400b5d4d20eb7cd1f3f3694d6bfc703ba473c452f78')
    image,meta,view,info=candidate
    assert sha256(image).hexdigest()==meta['sha256']
    assert meta['raster_retry'] and meta['first_low_rollback'] and not meta['installable']
    tok,parts,title=unpack_ap20(image)
    parent=check_output(['git','show','6546bee8997dd47f1f5b10aca56522ba0a4288a9:dist/AMOSPro_AGA.Lib'],cwd=root)
    assert sha256(parent).hexdigest()==ACTIVE['dist/AMOSPro_AGA.Lib']
    oldtok,oldparts,oldtitle=unpack_ap20(parent)
    assert tok==oldtok and len(parts)==len(oldparts)==252
    assert b'alpha.15' in oldtitle and title==oldtitle.replace(b'alpha.15',b'I3pubtst')
    newtitle=oldtitle.replace(b'alpha.15',b'alpha.16')
    lib=repack_ap20(image,tok,parts,newtitle)
    assert unpack_ap20(lib)==(tok,parts,newtitle)
    assert repack_ap20(lib,tok,parts,title)==image
    assert sha256(lib).hexdigest()=='c95734ae2f61c20e68450400b5d4d20eb7cd1f3f3694d6bfc703ba473c452f78'
    audit=inspect(parse(lib))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=list(walk_tokens(tok))
    assert len({r['name'] for r in rows if r['signature']})==119
    assert len([r for r in rows if r['signature']])==120
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    pc16_displacements(parts)
    asc=(root/'tests/current/SPRITE_PUBLIC.asc').read_bytes()
    abk=(root/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    assert b'M19_S3A3_DIAG_V2' in asc
    check_call([sys.executable,'-B',str(root/'tools/amos_preflight.py'),
                '--strict-target',str(root/'tests/current/SPRITE_PUBLIC.asc')])
    assert {p:identity((root/p).read_bytes()) for p in ACTIVE}==before
    dest.mkdir(parents=True)
    (dest/'AMOSPro_AGA.Lib').write_bytes(lib)
    (dest/'SPRITE_PUBLIC.asc').write_bytes(asc)
    (dest/'AGSP_HOTSPOT_TEST.ABK').write_bytes(abk)
    receipt=dict(stage='alpha.16-test-only',source_ref=os.environ['GITHUB_SHA'],
        candidate=identity(lib),source_image=identity(image),asc=identity(asc),abk=identity(abk),
        parent=identity(parent),protected=before,
        commands=119,signatures=120,entries=252,first_low_rollback=True,raster_retry=True,
        lifecycle_free=meta['lifecycle_free'],unit142_free=meta['unit142_free'],
        gate_a=True,active=before['dist/AMOSPro_AGA.Lib']==identity(lib),promoted=False,runtime_tested=False,
        compiler_tested=False,physical_tested=False)
    (dest/'RECEIPT.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n',encoding='ascii')
    (dest/'README.txt').write_text(
        '0.15.0-alpha.16 TEST ONLY. Gate A qualified; no LAST_GOOD promotion.\n'
        'Install the Lib and Merge ASCII the included diagnostic in a fresh AMOS session.\n'
        'Use the unchanged ABK. Runtime first, same WinUAE environment.\n'
        'Return RAM:M19_S3A3_DIAG_RUNTIME.TXT and visual observation of sprites.\n'
        'No Compiler until Runtime and visual checks pass. No LAST_GOOD replacement.\n'
        'Three publication attempts maximum; no change to beam thresholds.\n',
        encoding='ascii')
    print('M19_ALPHA16_TEST_RECEIPT '+json.dumps(receipt,sort_keys=True),flush=True)


# Exact combined source identity from the targeted Gate A on 5b8527e.
# The receipt below is only emitted after the entire linked regression.
COMBINED_SHA='8108f47ff2c25a711ee54a211307af8ad2a75d68de018a1e95207ac198a40458'
ALPHA16_SHA='c95734ae2f61c20e68450400b5d4d20eb7cd1f3f3694d6bfc703ba473c452f78'
ALPHA17_SHA='5469476eee75b7b36a6104de333beb2392b74dcf3cf1c0638ee736f1085e4d94'
ALPHA17_BLOB='485356fd41953b158ded197bcb79280a0a01ca87'
ALPHA17_QUALIFIED='8b8ef1bb0c7a5b9f9605c6f246aecd714edcec9a'
SCAN_HOOKS=(7960,10864,18236,21214,28608,31582)
RETIRED_HOOK=51662


def preview_combined_candidate(candidate):
    """In-memory receipt only; no library, ASC, archive or delivery."""
    image,meta,view,info=candidate
    assert sha256(image).hexdigest()==meta['sha256']==COMBINED_SHA
    assert meta['hidden_retired_tail'] and meta['palette_scan_fast']
    assert meta['first_low_rollback'] and meta['raster_retry']
    assert not meta['installable'] and not info['installable']
    # The CI source root is deliberately historical. Read the actual
    # checkout, never the substituted input used to reconstruct alpha.14.
    workspace=os.environ.get('GITHUB_WORKSPACE')
    if not workspace:
        print('M19_COMBINED_RECEIPT_NO_ACTIVE_WORKSPACE',flush=True)
        return
    root=Path(workspace).resolve()
    expected=dict(ACTIVE)
    expected['dist/AMOSPro_AGA.Lib']=ALPHA16_SHA
    before={p:identity((root/p).read_bytes()) for p in expected}
    assert all(before[p]['sha256']==s for p,s in expected.items() if p!='dist/AMOSPro_AGA.Lib')
    assert before['dist/AMOSPro_AGA.Lib']['sha256'] in (ALPHA16_SHA,ALPHA17_SHA)
    assert sorted(p.name for p in (root/'tests/current').glob('*.asc'))==['SPRITE_PUBLIC.asc']
    current=(root/'dist/AMOSPro_AGA.Lib').read_bytes()
    parent=check_output(['git','show',ALPHA17_QUALIFIED+':dist/AMOSPro_AGA.Lib'],cwd=root)
    assert sha256(parent).hexdigest()==ALPHA16_SHA
    oldtok,oldparts,oldtitle=unpack_ap20(parent)
    tok,parts,title=unpack_ap20(image)
    assert len(parts)==len(oldparts)==252 and tok==oldtok
    assert b'alpha.16' in oldtitle
    assert title==oldtitle.replace(b'alpha.16',b'I3pubtst')
    assert [i for i,(a,b) in enumerate(zip(oldparts,parts)) if a!=b]==[145]
    assert len(parts[144])==len(oldparts[144])==65528
    assert len(oldparts[145])==55782 and len(parts[145])==56596
    assert meta['lifecycle_free']==MAX_UNIT_BYTES-len(parts[145])==8938
    spans=[(at,at+12) for at in SCAN_HOOKS]+[(RETIRED_HOOK,RETIRED_HOOK+6)]
    allowed=set(i for a,b in spans for i in range(a,b))
    changed={i for i,(a,b) in enumerate(zip(oldparts[145],parts[145])) if a!=b}
    assert changed<=allowed and all(changed.intersection(range(a,b)) for a,b in spans)
    assert len(parts[145])-len(oldparts[145])==814
    # Exact title-only repack; this routine never writes a file.
    prospective=oldtitle.replace(b'alpha.16',b'alpha.17')
    lib=repack_ap20(image,tok,parts,prospective)
    assert unpack_ap20(lib)==(tok,parts,prospective)
    assert repack_ap20(lib,tok,parts,title)==image
    assert identity(lib)==dict(bytes=245660,sha256=ALPHA17_SHA,git_blob=ALPHA17_BLOB)
    if sha256(current).hexdigest()==ALPHA17_SHA:
        assert current==lib
    audit=inspect(parse(lib))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=list(walk_tokens(tok))
    assert len({r['name'] for r in rows if r['signature']})==119
    assert len([r for r in rows if r['signature']])==120
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    pc16_displacements(parts)
    check_call([sys.executable,'-B',str(root/'tools/amos_preflight.py'),
                '--strict-target',str(root/'tests/current/SPRITE_PUBLIC.asc')])
    assert {p:identity((root/p).read_bytes()) for p in expected}==before
    receipt=dict(stage='alpha.17-preview-in-memory',
        source_ref=os.environ['GITHUB_SHA'],candidate=identity(lib),
        source_image=identity(image),parent=identity(parent),protected=before,
        commands=119,signatures=120,entries=252,changed_groups=[145],
        scan_hooks=list(SCAN_HOOKS),retired_hook=RETIRED_HOOK,
        lifecycle_free=meta['lifecycle_free'],unit142_free=meta['unit142_free'],
        gate_a=True,active=current==lib,installable=False,promoted=False,
        runtime_tested=False,compiler_tested=False,physical_tested=False)
    print('M19_COMBINED_IN_MEMORY_RECEIPT '+json.dumps(receipt,sort_keys=True),flush=True)


    return lib,receipt


def reconstruct_authorized_alpha17():
    """Reconstruct exact Gate A bytes for the single authorized delivery.

    This is not a new Gate A: run 47583245897 is the completed qualification.
    Read-only runner, no artifact distribution, no git push, no alternate Lib.
    """
    import argparse
    from base64 import b64encode
    import m19_s3a3_dispatch_source as dispatch
    from m19_s3a3_first_low_fix_source import link_first_low_rollback
    from m19_s3a3_raster_retry_source import link_raster_retry,link_palette_scan
    assert os.environ.get('M19_AUTHORIZED_EXPORT')=='true'
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('vasm','historical-alpha10','exact-alpha14','source-root','cache'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    root=Path(os.environ['GITHUB_WORKSPACE']).resolve()
    assert sha256((root/'dist/AMOSPro_AGA.Lib').read_bytes()).hexdigest()==ALPHA16_SHA
    assert check_output(['git','rev-parse','HEAD^'],cwd=root).decode().strip()=='61538afa619da4d1138ed66d6492843dddc2fa9c'
    base=dispatch.build(a.vasm,a.historical_alpha10,a.exact_alpha14,a.source_root,a.cache)
    rollback=link_first_low_rollback(a.vasm,a.source_root,base)
    retry=link_raster_retry(a.vasm,a.source_root,rollback)
    hidden=dispatch.link_hidden_retired_tail(a.vasm,a.source_root,retry)
    candidate=link_palette_scan(a.vasm,a.source_root,rollback,hidden)
    lib,receipt=preview_combined_candidate(candidate)
    assert not receipt['active'] and not receipt['promoted']
    # Transport only for the authorized canonical Git blob. The receiver
    # verifies SHA256 independently before uploading/activating it.
    encoded=b64encode(lib).decode('ascii')
    chunks=[encoded[i:i+2048] for i in range(0,len(encoded),2048)]
    print('M19_ALPHA17_EXPORT_ID '+json.dumps(dict(receipt=receipt,
          qualified_ref=ALPHA17_QUALIFIED,qualified_run=47583245897,
          chunks=len(chunks),encoded_bytes=len(encoded)),sort_keys=True),flush=True)
    for i,chunk in enumerate(chunks):
        print('M19_ALPHA17_EXPORT_CHUNK %04d %s'%(i,chunk),flush=True)
    print('M19_ALPHA17_EXPORT_END '+ALPHA17_SHA,flush=True)


if __name__=='__main__':
    reconstruct_authorized_alpha17()
