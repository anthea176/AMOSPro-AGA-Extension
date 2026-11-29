#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Opt-in v10 overlay on the authoritative v9 source copies."""
from m19_s2h_ergonomics_source import transform as v9
from m19_s2f_clip_source import once

PUBLIC = 'M19_S2D_PUBLIC_MC68020.s'
REG = 'M19_S2D_REGISTRY_MC68020.s'
ROOT = 'M19_S2D_PERSIST_ROOT_MC68020.s'
RECORD_BYTES = 228
REGISTRY_BYTES = 800
REGISTRY_VERSION = 10


def transform(name, source):
    s = v9(name, source)
    if name == PUBLIC:
        patches = (
            ('I_FRAME equ 488',
             'K_MODE equ 488\nK_FLIP equ 492\nK_MLR equ 496\nK_MTB equ 500\n'
             'K_G_IN equ 504\nK_G_OUT equ 548\nI_FRAME equ 580'),
            ('    move.l W_KEY(a2),W_R_KEY(a4)\n    lea W_PAL(a2),a0',
             '    move.l W_KEY(a2),W_R_KEY(a4)\n'
             '    move.l K_MODE(a2),W_R_MODE(a4)\n'
             '    move.l K_MLR(a2),W_R_MLR(a4)\n'
             '    move.l K_MTB(a2),W_R_MTB(a4)\n    lea W_PAL(a2),a0'),
            ('    move.l 12(a4),W_WIDTH(a2)\n    move.l 16(a4),I_TYPE(a2)',
             '    tst.l K_FLIP(a2)\n    bne.w s2j_active_mode\n'
             '    move.l W_R_MODE(a4),K_MODE(a2)\ns2j_active_mode:\n'
             '    move.l 12(a4),W_WIDTH(a2)\n    move.l 16(a4),I_TYPE(a2)'),
            ('    move.l W_KEY(a2),d0\n    cmp.l W_R_KEY(a4),d0\n    beq.w s2d_pub_move',
             '    bsr.w s2j_current_key\n    tst.l d0\n    bne.w s2d_pub_move'),
            ('    move.l W_R_STAGEKEY(a4),d0\n    cmp.l W_KEY(a2),d0\n    beq.w s2d_pub_exchange',
             '    bsr.w s2j_stage_key\n    tst.l d0\n    bne.w s2d_pub_exchange'),
            ('    clr.l W_R_STAGEKEY(a4)\n    movea.l a4,a0',
             '    clr.l W_R_STAGEKEY(a4)\n    clr.l W_R_STAGEMODE(a4)\n'
             '    clr.l W_R_STAGEMLR(a4)\n    clr.l W_R_STAGEMTB(a4)\n    movea.l a4,a0'),
            ('    move.l W_KEY(a2),W_R_STAGEKEY(a4)\n    move.l W_CACHE(a2),W_R_STAGECACHE(a4)',
             '    move.l W_KEY(a2),W_R_STAGEKEY(a4)\n'
             '    move.l K_MODE(a2),W_R_STAGEMODE(a4)\n'
             '    move.l K_MLR(a2),W_R_STAGEMLR(a4)\n'
             '    move.l K_MTB(a2),W_R_STAGEMTB(a4)\n'
             '    move.l W_CACHE(a2),W_R_STAGECACHE(a4)'),
            ('    move.l d0,W_R_STAGEKEY(a4)\n    tst.l W_SAME(a2)',
             '    move.l d0,W_R_STAGEKEY(a4)\n    bsr.w s2j_exchange_keys\n    tst.l W_SAME(a2)'),
            ('    clr.l W_SAME(a2)\n    rts\n\np2i_context:',
             '    clr.l W_SAME(a2)\n    clr.l K_MODE(a2)\n    clr.l K_FLIP(a2)\n    rts\n\np2i_context:'),
            ('    tst.l (a0)\n    bne.s p2m_release_return\n    movea.l I_CELL(a2),a0',
             '    tst.l (a0)\n    bne.s p2m_release_return\n'
             '    tst.l W_G_LIMITLR(a0)\n    bne.s p2m_release_return\n    movea.l I_CELL(a2),a0'),
            ('    or.l 48(a0),d0\n    move.l #-123,I_PHASE(a2)',
             '    or.l 48(a0),d0\n    or.l W_G_LIMITLR(a0),d0\n'
             '    or.l W_G_LIMITTB(a0),d0\n    move.l #-123,I_PHASE(a2)'),
            ('    bne.s s2f_pub_drop\n', '    bne.w s2f_pub_drop\n'),
            ('    beq.s s2d_pub_stage_new\n', '    beq.w s2d_pub_stage_new\n'),
        )
        for old, new in patches:
            s = once(s, old, new)
        s += '\n    include "M19_S2J_GEOMETRY_MC68020.s"\n'
        s += '    include "M19_S2J_CACHE_RENDER_MC68020.s"\n'
    elif name == REG:
        patches = (
            ('named v9 registry', 'named v10 registry'),
            ('W_REC_BYTES equ 196', 'W_REC_BYTES equ 228'),
            ('W_R_Y equ 192', 'W_R_Y equ 192\n'
             'W_R_MODE equ 196\nW_R_MLR equ 200\nW_R_MTB equ 204\n'
             'W_R_STAGEMODE equ 208\nW_R_STAGEMLR equ 212\nW_R_STAGEMTB equ 216\n'
             'W_R_LIMITLR equ 220\nW_R_LIMITTB equ 224\n'
             'W_G_LIMITLR equ 736\nW_G_LIMITTB equ 740'),
            ('addi.l #640,d0', 'addi.l #744,d0'),
            ('moveq #48,d1\ns2d_reg_zero:', 'moveq #56,d1\ns2d_reg_zero:'),
            ('moveq #48,d0\ns2d_drain_clear:', 'moveq #56,d0\ns2d_drain_clear:'),
            ('    tst.l (a2)\n    bne.s s2d_drain_result\n    bra.s s2d_drain_empty',
             '    tst.l (a2)\n    bne.s s2d_drain_result\n'
             '    tst.l W_G_LIMITLR(a2)\n    bne.s s2d_drain_result\n    bra.s s2d_drain_empty'),
            ('s2d_drain_empty:\n    clr.l 4(a2)',
             's2d_drain_empty:\n    clr.l W_G_LIMITLR(a2)\n    clr.l W_G_LIMITTB(a2)\n    clr.l 4(a2)'),
        )
        for old, new in patches:
            s = once(s, old, new)
    elif name == ROOT:
        patches = (
            ('v9 private named transaction; v8 must be refused',
             'v10 private named transaction; v9 must be refused'),
            ('696-byte allocation', '800-byte allocation'),
            ('Three 196-byte inline records at root+52/+248/+444',
             'Three 228-byte inline records at root+52/+280/+508; global at +736'),
            ('move.l #696,d0', 'move.l #800,d0'),
            ('move.l #$000902b8,52(a3)', 'move.l #$000a0320,52(a3)'),
            ('move.w #146,d0 ; DBRA consumes only the low WORD (147 longs)',
             'move.w #172,d0 ; DBRA consumes only the low WORD (173 longs)'),
            ('addi.l #695,d0', 'addi.l #799,d0'),
            ('cmpi.l #$000902b8,52(a4)', 'cmpi.l #$000a0320,52(a4)'),
        )
        for old, new in patches:
            s = once(s, old, new)
    return s


def public_helpers(source):
    marker = 's2f_pub_render:\n'
    assert source.count(marker) == 1
    return source[:source.index(marker)] + '    include "M19_S2J_PUBLIC_MC68020.s"\n'


def ergonomic_helpers(source):
    a, b = 's2h_no_registry:\n', 's2h_finish:\n'
    assert source.count(a) == source.count(b) == 1
    i, j = source.index(a), source.index(b)
    assert i < j
    return source[:i] + a + '    bra.w s2j_no_active_registry\n\n' + source[j:]
