#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2c v12 public source overlay; preserve qualified v11 routes for 2..7."""
from m19_s2f_clip_source import once
from m19_s3a1_display_source import public as public11, geometry_public as geom11
from m19_s3a1_display_source import priority, PICK
from m19_s3a2_lifecycle_source import show, frame, sprite_retire, GUARD, without_graphics_ceiling

PLAN = 'M19_S3A2_CHANNEL_PLAN_MC68020.s'

# A2 public stack frame, A0 receipt or NULL. Short read-only observation;
# no allocation, wait or VideoControl while Forbid is held.
HELPERS = '''
s3a2_pub_guard:
    movea.l I_REC(a2),a0
s3a2_guard_record_or_free:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a4
    movea.l I_GFX(a2),a5
    movea.l $0004.w,a6
    jsr -132(a6)
    move.l a4,d0
    beq.w s3a2_guard_vacant
    movea.l a4,a0
    movea.l a5,a6
    bsr.w AGSP_S3A2_POINTER_RECEIPT
    bra.w s3a2_guard_permit
s3a2_guard_vacant:
    movea.l a5,a0
    movea.l I_VP(a2),a1
    move.l W_WIDTH(a2),d0
    bsr.w AGSP_S3A2_POINTER_PROOF
s3a2_guard_permit:
    move.l d0,d7
    movea.l $0004.w,a6
    jsr -138(a6)
    move.l d7,d0
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Check the existing channel1 record's palette, not the new image's.
; The prior guard proved mapping 16/16 and the same active viewport.
; No writes to ColorMap or the record, only the private RGB scratch.
s3a2_live_rgb:
    movem.l d1-d7/a0-a1/a3-a6,-(sp)
    move.l I_CM(a2),d0
    cmp.l 64(a4),d0
    bne.w s3a2_live_rgb_no
    movea.l d0,a0
    moveq #17,d0
    moveq #3,d1
    lea W_RGB(a2),a1
    movea.l I_GFX(a2),a6
    jsr -900(a6)
    lea W_RGB(a2),a0
    lea W_R_PAL+3(a4),a1
    moveq #8,d7
s3a2_live_rgb_loop:
    move.b (a0),d0
    cmp.b (a1)+,d0
    bne.w s3a2_live_rgb_no
    addq.l #4,a0
    dbra d7,s3a2_live_rgb_loop
    moveq #1,d0
    bra.w s3a2_live_rgb_return
s3a2_live_rgb_no:
    moveq #0,d0
s3a2_live_rgb_return:
    movem.l (sp)+,d1-d7/a0-a1/a3-a6
    rts
'''

def public(s):
    s = public11(s)
    p = PICK
    p = once(p, '    clr.l W_CWIDTH(a2)\n', '    clr.l W_CWIDTH(a2)\n    clr.l W_SLOT(a2) ; proof scratch before slot selection\n')
    p = once(p, '    moveq #0,d7\ns3a_pick_plan:', '''    movea.l I_ROOT(a2),a0
    lea 1420(a0),a4
    tst.l W_R_ID(a4)
    beq.w s3a2_pick_vacant
    ; A published seventh sprite must be proven, including its palette,
    ; even when the new request will use an old channel.
    movea.l a4,a0
    bsr.w s3a2_guard_record_or_free
    cmpi.l #7,d0
    bne.w s3a2_pick_ready
    bsr.w s3a2_live_rgb
    tst.l d0
    beq.w s3a2_pick_ready
    move.l #15,W_SLOT(a2)
    bra.w s3a2_pick_ready
s3a2_pick_vacant:
    cmpi.l #2,I_TYPE(a2)
    bne.w s3a2_pick_ready
    tst.l W_LAYER(a2)
    bne.w s3a2_pick_ready
    move.l #1,W_CH(a2)
    bsr.w s3a_palette_only
    tst.l d0
    beq.w s3a2_pick_ready
    bsr.w s3a2_pub_guard
    cmpi.l #7,d0
    bne.w s3a2_pick_ready
    bset #3,d6
    move.l #15,W_SLOT(a2)
s3a2_pick_ready:
    moveq #0,d7
s3a_pick_plan:''')
    p = once(p, '    bsr.w AGSP_S3A1_PLAN\n', '''    move.l d6,-(sp)
    move.l W_SLOT(a2),d6
    bsr.w AGSP_S3A2_PLAN
    move.l (sp)+,d6
''')
    p = once(p, '    subq.l #2,d0\n    mulu.w #W_REC_BYTES,d0', '''    cmpi.l #1,d0
    bne.w s3a2_pick_old_slot
    moveq #6,d0
    bra.w s3a2_pick_slot
s3a2_pick_old_slot:
    subq.l #2,d0
s3a2_pick_slot:
    mulu.w #W_REC_BYTES,d0''')
    s = once(s,PICK,p)
    s = once(s,'    cmpi.l #63,d1\n    bne.w p2i_end','    cmpi.l #127,d1\n    bne.w p2i_end')
    s = once(s,'s2d_pub_palette:\n    bsr.w s3a_neighbor_guard', '''s2d_pub_palette:
    cmpi.l #1,W_CH(a2)
    bne.w s3a2_pub_old_palette
    bsr.w s3a2_pub_guard
    cmpi.l #7,d0
    bne.w p2i_no
s3a2_pub_old_palette:
    bsr.w s3a_neighbor_guard''')
    s = once(s,'AGSP_S3A1_PALETTE_BASE','AGSP_S3A2_PALETTE_BASE')
    s = once(s,'    bsr.w AGSP_S2D_EXT_FIRST_SHOW\n    tst.l d0\n    beq.w s2d_pub_retire_failed\n', '''    bsr.w AGSP_S2D_EXT_FIRST_SHOW
    tst.l d0
    beq.w s2d_pub_retire_failed
    cmpi.l #1,W_CH(a2)
    bne.w s3a2_show_ok
    bsr.w s2d_pub_palette
    tst.l d0
    beq.w s2d_pub_retire_failed
s3a2_show_ok:
''')
    # The qualified v11 path has source-side geometry/cache work after
    # MOVE, so do not replace its success/commit sequence.
    s = once(s,'    bsr.w AGSP_S2D_EXT_MOVE\n    tst.l d0\n    beq.w s2d_pub_active_failed\n', '''    bsr.w AGSP_S2D_EXT_MOVE
    tst.l d0
    beq.w s2d_pub_active_failed
    cmpi.l #1,W_CH(a2)
    bne.w s3a2_move_ok
    bsr.w s2d_pub_palette
    tst.l d0
    beq.w s2d_pub_retire_failed
s3a2_move_ok:
''')
    s = once(s,'    include "M19_S3A1_CHANNEL_PLAN_MC68020.s"\n',
             HELPERS+'    include "'+PLAN+'"\n    include "'+GUARD+'"\n')
    return without_graphics_ceiling(s)


def geometry_public(s):
    s=geom11(s)
    s=once(s,'    cmpi.l #63,d1\n    bne.w p2i_end',
             '    cmpi.l #127,d1\n    bne.w p2i_end')
    return once(s,'    moveq #5,d7\ns2j_limit_scan:',
                  '    moveq #6,d7\ns2j_limit_scan:')
