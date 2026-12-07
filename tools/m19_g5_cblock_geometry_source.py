#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P3 AGACBLK geometry: authenticated source-to-source, RAM-only link.

Three public wrappers each embed a private copy core.  The 4096 geometry
ceiling is changed to the existing signed screen ceiling of 32767 only.
Bank payload (1 MiB), exact method alignment, Chip checks and ABI stay fixed.
"""
from __future__ import annotations

from hashlib import sha1, sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from build_m19_g5_agapic_geometry_link import build as build_p2

ROOT = Path(__file__).resolve().parents[1]
PARENT_SHA = 'd17fd3ef5ec4b6a28ff6c4119b528436f7b69285b3d923cf21162edffe01851d'
PARENT_BYTES = 194956
PINS = {
    'm18_cblock_bank_emit': '7f0c510303b176045c12cbbb335a24d88ae37b2b',
    'm18_cblock_copy_emit': '9029ce57b272efcf69eae1838dbc817a11e7cc1c',
}
CMP_OLD = bytes.fromhex('0c8000001000')  # CMPI.L #4096,D0
CMP_NEW = bytes.fromhex('0c8000007fff')  # CMPI.L #32767,D0
PUBLIC = (
    ('aga c block capture', 'emit_capture'),
    ('aga c block draw', 'emit_draw'),
    ('aga c block restore', 'emit_restore'),
)

def load_source(name):
    raw = (ROOT / 'tools' / (name + '.py')).read_bytes()
    blob = b'blob ' + str(len(raw)).encode() + b'\0' + raw
    assert sha1(blob).hexdigest() == PINS[name], ('source pin changed', name)
    return raw.decode('utf-8')

def module_source(name, source):
    ns = {'__name__': '_g5p3_' + name, '__file__': str(ROOT / 'tools' / (name + '.py'))}
    exec(compile(source, ns['__file__'], 'exec'), ns)
    return ns

def pairs():
    copy_source = load_source('m18_cblock_copy_emit')
    bank_source = load_source('m18_cblock_bank_emit')
    assert copy_source.count("c.imm('cmp',4096,D(0))") == 1
    assert bank_source.count('c.imm("cmp",4096,D(0))') == 2

    copy_old = module_source('m18_cblock_copy_emit', copy_source)
    copy_new = module_source('m18_cblock_copy_emit',
        copy_source.replace("c.imm('cmp',4096,D(0))", "c.imm('cmp',32767,D(0))"))
    bank_old = module_source('m18_cblock_bank_emit', bank_source)
    bank_new = module_source('m18_cblock_bank_emit',
        bank_source.replace('c.imm("cmp",4096,D(0))', 'c.imm("cmp",32767,D(0))'))
    bank_new['emit_cblock_copy_core'] = copy_new['emit_cblock_copy_core']
    assert copy_old['emit_cblock_copy_core']()[0].count(CMP_OLD) == 2
    assert copy_new['emit_cblock_copy_core']()[0] == copy_old['emit_cblock_copy_core']()[0].replace(CMP_OLD,CMP_NEW)
    result = []
    for public, name in PUBLIC:
        old, labels = bank_old[name]()
        new, new_labels = bank_new[name]()
        assert labels == new_labels and len(old) == len(new)
        assert old.count(CMP_OLD) == 6 and new == old.replace(CMP_OLD, CMP_NEW), public
        assert old[labels['copy_core']:].startswith(copy_old['emit_cblock_copy_core']()[0])
        assert new[labels['copy_core']:].startswith(copy_new['emit_cblock_copy_core']()[0])
        result.append((public, old, new, labels))
    return result

def link(parent, report):
    assert len(parent) == PARENT_BYTES and sha256(parent).hexdigest() == PARENT_SHA
    assert report['sha256'] == PARENT_SHA
    tokens, groups, title = unpack_ap20(parent)
    assert len(groups) == 257
    rows = {r['name']: r for r in walk_tokens(tokens) if r['signature']}
    changed = [bytearray(g) for g in groups]
    receipts = []
    occupied = set()
    for public, old, new, labels in pairs():
        entry = rows[public]['function']
        assert rows[public]['instruction'] == 1
        stub = groups[entry]
        assert stub[:2] == RBSR and stub[6:8] == bytes.fromhex('4e75')
        group, offset = unpack_from('>HH', stub, 2)
        assert group == 145
        start = offset + len(DISPATCH_V2)
        end = start + len(old)
        assert groups[group][start:end] == old, (public, 'old source != parent')
        assert len(new) == len(old)
        for i, (a, b) in enumerate(zip(old, new)):
            if a != b:
                address = start + i
                assert (group, address) not in occupied
                occupied.add((group, address))
                changed[group][address] = b
        assert bytes(changed[group][start:end]) == new
        receipts.append(dict(public=public, entry=entry, group=group, start=start,
                             bytes=len(old), cmp_count=6,
                             core_offset=labels['copy_core'],
                             old_sha256=sha256(old).hexdigest(),
                             new_sha256=sha256(new).hexdigest()))
    updated = [bytes(g) for g in changed]
    assert [i for i, (a, b) in enumerate(zip(groups, updated)) if a != b] == [145]
    assert len(occupied) == 36
    assert [len(g) for g in updated] == [len(g) for g in groups]
    image = repack_ap20(parent, tokens, updated, title)
    assert len(image) == len(parent)
    assert unpack_ap20(image) == (tokens, updated, title)
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert len([r for r in walk_tokens(tokens) if r['signature']]) == 119
    out = dict(report)
    out.update(sha256=sha256(image).hexdigest(), bytes=len(image),
               previous_g5p2_sha256=PARENT_SHA,
               cblock_geometry=dict(sources=PINS, routes=receipts,
                                    comparisons=18, changed_bytes=36,
                                    max_screen_axis=32767,
                                    max_bank_payload=1048576,
                                    method_alignment_unchanged=True),
               qualification='G5-P3 source AP20 link; RAM only; B/C/D NOT RUN')
    return image, out

def build(vasm, reference_alpha14=None, *, return_image=False):
    parent, report = build_p2(vasm, reference_alpha14, return_image=True)
    image, result = link(parent, report)
    return (image, result) if return_image else result

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', required=True, type=Path)
    parser.add_argument('--reference-alpha14', required=True, type=Path)
    a = parser.parse_args()
    print('G5_P3_CBLOCK_SOURCE_LINK_PASS', build(a.vasm, a.reference_alpha14), flush=True)
