; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 dual-UCL owner: build actual detached User Copper list B from
; the already-packed BACK pair, without touching live list A or its streams.
; Production source-only engine stage; NO OS handoff/public command yet.
;
; Call: A0 verified borrowed root, A5 owning AMOS, A3 cursor cache;
;       D1 width16/32/64, D2=1 caller proof, D3 exact OS upper mask.
; 1 B UCL constructed and byte-checked against the detached bank pair;
; 0 pre-effect refusal (no allocation), -211 post-CINIT ambiguity;
; all other registers preserved. Never free A, B, context or CHIP streams.
; The 84-byte allocation at S3X_PAIR+32 is owned by current root.
; A at +0, B at +12, P2 ctx at +24; no new root pointer or token.
; Expects OWNER, 16/32/64 backend and OS_SIDECAR_RETIRE in SAME LIFE.
; This builds CINIT(12), CWAIT14, four SPR0/1 pointer MOVEs, CEND.
; It intentionally does NOT write the active LOF, call P4_BIND/P2_OS,
; change front/swap/generation, or assert DMA retirement.
;
AGSP_S3A3_OS_BUILD_DETACHED_UCL:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #56,sp
    cmpi.l #1,d2
    bne.w s3x_osb_no
    movea.l a0,a4
    move.l d1,d7
    move.l d3,d5
    moveq #3,d4
    bsr.l s3x_ow_owner
    tst.l d0
    beq.w s3x_osb_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_osb_pending
    cmpi.l #4,S3X_PAIR(a4)
    bne.w s3x_osb_no
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_osb_no
    cmpi.l #3,S3X_READY(a4)
    bne.w s3x_osb_no
    ; Check the current A list is exactly the one attached to this Screen.
    movea.l S3X_SESSION+4(a4),a0
    move.l 64(a0),d0
    cmp.l S3X_PAIR+32(a4),d0
    bne.w s3x_osb_no
    move.l S3X_PAIR+32(a4),d0
    beq.w s3x_osb_no
    moveq #84,d1
    bsr.l s3x_ow_new_span
    tst.l d0
    beq.w s3x_osb_no
    movea.l S3X_PAIR+32(a4),a0
    bsr.l i3c16_s3r_os_sidecar_empty
    tst.l d0
    beq.w s3x_osb_no
    ; Shadow the existing 56-byte receipt. Never change root receipt.
    lea S3X_PAIR(a4),a0
    movea.l sp,a1
    moveq #13,d6
s3x_osb_copy:
    move.l (a0)+,(a1)+
    dbra d6,s3x_osb_copy
    movea.l S3X_PAIR+32(a4),a3
    lea 12(a3),a6
    move.l a6,32(sp)
    move.l S3X_SWAP+16(a4),36(sp)
    move.l S3X_SWAP+20(a4),40(sp)
    ; Verify the two packed BACK headers/terminators through real I2g.
    movea.l sp,a0
    moveq #1,d0
    moveq #1,d1
    moveq #4,d6
    bsr.l s3x_backend_dispatch
    cmpi.l #1,d0
    bne.w s3x_osb_no
    ; CINIT may allocate an internal CopList. From here onward, never
    ; return clean refusal or free on any ambiguous result.
    movea.l S3X_RESERVED(a4),a6
    movea.l S3X_PAIR+32(a4),a0
    lea 12(a0),a0
    moveq #12,d0
    jsr -594(a6)
    tst.l d0
    beq.w s3x_osb_pending
    ; Exact natural I2g preparation used in alpha.17; all detached.
    moveq #-30,d0
    moveq #$40,d1
    bsr.w s3x_osb_wait
    move.l #$00dff120,d0
    move.l S3X_SWAP+16(a4),d1
    swap d1
    andi.l #$ffff,d1
    bsr.w s3x_osb_move
    move.l #$00dff122,d0
    move.l S3X_SWAP+16(a4),d1
    andi.l #$ffff,d1
    bsr.w s3x_osb_move
    move.l #$00dff124,d0
    move.l S3X_SWAP+20(a4),d1
    swap d1
    andi.l #$ffff,d1
    bsr.w s3x_osb_move
    move.l #$00dff126,d0
    move.l S3X_SWAP+20(a4),d1
    andi.l #$ffff,d1
    bsr.w s3x_osb_move
    move.l #10000,d0
    move.l #255,d1
    bsr.w s3x_osb_wait
    ; I2g's own exact UCL validator, with only the shadow receipt.
    movea.l sp,a5
    movea.l S3X_RESERVED(a4),a6
    cmpi.l #16,d7
    beq.s s3x_osb_check16
    cmpi.l #32,d7
    beq.s s3x_osb_check32
    bsr.l i3c64_s3f_ucl
    bra.s s3x_osb_checked
s3x_osb_check32:
    bsr.l i3c32_s3f_ucl
    bra.s s3x_osb_checked
s3x_osb_check16:
    bsr.l i3c16_s3f_ucl
s3x_osb_checked:
    cmpi.l #1,d0
    bne.s s3x_osb_pending
    moveq #1,d0
    bra.s s3x_osb_out
s3x_osb_pending:
    bset #7,S3X_ALLOC_JOURNAL(a4)
    move.l #-211,d0
    bra.s s3x_osb_out
s3x_osb_no:
    moveq #0,d0
s3x_osb_out:
    adda.w #56,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3x_osb_wait:
    movea.l S3X_PAIR+32(a4),a1
    lea 12(a1),a1
    movea.l S3X_RESERVED(a4),a6
    jsr -378(a6)
    movea.l S3X_PAIR+32(a4),a1
    lea 12(a1),a1
    jsr -366(a6)
    rts

s3x_osb_move:
    movea.l S3X_PAIR+32(a4),a1
    lea 12(a1),a1
    movea.l S3X_RESERVED(a4),a6
    jsr -372(a6)
    movea.l S3X_PAIR+32(a4),a1
    lea 12(a1),a1
    jsr -366(a6)
    rts
    even
