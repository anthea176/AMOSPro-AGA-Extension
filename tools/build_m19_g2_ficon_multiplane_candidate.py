#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G2 in-memory AP20 candidate: install the source-backed F Icon 1..8-plane unit.

The parent is the exact reproducible alpha.14 S3a.2 binary (SHA-pinned);
the ONLY new executable bytes come from the G2 MC68020 source emitter.
No disassembly, no file output, no mutation of dist/ or LAST_GOOD.
Every existing AP20 group index and token index is rebased when an island
is inserted near the F Icon public stub. This is a Gate-A candidate only.
Optionally pass an alpha.14 image rebuilt from the authoritative builder.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from

from audit_ap20 import inspect, parse, walk_tokens, token_role_issues
from compiler_relocation import GETP, RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from m19_g2_ficon_multiplane_ap20_emit import (
    GETADR_MARKER, emit_g2_ficon_multiplane_ap20,
)

ROOT = Path(__file__).resolve().parents[1]
PARENT_SHA = 'e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7'
PARENT_BYTES = 180636
FICON = 'aga f icon'
FICON_SIGNATURE = '00,0,0,0,0'
RTS = bytes.fromhex('4e75')


def build(parent: bytes | None = None, *, opt020: bool = True):
    """Return candidate bytes and audit metrics; NEVER write a .Lib file."""
    if parent is None:
        parent = (ROOT / 'dist/AMOSPro_AGA.Lib').read_bytes()
    if sha256(parent).hexdigest() != PARENT_SHA or len(parent) != PARENT_BYTES:
        raise ValueError('parent is not the authoritatively qualified alpha.14')
    tok, old, title = unpack_ap20(parent)
    oldaudit = inspect(parse(parent))
    if oldaudit['issues'] or token_role_issues(oldaudit['tokens']):
        raise ValueError('invalid canonical parent AP20')
    rows = list(walk_tokens(tok))
    target = [r for r in rows if r['name'] == FICON and r['signature']]
    if len(target) != 1 or target[0]['signature'] != FICON_SIGNATURE:
        raise ValueError('F Icon token must be unique and unchanged')
    index = target[0]['function']
    if not 2 <= index < len(old):
        raise ValueError('invalid F Icon AP20 function index')
    prior = old[index]
    if not prior.startswith(RBSR) or prior[6:8] != RTS:
        raise ValueError('F Icon is not a verified Rbsr wrapper')
    # A GetP suffix belongs to the NEXT public entry; never separate those.
    insert = index + 1
    while insert < len(old) and old[insert - 1].endswith(GETP):
        insert += 1
    native, labels = emit_g2_ficon_multiplane_ap20(opt020=opt020)
    if native.count(GETADR_MARKER) != 1:
        raise ValueError('unexpected AMOS Bank GetAdr native relocation')
    island = DISPATCH_V2 + native
    if len(island) > MAX_UNIT_BYTES:
        raise ValueError('new native AP20 island exceeds Compiler unit size')

    newparts = list(old[:insert]) + [island] + list(old[insert:])
    newtok = bytearray(tok)
    for row in rows:
        for offset, old_index in ((row['offset'], row['instruction']),
                                  (row['offset'] + 2, row['function'])):
            if old_index >= insert:
                pack_into('>H', newtok, offset, old_index + 1)
    # Rebase group references, preserving original instruction bodies,
    # offset within every old group, RTS and optional trailing GetP.
    for i, original in enumerate(old):
        ni = i + int(i >= insert)
        if i == index:
            suffix = original[8:]
            newparts[ni] = RBSR + pack('>HH', insert, 0) + RTS + suffix
        elif original.startswith(RBSR):
            group, inner = unpack_from('>HH', original, 2)
            if group >= insert:
                group += 1
            newparts[ni] = RBSR + pack('>HH', group, inner) + original[6:]
        else:
            assert newparts[ni] == original
    assert len(newparts) == len(old) + 1
    assert all(len(p) <= MAX_UNIT_BYTES for p in newparts)
    if newparts[insert] != island or newparts[index][:4] != RBSR + pack('>H', insert):
        raise AssertionError('G2 island routing mismatch')
    source_title = title.replace(b'alpha.14', b'alpha.14-G2source')
    if source_title == title:
        raise ValueError('unable to mark source-only candidate')
    if len(source_title) & 1:
        source_title += b'\0'
    candidate = repack_ap20(parent, bytes(newtok), newparts, source_title)
    if unpack_ap20(candidate) != (bytes(newtok), newparts, source_title):
        raise AssertionError('AP20 roundtrip mismatch')
    audit = inspect(parse(candidate))
    if audit['issues'] or token_role_issues(audit['tokens']):
        raise AssertionError(('candidate public API invalid', audit['issues']))
    output_rows = list(walk_tokens(bytes(newtok)))
    assert [(r['name'],r['signature']) for r in rows] == [
        (r['name'],r['signature']) for r in output_rows]
    assert [r['function'] for r in output_rows if r['name']==FICON] == [index]
    links = pc16_displacements(newparts)
    if index not in links:
        raise AssertionError('missing G2 F Icon public compiler link')
    unchanged = 0
    for i, original in enumerate(old):
        if i == index:
            continue
        ni = i + int(i >= insert)
        if original.startswith(RBSR):
            assert newparts[ni][:2] == RBSR and newparts[ni][4:] == original[4:]
        else:
            assert newparts[ni] == original
        unchanged += 1
    return candidate, {
        'base_sha256': PARENT_SHA, 'candidate_sha256': sha256(candidate).hexdigest(),
        'bytes': len(candidate), 'entries': len(newparts), 'insert_index': insert,
        'ficon_index': index, 'unchanged_entries': unchanged,
        'native_bytes': len(native), 'native_group_bytes': len(island),
        'max_pc16': max(map(abs, links.values())),
        'native_core_offset': labels['core'], 'public_commands':len({
            r['name'] for r in rows if r['signature']}),
        'external_tests': 'NOT RUN; source-only in-memory candidate',
    }


if __name__ == '__main__':
    candidate, info = build()
    rebuilt, info2 = build()
    assert candidate == rebuilt and info == info2, 'nondeterministic G2 source'
    print('G2 FICON CANDIDATE GATE A LINK', info)
