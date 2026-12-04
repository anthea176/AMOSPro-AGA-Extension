; AGA_NATIVE_MIN_CPU: MC68020
; I3c.2b.1 PRIVATE DETACHED allocation only; not linked to the AMOS Lib.
; Source provenance: I2g width/size contract 9e5899a99ef09de10129a1eb1f09aa19e3c4b2ad,
; P12 allocation/CHIP span 639d542c81c4aa0d80ab07fd74b3d2417c57297d.
; Include after the v14 S3X_* equates. No second named allocation.
; A0 exact authenticated, borrowed v14 root, A5 owning AMOS context.
; D0=0 allocate, 1 abort BEFORE any Get/fuse/DMA/publication.
; D1=16/32/64, D2=1 caller proof: exact root extent, lifetime owner,
; all existing upper receipts/width valid, no low object or pending
; operations, and no stream has ever been exposed to any DMA producer.
; D0=1 accepted, 0 clean refusal, -211 uncertain (retain, no retry/free).
; D1-D7/A0-A6 preserved. Semaphore held by caller; no Forbid or Disable.
; Journal at formerly reserved +1844: 0 empty, 16/32/64 detached-ready,
; high bit = transaction/quarantine; set BEFORE effects. Four exact
; AllocMem pointers recorded at S3X_SWAP+8..20, front at S3X_PAIR+36/40.
; No implicit reservation, UCL allocation, descriptor or activation.
; An abort never operates on a published pair, even if width is correct.
S3X_ALLOC_JOURNAL equ S3X_RESERVED+4

AGSP_S3A3_DETACHED_BANKS:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d2
    bne.w s3x_da_no
    cmpi.l #1,d0
    bhi.w s3x_da_no
    move.l d0,d4
    move.l d1,d7
    move.l #4096,d6
    cmpi.l #16,d7
    beq.s s3x_da_width
    cmpi.l #32,d7
    beq.s s3x_da_width
    cmpi.l #64,d7
    bne.w s3x_da_no
    move.l #8192,d6
s3x_da_width:
    move.l d7,d5
    lsr.l #3,d5
    subq.l #1,d5
    movea.l a0,a4
    bsr.w s3x_da_guard
    tst.l d0
    beq.w s3x_da_no
    move.l S3X_ALLOC_JOURNAL(a4),d0
    bmi.w s3x_da_pending
    tst.l d4
    bne.w s3x_da_abort
    tst.l d0
    bne.w s3x_da_no
    bsr.w s3x_da_all_empty
    tst.l d0
    beq.w s3x_da_no
    move.l d7,d0
    ori.l #$80000000,d0
    move.l d0,S3X_ALLOC_JOURNAL(a4)
    lea S3X_SWAP+8(a4),a3
    moveq #3,d3
s3x_da_alloc_next:
    move.l d6,d0
    move.l #$10002,d1            ; MEMF_CHIP | MEMF_CLEAR
    jsr -198(a6)                 ; AllocMem
    move.l d0,(a3)               ; record result before checking it
    beq.w s3x_da_oom
    bsr.w s3x_da_span
    tst.l d0
    beq.w s3x_da_pending         ; never free an ambiguous allocation
    addq.l #4,a3
    dbra d3,s3x_da_alloc_next
    lea S3X_PAIR(a4),a0
    move.l a0,S3X_SWAP+4(a4)
    move.l S3X_SWAP+8(a4),S3X_PAIR+36(a4)
    move.l S3X_SWAP+12(a4),S3X_PAIR+40(a4)
    move.l d7,S3X_ALLOC_JOURNAL(a4)
    bra.w s3x_da_yes

s3x_da_abort:
    tst.l d0
    bne.s s3x_da_abort_owned
    bsr.w s3x_da_all_empty       ; idempotent only for a truly empty receipt
    bra.w s3x_da_out
s3x_da_abort_owned:
    cmp.l d7,d0
    bne.w s3x_da_no              ; never infer a FreeMem size from the caller
    bsr.w s3x_da_unpublished
    tst.l d0
    beq.w s3x_da_no
    ; Check every exact span before the FIRST FreeMem.
    lea S3X_SWAP+8(a4),a3
    moveq #3,d3
s3x_da_validate_next:
    bsr.w s3x_da_span
    tst.l d0
    beq.w s3x_da_bad_owned
    addq.l #4,a3
    dbra d3,s3x_da_validate_next
    bset #7,S3X_ALLOC_JOURNAL(a4) ; high byte of big-endian LONG
    clr.l S3X_SWAP+4(a4)
    clr.l S3X_PAIR+36(a4)
    clr.l S3X_PAIR+40(a4)
    bsr.w s3x_da_free
    bra.w s3x_da_yes
s3x_da_bad_owned:
    bset #7,S3X_ALLOC_JOURNAL(a4)
    bra.w s3x_da_pending

s3x_da_oom:
    ; Only the successful, validated and never-published prefix exists.
    ; Journal is still pending. No pointers to either bank have escaped.
    bsr.w s3x_da_free
    bra.w s3x_da_no
s3x_da_free:
    lea S3X_SWAP+8(a4),a3
    moveq #3,d3
s3x_da_free_next:
    move.l (a3),d0
    beq.s s3x_da_free_skip
    movea.l d0,a1
    move.l d6,d0
    jsr -210(a6)                 ; FreeMem, exact original pointer/size
    clr.l (a3)                   ; pending prevents a repeated uncertain free
s3x_da_free_skip:
    addq.l #4,a3
    dbra d3,s3x_da_free_next
    clr.l S3X_ALLOC_JOURNAL(a4)
    rts

; A3 current journal entry, A4 root, D5 alignment mask, D6 bytes.
; All earlier entries have passed this same proof. Check the full
; half-open interval against the named allocation and every earlier bank.
; TypeOfMem endpoints corroborate actual fresh AllocMem, not ownership.
s3x_da_span:
    move.l (a3),d2
    beq.w s3x_da_no_span
    move.l d2,d0
    and.l d5,d0
    bne.w s3x_da_no_span
    move.l d2,d1
    add.l d6,d1
    bcs.w s3x_da_no_span
    lea -56(a4),a0
    cmp.l a0,d1
    bls.s s3x_da_peers
    lea S3X_ROOT_BYTES(a4),a0
    cmp.l a0,d2
    bcs.w s3x_da_no_span
s3x_da_peers:
    lea S3X_SWAP+8(a4),a0
s3x_da_peer:
    cmpa.l a3,a0
    beq.s s3x_da_chip
    move.l (a0)+,d0
    cmp.l d0,d1
    bls.s s3x_da_peer
    add.l d6,d0
    bcs.w s3x_da_no_span
    cmp.l d0,d2
    bcc.s s3x_da_peer
    bra.w s3x_da_no_span
s3x_da_chip:
    movea.l d2,a1
    jsr -534(a6)
    btst #1,d0
    beq.s s3x_da_no_span
    move.l d2,d0
    add.l d6,d0
    subq.l #1,d0
    movea.l d0,a1
    jsr -534(a6)
    btst #1,d0
    beq.s s3x_da_no_span
    moveq #1,d0
    rts
s3x_da_no_span:
    moveq #0,d0
    rts

; No pair state, UCL, neutral descriptor, witness, publication phase,
; generation or lease may exist yet. Only the exact four detached
; pointers and pair identity are accepted by the abort entry.
s3x_da_unpublished:
    lea S3X_PAIR(a4),a0
    moveq #8,d0
    bsr.w s3x_da_zero
    tst.l d0
    beq.w s3x_da_guard_no
    lea S3X_PAIR+44(a4),a0
    moveq #18,d0
    bsr.w s3x_da_zero
    tst.l d0
    beq.w s3x_da_guard_no
    tst.l S3X_SWAP(a4)
    bne.w s3x_da_guard_no
    lea S3X_SWAP+24(a4),a0
    moveq #4,d0
    bsr.w s3x_da_zero
    tst.l d0
    beq.w s3x_da_guard_no
    lea S3X_PAIR(a4),a0
    cmpa.l S3X_SWAP+4(a4),a0
    bne.w s3x_da_guard_no
    move.l S3X_PAIR+36(a4),d0
    cmp.l S3X_SWAP+8(a4),d0
    bne.w s3x_da_guard_no
    move.l S3X_PAIR+40(a4),d0
    cmp.l S3X_SWAP+12(a4),d0
    bne.w s3x_da_guard_no
    moveq #1,d0
    rts
s3x_da_all_empty:
    lea S3X_PAIR(a4),a0
    moveq #(S3X_RESERVED-S3X_PAIR)/4-1,d0
    bra.s s3x_da_zero
s3x_da_zero:
    tst.l (a0)+
    bne.s s3x_da_guard_no
    dbra d0,s3x_da_zero
    moveq #1,d0
    rts

; Caller must already have authenticated this whole named allocation.
; The following checks are not a substitute for Enter or a real context
; witness. They prevent accidental use of the wrong owner/schema/lifetime.
s3x_da_guard:
    move.l a4,d0
    cmpi.l #56,d0
    bcs.w s3x_da_guard_no
    btst #0,d0
    bne.w s3x_da_guard_no
    addi.l #S3X_ROOT_BYTES,d0
    bcs.w s3x_da_guard_no
    cmpi.l #$41475350,-8(a4)
    bne.w s3x_da_guard_no
    cmpi.l #$000e0854,-4(a4)
    bne.w s3x_da_guard_no
    move.l 16(a4),d0
    beq.w s3x_da_guard_no
    cmp.l -16(a4),d0
    bne.w s3x_da_guard_no
    cmp.l 48(a4),d0
    bne.w s3x_da_guard_no
    cmpi.w #1,-42(a4)
    bne.w s3x_da_guard_no
    cmpa.l 4(a4),a5
    bne.w s3x_da_guard_no
    move.l a5,d0
    beq.w s3x_da_guard_no
    btst #0,d0
    bne.w s3x_da_guard_no
    movea.l 456(a5),a2
    cmpa.l 8(a4),a2
    bne.w s3x_da_guard_no
    move.l a2,d0
    beq.w s3x_da_guard_no
    btst #0,d0
    bne.w s3x_da_guard_no
    cmpi.l #2,S3X_SESSION(a4)
    bne.w s3x_da_guard_no
    move.l S3X_CURSOR(a4),d0
    cmpi.l #1,d0
    beq.s s3x_da_cursor_ok
    cmpi.l #2,d0
    bne.w s3x_da_guard_no
s3x_da_cursor_ok:
    move.l S3X_SESSION+4(a4),d0
    beq.w s3x_da_guard_no
    cmp.l 12(a4),d0
    bne.w s3x_da_guard_no
    cmp.l (a2),d0
    bne.w s3x_da_guard_no
    move.l S3X_SESSION+8(a4),d0
    beq.w s3x_da_guard_no
    cmp.l 36(a2),d0
    bne.w s3x_da_guard_no
    move.l S3X_SESSION+12(a4),d0
    beq.w s3x_da_guard_no
    cmp.l 4(a2),d0
    bne.w s3x_da_guard_no
    move.l S3X_RESERVED(a4),d0
    beq.w s3x_da_guard_no
    cmp.l 8(a2),d0
    bne.w s3x_da_guard_no
    cmpi.l #6,(a4)
    bhi.w s3x_da_guard_no
    lea 52+6*228(a4),a0
    moveq #56,d0
    bsr.w s3x_da_zero
    tst.l d0
    beq.w s3x_da_guard_no
    lea S3X_SLOT0(a4),a0
    moveq #56,d0
    bsr.w s3x_da_zero
    tst.l d0
    beq.w s3x_da_guard_no
    movea.l 4.w,a6
    move.l a6,d0
    beq.s s3x_da_guard_no
    btst #0,d0
    bne.s s3x_da_guard_no
    cmpi.w #39,20(a6)
    bcs.s s3x_da_guard_no
    cmpi.w #534,16(a6)
    bcs.s s3x_da_guard_no
    moveq #1,d0
    rts
s3x_da_guard_no:
    moveq #0,d0
    rts
s3x_da_yes:
    moveq #1,d0
    bra.s s3x_da_out
s3x_da_no:
    moveq #0,d0
    bra.s s3x_da_out
s3x_da_pending:
    move.l #-211,d0
s3x_da_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
