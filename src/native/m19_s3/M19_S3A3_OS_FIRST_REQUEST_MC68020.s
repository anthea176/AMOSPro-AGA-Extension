; AGA_NATIVE_MIN_CPU: MC68020
; M19 first real AMOS owner -> P4_BIND -> P4_REQUEST OS Copper transition.
; Private owner action4 (opt-in only); NEVER a public Aga Sprite RC1.
; Requires action3 already constructed independent B UCL from packed bank.
; After calling Intuition the root is quarantined: there is still no
; independent DMA retirement or public logical-record/generation commit.
; NO direct LOF writes, no VBeamPos deadline, no back-buffer overwrite,
; no FreeMem / FreeSprite, no new named allocation or public API token.
;
; Call: A0 borrowed root; A5 owning AMOS; A3 cursor; D1 width16/32/64,
; D2=1 exact authenticated owner proof, D3 upper OS sprite mask.
; 1 means OS accepted *request only* (not public/visible guarantee);
; 0 pre-effect refusal; -211 uncertain/sticky, all resources retained.
; All except D0 preserved, outside Forbid/Disable.
;
AGSP_S3A3_OS_FIRST_REQUEST:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #56,sp
    cmpi.l #1,d2
    bne.w s3x_osr_no
    movea.l a0,a4
    move.l d1,d7
    move.l d3,d5
    moveq #4,d4
    bsr.l s3x_ow_owner
    tst.l d0
    beq.w s3x_osr_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_osr_pending
    cmpi.l #4,S3X_PAIR(a4)
    bne.w s3x_osr_no
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_osr_no
    cmpi.l #3,S3X_READY(a4)
    bne.w s3x_osr_no
    move.l S3X_PAIR+32(a4),d0
    beq.w s3x_osr_no
    moveq #84,d1
    bsr.l s3x_ow_new_span
    tst.l d0
    beq.w s3x_osr_no
    movea.l S3X_PAIR+32(a4),a3
    ; Check B was initialized; CINIT has a real CopList, not A's list.
    tst.l 16(a3)
    beq.w s3x_osr_no
    cmp.l 20(a3),d0
    ; Ignore D0 above: it is the span checker result, not a UCL word.
    move.l 16(a3),d0
    cmp.l 20(a3),d0
    bne.w s3x_osr_no
    move.l 4(a3),d1
    cmp.l d0,d1
    beq.w s3x_osr_no
    ; Copy the existing 56-byte typed pair receipt without any live edit.
    lea S3X_PAIR(a4),a0
    movea.l sp,a1
    moveq #13,d6
s3x_osr_copy:
    move.l (a0)+,(a1)+
    dbra d6,s3x_osr_copy
    lea 12(a3),a0
    move.l a0,32(sp)
    move.l S3X_SWAP+16(a4),36(sp)
    move.l S3X_SWAP+20(a4),40(sp)
    movea.l sp,a5
    movea.l S3X_RESERVED(a4),a6
    cmpi.l #16,d7
    beq.s s3x_osr_w16
    cmpi.l #32,d7
    beq.s s3x_osr_w32
    bsr.l i3c64_s3f_ucl
    bra.s s3x_osr_checked
s3x_osr_w32:
    bsr.l i3c32_s3f_ucl
    bra.s s3x_osr_checked
s3x_osr_w16:
    bsr.l i3c16_s3f_ucl
s3x_osr_checked:
    cmpi.l #1,d0
    bne.w s3x_osr_no
    ; The actual parent P4 verifies active View/LOF, old/new UCLs,
    ; all four pinned streams and a zero P2 context before any mutation.
    movea.l a4,a0
    lea 24(a3),a1
    lea 12(a3),a2
    moveq #1,d0
    bsr.l P4_BIND
    cmpi.l #1,d0
    bne.w s3x_osr_no
    ; P4 bind has now staged a P2 context. No speculative reuse.
    lea 24(a3),a0
    movea.l S3X_SESSION+12(a4),a6
    bsr.l P4_REQUEST
    cmpi.l #1,d0
    bne.s s3x_osr_pending
    ; OS has accepted the handoff; old root witness/public phase still
    ; refer to UCL A, so deliberately quarantine until the new LOF,
    ; logical generation and DMA retirement path are really integrated.
    bset #7,S3X_ALLOC_JOURNAL(a4)
    moveq #1,d0
    bra.s s3x_osr_out
s3x_osr_pending:
    bset #7,S3X_ALLOC_JOURNAL(a4)
    move.l #-211,d0
    bra.s s3x_osr_out
s3x_osr_no:
    moveq #0,d0
s3x_osr_out:
    adda.w #56,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
