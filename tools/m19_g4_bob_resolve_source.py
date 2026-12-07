#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Opt-in G4 Bob descriptor source for the verified S2k tail.

Keep the historical bridge and all six Bob service contracts. Extend the
private context snapshot with numerical screen dimensions, compare them
after the second identity read, and clamp against that pinned snapshot.
The public/private result remains the original 56-byte descriptor.

This module returns source copies only. The caller must authenticate the
old tail, assemble these sources, and replace only that tail in memory.
No historical source, installed Lib, bank or AMOS test is written here.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HISTORICAL_RESOLVER_SHA = '44ef5269371374d872c2af3e02ae32d02c7708f643c2a329de451eaf92f746c6'
HISTORICAL_BRIDGE_SHA = 'a04b23edd2645b78a3c03e6d9d5becdd114f51bb8e056106a157d4222231534d'
DYNAMIC_KERNEL_SHA = 'dcfa5cf1c2084fe902d786d91b7c8778e86c35c0fadcad858b4b3f1fa1165044'
CALLBACKS = ('CONTEXT', 'IMAGE', 'HOT', 'LOOKUP', 'MODE')
SYMBOLS = ('s2k_bob_bridge', 's2k_bob_resolve', 'br_context',
           'br_geometry', 'br_limit', 'AGSP_S2K_COLLISION', 's2k_validate')


def _checked(text: str, expected: str, name: str) -> str:
    if sha256(text.encode('ascii')).hexdigest() != expected:
        raise ValueError(f'G4 Bob source ancestry mismatch: {name}')
    return text


def _once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f'G4 Bob source anchor is not unique: {old!r}')
    return source.replace(old, new, 1)


def resolver_source(historical_text: str) -> str:
    """Transform only the exact S2k source; no binary-derived edits."""
    source = _checked(historical_text, HISTORICAL_RESOLVER_SHA, 'S2k resolver')
    source = _once(source,
        'BR_CTX2 equ 248\nBR_DESC equ 296\nBR_FRAME equ 352',
        'BR_CTX2 equ 256\nBR_DESC equ 312\nBR_FRAME equ 368')
    source = _once(source,
        '    moveq #11,d0\nbr_compare_ctx:',
        '    moveq #13,d0\nbr_compare_ctx:')
    source = _once(source,
        '; 48-byte context snapshot: context/state/screen/mode then global/local\n'
        '; signed L,T,R,B. P1c context validates owner and State; source-private\n',
        '; 56-byte context snapshot: context/state/screen/mode, global/local\n'
        '; signed L,T,R,B, then screen W/H. Both snapshots include W/H.\n'
        '; P1c context validates owner and State; source-private\n')
    source = _once(source,
        '    cmpi.l #320,12(a1)\n'
        '    bne.w bc_fail\n'
        '    cmpi.l #256,16(a1)\n'
        '    bne.w bc_fail\n',
        '    move.l 12(a1),d0\n'
        '    cmpi.l #16,d0\n'
        '    bcs.w bc_fail\n'
        '    cmpi.l #32767,d0\n'
        '    bhi.w bc_fail\n'
        '    move.l d0,48(a3)\n'
        '    move.l 16(a1),d0\n'
        '    cmpi.l #1,d0\n'
        '    bcs.w bc_fail\n'
        '    cmpi.l #32767,d0\n'
        '    bhi.w bc_fail\n'
        '    move.l d0,52(a3)\n')
    # These are dimensions. The separate 4096 check on D0 is the AGBO
    # image-ID contract and deliberately remains unchanged.
    for register in ('d4', 'd5'):
        source = _once(source, f'    cmpi.l #4096,{register}\n',
                       f'    cmpi.l #32767,{register}\n')
    for register, field in (('d2', 48), ('d3', 52)):
        old_bound = 320 if field == 48 else 256
        source = _once(source,
            f'    cmpi.l #{old_bound},{register}\n    bge.w bg_limits',
            f'    cmp.l BR_CTX+{field}(a2),{register}\n    bge.w bg_limits')
    for register, field, label in (('d4', 48, 'bg_right'),
                                   ('d5', 52, 'bg_bottom')):
        old_bound = 320 if field == 48 else 256
        source = _once(source,
            f'    cmpi.l #{old_bound},{register}\n'
            f'    ble.w {label}\n    move.l #{old_bound},{register}',
            f'    cmp.l BR_CTX+{field}(a2),{register}\n'
            f'    ble.w {label}\n    move.l BR_CTX+{field}(a2),{register}')
    source = _once(source,
        '    ; Bound the positive origin before adding dimensions. Negative\n'
        '    ; origin plus positive extent cannot overflow.\n',
        '    ; Pin positive origins below the captured W/H <=32767 before\n'
        '    ; adding image extents <=32767. Negative origin plus positive\n'
        '    ; extent cannot overflow. Never reread live geometry here.\n')
    assert source.count('cmpi.l #4096,') == 1
    assert 'cmpi.l #320,' not in source and 'cmpi.l #256,' not in source
    return ('; AGA_NATIVE_MIN_CPU: MC68020\n'
            '; G4 opt-in: dynamic Bob screen and image dimensions.\n'
            '; Source ancestor SHA256: ' + HISTORICAL_RESOLVER_SHA + '\n' + source)


def tail_sources(callbacks: dict[str, int], tail_start: int,
                 identity_delta: int) -> dict[str, str]:
    """Return a complete assembler include tree, including ``master.s``.

    ``callbacks`` contains verified group-relative source labels. The
    tail entry and all callbacks retain their old offsets. The bridge's
    PC32 expressions are assembled again; no opcode patch is performed.
    ``SYMBOLS`` names the optional zero-byte symbol receipt for the caller.
    """
    if set(callbacks) != set(CALLBACKS):
        raise ValueError('G4 Bob requires the five source-derived callbacks')
    if not (0 < tail_start <= 65534 and tail_start % 2 == 0):
        raise ValueError('Invalid G4 Bob tail start')
    if not all(type(off) is int and 0 <= off < tail_start and off % 2 == 0
               for off in callbacks.values()):
        raise ValueError('G4 Bob callback is outside the preserved prefix')
    if not (type(identity_delta) is int and 0 < identity_delta < 0x80000000
            and identity_delta % 2 == 0):
        raise ValueError('Invalid State-relative Bob identity offset')
    bridge_name = 'M19_S2K_BOB_BRIDGE_MC68020.s'
    kernel_name = 'M19_G4_COLLISION_DYNAMIC_MC68020.s'
    resolver_name = 'M19_G4_BOB_RESOLVE_MC68020.s'
    bridge = _checked((ROOT / 'src/native/m19_s2' / bridge_name).read_text('ascii'),
                      HISTORICAL_BRIDGE_SHA, 'S2k bridge')
    kernel = _checked((ROOT / 'src/native/m19_g4' / kernel_name).read_text('ascii'),
                      DYNAMIC_KERNEL_SHA, 'G4 collision kernel')
    resolver = resolver_source((ROOT / 'src/native/m19_s2' /
                                'M19_S2K_BOB_RESOLVE_MC68020.s').read_text('ascii'))
    master = '; AGA_NATIVE_MIN_CPU: MC68020\n'
    master += ''.join(f'S2K_BC_{key} equ {callbacks[key] - tail_start}\n'
                      for key in CALLBACKS)
    master += f'S2K_BC_IDENTITY equ {identity_delta}\n'
    master += ''.join(f'    include "{name}"\n'
                      for name in (bridge_name, kernel_name, resolver_name))
    return {bridge_name: bridge, kernel_name: kernel,
            resolver_name: resolver, 'master.s': master}
