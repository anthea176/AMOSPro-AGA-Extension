#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Opt-in v9 registry and ergonomic API on exact S2g sources.
Never alter the historical source copies. Both Close and display use v9.
"""
from m19_s2g_priority_source import transform as s2g_transform
from m19_s2f_clip_source import once

PUBLIC='M19_S2D_PUBLIC_MC68020.s'
REG='M19_S2D_REGISTRY_MC68020.s'
ROOT='M19_S2D_PERSIST_ROOT_MC68020.s'
def transform(name,source):
    s=s2g_transform(name,source)
    if name==PUBLIC:
        patches=(
          ('    bra.w s2g_pub_sprite5\n',
           '    bra.w s2g_pub_sprite5\n    bra.w s2h_x\n    bra.w s2h_y\n    bra.w s2h_image\n    bra.w s2h_layer\n    bra.w s2h_hotspot\n'),
          ('I_FRAME equ 472','H_X equ 472\nH_Y equ 476\nH_OP equ 480\nH_ENTRY equ 484\nI_FRAME equ 488'),
          ('    move.l (a3)+,I_ID(a2)\n    move.l a3,I_ARGS(a2)\n    bsr.w p2i_init',
           '    move.l (a3)+,I_ID(a2)\n    move.l a3,I_ARGS(a2)\n    move.l I_X(a2),H_X(a2)\n    move.l I_Y(a2),H_Y(a2)\n    bsr.w p2i_init'),
          ('    bsr.w AGSP_S2D_EXT_FIRST_SHOW\n    tst.l d0\n    beq.w s2d_pub_retire_failed\n    bra.w p2i_success',
           '    bsr.w AGSP_S2D_EXT_FIRST_SHOW\n    tst.l d0\n    beq.w s2d_pub_retire_failed\n    bsr.w s2h_commit_anchor\n    bra.w p2i_success'),
          ('    bsr.w AGSP_S2D_EXT_EXCHANGE\n    tst.l d0\n    beq.w s2d_pub_active_failed\n    movea.l I_REC(a2),a4',
           '    bsr.w AGSP_S2D_EXT_EXCHANGE\n    tst.l d0\n    beq.w s2d_pub_active_failed\n    bsr.w s2h_commit_anchor\n    movea.l I_REC(a2),a4'),
          ('    bsr.w AGSP_S2D_EXT_MOVE\n    tst.l d0\n    beq.w s2d_pub_active_failed\n    bra.w p2i_success',
           '    bsr.w AGSP_S2D_EXT_MOVE\n    tst.l d0\n    beq.w s2d_pub_active_failed\n    bsr.w s2h_commit_anchor\n    bra.w p2i_success'),
          ('s2d_pub_found:\n    move.l 28(a4),W_HOT(a2)',
           's2d_pub_found:\n    move.l a4,H_ENTRY(a2)\n    move.l 28(a4),W_HOT(a2)'),
        )
        for old,new in patches:s=once(s,old,new)
        s+='\n    include "M19_S2H_ERGONOMICS_MC68020.s"\n'
    elif name==REG:
        for old,new in (
          ('named v8 registry','named v9 registry'),
          ('W_REC_BYTES equ 188','W_REC_BYTES equ 196'),
          ('W_R_STAGEKEY equ 184','W_R_STAGEKEY equ 184\nW_R_X equ 188\nW_R_Y equ 192'),
          ('addi.l #616,d0','addi.l #640,d0'),
          ('moveq #46,d1\ns2d_reg_zero:','moveq #48,d1\ns2d_reg_zero:'),
          ('moveq #46,d0\ns2d_drain_clear:','moveq #48,d0\ns2d_drain_clear:'),
        ):s=once(s,old,new)
    elif name==ROOT:
        for old,new in (
          ('v8 private named transaction; v7 must be refused','v9 private named transaction; v8 must be refused'),
          ('672-byte allocation','696-byte allocation'),
          ('Three 188-byte inline records at root+52/+240/+428','Three 196-byte inline records at root+52/+248/+444'),
          ('move.l #672,d0','move.l #696,d0'),
          ('move.l #$000802a0,52(a3)','move.l #$000902b8,52(a3)'),
          ('move.w #140,d0 ; DBRA consumes only the low WORD (141 longs)','move.w #146,d0 ; DBRA consumes only the low WORD (147 longs)'),
          ('addi.l #671,d0','addi.l #695,d0'),
          ('cmpi.l #$000802a0,52(a4)','cmpi.l #$000902b8,52(a4)'),
        ):s=once(s,old,new)
    return s
