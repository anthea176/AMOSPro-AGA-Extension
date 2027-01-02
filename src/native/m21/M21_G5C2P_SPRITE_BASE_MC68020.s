; AGA_NATIVE_MIN_CPU: MC68020
; G5C2p owner-local reversible odd sprite base, no DMA/public route.
; A4 pinned owner, A5 Intuition, A6 graphics. All calls task context.
; State 0 untouched; 1 restore owed (even partial/failed SET); 2 verified.
; Only the observed 320x256/$440, 2/4 logical-plane pairs are eligible.
G5P_STATE equ 8332
G5P_OLD_ODD equ 8336

g5p_setup:
    tst.l G5P_STATE(a4)
    bne.w g5p_no
    cmpi.l #$440,60(a4)
    bne.w g5p_yes
    cmpi.l #320,36(a4)
    bne.w g5p_yes
    cmpi.l #256,40(a4)
    bne.w g5p_yes
    move.l M21_LOG1(a4),d0
    cmpi.l #2,d0
    beq.s g5p_depth2
    cmpi.l #4,d0
    bne.w g5p_yes
g5p_depth2:
    move.l M21_LOG2(a4),d0
    cmpi.l #2,d0
    beq.s g5p_read_old
    cmpi.l #4,d0
    bne.w g5p_yes
g5p_read_old:
    bsr.w g5p_get
    tst.l d0
    beq.w g5p_yes             ; unknown GET: no write, legacy owner
    cmpi.l #16,d1
    bne.w g5p_yes
    cmpi.l #16,d2
    bne.w g5p_yes
    move.l d2,G5P_OLD_ODD(a4)
    move.l #1,G5P_STATE(a4)   ; obligation BEFORE calling VideoControl
    moveq #32,d0
    bsr.w g5p_set_odd
    tst.l d0
    beq.s g5p_setup_undo
    bsr.w g5p_get
    tst.l d0
    beq.s g5p_setup_undo
    cmpi.l #16,d1
    bne.s g5p_setup_undo
    cmpi.l #32,d2
    bne.s g5p_setup_undo
    move.l #2,G5P_STATE(a4)
    bra.s g5p_yes
g5p_setup_undo:
    ; Fail-closed if exact restoration could not be proved; caller rollback.
    ; Otherwise preserve pre-G5C2p screen behaviour.
    bra.w g5p_restore

g5p_verify:
    move.l G5P_STATE(a4),d0
    beq.w g5p_yes
    cmpi.l #2,d0
    bne.w g5p_no
    bsr.w g5p_get
    tst.l d0
    beq.w g5p_no
    cmpi.l #16,d1
    bne.w g5p_no
    cmpi.l #32,d2
    bne.w g5p_no
    bra.w g5p_yes

g5p_restore:
    tst.l G5P_STATE(a4)
    beq.w g5p_yes
    cmpi.l #16,G5P_OLD_ODD(a4)
    bne.w g5p_no
    move.l #1,G5P_STATE(a4)  ; no longer verified, retain retry obligation
    move.l G5P_OLD_ODD(a4),d0
    bsr.w g5p_set_odd
    tst.l d0
    beq.w g5p_no
    bsr.w g5p_get
    tst.l d0
    beq.w g5p_no
    cmpi.l #16,d1
    bne.w g5p_no
    cmp.l G5P_OLD_ODD(a4),d2
    bne.w g5p_no
    clr.l G5P_OLD_ODD(a4)
    clr.l G5P_STATE(a4)
g5p_yes:
    moveq #1,d0
    rts
g5p_no:
    moveq #0,d0
    rts

; Query exact tags and no assumption on unsupported callers.
; D0 boolean, D1 even base, D2 odd base.
g5p_get:
    movem.l d3-d7/a0-a3/a5-a6,-(sp)
    bsr.w m21o_cm
    tst.l d0
    beq.s g5p_get_no
    cmpi.w #48,2(a0)
    bcs.s g5p_get_no
    lea -24(sp),sp
    movea.l sp,a1
    move.l #$80000028,(a1)
    move.l #$6a5a5a5a,4(a1)
    move.l #$80000029,8(a1)
    move.l #$6a5a5a5a,12(a1)
    clr.l 16(a1)
    clr.l 20(a1)
    jsr -708(a6)
    tst.l d0
    bne.s g5p_get_frame_no
    cmpi.l #$8000002c,(sp)
    bne.s g5p_get_frame_no
    cmpi.l #$8000002d,8(sp)
    bne.s g5p_get_frame_no
    move.l 4(sp),d1
    move.l 12(sp),d2
    lea 24(sp),sp
    moveq #1,d0
    bra.s g5p_get_out
g5p_get_frame_no:
    lea 24(sp),sp
g5p_get_no:
    moveq #0,d0
g5p_get_out:
    movem.l (sp)+,d3-d7/a0-a3/a5-a6
    rts

; Single public VideoControl SET, never changes even base or RGB.
; D0 requested odd base, D0 boolean. A4 owner pinned.
g5p_set_odd:
    movem.l d2-d7/a0-a3/a5-a6,-(sp)
    move.l d0,d4
    bsr.w m21o_cm
    tst.l d0
    beq.s g5p_set_no
    cmpi.w #48,2(a0)
    bcs.s g5p_set_no
    lea -16(sp),sp
    movea.l sp,a1
    move.l #$8000002d,(a1)
    move.l d4,4(a1)
    clr.l 8(a1)
    clr.l 12(a1)
    jsr -708(a6)
    lea 16(sp),sp
    tst.l d0
    bne.s g5p_set_no
    moveq #1,d0
    bra.s g5p_set_out
g5p_set_no:
    moveq #0,d0
g5p_set_out:
    movem.l (sp)+,d2-d7/a0-a3/a5-a6
    rts
