#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G2 multi-routine AP20 in-memory candidate (no dist/ writing).

Start with exact source-qualified 0.15.0-alpha.14, not decoded code.
Apply SOURCE-EMITTED 16x16 1..8 plane F Icon, F Blit and F Icon Capture
without touching the other 115 named commands or the original routines.
New bridge islands preserve the original token spelling/signatures,
Compiler V2 GRouB relocations, GetP ownership and all old code bytes.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack,pack_into,unpack_from

from audit_ap20 import parse,inspect,walk_tokens,token_role_issues
from compiler_relocation import GETP,RBSR,unpack_ap20,repack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g2_ficon_multiplane_candidate import build as build_ficon
from m19_g2_ficon_chip_ap20_emit import (
    GETADR_MARKER as CHIP_GETADR,emit_g2_chip_multiplane_ap20)
from m19_g2_ficon_capture_emit import (
    GETADR_MARKER as CAP_GETADR,emit_g2_ficon_multiplane_capture)

RTS=bytes.fromhex('4e75')
FUNCTIONS=(
    ('aga f blit','00,0,0,0,0',emit_g2_chip_multiplane_ap20,CHIP_GETADR),
    ('aga f icon capture','00,0,0,0',
     emit_g2_ficon_multiplane_capture,CAP_GETADR),
)


def install_island(image:bytes,name:str,signature:str,code:bytes):
    tokens,old,title=unpack_ap20(image)
    rows=list(walk_tokens(tokens))
    found=[r for r in rows if r['name']==name and r['signature']]
    if len(found)!=1 or found[0]['signature']!=signature:
        raise ValueError(f'public {name}: unexpected command signature')
    index=found[0]['function']
    if not 2<=index<len(old):
        raise ValueError('invalid native index')
    prior=old[index]
    if not prior.startswith(RBSR) or prior[6:8]!=RTS:
        raise ValueError('expected a compiler-safe public Rbsr stub')
    insert=index+1
    while insert<len(old) and old[insert-1].endswith(GETP):
        insert+=1
    island=DISPATCH_V2+code
    if len(island)>MAX_UNIT_BYTES or len(island)&1:
        raise ValueError('native island overflows Compiler unit')
    newparts=list(old[:insert])+[island]+list(old[insert:])
    newtokens=bytearray(tokens)
    for row in rows:
        for at,previous in ((row['offset'],row['instruction']),
                            (row['offset']+2,row['function'])):
            if previous>=insert:
                pack_into('>H',newtokens,at,previous+1)
    for oldindex,entry in enumerate(old):
        newindex=oldindex+int(oldindex>=insert)
        if oldindex==index:
            newparts[newindex]=RBSR+pack('>HH',insert,0)+RTS+entry[8:]
        elif entry.startswith(RBSR):
            g,offset=unpack_from('>HH',entry,2)
            g+=int(g>=insert)
            newparts[newindex]=RBSR+pack('>HH',g,offset)+entry[6:]
        else:
            assert newparts[newindex]==entry
    assert len(newparts)==len(old)+1
    rebuilt=repack_ap20(image,bytes(newtokens),newparts,title)
    verify=inspect(parse(rebuilt))
    if verify['issues'] or token_role_issues(verify['tokens']):
        raise AssertionError((name,verify['issues']))
    output=list(walk_tokens(bytes(newtokens)))
    if [(r['name'],r['signature']) for r in output]!=[
            (r['name'],r['signature']) for r in rows]:
        raise AssertionError('public API changed unexpectedly')
    links=pc16_displacements(newparts)
    if newparts[insert]!=island or index not in links:
        raise AssertionError('new native AP20 island not executable')
    return rebuilt,dict(name=name,entry=index,group=insert,bytes=len(island),
                        pc16=max(map(abs,links.values())),
                        old_entries_kept=len(old)-1)


def build(parent:bytes|None=None,*,opt020=True):
    baseline,first=build_ficon(parent,opt020=opt020)
    source_rows=list(walk_tokens(unpack_ap20(baseline)[0]))
    source_api={(r['name'],r['signature']) for r in source_rows if r['signature']}
    image=baseline
    report=[dict(name='aga f icon',group=first['insert_index'],
                 entry=first['ficon_index'],bytes=first['native_group_bytes'],
                 pc16=first['max_pc16'])]
    for name,sig,emitter,marker in FUNCTIONS:
        if name=='aga f icon capture':
            native,_=emitter(opt020=opt020)
        else:
            native,_=emitter()
        if native.count(marker)!=1:
            raise ValueError('source AMOS relocation marker mismatch')
        image,detail=install_island(image,name,sig,native)
        report.append(detail)
    tokens,parts,title=unpack_ap20(image)
    if len(parts)!=252:
        raise AssertionError(f'G2 expected three added AP20 islands, got {len(parts)}')
    if {(r['name'],r['signature']) for r in walk_tokens(tokens) if r['signature']}!=source_api:
        raise AssertionError('G2 altered the public API')
    changed_title=title.replace(b'G2source',b'G2-batch')
    if changed_title==title:
        raise ValueError('missing G2 source-only title marker')
    if len(changed_title)&1:
        changed_title+=b'\0'
    image=repack_ap20(image,tokens,parts,changed_title)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    return image,dict(
        parent_sha256=first['base_sha256'],
        sha256=sha256(image).hexdigest(),
        bytes=len(image),public_names=118,signatures=119,
        entries=len(parts),islands=report,
        max_pc16=max(map(abs,pc16_displacements(parts).values())),
        installable=False,runtime_tested=False,compiler_tested=False,
    )


if __name__=='__main__':
    image,meta=build()
    assert (image,meta)==build()
    print('G2 BATCH FICON/BLIT/CAPTURE SOURCE-ONLY AP20 GATE A',meta)
