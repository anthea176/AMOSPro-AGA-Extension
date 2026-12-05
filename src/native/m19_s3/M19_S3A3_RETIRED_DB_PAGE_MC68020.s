; AGA_NATIVE_MIN_CPU: MC68020
; Read-only page receipt for the retained lower-pair context.
; Called under Forbid, after the exact owner/selected-list proof.
; A0 = authenticated private AGA State, A1 = caller's 40-byte
; snapshot, D0 = 0 capture / 1 strict compare. D0 result 1/0.
; No DB allocation, no GetMsg, no page/producer writes.
; Source contracts: I2g context witness and legacy DBState.
; The caller holds the same named borrow throughout the operation.
s3x_rr_page:
    movem.l d1-d7/a0-a6,-(sp)
    lea -40(sp),sp
    movea.l sp,a2
    movea.l a0,a4
    movea.l a1,a3
    move.l d0,d7
    cmpi.l #1,d7
    bhi.w s3x_rr_page_no
    movea.l a2,a0
    moveq #9,d0
s3x_rr_page_zero:
    clr.l (a0)+
    dbra d0,s3x_rr_page_zero
    move.l 32(a4),d0
    beq.w s3x_rr_page_commit
    move.l d0,(a2)
    moveq #48,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_rr_page_no
    movea.l (a2),a5
    tst.l 20(a5)
    bne.w s3x_rr_page_no
    move.l 8(a5),d0
    cmpi.l #1,d0
    bhi.w s3x_rr_page_no
    move.l d0,20(a2)
    move.l (a5),d0
    cmp.l 4(a5),d0
    beq.w s3x_rr_page_no
    move.l d0,4(a2)
    moveq #8,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_rr_page_no
    move.l 4(a5),d0
    move.l d0,8(a2)
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_rr_page_no
    move.l 12(a5),d0
    beq.w s3x_rr_page_no
    cmp.l 16(a5),d0
    beq.w s3x_rr_page_no
    tst.l 16(a5)
    beq.w s3x_rr_page_no
    move.l d0,12(a2)
    move.l 16(a5),16(a2)
    movea.l 4(a2),a0
    movea.l 8(a2),a1
    move.l 4(a0),d0
    beq.w s3x_rr_page_no
    cmp.l 4(a1),d0
    beq.w s3x_rr_page_no
    tst.l 4(a1)
    beq.w s3x_rr_page_no
    move.l d0,32(a2)
    move.l 4(a1),36(a2)
    move.l (a0),d0
    cmp.l (a1),d0
    beq.w s3x_rr_page_no
    move.l d0,24(a2)
    move.l (a1),28(a2)
    lea 24(a2),a1
    moveq #1,d6
s3x_rr_page_bitmap:
    move.l (a1)+,d0
    moveq #40,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_rr_page_no
    movea.l -4(a1),a0
    cmpi.w #40,(a0)
    bcs.w s3x_rr_page_no
    cmpi.w #256,2(a0)
    bcs.w s3x_rr_page_no
    cmpi.b #8,5(a0)
    bne.w s3x_rr_page_no
    dbra d6,s3x_rr_page_bitmap
    move.l (a4),d0
    move.l #84,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_rr_page_no
    movea.l (a4),a0
    move.l 80(a0),d0
    moveq #12,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_rr_page_no
    movea.l 80(a0),a0
    tst.l (a0)
    bne.w s3x_rr_page_no
    move.l 24(a2),d0
    tst.l 20(a2)
    beq.s s3x_rr_page_visible
    move.l 28(a2),d0
s3x_rr_page_visible:
    cmp.l 4(a0),d0
    bne.w s3x_rr_page_no
s3x_rr_page_commit:
    movea.l a2,a0
    movea.l a3,a1
    moveq #9,d0
    tst.l d7
    beq.s s3x_rr_page_copy
s3x_rr_page_match:
    cmpm.l (a0)+,(a1)+
    bne.s s3x_rr_page_no
    dbra d0,s3x_rr_page_match
    bra.s s3x_rr_page_yes
s3x_rr_page_copy:
    move.l (a0)+,(a1)+
    dbra d0,s3x_rr_page_copy
s3x_rr_page_yes:
    moveq #1,d0
    bra.s s3x_rr_page_out
s3x_rr_page_no:
    moveq #0,d0
s3x_rr_page_out:
    lea 40(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
