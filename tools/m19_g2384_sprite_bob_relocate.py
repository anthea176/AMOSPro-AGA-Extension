#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Repair the source-proven embedded S2k Sprite -> Bob RBSR after G2/G23.

Public stubs are reindexed by the island builders. The S2k mixed-collision
stub is inside the native Sprite unit and needs its own relocation receipt.
Identify both units from public tokens and exact alpha.14 source ancestry;
change only the unsigned group WORD in the final eight-byte Sprite stub.
No assembly, disassembly, library output or public token modification.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack, unpack_from

from audit_ap20 import walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from compiler_relocation import RBSR, unpack_ap20
from m19_p0a_get_bob_emit import emit_get_bob
from m19_g4_p0a_get_bob_emit import emit_g4_p0a_get_bob


ACTIVE_SHA = 'e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7'
RTS = b'\x4e\x75'
RESERVE = 16384
SPRITE = ('aga sprite', '00,0,0,0', 'function')
MIXED = ('aga sprite bob col', '00,0,0', 'function')
GET_BOB = ('get aga bob', 'I0,0,0,0,0', 'instruction')
CLOSE = ('aga screen close', 'I', 'instruction')


def _route(tokens, parts, command):
    name, signature, role = command
    found = [r for r in walk_tokens(tokens)
             if (r['name'], r['signature']) == (name, signature)]
    if len(found) != 1:
        raise ValueError(('public source signature missing or duplicated', command))
    entry = found[0][role]
    if not 2 <= entry < len(parts):
        raise ValueError(('public source entry out of bounds', command, entry))
    stub = parts[entry]
    if stub[:2] != RBSR or stub[6:8] != RTS:
        raise ValueError(('public source entry is not an RBSR stub', command, entry))
    group, offset = unpack_from('>HH', stub, 2)
    if not 2 <= group < len(parts) or not parts[group].startswith(DISPATCH_V2):
        raise ValueError(('public source target is not a native V2 unit', command, group))
    if offset % 2 or not 0 <= offset < len(parts[group]) - len(DISPATCH_V2):
        raise ValueError(('public source target offset out of bounds', command, offset))
    return entry, group, offset


def _updated_bob(old_bob, get_offset):
    """The only allowed Bob payload delta is the eight source P0a bounds."""
    old, old_labels = emit_get_bob()
    new, new_labels = emit_g4_p0a_get_bob()
    if len(old) != len(new) or old_labels != new_labels:
        raise ValueError('P0a source length or entry labels changed')
    changed = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
    if len(changed) != 16:
        raise ValueError(('P0a source does not contain exactly eight bound changes', changed))
    for first, last in zip(changed[::2], changed[1::2]):
        if (last != first + 1 or
                old[first - 2:first + 2] != bytes.fromhex('00001000') or
                new[first - 2:first + 2] != bytes.fromhex('00007fff')):
            raise ValueError(('P0a source delta is not a 4096 -> 32767 bound', first))
    first = len(DISPATCH_V2) + get_offset - old_labels['get_entry']
    if first < len(DISPATCH_V2) or old_bob[first:first + len(old)] != old:
        raise ValueError('canonical Bob no longer contains the exact P0a source span')
    return old_bob[:first] + new + old_bob[first + len(old):], first + len(old)


def repair(canonical: bytes, old: list[bytes], tokens: bytes,
           grouped: list[bytes]):
    """Return the one-WORD repair and independently verified link metadata."""
    if sha256(canonical).hexdigest() != ACTIVE_SHA:
        raise ValueError('G2384 Sprite/Bob repair requires exact alpha.14')
    old_tokens, verified_old, _ = unpack_ap20(canonical)
    if old != verified_old:
        raise ValueError('provided canonical groups do not match authenticated alpha.14')
    if len(old) != 249 or len(grouped) != 257:
        raise ValueError('G2384 Sprite/Bob repair expects 249 -> 257 AP20 entries')
    before_api = [(r['name'], r['signature']) for r in walk_tokens(old_tokens)]
    after_api = [(r['name'], r['signature']) for r in walk_tokens(tokens)]
    if before_api != after_api:
        raise ValueError('G2384 public names or signatures changed')
    public = [(name, sig) for name, sig in after_api if sig]
    if len(public) != 119 or len({name for name, _ in public}) != 118:
        raise ValueError('G2384 expected 118 names and 119 signatures')

    old_routes = {key: _route(old_tokens, old, key)
                  for key in (SPRITE, MIXED, GET_BOB, CLOSE)}
    routes = {key: _route(tokens, grouped, key) for key in old_routes}
    for key in old_routes:
        if routes[key][2] != old_routes[key][2]:
            raise ValueError(('source-proven public native offset changed', key))
    old_sprite, old_bob = old_routes[MIXED][1], old_routes[GET_BOB][1]
    sprite, bob = routes[MIXED][1], routes[GET_BOB][1]
    if (old_routes[SPRITE][1] != old_sprite or old_routes[CLOSE][1] != old_bob or
            routes[SPRITE][1] != sprite or routes[CLOSE][1] != bob):
        raise ValueError('public Sprite/Mixed or Get Bob/Close targets disagree')
    if not old_sprite < old_bob or not sprite < bob:
        raise ValueError('source-proven Sprite/Bob unit order changed')

    original = old[old_sprite]
    site = len(original) - 8
    tail = original[site:]
    if tail[:2] != RBSR or tail[6:] != RTS:
        raise ValueError('canonical Sprite has lost its final S2k mixed RBSR')
    source_bob, offset = unpack_from('>HH', tail, 2)
    if source_bob != old_bob or offset % 2:
        raise ValueError('canonical mixed tail does not target the public Bob unit')
    bridge_start = len(DISPATCH_V2) + offset
    if not 32767 < offset < len(old[old_bob]) - len(DISPATCH_V2):
        raise ValueError('canonical source S2k Bob tail offset changed')
    expected_bob, p0a_end = _updated_bob(old[old_bob], old_routes[GET_BOB][2])
    if p0a_end > bridge_start:
        raise ValueError('P0a edit would overlap the source S2k Bob bridge')
    if grouped[bob] != expected_bob:
        raise ValueError('Bob native payload differs outside the eight source P0a bounds')
    if grouped[bob][bridge_start:] != old[old_bob][bridge_start:]:
        raise ValueError('S2k native Bob bridge or resolver payload changed')
    if [i for i, part in enumerate(grouped) if part == original] != [sprite]:
        raise ValueError('source-proven complete Sprite unit is changed or non-unique')
    if [i for i, part in enumerate(grouped) if part == expected_bob] != [bob]:
        raise ValueError('source-proven complete Bob unit is non-unique')
    if bob == old_bob:
        raise ValueError('expected grouped Sprite/Bob reindex is absent')

    patched = bytearray(original)
    patched[site + 2:site + 4] = pack('>H', bob)
    changed = [i for i, (a, b) in enumerate(zip(original, patched)) if a != b]
    if not changed or any(i not in (site + 2, site + 3) for i in changed):
        raise ValueError(('unexpected Sprite native delta', changed))
    if bytes(patched[site:]) != RBSR + pack('>HH', bob, offset) + RTS:
        raise ValueError('embedded Sprite/Bob group rewrite failed')
    result = list(grouped)
    result[sprite] = bytes(patched)
    assert all(result[i] == grouped[i] for i in range(len(grouped)) if i != sprite)
    assert len(result[sprite]) == len(original)
    if any(len(part) > MAX_UNIT_BYTES for part in result):
        raise ValueError('grouped candidate exceeds a Compiler native unit limit')
    if len(result[sprite]) + RESERVE > MAX_UNIT_BYTES:
        raise ValueError('Sprite no longer has the 16 KiB native reserve')
    # V2 RBSR reaches the dispatcher at group base; the inline unsigned
    # offset then selects the S2k bridge, not an extra PC16 displacement.
    direct = sum(map(len, result[sprite:bob])) - site - 2
    reserve = direct + RESERVE
    if not all(d % 2 == 0 and 0 < d < 32766 for d in (direct, reserve)):
        raise ValueError(('Sprite/Bob BSR.W or 16 KiB reserve overflows', direct, reserve))
    return result, dict(
        old_sprite_group=old_sprite, old_bob_group=old_bob,
        sprite_group=sprite, bob_group=bob, sprite_tail_site=site,
        bob_offset=offset, group_operands_changed=changed,
        sprite_bob_pc16=direct, reserve_sprite_bob_pc16=reserve,
        sprite_bytes=len(original), bob_bytes=len(result[bob]),
        bridge_bytes=len(result[bob]) - bridge_start,
        source='alpha.14 exact S2k Sprite/Bob; eight source P0a bounds only',
        active_unchanged=True)
