; AGA_NATIVE_MIN_CPU: MC68020
; S2h v9: commit original 32-bit logical anchor after successful OS
; publication, not the clipped descriptor origin. Same registry borrow
; as Sprite/Off/Close. Getter absence sentinel matches Bob convention.
; A valid signed anchor can equal -32769; I Sprite disambiguates.
; Setter edits selected AGSP image only with no named Sprite registry.
; No live DMA, no allocation, no implicit palette change or Swap.

s2h_commit_anchor:
    movea.l I_REC(a2),a4
    move.l H_X(a2),W_R_X(a4)
    move.l H_Y(a2),W_R_Y(a4)
    rts

s2h_x:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #0,d0
    bra.s s2h_get
s2h_y:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #1,d0
    bra.s s2h_get
s2h_image:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #2,d0
    bra.s s2h_get
s2h_layer:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #3,d0
s2h_get:
    lea -I_FRAME(sp),sp
    movea.l sp,a2
    move.l d0,H_OP(a2)
    move.l d3,I_ID(a2)
    move.l a3,I_ARGS(a2)
    bsr.w p2i_init
    move.l #-32769,I_RESULT(a2)
    tst.l d0
    beq.w s2h_finish
    bsr.w p2i_context
    tst.l d0
    beq.w s2h_finish
    movea.l I_CELL(a2),a0
    tst.l (a0)
    beq.w s2h_finish
    bsr.w p2i_live
    tst.l d0
    beq.w s2h_finish
    move.l I_REC(a2),d0
    beq.w s2h_finish
    movea.l d0,a4
    cmpi.l #31,24(a4)
    bne.w s2h_finish
    cmpi.l #2,80(a4)
    beq.w s2h_finish
    move.l H_OP(a2),d0
    beq.s s2h_get_x
    cmpi.l #1,d0
    beq.s s2h_get_y
    cmpi.l #2,d0
    beq.s s2h_get_image
    move.l 20(a4),d0
    lsr.l #1,d0
    bra.s s2h_get_save
s2h_get_x:
    move.l W_R_X(a4),d0
    bra.s s2h_get_save
s2h_get_y:
    move.l W_R_Y(a4),d0
    bra.s s2h_get_save
s2h_get_image:
    move.l W_R_IMAGE(a4),d0
s2h_get_save:
    move.l d0,I_RESULT(a2)
    bra.w s2h_finish

; D3=hotspot Y, A3 -> X then image. Only 16-bit signed hotspot.
s2h_hotspot:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -I_FRAME(sp),sp
    movea.l sp,a2
    move.l #4,H_OP(a2)
    move.l d3,H_Y(a2)
    move.l (a3)+,H_X(a2)
    move.l (a3)+,I_IMAGE(a2)
    move.l a3,I_ARGS(a2)
    bsr.w p2i_zero
    move.l H_X(a2),d0
    move.w d0,d1
    ext.l d1
    cmp.l d0,d1
    bne.w s2h_finish
    move.l H_Y(a2),d0
    move.w d0,d1
    ext.l d1
    cmp.l d0,d1
    bne.w s2h_finish
    cmpi.l #1,I_IMAGE(a2)
    bcs.w s2h_finish
    cmpi.l #4096,I_IMAGE(a2)
    bhi.w s2h_finish
    bsr.w p2i_context
    tst.l d0
    beq.w s2h_finish
    bsr.w s2h_no_registry
    tst.l d0
    beq.w s2h_finish
    bsr.w s2d_pub_bank
    tst.l d0
    beq.w s2h_finish
    ; Reject any registry, even foreign or pending, before mutation.
    bsr.w s2h_no_registry
    tst.l d0
    beq.w s2h_finish
    bsr.w s2d_pub_expect
    tst.l d0
    beq.w s2h_finish
    movea.l H_ENTRY(a2),a4
    movea.l I_SNAPSHOT+8(a2),a0
    move.l H_X(a2),d0
    swap d0
    move.w H_Y+2(a2),d0
    cmp.l 28(a4),d0
    beq.s s2h_hot_ok
    cmpi.l #-1,24(a0)
    beq.s s2h_finish
    ; Same task owns AMOS bank; no OS call between the two writes.
    move.l d0,28(a4)
    addq.l #1,24(a0)
s2h_hot_ok:
    move.l #1,I_RESULT(a2)
    bra.s s2h_finish

s2h_no_registry:
    movea.l I_CELL(a2),a0
    tst.l (a0)
    bne.s s2h_reg_no
    moveq #0,d0
    bsr.w s2b_p2h_enter
    tst.l d0
    beq.s s2h_reg_absent
    move.l d0,I_ROOT(a2)
    bra.s s2h_reg_no
s2h_reg_absent:
    cmpi.l #1,d1
    bne.s s2h_reg_no
    moveq #1,d0
    rts
s2h_reg_no:
    moveq #0,d0
    rts

s2h_finish:
    movea.l I_ROOT(a2),a0
    move.l a0,d0
    beq.s s2h_return
    bsr.w s2b_p2h_leave
    tst.l d0
    bne.s s2h_return
    cmpi.l #4,H_OP(a2)
    beq.s s2h_set_fail
    move.l #-32769,I_RESULT(a2)
    bra.s s2h_return
s2h_set_fail:
    clr.l I_RESULT(a2)
s2h_return:
    move.l I_RESULT(a2),d3
    movea.l I_ARGS(a2),a3
    lea I_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
