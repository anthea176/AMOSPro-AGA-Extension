#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S3a.1 v11 display/public source overlay on exact S2k temporary sources.

No historical source is overwritten. Caller must hold the named registry
borrow and maintain the audited graphics context. Only actual owned channels
are touched; all-eight read-only scans remain retirement witnesses.
"""
from m19_s2f_clip_source import once
from m19_s3a1_lifecycle_source import word_branches, retire_source, blank_source
from emit_m19_s2d_ext_close_slice import section

def edits(s, pairs):
    for a,b in pairs:s=once(s,a,b)
    return s

def channel(s,prefix,bad):
    label=prefix+'_channel'
    # FIRST_SHOW calls its label channel_ok; Frame calls channel.
    if prefix=='s2d_c':label+='_ok'
    return once(s,
        '    cmpi.l #2,d6\n    beq.s '+label+'\n'
        '    cmpi.l #4,d6\n    beq.s '+label+'\n'
        '    cmpi.l #6,d6\n    bne.w '+bad+'\n'+label+':',
        '    cmpi.l #2,d6\n    bcs.w '+bad+'\n'
        '    cmpi.l #7,d6\n    bhi.w '+bad+'\n'
        '    cmpi.l #2,d5\n    beq.w '+label+'\n'
        '    btst #0,d6\n    bne.w '+bad+'\n'+label+':')

def show(s):
    s=channel(s,'s2d_c','s2d_c_bad')
    s=edits(s,(
        ('    cmpi.l #7,24(a3)\n    bne.w s2d_c_bad',
         '    moveq #7,d0\n    cmpi.l #2,16(a3)\n    bne.w s3a_show_state\n'
         '    moveq #5,d0\ns3a_show_state:\n    cmp.l 24(a3),d0\n    bne.w s2d_c_bad'),
        ('s2d_c_simple:\n    tst.l 56(a3)',
         's2d_c_simple:\n    tst.l 8(a3)\n    bne.w s2d_c_bad\n    tst.l 56(a3)'),
        ('    cmp.w 10(a0),d6\n    bne.w s2d_c_bad\n    movea.l 8(a3),a0',
         '    cmp.w 10(a0),d6\n    bne.w s2d_c_bad\n'
         '    cmpi.l #2,d5\n    beq.w s3a_show_image\n    movea.l 8(a3),a0'),
        ('    cmp.w 10(a0),d0\n    bne.w s2d_c_bad\n    movea.l 52(a3),a0',
         '    cmp.w 10(a0),d0\n    bne.w s2d_c_bad\ns3a_show_image:\n    movea.l 52(a3),a0'),
        ('    ; Get alone does not initialize old coordinates or populate the table.\n    movea.l 8(a3),a1',
         '    ; Prime only owned blank(s), then replace while hidden.\n'
         '    cmpi.l #2,d5\n    beq.w s3a_show_primary\n    movea.l 8(a3),a1'),
        ('    beq.w s2d_c_uncertain\n    movea.l 4(a3),a1\n    bsr.w s2d_c_hide',
         '    beq.w s2d_c_uncertain\ns3a_show_primary:\n    movea.l 4(a3),a1\n    bsr.w s2d_c_hide'),
        ('    cmpa.l 4(a1),a2\n    bne.w s2d_c_uncertain\n    cmp.w 10(a4),d6',
         '    cmpi.l #2,d5\n    beq.w s3a_show_num\n'
         '    cmpa.l 4(a1),a2\n    bne.w s2d_c_uncertain\ns3a_show_num:\n    cmp.w 10(a4),d6'),
        ('    cmp.w 10(a4),d6\n    bne.w s2d_c_uncertain\n    move.l d6,d0',
         '    cmp.w 10(a4),d6\n    bne.w s2d_c_uncertain\n'
         '    cmpi.l #2,d5\n    beq.w s3a_show_xy\n    move.l d6,d0'),
        ('    cmp.w 10(a2),d0\n    bne.w s2d_c_uncertain\n    cmp.w 6(a4),d2',
         '    cmp.w 10(a2),d0\n    bne.w s2d_c_uncertain\ns3a_show_xy:\n    cmp.w 6(a4),d2'),
        ('    bne.s s2d_c_visible_simple','    bne.w s3a_show_done'),
        ('s2d_c_visible_simple:\n    cmpi.w #0,6(a2)\n    bne.w s2d_c_uncertain\n'
         '    cmpi.w #257,8(a2)\n    bne.w s2d_c_uncertain\n'
         '    move.l 44(a3),d0\n    addi.l #176,d0\n',''),
        ('    cmp.w 10(a0),d0\n    bne.w s2d_c_uncertain\n    move.l #31,24(a3)',
         '    cmp.w 10(a0),d0\n    bne.w s2d_c_uncertain\ns3a_show_done:\n    move.l #31,24(a3)'),
        ('    moveq #3,d0\n    lsl.l d6,d0',
         '    moveq #1,d0\n    cmpi.l #2,d5\n    beq.w s3a_context_mask\n'
         '    moveq #3,d0\ns3a_context_mask:\n    lsl.l d6,d0'),
        ('    cmp.b d0,d1\n    bne.w s2d_c_no\n    move.l 40(a3),d0',
         '    cmp.b d0,d1\n    bne.w s2d_c_no\n'
         '    move.b 448(a5),d1\n    and.b d0,d1\n    bne.w s2d_c_no\n    move.l 40(a3),d0'),
        ('    cmp.w 4(a0),d1\n    bne.w s2d_c_no\n    addq.w #2,d1',
         '    cmp.w 4(a0),d1\n    bne.w s2d_c_no\n'
         '    cmpi.l #2,d5\n    beq.w s3a_context_table\n    addq.w #2,d1'),
        ('    cmp.w 12(a0),d1\n    bne.w s2d_c_no\n    move.l a0,-(sp)',
         '    cmp.w 12(a0),d1\n    bne.w s2d_c_no\ns3a_context_table:\n    move.l a0,-(sp)'),
        ('    cmpa.l 4(a1),a2\n    bne.w s2d_c_no\n    move.l a4,d0',
         '    cmpi.l #2,d5\n    beq.w s3a_hidden_primary\n'
         '    cmpa.l 4(a1),a2\n    bne.w s2d_c_no\ns3a_hidden_primary:\n    move.l a4,d0'),
        ('s2d_c_hidden_odd:\n    move.l a2,d0',
         's2d_c_hidden_odd:\n    cmpi.l #2,d5\n    beq.w s2d_c_hidden_copper\n    move.l a2,d0'),
        ('    cmp.w 14(a0),d0\n    bne.w s2d_c_no\n    swap d0',
         '    cmpi.l #2,d5\n    beq.w s3a_hidden_hi\n'
         '    cmp.w 14(a0),d0\n    bne.w s2d_c_no\ns3a_hidden_hi:\n    swap d0'),
        ('    cmp.w 10(a0),d0\n    bne.w s2d_c_no\n    moveq #1,d0',
         '    cmpi.l #2,d5\n    beq.w s3a_hidden_yes\n'
         '    cmp.w 10(a0),d0\n    bne.w s2d_c_no\ns3a_hidden_yes:\n    moveq #1,d0'),
    ))
    return word_branches(s,'s2d_c_')

def frame(s):
    s=channel(s,'s2d_x','s2d_c_no')
    s=edits(s,(
        ('    tst.l 56(a3)\n    bne.w s2d_c_no\n    movea.l 8(a3),a2\n'
         '    movea.l a2,a0\n    moveq #1,d0\n    moveq #0,d1\n    bra.s s2d_x_current_odd',
         '    move.l 8(a3),d0\n    or.l 56(a3),d0\n    or.l 76(a3),d0\n'
         '    bne.w s2d_c_no\n    suba.l a2,a2\n    bra.w s3a_current_xy'),
        ('    bsr.w s2d_c_descriptor\n    tst.l d0\n    beq.w s2d_c_no\n    moveq #0,d2',
         '    bsr.w s2d_c_descriptor\n    tst.l d0\n    beq.w s2d_c_no\ns3a_current_xy:\n    moveq #0,d2'),
        ('    cmpa.l 4(a1),a2\n    bne.w s2d_c_no\n    cmp.w 10(a4),d6',
         '    cmpi.l #2,d5\n    beq.w s3a_refs_num\n'
         '    cmpa.l 4(a1),a2\n    bne.w s2d_c_no\ns3a_refs_num:\n    cmp.w 10(a4),d6'),
        ('    cmp.w 10(a4),d6\n    bne.w s2d_c_no\n    move.l d6,d0',
         '    cmp.w 10(a4),d6\n    bne.w s2d_c_no\n'
         '    cmpi.l #2,d5\n    beq.w s3a_refs_xy\n    move.l d6,d0'),
        ('    cmp.w 10(a2),d0\n    bne.w s2d_c_no\n    cmp.w 6(a4),d2',
         '    cmp.w 10(a2),d0\n    bne.w s2d_c_no\ns3a_refs_xy:\n    cmp.w 6(a4),d2'),
        ('    bne.s s2d_x_simple','    bne.w s3a_refs_done'),
        ('s2d_x_simple:\n    cmpi.w #0,6(a2)\n    bne.w s2d_c_no\n'
         '    cmpi.w #257,8(a2)\n    bne.w s2d_c_no\n'
         '    move.l 44(a3),d0\n    addi.l #176,d0\n',''),
        ('    cmp.w 10(a0),d0\n    bne.w s2d_c_no\n    moveq #1,d0',
         '    cmp.w 10(a0),d0\n    bne.w s2d_c_no\ns3a_refs_done:\n    moveq #1,d0'),
    ))
    return word_branches(s,'s2d_x_')

def sprite_retire(s):
    # Both clients use the SAME P2b.1 body. The Sprite unit already has
    # transformed frame/show with their own shared span/no/refs helpers.
    r=retire_source()
    label='AGSP_S2D_EXT_RETIRE:\n'
    body=section(r,label,'s2d_x_unreferenced:\n')
    state=section(r,'s3a_life_state:\n')
    return s[:s.index(label)]+body+state+'\n    include "M19_S2D_EXT_FRAME_MC68020.s"\n'

PICK = '''s2d_pub_pick:
    movea.l I_ROOT(a2),a0
    move.l I_ID(a2),d0
    bsr.w AGSP_S2B_SCAN
    tst.l d1
    bmi.w p2i_no
    tst.l d0
    bne.w p2i_no
    tst.l d1
    beq.w p2i_no
    clr.l W_CWIDTH(a2)
    moveq #0,d6
    moveq #2,d7
s3a_pick_palette:
    move.l d7,W_CH(a2)
    bsr.w s3a_palette_only
    tst.l d0
    beq.w s3a_pick_next_palette
    move.l d7,d0
    lsr.l #1,d0
    subq.l #1,d0
    bset d0,d6
s3a_pick_next_palette:
    addq.l #2,d7
    cmpi.l #8,d7
    bcs.w s3a_pick_palette
    moveq #0,d7
s3a_pick_plan:
    movea.l I_ROOT(a2),a0
    move.l I_TYPE(a2),d0
    move.l W_LAYER(a2),d1
    movea.l I_GFX(a2),a6
    moveq #0,d2
    move.b 166(a6),d2
    or.l d7,d2
    move.l d6,d3
    move.l W_WIDTH(a2),d4
    move.l I_ID(a2),d5
    bsr.w AGSP_S3A1_PLAN
    tst.l d0
    bmi.w p2i_no
    move.l d0,W_CH(a2)
    bsr.w s3a_neighbor_guard
    tst.l d0
    bne.w s3a_pick_chosen
    ; A non-owned published odd neighbour might be attached. Refuse
    ; this even target, not the entire pair or other free channels.
    move.l W_CH(a2),d0
    bset d0,d7
    bra.w s3a_pick_plan
s3a_pick_chosen:
    move.l W_CH(a2),d0
    subq.l #2,d0
    mulu.w #W_REC_BYTES,d0
    movea.l I_ROOT(a2),a0
    lea 52(a0,d0.l),a4
    move.l a4,W_SLOT(a2)
    tst.l (a0)
    beq.w s3a_pick_yes
    move.l W_WIDTH(a2),W_CWIDTH(a2)
s3a_pick_yes:
    moveq #1,d0
    rts

'''
GUARD = '''; An even simple Move/Change can propagate to an attached odd.
; Never dereference a foreign descriptor. Permit absent table entry, or
; prove the published odd is our independent, non-attached live receipt.
; Caller holds the named borrow and excludes asynchronous republishing.
s3a_neighbor_guard:
    movem.l d1-d7/a0-a1/a3-a6,-(sp)
    cmpi.l #2,I_TYPE(a2)
    bne.w s3a_neighbor_yes
    move.l W_CH(a2),d6
    btst #0,d6
    bne.w s3a_neighbor_yes
    movea.l I_GFX(a2),a6
    movea.l 208(a6),a0
    moveq #31,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a_neighbor_no
    move.l d6,d0
    addq.l #1,d0
    lsl.l #2,d0
    move.l 0(a0,d0.l),d5
    beq.w s3a_neighbor_yes
    move.l d6,d0
    subq.l #1,d0
    mulu.w #W_REC_BYTES,d0
    movea.l I_ROOT(a2),a0
    lea 52(a0,d0.l),a3
    tst.l W_R_ID(a3)
    beq.w s3a_neighbor_no
    cmpi.l #2,16(a3)
    bne.w s3a_neighbor_no
    cmpi.l #31,24(a3)
    bne.w s3a_neighbor_no
    cmp.l 52(a3),d5
    bne.w s3a_neighbor_no
    move.l W_WIDTH(a2),d4
    cmp.l 12(a3),d4
    bne.w s3a_neighbor_no
    lsr.l #4,d4
    movea.l d5,a0
    move.l 60(a3),d0
    moveq #0,d1
    bsr.w s2d_c_descriptor
    tst.l d0
    beq.w s3a_neighbor_no
    addq.l #1,d6
    movea.l d5,a0
    cmp.w 10(a0),d6
    bne.w s3a_neighbor_no
s3a_neighbor_yes:
    moveq #1,d0
    bra.w s3a_neighbor_return
s3a_neighbor_no:
    moveq #0,d0
s3a_neighbor_return:
    movem.l (sp)+,d1-d7/a0-a1/a3-a6
    rts

'''

def public(s):
    old=section(s,'s2d_pub_pick:\n','; Palette contract:')
    s=once(s,old,PICK+GUARD)
    s=edits(s,(
        ('    cmpi.l #7,d1\n    bne.w p2i_end','    cmpi.l #63,d1\n    bne.w p2i_end'),
        ('s2d_pub_palette:\n    movem.l',
         's2d_pub_palette:\n    bsr.w s3a_neighbor_guard\n    tst.l d0\n    beq.w p2i_no\n'
         's3a_palette_only:\n    movem.l'),
        ('    move.l W_CH(a2),d0\n    add.l d0,d0\n    addi.l #17,d0',
         '    move.l W_CH(a2),d0\n    move.l I_TYPE(a2),d1\n    bsr.w AGSP_S3A1_PALETTE_BASE'),
        ('    move.l (a1),d0\n    or.l 4(a1),d0',
         '    move.l (a1),d0\n    cmpi.l #2,d5\n    beq.w s3a_preget_table\n'
         '    or.l 4(a1),d0\ns3a_preget_table:\n    tst.l d0'),
        ('    cmp.w 14(a0),d0\n    bne.s s2d_pub_preget_pending\n    swap d0',
         '    cmpi.l #2,d5\n    beq.w s3a_preget_hi\n'
         '    cmp.w 14(a0),d0\n    bne.w s2d_pub_preget_pending\ns3a_preget_hi:\n    swap d0'),
        ('    cmp.w 10(a0),d0\n    bne.s s2d_pub_preget_pending\n    bsr.w s2d_x_lists',
         '    cmpi.l #2,d5\n    beq.w s3a_preget_lists\n'
         '    cmp.w 10(a0),d0\n    bne.w s2d_pub_preget_pending\ns3a_preget_lists:\n    bsr.w s2d_x_lists'),
    ))
    return word_branches(s,'s2d_pub_')+'\n    include "M19_S3A1_CHANNEL_PLAN_MC68020.s"\n'

def priority(s):
    return once(s,'    add.l d0,d0\n    cmp.l 20(a4),d0',
                  '    move.l 20(a4),d1\n    lsr.l #1,d1\n    cmp.l d1,d0')

def geometry_public(s):
    return edits(s,(
        ('    cmpi.l #7,d1\n    bne.w p2i_end','    cmpi.l #63,d1\n    bne.w p2i_end'),
        ('    moveq #2,d7\ns2j_limit_scan:','    moveq #5,d7\ns2j_limit_scan:'),
    ))
