#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Opt-in v11 common registry source, derived from the exact v10 overlay.

No AP20 activation. Both future clients must include this same transform.
Retire/Reclaim entry labels are resolved by the P2b v11 lifecycle, NEVER
by the historical v10 pair-only body for simple sprites.
"""
from m19_s2j_public_source import transform as v10
from m19_s2f_clip_source import once

REG = 'M19_S2D_REGISTRY_MC68020.s'
ROOT = 'M19_S2D_PERSIST_ROOT_MC68020.s'
VERSION, NAMED_BYTES, RECORD_BYTES = 11, 1484, 228
GLOBAL_LR, GLOBAL_TB = 1420, 1424


def transform(name, source):
    assert name in (REG, ROOT)
    s = v10(name, source)
    if name == REG:
        for old, new in (
            ('named v10 registry, three inline',
             'named v11 registry, six inline'),
            ('W_G_LIMITLR equ 736\nW_G_LIMITTB equ 740',
             'W_G_LIMITLR equ 1420\nW_G_LIMITTB equ 1424'),
            ('    addi.l #744,d0\n    bcs.w s2d_reg_bad\n    cmpi.l #3,(a2)',
             '    addi.l #1428,d0\n    bcs.w s2d_reg_bad\n'
             '    bsr.w s3a_reg_header\n    tst.l d0\n    beq.w s2d_reg_bad\n'
             '    cmpi.l #6,(a2)'),
            ('    bset d3,d4\n    bra.w s2d_reg_next',
             '    btst #0,d3\n    beq.s s3a_reg_free_slot\n'
             '    cmpi.l #4,16-W_REC_BYTES(a3)\n    beq.w s2d_reg_next\n'
             's3a_reg_free_slot:\n    bset d3,d4\n    bra.w s2d_reg_next'),
            ('    move.l d3,d1\n    add.l d1,d1\n    addq.l #2,d1',
             '    move.l d3,d1\n    addq.l #2,d1'),
            ('    cmpi.l #4,d0\n    bne.w s2d_reg_bad\n    tst.l 56(a3)',
             '    cmpi.l #4,d0\n    bne.w s2d_reg_bad\n'
             '    btst #0,d3\n    bne.w s2d_reg_bad\n'
             '    tst.l W_REC_BYTES+W_R_ID(a3)\n    bne.w s2d_reg_bad\n'
             '    tst.l 8(a3)\n    beq.w s2d_reg_bad\n    tst.l 56(a3)'),
            ('s2d_reg_simple:\n    tst.l 56(a3)',
             's2d_reg_simple:\n    tst.l 8(a3)\n    bne.w s2d_reg_bad\n'
             '    tst.l 56(a3)'),
            ('    tst.l 8(a3)\n    beq.w s2d_reg_bad\n    tst.l 52(a3)',
             '    tst.l 52(a3)'),
            ('s2d_reg_peers:\n    bsr.w s2f_reg_validate',
             's2d_reg_peers:\n    bsr.w s3a_reg_state\n    tst.l d0\n'
             '    beq.w s2d_reg_bad\n    bsr.w s2f_reg_validate'),
            ('    cmpi.l #3,d3\n    bcs.w s2d_reg_slot\n'
             '    cmp.l (a2),d2\n    bne.s s2d_reg_bad',
             '    cmpi.l #6,d3\n    bcs.w s2d_reg_slot\n'
             '    cmp.l (a2),d2\n    bne.s s2d_reg_bad\n'
             '    bsr.w s3a_reg_ranges\n    tst.l d0\n    beq.s s2d_reg_bad'),
            ('    moveq #2,d4\n    lea 52(a2),a3\ns2d_drain_slot:',
             '    moveq #5,d4\n    lea 52(a2),a3\ns2d_drain_slot:'),
        ):
            s = once(s, old, new)
        # Growth within the scan body can invalidate old short branches.
        # Retain exact semantics, use explicit WORD branches in v11 only.
        import re
        s = re.sub(r'(?m)^(\s+b[a-z]+)\.s(\s+\w+)', r'\1.w\2', s)
        s += '\n    include "M19_S3A1_REGISTRY_CHECK_MC68020.s"\n'
    else:
        for old, new in (
            ('v10 private named transaction; v9 must be refused',
             'v11 private named transaction; v10 and older must be refused'),
            ('800-byte allocation', '1484-byte allocation'),
            ('Three 228-byte inline records at root+52/+280/+508; global at +736',
             'Six 228-byte inline records at root+52; globals at +1420/+1424'),
            ('move.l #800,d0', 'move.l #1484,d0'),
            ('move.l #$000a0320,52(a3)', 'move.l #$000b05cc,52(a3)'),
            ('move.w #172,d0 ; DBRA consumes only the low WORD (173 longs)',
             'move.w #343,d0 ; 344 longs: six records plus two globals'),
            ('addi.l #799,d0', 'addi.l #55,d0'),
            ('    cmpi.l #$000a0320,52(a4)\n    bne.s s2b_p2h_invalid\n'
             '    moveq #1,d0',
             '    cmpi.l #$000b05cc,52(a4)\n    bne.s s2b_p2h_invalid\n'
             '    ; Refuse the old schema BEFORE probing the extended tail.\n'
             '    move.l a4,d0\n    addi.l #1483,d0\n'
             '    bcs.s s2b_p2h_invalid\n    movea.l d0,a1\n'
             '    jsr -534(a6)\n    tst.l d0\n    beq.s s2b_p2h_invalid\n'
             '    moveq #1,d0'),
        ):
            s = once(s, old, new)
        # The header validation grows; avoid a fragile short range.
        import re
        s = re.sub(r'(?m)^(\s+b[a-z]+)\.s(\s+s2b_p2h_invalid)', r'\1.w\2', s)
    return s
