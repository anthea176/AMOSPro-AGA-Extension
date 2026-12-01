#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Opt-in v12 registry overlay on the qualified v11 source.

Seven records, slot 6 = independent simple channel 1. No AP20 activation.
Both future clients must use this transform. Scan/drain validate receipts;
they do not establish OS/pointer ownership. Real v12 Retire/Reclaim and
all other slot/mask consumers must be qualified before integration.
"""
from m19_s3a1_registry_source import transform as v11, REG, ROOT
from m19_s2f_clip_source import once

VERSION, NAMED_BYTES, RECORD_BYTES = 12, 1712, 228
GLOBAL_LR, GLOBAL_TB = 1648, 1652
CHANNELS = (2, 3, 4, 5, 6, 7, 1)


def transform(name, source):
    assert name in (REG, ROOT)
    s = v11(name, source)
    if name == REG:
        patches = (
            ('named v11 registry, six inline', 'named v12 registry, seven inline'),
            ('W_G_LIMITLR equ 1420\nW_G_LIMITTB equ 1424',
             'W_G_LIMITLR equ 1648\nW_G_LIMITTB equ 1652'),
            ('    addi.l #1428,d0', '    addi.l #1656,d0'),
            ('    cmpi.l #6,(a2)', '    cmpi.l #7,(a2)'),
            # Preserve the old slot/physical mapping; only the last slot
            # is exceptional. Bit 6 in the free SLOT mask means channel 1.
            ('    move.l d3,d1\n    addq.l #2,d1\n    cmp.l 20(a3),d1',
             '    move.l d3,d1\n    addq.l #2,d1\n'
             '    cmpi.l #6,d3\n    bne.w s3a2_reg_channel\n'
             '    moveq #1,d1\ns3a2_reg_channel:\n    cmp.l 20(a3),d1'),
            # Never read a companion past the last slot. Channel 1 can
            # only be simple, regardless of record or OS flag contents.
            ('    cmpi.l #4,d0\n    bne.w s2d_reg_bad\n    btst #0,d3',
             '    cmpi.l #4,d0\n    bne.w s2d_reg_bad\n'
             '    cmpi.l #6,d3\n    beq.w s2d_reg_bad\n    btst #0,d3'),
            ('    cmpi.l #6,d3\n    bcs.w s2d_reg_slot',
             '    cmpi.l #7,d3\n    bcs.w s2d_reg_slot'),
            ('    moveq #5,d4\n    lea 52(a2),a3\ns2d_drain_slot:',
             '    moveq #6,d4\n    lea 52(a2),a3\ns2d_drain_slot:'),
            ('    include "M19_S3A1_REGISTRY_CHECK_MC68020.s"',
             '    include "M19_S3A2_REGISTRY_CHECK_MC68020.s"'),
        )
    else:
        patches = (
            ('v11 private named transaction; v10 and older must be refused',
             'v12 private named transaction; v11 and older must be refused'),
            ('1484-byte allocation', '1712-byte allocation'),
            ('Six 228-byte inline records at root+52; globals at +1420/+1424',
             'Seven 228-byte inline records at root+52; globals at +1648/+1652'),
            ('move.l #1484,d0', 'move.l #1712,d0'),
            ('move.l #$000b05cc,52(a3)', 'move.l #$000c06b0,52(a3)'),
            ('move.w #343,d0 ; 344 longs: six records plus two globals',
             'move.w #400,d0 ; 401 longs: seven records plus two globals'),
            ('cmpi.l #$000b05cc,52(a4)', 'cmpi.l #$000c06b0,52(a4)'),
            ('addi.l #1483,d0', 'addi.l #1711,d0'),
        )
    for old, new in patches:
        s = once(s, old, new)
    return s
