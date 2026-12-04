; AGA_NATIVE_MIN_CPU: MC68020
; Private frame transaction on the qualified I3c-lease image
; SHA256 0e84684bdfe4cdfd04d8448a654b96537cbbbbf11d8967b8a1937cd6c4fc97a5.
; I2f geometry / I2e.3 pack / I2h publication are unchanged.
; A0 borrowed v14 root, A3 exact cursor cache, A5 owning AMOS.
; D0 0 prepare+publish, 1 retry publication ONLY; D1 width, D2 proof1,
; D3 exact upper OS mask. A1 immutable pinned 52-byte frame for action0.
; Frame: LONG mode 2 (two simple) or 4 (one attached), then two
; 24-byte descriptors: visible(0/1), y, height, calibrated raw x,
; body pointer, exact body bytes (width/4*height). Even hidden
; descriptors need a valid body span/geometry; source not read if hidden.
; Attached descriptors MUST agree on the first four LONGs.
; Caller proves upper receipts, palette/mode, private V40 screen,
; immutable staging spans disjoint from all other live objects/code/
; stack and no competing IRQ writer; task-level borrow held throughout.
; READY 1 grants pack; 2 consumed, 3 packed but not published.
; On success I2h phase2, READY2, old bank pinned until lease reclaim.
; Clean pre-write raster refusal leaves READY3; retry never repacks.
; Partial pack / uncertain publication or post-check: sticky -211.
; No logical records, AMOS hooks, screen swaps, allocations or frees.
; Forbid around checks and bounded detached CPU packing, not WaitTOF.
; All except D0 preserved.
S3X_FR_PACK0 equ 52
S3X_FR_PACK1 equ 96
S3X_FR_PLAN equ 140
S3X_FR_INPUT equ 184
S3X_FR_BYTES equ 188

AGSP_S3A3_FRAME:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #S3X_FR_BYTES,sp
    move.l a1,S3X_FR_INPUT(sp)
    cmpi.l #1,d0
    bhi.w s3x_fr_no
    move.l d0,d4
    addq.l #2,d4                ; noninitial lease guard
    cmpi.l #1,d2
    bne.w s3x_fr_no
    move.l d1,d7
    cmpi.l #16,d7
    beq.s s3x_fr_width
    cmpi.l #32,d7
    beq.s s3x_fr_width
    cmpi.l #64,d7
    bne.w s3x_fr_no
s3x_fr_width:
    move.l d3,d5
    andi.l #$ffffff03,d3
    bne.w s3x_fr_no
    movea.l a0,a4
    bsr.l s3x_ow_owner
    tst.l d0
    beq.w s3x_fr_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_fr_pending
    movea.l sp,a2
    bsr.l i3c16_s3f_lock
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_fr_unlock_no
    move.l S3X_SWAP+28(a4),d0
    cmp.l S3X_SAFEGEN(a4),d0
    bne.w s3x_fr_unlock_no
    cmpi.l #-1,d0
    beq.w s3x_fr_unlock_no
    cmpi.l #3,d4
    beq.w s3x_fr_try
    cmpi.l #1,S3X_READY(a4)
    bne.w s3x_fr_unlock_no
    bsr.l s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_fr_unlock
    ; Snapshot the two immutable descriptors before any bank write.
    move.l S3X_FR_INPUT(a2),d0
    moveq #52,d1
    bsr.l s3x_ow_new_span
    tst.l d0
    beq.w s3x_fr_unlock_no
    move.l S3X_FR_INPUT(a2),d0
    moveq #52,d1
    move.l a2,d2
    move.l #S3X_FR_BYTES,d3
    bsr.l s3x_ow_disjoint
    tst.l d0
    beq.w s3x_fr_unlock_no
    movea.l S3X_FR_INPUT(a2),a0
    movea.l a2,a1
    moveq #12,d0
s3x_fr_copy:
    move.l (a0)+,(a1)+
    dbra d0,s3x_fr_copy
    cmpi.l #2,(a2)
    beq.s s3x_fr_geometry
    cmpi.l #4,(a2)
    bne.w s3x_fr_unlock_no
    lea 4(a2),a0
    lea 28(a2),a1
    moveq #3,d0
s3x_fr_attach_geometry:
    cmpm.l (a0)+,(a1)+
    bne.w s3x_fr_unlock_no
    dbra d0,s3x_fr_attach_geometry
s3x_fr_geometry:
    move.l S3X_SWAP+24(a4),d0
    eori.l #1,d0
    lea S3X_SWAP+8(a4),a0
    move.l (a0,d0.l*8),d2
    lea 4(a2),a6
    lea S3X_FR_PACK0(a2),a1
    bsr.w s3x_fr_build
    tst.l d0
    beq.w s3x_fr_unlock_no
    move.l S3X_SWAP+24(a4),d0
    eori.l #1,d0
    lea S3X_SWAP+8(a4),a0
    move.l 4(a0,d0.l*8),d2
    lea 28(a2),a6
    lea S3X_FR_PACK1(a2),a1
    bsr.w s3x_fr_build
    tst.l d0
    beq.w s3x_fr_unlock_no
    ; No cross-source alias: both source spans already verified.
    move.l S3X_FR_PACK0+20(a2),d0
    move.l S3X_FR_PACK0+36(a2),d1
    move.l S3X_FR_PACK1+20(a2),d2
    move.l S3X_FR_PACK1+36(a2),d3
    bsr.l s3x_ow_disjoint
    tst.l d0
    beq.w s3x_fr_unlock_no
    cmpi.l #4,(a2)
    bne.s s3x_fr_pack_guard
    move.l #4,S3X_FR_PACK0+8(a2)
    move.l S3X_FR_PACK1+20(a2),S3X_FR_PACK0+24(a2)
    move.l S3X_FR_PACK1+28(a2),S3X_FR_PACK0+32(a2)
s3x_fr_pack_guard:
    ; Renew proof after request validation, still under the same lock.
    bsr.l s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_fr_unlock
    cmpi.l #1,S3X_READY(a4)
    bne.w s3x_fr_unlock_no
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_fr_unlock_no
    move.l S3X_SWAP+28(a4),d0
    cmp.l S3X_SAFEGEN(a4),d0
    bne.w s3x_fr_unlock_no
    move.l #2,S3X_READY(a4)      ; consume BEFORE first detached write
    lea S3X_FR_PACK0(a2),a0
    moveq #1,d0
    moveq #6,d6
    bsr.l s3x_backend_dispatch
    cmpi.l #1,d0
    bne.w s3x_fr_unlock_quarantine
    cmpi.l #4,(a2)
    beq.s s3x_fr_packed
    lea S3X_FR_PACK1(a2),a0
    moveq #1,d0
    moveq #6,d6
    bsr.l s3x_backend_dispatch
    cmpi.l #1,d0
    bne.w s3x_fr_unlock_quarantine
s3x_fr_packed:
    move.l #3,S3X_READY(a4)
s3x_fr_try:
    cmpi.l #3,S3X_READY(a4)
    bne.w s3x_fr_unlock_no
    bsr.l s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_fr_unlock
    bsr.l i3c16_s3f_unlock
    ; I2h itself rechecks the full witness and applies only the
    ; approved eight WORD operands. WaitTOF outside task Forbid.
    moveq #1,d0
    moveq #1,d1
    bsr.l s3x_ow_swap_call
    cmpi.l #-211,d0
    beq.w s3x_fr_quarantine
    cmpi.l #1,d0
    bne.w s3x_fr_out           ; no write: keep packed bank for retry
    bsr.l i3c16_s3f_lock
    bsr.l s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_fr_unlock_quarantine
    cmpi.l #2,S3X_SWAP(a4)
    bne.w s3x_fr_unlock_quarantine
    cmpi.l #3,S3X_READY(a4)
    bne.w s3x_fr_unlock_quarantine
    move.l S3X_SAFEGEN(a4),d0
    addq.l #1,d0
    beq.w s3x_fr_unlock_quarantine
    cmp.l S3X_SWAP+28(a4),d0
    bne.w s3x_fr_unlock_quarantine
    move.l #2,S3X_READY(a4)      ; only now eligible for fenced reclaim
    moveq #1,d0
    bra.w s3x_fr_unlock
s3x_fr_unlock_quarantine:
    bset #7,S3X_ALLOC_JOURNAL(a4)
    move.l #-211,d0
    bra.s s3x_fr_unlock
s3x_fr_unlock_no:
    moveq #0,d0
s3x_fr_unlock:
    bsr.l i3c16_s3f_unlock
    bra.s s3x_fr_out
s3x_fr_quarantine:
    bset #7,S3X_ALLOC_JOURNAL(a4)
s3x_fr_pending:
    move.l #-211,d0
    bra.s s3x_fr_out
s3x_fr_no:
    moveq #0,d0
s3x_fr_out:
    adda.w #S3X_FR_BYTES,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Build ONE complete simple I2k request on the private stack.
; A6 descriptor, A1 output44, D2 exact detached destination.
; Check all source extents, size, visibility, geometry before returning.
; D0 boolean, all other registers preserved. No sprite bank write.
s3x_fr_build:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d7,(a1)
    move.l 8(a6),d0
    beq.w s3x_fr_build_no
    cmpi.l #256,d0
    bhi.w s3x_fr_build_no
    move.l d0,4(a1)
    move.l #2,8(a1)
    move.l (a6),d1
    cmpi.l #1,d1
    bhi.w s3x_fr_build_no
    move.l d1,12(a1)
    clr.l 16(a1)
    move.l 16(a6),20(a1)
    clr.l 24(a1)
    move.l d2,28(a1)
    clr.l 32(a1)
    move.l d7,d1
    lsr.l #2,d1
    mulu.w d0,d1
    cmp.l 20(a6),d1
    bne.w s3x_fr_build_no
    move.l d1,36(a1)
    move.l #4096,40(a1)
    cmpi.l #64,d7
    bne.s s3x_fr_build_span
    move.l #8192,40(a1)
s3x_fr_build_span:
    move.l 20(a1),d0
    bsr.l s3x_ow_new_span
    tst.l d0
    beq.w s3x_fr_build_no
    move.l 20(a1),d0
    move.l 36(a1),d1
    move.l a2,d2
    move.l #S3X_FR_BYTES,d3
    bsr.l s3x_ow_disjoint
    tst.l d0
    beq.w s3x_fr_build_no
    lea S3X_FR_PLAN(a2),a0
    move.l S3X_PAIR+44(a4),(a0)
    clr.l 4(a0)
    move.l #256,8(a0)
    move.l #2,12(a0)
    move.l 4(a6),16(a0)
    move.l 8(a6),20(a0)
    move.l 12(a6),24(a0)
    moveq #1,d0
    moveq #5,d6
    bsr.l s3x_backend_dispatch
    cmpi.l #1,d0
    bne.s s3x_fr_build_no
    tst.l 12(a1)
    beq.s s3x_fr_build_yes
    move.l 40(a0),16(a1)
s3x_fr_build_yes:
    moveq #1,d0
    bra.s s3x_fr_build_out
s3x_fr_build_no:
    moveq #0,d0
s3x_fr_build_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
