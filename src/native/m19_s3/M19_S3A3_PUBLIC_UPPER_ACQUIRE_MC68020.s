; AGA_NATIVE_MIN_CPU: MC68020
; Source-linked mixed upper acquisition, exact parent SHA256
; 2819db3fc8fd55342b32e6dfc51e355a1b38c1a3189c4234d4ca579a9d2c6667.
; Reuse S2j source cache, raster, allocations, bank and palette checks;
; historical V40 same-width GetExtSpriteA contract; no new OS API.
; Before record transfer: complete typed audit and P12/I2g witnesses.
; After transfer: legacy exact allocation/neutral slot checks. A failed
; Get may already expose a descriptor: sticky journal, retain receipt.
; Only the exact expected mask delta is committed to Pair+28. For each
; hidden Move/Change/Reveal use strict current pair and OS slot proof.
; No implicit detach/rearm, Get/Free0, direct Copper or GfxBase write.
; This tranche enables simple upper objects; mixed new ATTACH still
; refuses before allocation until its real public lifecycle is tested.
; Classic upper path (journal zero) is unchanged.

s3xp_acq_choice:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #2,I_TYPE(a2)
    bne.w s3xp_acq_no
    move.l W_WIDTH(a2),d0
    cmp.l XP_WIDTH(a2),d0
    bne.w s3xp_acq_no
    bsr.l s3xp_upper_guard
    cmpi.l #-211,d0
    beq.w s3xp_acq_choice_pending
    cmpi.l #1,d0
    bne.w s3xp_acq_no
    bsr.l s3xp_ret_proof
    cmpi.l #-211,d0
    beq.w s3xp_acq_choice_pending
    bra.w s3xp_acq_out
s3xp_acq_choice_pending:
    move.l #-211,I_RESULT(a2)
s3xp_acq_no:
    moveq #0,d0
s3xp_acq_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3xp_acq_before_record:
    bsr.l s3xp_is_mixed
    beq.w s3xp_acq_yes
    bsr.w s3xp_acq_choice
    cmpi.l #1,d0
    bne.w s3xp_acq_return
    movem.l d1-d7/a0-a6,-(sp)
    movea.l I_ROOT(a2),a0
    move.l W_CH(a2),d0
    cmpi.l #2,d0
    bcs.w s3xp_acq_no
    cmpi.l #7,d0
    bhi.w s3xp_acq_no
    subq.l #2,d0
    mulu.w #228,d0
    lea 52(a0,d0.l),a1
    cmpa.l W_SLOT(a2),a1
    bne.w s3xp_acq_no
    moveq #56,d1
s3xp_acq_zero:
    tst.l (a1)+
    bne.w s3xp_acq_no
    dbra d1,s3xp_acq_zero
    moveq #1,d0
    bra.w s3xp_acq_out
s3xp_acq_yes:
    moveq #1,d0
s3xp_acq_return:
    rts

s3xp_acq_preget:
    bsr.l s3xp_is_mixed
    beq.l s2d_pub_preget
    ; A persistent receipt already owns the detached objects.
    ; No ordinary error cleanup may release an uncertain receipt.
    move.l #1,XP_OP(a2)
    bsr.l s3xp_ret_proof
    cmpi.l #1,d0
    bne.w s3xp_acq_pending
    bsr.l s2d_pub_preget
    tst.l d0
    beq.w s3xp_acq_pending
    moveq #1,d0
    rts

s3xp_acq_get:
    bsr.l s3xp_is_mixed
    beq.l AGSP_S2D_ACQUIRE_BLANK_PAIR
    movem.l d2-d7/a0-a6,-(sp)
    movea.l I_REC(a2),a4
    movea.l I_ROOT(a2),a3
    move.l XP_MASK(a2),d5
    cmp.l 1704(a3),d5
    bne.w s3xp_get_bad
    move.l 20(a4),d6
    cmpi.l #2,d6
    bcs.w s3xp_get_bad
    cmpi.l #7,d6
    bhi.w s3xp_get_bad
    cmpi.l #2,16(a4)
    bne.w s3xp_get_bad
    btst d6,d5
    bne.w s3xp_get_bad
    bset d6,d5
    bsr.l s3xp_ret_proof
    cmpi.l #1,d0
    bne.w s3xp_get_bad
    movea.l a4,a0
    movea.l I_GFX(a2),a6
    bsr.l AGSP_S2D_ACQUIRE_BLANK_PAIR
    cmpi.l #1,d0
    bne.w s3xp_get_bad
    cmpi.l #5,24(a4)
    bne.w s3xp_get_bad
    move.l d5,d0
    ori.b #3,d0
    cmp.b 166(a6),d0
    bne.w s3xp_get_bad
    move.l d5,1704(a3)
    move.l d5,XP_MASK(a2)
    bsr.l s3xp_ret_proof
    cmpi.l #1,d0
    bne.w s3xp_get_bad
    ; V40 Get alone must not populate the table or expose data.
    movea.l 48(a4),a0
    tst.l (a0,d6.l*4)
    bne.w s3xp_get_bad
    movea.l 44(a4),a0
    move.l a0,d1
    addi.l #176,d1
    lea 88(a0,d6.l*8),a0
    cmp.w 6(a0),d1
    bne.w s3xp_get_bad
    swap d1
    cmp.w 2(a0),d1
    bne.w s3xp_get_bad
    moveq #1,d0
    moveq #0,d1
    bra.w s3xp_get_out
s3xp_get_bad:
    bsr.w s3xp_acq_pending
    moveq #2,d1
s3xp_get_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

s3xp_acq_show:
    bsr.l s3xp_is_mixed
    beq.l AGSP_S2D_EXT_FIRST_SHOW
    movem.l d2-d7/a0-a6,-(sp)
    movea.l I_REC(a2),a4
    cmpi.l #5,24(a4)
    bne.w s3xp_show_bad
    cmpi.l #2,16(a4)
    bne.w s3xp_show_bad
    bsr.l s3xp_ret_proof
    cmpi.l #1,d0
    bne.w s3xp_show_bad
    move.l 12(a4),d4
    lsr.l #4,d4
    movea.l 4(a4),a0
    moveq #1,d0
    moveq #0,d1
    bsr.l s2d_c_descriptor
    tst.l d0
    beq.w s3xp_show_bad
    movea.l 52(a4),a0
    move.l 60(a4),d0
    moveq #0,d1
    bsr.l s2d_c_descriptor
    tst.l d0
    beq.w s3xp_show_bad
    move.l #15,24(a4)
    moveq #4,d0
    moveq #0,d1
    bsr.l s3xp_frame_move_os
    moveq #4,d0
    moveq #0,d1
    bsr.l s3xp_frame_refs
    cmpi.l #1,d0
    bne.w s3xp_show_bad
    bsr.l s3xp_ret_proof
    cmpi.l #1,d0
    bne.w s3xp_show_bad
    moveq #4,d0
    moveq #52,d1
    bsr.l s3xp_frame_change
    tst.l d0
    beq.w s3xp_show_bad
    moveq #52,d0
    moveq #0,d1
    bsr.l s3xp_frame_refs
    cmpi.l #1,d0
    bne.w s3xp_show_bad
    bsr.l s3xp_ret_proof
    cmpi.l #1,d0
    bne.w s3xp_show_bad
    moveq #52,d0
    moveq #1,d1
    bsr.l s3xp_frame_move_os
    moveq #52,d0
    moveq #1,d1
    bsr.l s3xp_frame_refs
    cmpi.l #1,d0
    bne.w s3xp_show_bad
    bsr.l s3xp_ret_proof
    cmpi.l #1,d0
    bne.w s3xp_show_bad
    move.l #31,24(a4)
    bsr.l s3xp_upper_guard
    cmpi.l #1,d0
    bne.w s3xp_show_bad
    bsr.l s2d_pub_palette
    tst.l d0
    beq.w s3xp_show_bad
    moveq #1,d0
    moveq #0,d1
    bra.w s3xp_show_out
s3xp_show_bad:
    bsr.w s3xp_acq_pending
    moveq #2,d1
s3xp_show_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

s3xp_acq_pending:
    movem.l a0,-(sp)
    movea.l I_ROOT(a2),a0
    bset #7,1844(a0)
    move.l #-211,I_RESULT(a2)
    movem.l (sp)+,a0
    moveq #0,d0
    rts
    even
