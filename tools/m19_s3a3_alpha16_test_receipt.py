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
