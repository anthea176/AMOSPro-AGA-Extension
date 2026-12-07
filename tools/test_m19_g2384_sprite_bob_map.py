#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Audit the embedded Sprite/Bob relocation and reject corrupt source links.

Pure Python source emission and AP20 bytes only. No VASM, emulator, Lib
output or manual artifact changes. Public command agreement, the exact
callee payload and the reserved PC16 reach are independent witnesses.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from

from audit_ap20 import inspect, parse, walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import GETP, RBSR, unpack_ap20
from build_m19_g2384_bob_dynamic_candidate import build
from m19_g2384_sprite_bob_relocate import ACTIVE_SHA, repair


ROOT = Path(__file__).resolve().parents[1]


def command(tokens, parts, name, role):
    row, = [r for r in walk_tokens(tokens) if r['name'] == name]
    entry = row[role]
    stub = parts[entry]
    assert stub[:2] == RBSR and stub[6:8] == b'\x4e\x75'
    return entry, *unpack_from('>HH', stub, 2)


def changed_group(parts, index, at, replacement):
    result = list(parts)
    part = parts[index]
    result[index] = part[:at] + replacement + part[at + len(replacement):]
    return result


def reject(name, canonical, old, tokens, parts, reason):
    try:
        repair(canonical, old, tokens, parts)
    except ValueError as exc:
        assert reason in str(exc), (name, reason, str(exc))
        print('G2384_SPRITE_BOB_REJECT_PASS', name, flush=True)
        return 1
    raise AssertionError(('corrupt Sprite/Bob mapping was accepted', name))


def main():
    paths = (ROOT / 'dist/AMOSPro_AGA.Lib',
             ROOT / 'dist/AMOSPro_AGA_LAST_GOOD.Lib')
    protected = {p: p.read_bytes() for p in paths}
    canonical = protected[paths[0]]
    assert sha256(canonical).hexdigest() == ACTIVE_SHA
    old_tokens, old, _ = unpack_ap20(canonical)
    old_sprite_entry, old_sprite, old_mixed_offset = command(
        old_tokens, old, 'aga sprite bob col', 'function')
    _, old_bob, old_get_offset = command(old_tokens, old, 'get aga bob', 'instruction')
    _, old_close_bob, old_close_offset = command(
        old_tokens, old, 'aga screen close', 'instruction')
    assert old_close_bob == old_bob and old_sprite_entry < old_sprite < old_bob
    tail_offset = unpack_from('>H', old[old_sprite], len(old[old_sprite]) - 4)[0]
    bridge_start = len(DISPATCH_V2) + tail_offset
    count = 0
    for opt020 in (False, True):
        image, meta = build(canonical, opt020=opt020)
        tokens, parts, _ = unpack_ap20(image)
        mixed_entry, sprite, mixed_offset = command(
            tokens, parts, 'aga sprite bob col', 'function')
        get_entry, bob, get_offset = command(tokens, parts, 'get aga bob', 'instruction')
        close_entry, close_bob, close_offset = command(
            tokens, parts, 'aga screen close', 'instruction')
        link = meta['embedded_sprite_bob_relocation']
        assert close_bob == bob == link['bob_group']
        assert (mixed_offset, get_offset, close_offset) == (
            old_mixed_offset, old_get_offset, old_close_offset)
        assert sprite == link['sprite_group'] and sprite < bob
        assert len(parts) == 257 and parts[bob].startswith(DISPATCH_V2)
        assert not inspect(parse(image))['issues']
        assert [(r['name'], r['signature']) for r in walk_tokens(tokens)] == [
            (r['name'], r['signature']) for r in walk_tokens(old_tokens)]
        site = len(parts[sprite]) - 8
        assert parts[sprite][site:] == RBSR + pack('>HH', bob, tail_offset) + b'\x4e\x75'
        assert parts[sprite][:site + 2] == old[old_sprite][:site + 2]
        assert parts[sprite][site + 4:] == old[old_sprite][site + 4:]
        assert parts[bob][bridge_start:] == old[old_bob][bridge_start:]
        # Reconstruct the exact pre-repair input, including the already
        # corrected CORE/LIFE and P0a bounds, without normalizing any
        # other byte. The helper must change only the embedded group WORD.
        prior = changed_group(parts, sprite, site + 2, pack('>H', old_bob))
        fixed, receipt = repair(canonical, old, tokens, prior)
        assert fixed == parts and receipt == link
        assert {i for i, (a, b) in enumerate(zip(prior, fixed)) if a != b} == {sprite}
        core = meta['embedded_core_lifecycle_relocation']['core_group']
        life = meta['embedded_core_lifecycle_relocation']['life_group']
        assert fixed[core] == prior[core] and fixed[life] == prior[life]
        # Compute displacement from physical unit lengths, independently
        # of receipt fields. Appended Sprite growth moves both the end
        # stub and its target equally; the 16 KiB reserve remains explicit.
        direct = sum(len(part) for part in parts[sprite:bob]) - (site + 2)
        reserved = list(parts)
        reserved[sprite] += bytes(16384)
        spare = sum(len(part) for part in reserved[sprite:bob]) - (site + 2)
        assert (direct, spare) == (310, 16694)
        assert (link['sprite_bob_pc16'], link['reserve_sprite_bob_pc16']) == (direct, spare)
        count += 1
        print('G2384_SPRITE_BOB_MAP_PASS', 'OPT020', int(opt020),
              'Sprite', sprite, 'Bob', bob, 'offset', tail_offset,
              'native bridge bytes', len(parts[bob]) - bridge_start,
              'PC16', direct, '16KiB reserve', spare, flush=True)
        if not opt020:
            continue

        corrupt_canonical = canonical[:-1] + bytes([canonical[-1] ^ 1])
        count += reject('canonical identity', corrupt_canonical, old, tokens,
                        prior, 'requires exact alpha.14')
        bad_old = changed_group(old, old_sprite, 0, bytes([old[old_sprite][0] ^ 1]))
        count += reject('provided source groups', canonical, bad_old, tokens,
                        prior, 'do not match authenticated alpha.14')
        getp, = [i for i in (old_bob,) if prior[i] == GETP]
        bad = changed_group(prior, close_entry, 2, pack('>H', getp))
        count += reject('public Close targets GetP', canonical, old, tokens,
                        bad, 'target is not a native V2 unit')
        bad = changed_group(prior, close_entry, 2, pack('>H', sprite))
        count += reject('public Close/Get Bob disagreement', canonical, old,
                        tokens, bad, 'targets disagree')
        bad = changed_group(prior, close_entry, 4, pack('>H', close_offset + 2))
        count += reject('public Close offset', canonical, old, tokens,
                        bad, 'public native offset changed')
        bad = changed_group(prior, sprite, site + 4, pack('>H', tail_offset + 2))
        count += reject('embedded Bob offset', canonical, old, tokens,
                        bad, 'complete Sprite unit is changed or non-unique')
        at = bridge_start + 16
        bad = changed_group(prior, bob, at, bytes([prior[bob][at] ^ 1]))
        count += reject('native Bob bridge payload', canonical, old, tokens,
                        bad, 'Bob native payload differs')
        at = len(DISPATCH_V2) + 4
        bad = changed_group(prior, sprite, at, bytes([prior[sprite][at] ^ 1]))
        count += reject('non-tail Sprite payload', canonical, old, tokens,
                        bad, 'complete Sprite unit is changed or non-unique')
        # Keep the direct link within PC16 but make its required reserve
        # fail. Neither expected source unit is modified for this case.
        occupied = {mixed_entry, get_entry, close_entry}
        between = next(i for i in range(sprite + 1, bob)
                       if i not in occupied and prior[i] == GETP)
        bad = list(prior)
        bad[between] = DISPATCH_V2 + bytes(17000)
        count += reject('reserved PC16 overflow', canonical, old, tokens,
                        bad, '16 KiB reserve overflows')

    assert count == 11
    assert all(p.read_bytes() == value for p, value in protected.items())
    print('G2384_SPRITE_BOB_RELOCATION_PASS', count,
          '2 exact layouts + 9 corruption/refusal checks; no binary write', flush=True)


if __name__ == '__main__':
    main()
