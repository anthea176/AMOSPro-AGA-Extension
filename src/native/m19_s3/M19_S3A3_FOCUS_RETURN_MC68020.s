; AGA_NATIVE_MIN_CPU: MC68020
; Focus-return proof, exact Pair10 DB parent 2be9b1b09882d82b004faf4724b78073af1a450399fa793f6243a92b7acf948b.
; Explicit public mutation/Swap/Close only. No interrupt hook, OS
; focus change, Copper/stream write, new lease or pending recovery.
; Revalidate the SAME live pair and page after a graphics rebuild.
; Existing context kernel runs on private stack copies: a failed
; speculative witness cannot turn the real Pair4 into state3.
; Compare all original witness fields except selected CPR/LOF, and
; prove two advancing VBLs with identical new producers before commit.
; A0 root, D1 width, D2 proof1, D3 upper mask, A3 cursor cache,
; A5 owning AMOS. Caller has authenticated the full typed audit.
; All except D0 preserved. 0 clean refusal, 1 exact context.
FC_PAIR equ 0
FC_NEW equ 56
FC_GEN equ 120
FC_CPR equ 124
FC_LOF equ 128
FC_COUNT equ 132
FC_VBL equ 136
FC_FLAG equ 140
FC_SIZE equ 144

s3x_focus_refresh:
    movem.l d1-d7/a0-a6,-(sp)
    lea -FC_SIZE(sp),sp
    movea.l sp,a2
    movea.l a0,a4
    move.l d1,d7
    move.l d3,d5
    cmpi.l #1,d2
    bne.w s3x_fc_no
    cmpi.l #4,1676(a4)
    bne.w s3x_fc_no
    cmp.l 1844(a4),d7
    bne.w s3x_fc_no
    cmp.l 1704(a4),d5
    bne.w s3x_fc_no
    cmpi.l #1,1732(a4)
    bne.w s3x_fc_no
    ; Fast path does not renew or consume the current lease.
    bsr.l i3c16_s3f_lock
    bsr.w s3x_fc_active
    tst.l d0
    beq.w s3x_fc_unlock_no
    move.l 472(a6),d0
    cmp.l 1828(a4),d0
    bne.s s3x_fc_rebuild
    move.l 34(a6),d0
    cmp.l 1748(a4),d0
    bne.w s3x_fc_unlock_no
    move.l 50(a6),d0
    cmp.l 1756(a4),d0
    bne.w s3x_fc_unlock_no
    movea.l 34(a6),a0
    move.l 4(a0),d0
    cmp.l 1752(a4),d0
    bne.w s3x_fc_unlock_no
    bra.w s3x_fc_unlock_yes
s3x_fc_rebuild:
    move.l 1796(a4),d0
    cmpi.l #1,d0
    beq.s s3x_fc_phase
    cmpi.l #2,d0
    bne.w s3x_fc_unlock_no
s3x_fc_phase:
    cmp.l 1836(a4),d0
    bne.w s3x_fc_unlock_no
    subq.l #1,d0
    add.l 1832(a4),d0
    bcs.w s3x_fc_unlock_no
    cmp.l 1824(a4),d0
    bne.w s3x_fc_unlock_no
    clr.l FC_FLAG(a2)
    bsr.w s3x_fc_capture
    cmpi.l #1,d0
    bne.w s3x_fc_unlock_no
    move.l 500(a6),FC_VBL(a2)
    bsr.l i3c16_s3f_unlock
    moveq #1,d6
s3x_fc_wait:
    movea.l 1840(a4),a6
    jsr -270(a6)
    bsr.l i3c16_s3f_lock
    bsr.w s3x_fc_capture
    cmpi.l #1,d0
    bne.w s3x_fc_unlock_no
    move.l 500(a6),d0
    move.l d0,d1
    sub.l FC_VBL(a2),d1
    beq.w s3x_fc_unlock_no
    cmpi.l #16,d1
    bhi.w s3x_fc_unlock_no
    move.l d0,FC_VBL(a2)
    tst.w d6
    beq.s s3x_fc_commit
    bsr.l i3c16_s3f_unlock
    dbra d6,s3x_fc_wait
    bra.w s3x_fc_no
s3x_fc_commit:
    ; The exact same front and existing lease generations remain.
    ; Only replace the selected-list witness and observed ViewGen.
    move.l FC_CPR(a2),1752(a4)
    move.l FC_LOF(a2),1756(a4)
    move.l FC_GEN(a2),1828(a4)
s3x_fc_unlock_yes:
    bsr.l i3c16_s3f_unlock
    moveq #1,d0
    bra.s s3x_fc_out
s3x_fc_unlock_no:
    bsr.l i3c16_s3f_unlock
s3x_fc_no:
    moveq #0,d0
s3x_fc_out:
    lea FC_SIZE(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; A6 returns exact typed graphics base; no inactive-window mutation.
s3x_fc_active:
    move.l 1840(a4),d0
    move.l #504,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_fc_inactive
    movea.l 1840(a4),a6
    cmpi.w #40,20(a6)
    bne.w s3x_fc_inactive
    cmpi.w #504,18(a6)
    bcs.w s3x_fc_inactive
    tst.l 476(a6)
    bne.w s3x_fc_inactive
    move.l 456(a5),d0
    cmp.l 8(a4),d0
    bne.w s3x_fc_inactive
    moveq #40,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_fc_inactive
    movea.l 456(a5),a0
    move.l 36(a0),d0
    cmp.l 1664(a4),d0
    bne.w s3x_fc_inactive
    moveq #82,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_fc_inactive
    movea.l 1664(a4),a0
    move.l 24(a0),d0
    andi.l #$0000e000,d0
    cmpi.l #$2000,d0
    bne.w s3x_fc_inactive
    move.l 34(a6),d0
    moveq #18,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_fc_inactive
    movea.l 34(a6),a0
    move.l (a0),d0
    move.l 1660(a4),d1
    addi.l #44,d1
    cmp.l d1,d0
    bne.w s3x_fc_inactive
    moveq #40,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.s s3x_fc_inactive
    movea.l (a0),a0
    btst #5,32(a0)
    bne.s s3x_fc_inactive
    moveq #1,d0
    rts
s3x_fc_inactive:
    moveq #0,d0
    rts

; Caller owns Forbid; retain it until receipt commit or refusal.
s3x_fc_capture:
    movem.l d1-d7/a0-a5,-(sp)
    bsr.w s3x_fc_active
    tst.l d0
    beq.w s3x_fc_capture_no
    move.l 472(a6),d0
    tst.l FC_FLAG(a2)
    bne.s s3x_fc_same_gen
    move.l d0,FC_GEN(a2)
s3x_fc_same_gen:
    cmp.l FC_GEN(a2),d0
    bne.w s3x_fc_capture_no
    movea.l a4,a0
    moveq #0,d0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_fc_capture_no
    bsr.l s3x_le_banks
    tst.l d0
    beq.w s3x_fc_capture_no
    lea 1676(a4),a0
    lea FC_PAIR(a2),a1
    moveq #13,d0
s3x_fc_copy_pair:
    move.l (a0)+,(a1)+
    dbra d0,s3x_fc_copy_pair
    lea FC_NEW(a2),a1
    moveq #15,d0
s3x_fc_zero:
    clr.l (a1)+
    dbra d0,s3x_fc_zero
    lea FC_PAIR(a2),a0
    lea FC_NEW(a2),a1
    move.l a2,-(sp)
    movea.l 456(a5),a2
    moveq #0,d0
    moveq #1,d1
    moveq #1,d6
    bsr.l s3x_backend_dispatch
    movea.l (sp)+,a2
    cmpi.l #1,d0
    bne.w s3x_fc_capture_no
    lea 1676(a4),a0
    move.l a0,FC_NEW+4(a2)
    lea FC_NEW(a2),a0
    lea 1732(a4),a1
    moveq #0,d6
s3x_fc_compare:
    cmpi.w #5,d6
    beq.s s3x_fc_skip
    cmpi.w #6,d6
    beq.s s3x_fc_skip
    cmpm.l (a0)+,(a1)+
    bne.w s3x_fc_capture_no
    bra.s s3x_fc_next
s3x_fc_skip:
    addq.l #4,a0
    addq.l #4,a1
s3x_fc_next:
    addq.w #1,d6
    cmpi.w #16,d6
    bcs.s s3x_fc_compare
    movea.l 1840(a4),a6
    move.w $dff002,d0
    andi.w #$02a0,d0
    cmpi.w #$02a0,d0
    bne.w s3x_fc_capture_no
    move.l 38(a6),d0
    move.l #164,d1
    bsr.l i3c16_s3f_type
    btst #1,d0
    beq.w s3x_fc_capture_no
    movea.l 38(a6),a0
    bsr.l s3x_le_startup
    cmpi.l #1,d0
    bne.w s3x_fc_capture_no
    movea.l FC_NEW+20(a2),a0
    moveq #0,d1
    move.w 8(a0),d1
    movea.l FC_NEW+24(a2),a0
    bsr.l s3x_le_other_ptrs
    cmpi.l #1,d0
    bne.w s3x_fc_capture_no
    move.l 472(a6),d0
    cmp.l FC_GEN(a2),d0
    bne.w s3x_fc_capture_no
    tst.l 476(a6)
    bne.w s3x_fc_capture_no
    movea.l FC_NEW+20(a2),a0
    moveq #0,d1
    move.w 8(a0),d1
    tst.l FC_FLAG(a2)
    bne.s s3x_fc_capture_match
    move.l a0,FC_CPR(a2)
    move.l FC_NEW+24(a2),FC_LOF(a2)
    move.l d1,FC_COUNT(a2)
    move.l #1,FC_FLAG(a2)
    bra.s s3x_fc_capture_yes
s3x_fc_capture_match:
    cmpa.l FC_CPR(a2),a0
    bne.s s3x_fc_capture_no
    move.l FC_NEW+24(a2),d0
    cmp.l FC_LOF(a2),d0
    bne.s s3x_fc_capture_no
    cmp.l FC_COUNT(a2),d1
    bne.s s3x_fc_capture_no
s3x_fc_capture_yes:
    moveq #1,d0
    bra.s s3x_fc_capture_out
s3x_fc_capture_no:
    moveq #0,d0
s3x_fc_capture_out:
    movem.l (sp)+,d1-d7/a0-a5
    rts

; Existing checked relay wrapper: only the explicit preclose operation
; may renew a still-live, non-pending Pair4 context. All other private
; operations, postclose and failed-close keep their exact old target.
s3x_focus_checked:
    cmpi.l #7,d0
    bne.l AGSP_S3A3_CHECKED
    movem.l d0-d7/a0-a6,-(sp)
    movea.l a0,a4
    move.l a4,d0
    subi.l #56,d0
    bcs.w s3x_fc_close_refuse
    move.l #2132,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_fc_close_refuse
    cmpi.l #4,1676(a4)
    bne.s s3x_fc_close_delegate
    move.l 1844(a4),d7
    ble.s s3x_fc_close_delegate
    move.l 1704(a4),d5
    movea.l a4,a0
    moveq #0,d0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.s s3x_fc_close_refuse
    movea.l a4,a0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l s3x_focus_refresh
    cmpi.l #1,d0
    bne.s s3x_fc_close_refuse
s3x_fc_close_delegate:
    movem.l (sp)+,d0-d7/a0-a6
    bra.l AGSP_S3A3_CHECKED
s3x_fc_close_refuse:
    movem.l (sp)+,d0-d7/a0-a6
    move.l #-211,d0
    rts
    even
