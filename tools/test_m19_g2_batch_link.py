#!/usr/bin/env python3
"""G2 in-memory AP20 3-function batch and compiler relocation integrity.

Proves F Icon, F Blit and F Icon Capture are all redirected to separate
source-generated V2 native islands, without touching the 115 remaining
commands or the qualified/dist files. Source-only Gate A, no WinUAE.
"""
from pathlib import Path
from hashlib import sha256
from struct import unpack_from
from audit_ap20 import parse,inspect,walk_tokens
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g2_multiplane_batch_candidate import build
from build_m19_g2_ficon_multiplane_candidate import ROOT,PARENT_SHA

COMMANDS={'aga f icon':'00,0,0,0,0',
          'aga f blit':'00,0,0,0,0',
          'aga f icon capture':'00,0,0,0'}

def main():
    old=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    good=(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()
    assert sha256(old).hexdigest()==PARENT_SHA
    source_rows=list(walk_tokens(unpack_ap20(old)[0]))
    seen=[]
    for opt in (False,True):
        image,meta=build(old,opt020=opt)
        assert build(old,opt020=opt)==(image,meta)
        tok,parts,title=unpack_ap20(image)
        assert meta['entries']==len(parts)==252
        rows=list(walk_tokens(tok))
        assert [(r['name'],r['signature']) for r in rows]==[
            (r['name'],r['signature']) for r in source_rows]
        assert meta['public_names']==118 and meta['signatures']==119
        assert len(meta['islands'])==3
        assert {x['name'] for x in meta['islands']}==set(COMMANDS)
        for name,signature in COMMANDS.items():
            matches=[r for r in rows if r['name']==name]
            assert len(matches)==1 and matches[0]['signature']==signature
            target=matches[0]['function']
            assert parts[target].startswith(RBSR)
            group,offset=unpack_from('>HH',parts[target],2)
            assert offset==0 and parts[group].startswith(DISPATCH_V2)
            assert group not in (0,1)
        links=pc16_displacements(parts)
        assert max(map(abs,links.values()))==meta['max_pc16']
        assert not inspect(parse(image))['issues']
        assert b'G2-batch' in title
        seen.append(meta['sha256'])
    assert seen[0]!=seen[1],'the BFINS 020 source variant was not linked'
    assert (ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()==old
    assert (ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()==good
    print('G2 BATCH3 AP20 SOURCE GATE A PASS',
          '252 entries 118 commands 119 signatures',
          '3 independent native source islands')
    print('No Lib written or promoted; B/C/D pending')

if __name__=='__main__':
    main()
