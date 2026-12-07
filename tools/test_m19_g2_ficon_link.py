#!/usr/bin/env python3
"""G2 in-memory AP20 link checks for an exact alpha.14 source-qualified base.

No output library file or AMOS emulator invocation. Complements the CPU
nucleus and wrapper Gate A regressions with full native-group relocation.
"""
from pathlib import Path
from hashlib import sha256
from struct import unpack_from
from audit_ap20 import parse, inspect, walk_tokens
from compiler_relocation import unpack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g2_ficon_multiplane_candidate import build, PARENT_SHA, ROOT

def main():
    before=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    protected=(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()
    assert sha256(before).hexdigest()==PARENT_SHA
    source_rows=list(walk_tokens(unpack_ap20(before)[0]))
    reports=[]
    for opt020 in (False, True):
        raw,info=build(before,opt020=opt020)
        again,duplicate=build(before,opt020=opt020)
        assert raw==again and info==duplicate
        tok,parts,title=unpack_ap20(raw)
        rows=list(walk_tokens(tok))
        assert [(a['name'],a['signature']) for a in source_rows]==[
            (b['name'],b['signature']) for b in rows]
        assert len(parts)==250 and len(source_rows)==len(rows)
        ficon=[row for row in rows if row['name']=='aga f icon']
        assert len(ficon)==1 and ficon[0]['function']==info['ficon_index']
        stub=parts[info['ficon_index']]
        target,off=unpack_from('>HH',stub,2)
        assert stub.startswith(RBSR) and off==0
        assert target==info['insert_index'] and parts[target].startswith(DISPATCH_V2)
        assert len(parts[target])==info['native_group_bytes']
        assert info['unchanged_entries']==248 and info['public_commands']==118
        assert max(map(abs,pc16_displacements(parts).values()))==info['max_pc16']
        assert not inspect(parse(raw))['issues']
        reports.append(info)
        try:
            build(before[:64],opt020=opt020)
        except ValueError: pass
        else: raise AssertionError('truncated parent accepted')
        mutation=bytearray(before);mutation[100]^=1
        try:
            build(bytes(mutation),opt020=opt020)
        except ValueError: pass
        else: raise AssertionError('modified parent accepted')
    assert reports[0]['candidate_sha256'] != reports[1]['candidate_sha256']
    assert (ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()==before
    assert (ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()==protected
    print('G2 FICON IN-MEMORY 0.15 AP20 LINK GATE A PASS',
          [(x['entries'],x['insert_index'],x['native_group_bytes'],x['max_pc16'])
           for x in reports])
    print('Original 118 command signatures, 249 entries preserved as 250;',
          'no active Lib written.')

if __name__=='__main__':
    main()
