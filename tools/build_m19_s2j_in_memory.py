#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-only alpha.8. Preserve the exact alpha.7 active pair and ancestry."""
import argparse
import json
from hashlib import sha1, sha256
from pathlib import Path
from struct import pack, unpack_from
from audit_ap20 import inspect, parse, token, token_role_issues, walk_tokens
from compiler_relocation import GETP, RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_s2d_in_memory import build_s2d
from build_m19_s2i_in_memory import protected, build_s2i
from verify_m19_s2i_delivery import S2I_SHA, verify_library
from build_m19_s2r_in_memory import START, END, PATCHES, RECLAIM_PATCHES
from m19_s2j_public_source import RECORD_BYTES, REGISTRY_BYTES, REGISTRY_VERSION

APIS = (('aga sprite flip', '00,0'), ('aga limit sprite', '00,0,0,0,0'))
OLD_GROUP = 231
SHIFT = 2 * len(APIS)
GROUP = OLD_GROUP + SHIFT


def shifted(i):
    return i + SHIFT if i >= OLD_GROUP else i


def build_s2j(vasm):
    before = protected()
    from verify_m19_s2j_delivery import pre_s2j_library
    parent = pre_s2j_library(before[0], before[1])
    assert sha256(parent).hexdigest() == S2I_SHA
    verify_library(parent, before[1])
    tok, old, title = unpack_ap20(parent)
    assert len(old) == 240 and len(old[OLD_GROUP]) == 22808
    mid, info = build_s2d(vasm, hotspots=True, clipping=True, priority=True,
                         ergonomics=True, bank_edit=True, geometry=True)
    _, native, _ = unpack_ap20(mid)
    assert len(native) == 219 and info['root'] == 63334
    assert info['sprite_at'] == 6368 and info['record_bytes'] == RECORD_BYTES
    at = info['sprite_at']
    assert native[213][:len(DISPATCH_V2)+at] == old[OLD_GROUP][:len(DISPATCH_V2)+at]
    # Root and all legacy addresses outside the established close slice
    # remain identical. Four dispatch spans point into that slice.
    norm = bytearray(native[142])
    assert len(norm) == len(old[142])
    norm[START:END] = old[142][START:END]
    for off, span in PATCHES + RECLAIM_PATCHES:
        norm[off:off+len(span)] = old[142][off:off+len(span)]
    assert bytes(norm) == old[142]
    parts = list(old)
    parts[142] = native[142]
    parts[OLD_GROUP] = native[213]
    bank_old = 20582
    bank_new = info['bank_edit_at']

    def remap(part):
        if not part.startswith(RBSR):
            return part
        group, off = unpack_from('>HH', part, 2)
        if group == OLD_GROUP:
            if off in (bank_old, bank_old+4, bank_old+8):
                off += bank_new-bank_old
            else:
                assert off in (0, 8, *range(at, at+36, 4)), off
        return RBSR+pack('>HH', shifted(group), off)+part[6:]

    parts = [remap(p) for p in parts]
    nt = bytearray(tok)
    prior = list(walk_tokens(tok))
    for r in prior:
        for k, role in enumerate(('instruction', 'function')):
            pos = r['offset']+2*k
            nt[pos:pos+2] = pack('>H', shifted(r[role]))
    stubs, entries, additions = [], {}, b''
    for j, (name, sig) in enumerate(APIS):
        i = OLD_GROUP+2*j+1
        off = info['geometry_at']+4*j
        stubs.extend((GETP, RBSR+pack('>HH', GROUP, off)+b'\x4e\x75'))
        additions += token(name, 1, i, sig)
        entries[name] = i
    parts[OLD_GROUP:OLD_GROUP] = stubs
    nt = bytes(nt[:-6])+additions+bytes(nt[-6:])
    nz = title.replace(b'0.15.0-alpha.7', b'0.15.0-alpha.8')
    assert nz != title and len(nz) == len(title)
    assert len(parts) == 244 and all(len(p) <= MAX_UNIT_BYTES for p in parts)
    for i, p in enumerate(old):
        if i not in (142, OLD_GROUP):
            assert parts[shifted(i)] == remap(p), i
    links = pc16_displacements(parts)
    reserve = list(parts)
    reserve[GROUP] += bytes(16384)
    assert len(reserve[GROUP]) <= MAX_UNIT_BYTES
    reserved = pc16_displacements(reserve)
    image = repack_ap20(parent, nt, parts, nz)
    assert unpack_ap20(image) == (nt, parts, nz)
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows = [r for r in walk_tokens(nt) if r['signature']]
    before_rows = [r for r in prior if r['signature']]
    assert len(rows) == 117 and len({r['name'] for r in rows}) == 116
    assert [(r['name'], r['signature']) for r in rows[:-2]] == [
        (r['name'], r['signature']) for r in before_rows]
    assert [(r['name'], r['signature']) for r in rows[-2:]] == list(APIS)
    for r, p in zip(rows, before_rows):
        assert (r['instruction'], r['function']) == (
            shifted(p['instruction']), shifted(p['function']))
    for r in rows[-2:]:
        assert r['instruction'] == 1 and r['function'] == entries[r['name']]
    assert protected() == before
    return image, dict(info, parent_sha=S2I_SHA,
        sha256=sha256(image).hexdigest(), bytes=len(image),
        git_blob=sha1(f'blob {len(image)}'.encode()+b'\0'+image).hexdigest(),
        commands=116, signatures=117, entries=244, sprite_group=GROUP,
        new_group=236, playfield_entry=242, playfield_group=243,
        remapped={'aga bank image info': 238, 'aga bank image capture': 240},
        private_entry=214, private_offset=at+12, public_overload=True,
        ergonomics_entries={'aga x sprite':216,'aga y sprite':218,
            'aga i sprite':220,'aga sprite layer':222,'aga sprite hotspot':224},
        bank_edit_entries={'aga del sprite':226,'aga ins sprite':228,'aga sprite palette':230},
        geometry_entries=entries, registry_bytes=REGISTRY_BYTES,
        registry_version=REGISTRY_VERSION, record_bytes=RECORD_BYTES,
        sprite_unit_bytes=len(parts[GROUP]), sprite_group_free=MAX_UNIT_BYTES-len(parts[GROUP]),
        pc16_max=max(map(abs, links.values())),
        reserve_pc16=max(map(abs, reserved.values())), reserve_bytes=16384,
        installable=False, runtime_tested=False, compiler_tested=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm', required=True, type=Path)
    a = p.parse_args()
    before = protected()
    parent, _ = build_s2i(a.vasm)
    from verify_m19_s2j_delivery import pre_s2j_library, S2J_SHA, verify_library as verify_s2j
    assert parent == pre_s2j_library(before[0],before[1])
    first, meta = build_s2j(a.vasm)
    other, check = build_s2j(a.vasm)
    assert first == other and meta == check and protected() == before
    if sha256(before[0]).hexdigest()==S2J_SHA:
        assert first==before[0]
        verify_s2j(first,before[1])
    print('S2J_EXACT_SOURCE_BUILD_PASS '+json.dumps(meta, sort_keys=True), flush=True)
