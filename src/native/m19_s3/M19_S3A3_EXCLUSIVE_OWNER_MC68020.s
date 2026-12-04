; AGA_NATIVE_MIN_CPU: MC68020
; Final integration block: actual private pair lifetime inside v14.
; Calls the already-qualified detached allocator, I2g/I2h width dispatch
; and P12 API sequence. No public activation or new named registry.
; A0 exact root under Enter/Leave, A5 owner AMOS, A3 exact legacy cache.
; D0 0 acquire empty pair, 1 retire live, 2 dispose after real Close.
; D1 common width, D3 exact OS upper owned mask (bits 2..7).
; D2=1 exact caller proof for 0/1, =2 for 2 (actual CloseScreen success,
; no selectable alternate DMA list, DB drained, all records retired).
; Caller owns the validated upper registry, palette, context, allocation
; extents and cache provenance; no code pointer retained in any receipt.
; D0 1 complete, 0 clean refusal, -211 uncertain, no blind retry.
; Preserves D1-D7/A0-A6. Never Get/FreeSprite(0). No direct custom write.
; Initial pair is hidden; READY remains 0 until the P11 lease guard
; is integrated. No public sprite record is committed by this service.
; Journal bit31 is sticky on any unproved allocation or publication.
; Source refs: P12 639d542c81c4aa0d80ab07fd74b3d2417c57297d,
; I2g 9e589a99ef09de10129a1eb1f09aa19e3c4b2ad,
; I2h 1bee2dee9ce845167f14382049653874490cd0b4.
AGSP_S3A3_OWNER:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d0,d4
    cmpi.l #2,d4
    bhi.w s3x_ow_no
    moveq #1,d0
    cmpi.l #2,d4
    bne.s s3x_ow_proof
    moveq #2,d0
s3x_ow_proof:
    cmp.l d0,d2
    bne.w s3x_ow_no
    move.l d1,d7
    cmpi.l #16,d7
    beq.s s3x_ow_width
    cmpi.l #32,d7
    beq.s s3x_ow_width
    cmpi.l #64,d7
    bne.w s3x_ow_no
s3x_ow_width:
    move.l d3,d5
    andi.l #$ffffff03,d3
    bne.w s3x_ow_no
    movea.l a0,a4
    bsr.w s3x_ow_owner
    tst.l d0
    beq.w s3x_ow_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_ow_pending
    tst.l d4
    bne.w s3x_ow_retirement

    ; All effectful allocation remains inside this authenticated borrow.
    ; Existing detached guard also checks both low records are empty.
    bsr.w s3x_da_guard
    tst.l d0
    beq.w s3x_ow_no
    bsr.w s3x_ow_cursor
    tst.l d0
    beq.w s3x_ow_no
    movea.l S3X_RESERVED(a4),a6
    cmpi.w #1032,16(a6)
    bcs.w s3x_ow_no
    move.l S3X_SESSION+4(a4),d0
    moveq #86,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_ow_no
    movea.l S3X_SESSION+4(a4),a0
    tst.l 64(a0)                 ; Screen.ViewPort.UCopIns
    bne.w s3x_ow_no
    movea.l a4,a0
    moveq #0,d0
    move.l d7,d1
    moveq #1,d2
    bsr.w AGSP_S3A3_DETACHED_BANKS
    cmpi.l #1,d0
    bne.w s3x_ow_out
    ; Journal BEFORE any new resource or OS call, including void calls.
    bset #7,S3X_ALLOC_JOURNAL(a4)
    lea S3X_PAIR(a4),a0
    move.l S3X_RESERVED(a4),4(a0)
    move.l S3X_SESSION+12(a4),8(a0)
    move.l S3X_SESSION+4(a4),12(a0)
    movea.l 12(a0),a1
    lea 44(a1),a1
    move.l a1,16(a0)
    move.l d5,28(a0)
    movea.l 4.w,a6
    moveq #12,d0
    move.l #$10001,d1            ; MEMF_PUBLIC | MEMF_CLEAR
    jsr -198(a6)
    move.l d0,S3X_PAIR+32(a4)
    beq.w s3x_ow_clean
    moveq #12,d1
    bsr.w s3x_ow_new_span
    tst.l d0
    beq.w s3x_ow_pending
    movea.l S3X_RESERVED(a4),a6
    ; Same InitBitMap/AllocSpriteDataA contract as P12, four all-zero
    ; planes and width tag; private stack BitMap and tags, no mutable
    ; native global pointer. The zero plane covers 64x16 at most.
    lea -56(sp),sp
    movea.l sp,a0
    moveq #13,d0
s3x_ow_bm_zero:
    clr.l (a0)+
    dbra d0,s3x_ow_bm_zero
    movea.l sp,a0
    moveq #4,d0
    move.l d7,d1
    moveq #16,d2
    jsr -390(a6)
    move.l d7,d0
    lsr.l #3,d0
    cmp.w (sp),d0
    bne.w s3x_ow_bm_fail
    cmpi.w #16,2(sp)
    bne.w s3x_ow_bm_fail
    cmpi.b #4,5(sp)
    bne.w s3x_ow_bm_fail
    lea s3x_ow_zero_plane(pc),a0
    move.l a0,8(sp)
    move.l a0,12(sp)
    move.l a0,16(sp)
    move.l a0,20(sp)
    move.l #$81000000,40(sp)
    move.l d7,44(sp)
    lea 40(sp),a1
    movea.l sp,a2
    jsr -1020(a6)
    lea 56(sp),sp
    movea.l 456(a5),a2
    move.l d0,S3X_PAIR+20(a4)
    beq.w s3x_ow_clean
    moveq #16,d1
    bsr.w s3x_ow_new_span
    tst.l d0
    beq.w s3x_ow_pending
    movea.l S3X_PAIR+20(a4),a0
    cmpi.w #16,4(a0)
    bne.w s3x_ow_pending
    move.l d7,d0
    lsr.l #4,d0
    cmp.w 12(a0),d0
    bne.w s3x_ow_pending
    move.l (a0),d0
    move.l d0,S3X_PAIR+24(a4)
    move.l d7,d1
    lsr.l #3,d1
    subq.l #1,d1
    and.l d0,d1
    bne.w s3x_ow_pending
    move.l d7,d1
    lsr.l #2,d1
    mulu.w #18,d1
    bsr.w s3x_ow_new_span
    btst #1,d0
    beq.w s3x_ow_pending
    ; New descriptor, data and UCL must also be pairwise disjoint.
    move.l S3X_PAIR+24(a4),d0
    move.l d7,d1
    lsr.l #2,d1
    mulu.w #18,d1
    move.l S3X_PAIR+20(a4),d2
    moveq #16,d3
    bsr.w s3x_ow_disjoint
    tst.l d0
    beq.w s3x_ow_pending
    move.l S3X_PAIR+20(a4),d0
    moveq #16,d1
    move.l S3X_PAIR+32(a4),d2
    moveq #12,d3
    bsr.w s3x_ow_disjoint
    tst.l d0
    beq.w s3x_ow_pending
    move.l S3X_PAIR+24(a4),d0
    move.l d7,d1
    lsr.l #2,d1
    mulu.w #18,d1
    move.l S3X_PAIR+32(a4),d2
    moveq #12,d3
    bsr.w s3x_ow_disjoint
    tst.l d0
    beq.w s3x_ow_pending
    ; Match the qualified P12 / s3f_ctx_blank contract: POS/CTL
    ; may be initialized by graphics.library. Only nonattached headers,
    ; all 16 pixel rows and the terminating row must be neutral.
    movea.l S3X_PAIR+24(a4),a0
    btst #7,3(a0)
    bne.w s3x_ow_pending
    move.l d7,d1
    lsr.l #3,d1
    btst #7,1(a0,d1.l)
    bne.w s3x_ow_pending
    add.l d1,d1
    adda.l d1,a0
    move.l d7,d0
    lsr.l #4,d0
    mulu.w #17,d0
    subq.w #1,d0
s3x_ow_blank:
    tst.l (a0)+
    bne.w s3x_ow_pending
    dbra d0,s3x_ow_blank
    ; I2g Get (1). A returned zero with state0 is an authenticated
    ; clean refusal; all ambiguous results retain the entire journal.
    moveq #1,d0
    moveq #0,d6
    bsr.w s3x_ow_pair_call
    cmpi.l #1,d0
    beq.s s3x_ow_got
    tst.l d0
    bne.w s3x_ow_pending
    tst.l S3X_PAIR(a4)
    bne.w s3x_ow_pending
    bra.w s3x_ow_clean
s3x_ow_got:
    ; P12 reapply after width negotiation using the exact legacy buffer.
    ; No second cursor allocation, no private Intuition field writes.
    movea.l S3X_SESSION+12(a4),a6
    movea.l S3X_SESSION+8(a4),a0
    movea.l (a3),a1
    moveq #16,d0
    moveq #16,d1
    moveq #0,d2
    moveq #0,d3
    jsr -270(a6)
    movea.l S3X_RESERVED(a4),a6
    jsr -270(a6)
    jsr -270(a6)
    bsr.w s3x_ow_cursor
    tst.l d0
    beq.w s3x_ow_pending
    moveq #2,d0
    moveq #0,d6
    bsr.w s3x_ow_pair_call
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    cmpi.l #44,S3X_PAIR+44(a4)
    bne.w s3x_ow_pending
    ; Both fresh CHIP banks are zero. I2g validates the full hidden
    ; streams; construct only the private UCL and fuse it through OS.
    moveq #1,d0
    moveq #2,d6
    bsr.w s3x_ow_pair_call
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    moveq #3,d0
    moveq #0,d6
    bsr.w s3x_ow_pair_call
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    moveq #0,d0
    moveq #1,d6
    bsr.w s3x_ow_context_call
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    moveq #0,d0
    moveq #1,d1
    bsr.w s3x_ow_swap_call
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    move.l d7,S3X_ALLOC_JOURNAL(a4)
    ; No lease or logical record yet; the exact P11/P12 caller owns
    ; future pack/publication proof. Initial hidden pair is live.
    bra.w s3x_ow_yes
s3x_ow_bm_fail:
    lea 56(sp),sp
    movea.l 456(a5),a2
    bra.w s3x_ow_clean

s3x_ow_retirement:
    cmp.l S3X_ALLOC_JOURNAL(a4),d7
    bne.w s3x_ow_no
    cmp.l S3X_PAIR+28(a4),d5
    bne.w s3x_ow_no
    cmpi.l #1,d4
    bne.w s3x_ow_closed
    cmpi.l #10,S3X_PAIR(a4)
    beq.w s3x_ow_yes             ; idempotent after proven live retirement
    cmpi.l #4,S3X_PAIR(a4)
    bne.w s3x_ow_pending
    bsr.w s3x_da_guard
    tst.l d0
    beq.w s3x_ow_no
    move.l S3X_SWAP(a4),d0
    cmpi.l #1,d0
    bcs.w s3x_ow_no
    cmpi.l #2,d0
    bhi.w s3x_ow_pending
    bset #7,S3X_ALLOC_JOURNAL(a4)
    clr.l S3X_READY(a4)
    moveq #1,d0
    moveq #1,d1
    moveq #1,d2
    moveq #0,d3
    moveq #3,d6
    lea S3X_PAIR(a4),a0
    bsr.l s3x_backend_dispatch
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    cmpi.l #10,S3X_PAIR(a4)
    bne.w s3x_ow_pending
    move.l d7,S3X_ALLOC_JOURNAL(a4)
    bra.w s3x_ow_yes
s3x_ow_closed:
    ; D2=2 caller proves the actual CloseScreen BOOL and fences.
    ; Never dereference the old Screen or Window here. Legacy State
    ; still carries the old Screen identity until its cleanup runs.
    tst.l 36(a2)
    bne.w s3x_ow_no
    tst.l 32(a2)
    bne.w s3x_ow_no
    cmpi.l #10,S3X_PAIR(a4)
    bne.w s3x_ow_no
    move.l S3X_SWAP(a4),d0
    cmpi.l #1,d0
    bcs.w s3x_ow_no
    cmpi.l #2,d0
    bhi.w s3x_ow_pending
    bset #7,S3X_ALLOC_JOURNAL(a4)
    moveq #2,d0
    moveq #2,d1
    moveq #1,d2
    moveq #0,d3
    moveq #3,d6
    lea S3X_PAIR(a4),a0
    bsr.l s3x_backend_dispatch
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    moveq #3,d0
    moveq #3,d1
    moveq #1,d2
    bsr.w s3x_ow_swap_call
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    lea S3X_PAIR(a4),a0
    moveq #(S3X_RESERVED-S3X_PAIR)/4-1,d0
s3x_ow_closed_zero:
    clr.l (a0)+
    dbra d0,s3x_ow_closed_zero
    clr.l S3X_ALLOC_JOURNAL(a4)
    bra.w s3x_ow_yes

; Clean rollback before any acquired reservation. All nonzero resources
; reaching here are exact fresh allocations with validated extents.
; No rollback is attempted after a pending Get, CINIT or fusion result.
s3x_ow_clean:
    move.l S3X_PAIR+20(a4),d0
    beq.s s3x_ow_clean_ucl
    movea.l d0,a2
    movea.l S3X_RESERVED(a4),a6
    jsr -1032(a6)
s3x_ow_clean_ucl:
    move.l S3X_PAIR+32(a4),d0
    beq.s s3x_ow_clean_receipt
    movea.l d0,a1
    moveq #12,d0
    movea.l 4.w,a6
    jsr -210(a6)
s3x_ow_clean_receipt:
    lea S3X_PAIR(a4),a0
    moveq #8,d0
s3x_ow_clean_head:
    clr.l (a0)+
    dbra d0,s3x_ow_clean_head
    clr.l S3X_PAIR+44(a4)
    clr.l S3X_PAIR+48(a4)
    clr.l S3X_PAIR+52(a4)
    move.l d7,S3X_ALLOC_JOURNAL(a4)
    movea.l a4,a0
    moveq #1,d0
    move.l d7,d1
    moveq #1,d2
    bsr.w AGSP_S3A3_DETACHED_BANKS
    cmpi.l #1,d0
    bne.w s3x_ow_pending
    bra.w s3x_ow_no

s3x_ow_pair_call:
    lea S3X_PAIR(a4),a0
    moveq #1,d1
    bra.l s3x_backend_dispatch
s3x_ow_context_call:
    lea S3X_PAIR(a4),a0
    lea S3X_WITNESS(a4),a1
    movea.l 456(a5),a2
    moveq #1,d1
    bra.l s3x_backend_dispatch
s3x_ow_swap_call:
    move.l a4,-(sp)
    lea S3X_PAIR(a4),a0
    lea S3X_WITNESS(a4),a1
    movea.l 456(a5),a2
    lea S3X_SWAP(a4),a4
    moveq #7,d6
    bsr.l s3x_backend_dispatch
    movea.l (sp)+,a4
    rts

; New allocation span vs whole named root and all four independent
; banks. TypeOfMem confirms used extents, never substitutes for the
; actual AllocMem/AllocSpriteDataA receipt. Preserve requested length.
s3x_ow_new_span:
    movem.l d1-d6/a0-a2,-(sp)
    move.l d0,d6
    move.l d1,d4
    bsr.l i3c16_s3f_type
    move.l d0,d5
    beq.s s3x_ow_span_bad
    move.l d6,d0
    move.l d4,d1
    move.l a4,d2
    sub.l #56,d2
    move.l #S3X_ANCHOR_BYTES,d3
    bsr.w s3x_ow_disjoint
    tst.l d0
    beq.s s3x_ow_span_bad
    lea S3X_SWAP+8(a4),a0
    moveq #3,d2
    move.l d2,-(sp)
s3x_ow_span_bank:
    move.l (a0)+,d2
    move.l d6,d0
    move.l d4,d1
    move.l #4096,d3
    cmpi.l #64,d7
    bne.s s3x_ow_span_size
    move.l #8192,d3
s3x_ow_span_size:
    bsr.w s3x_ow_disjoint
    tst.l d0
    beq.s s3x_ow_span_pop
    subq.w #1,2(sp)
    bpl.s s3x_ow_span_bank
    addq.l #4,sp
    move.l d5,d0
    bra.s s3x_ow_span_out
s3x_ow_span_pop:
    addq.l #4,sp
s3x_ow_span_bad:
    moveq #0,d0
s3x_ow_span_out:
    movem.l (sp)+,d1-d6/a0-a2
    rts

; D0/D1 and D2/D3 half-open intervals. Return boolean, other regs kept.
s3x_ow_disjoint:
    movem.l d1-d3,-(sp)
    add.l d0,d1
    bcs.s s3x_ow_overlap
    add.l d2,d3
    bcs.s s3x_ow_overlap
    cmp.l d2,d1
    bls.s s3x_ow_disjoint_yes
    cmp.l d3,d0
    bcs.s s3x_ow_overlap
s3x_ow_disjoint_yes:
    moveq #1,d0
    bra.s s3x_ow_disjoint_out
s3x_ow_overlap:
    moveq #0,d0
s3x_ow_disjoint_out:
    movem.l (sp)+,d1-d3
    rts

; Exact named borrow, owner and screen identities; no dead Screen/Window
; dereference. The caller has already run Enter and upper registry audit.
s3x_ow_owner:
    move.l a4,d0
    cmpi.l #56,d0
    bcs.w s3x_ow_guard_no
    sub.l #56,d0
    move.l #S3X_ANCHOR_BYTES,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_ow_guard_no
    cmpi.l #$41475350,-8(a4)
    bne.w s3x_ow_guard_no
    cmpi.l #$000e0854,-4(a4)
    bne.w s3x_ow_guard_no
    move.l 16(a4),d0
    beq.w s3x_ow_guard_no
    cmp.l 48(a4),d0
    bne.w s3x_ow_guard_no
    cmp.l -16(a4),d0
    bne.w s3x_ow_guard_no
    cmpi.w #1,-42(a4)
    bne.w s3x_ow_guard_no
    cmpa.l 4(a4),a5
    bne.w s3x_ow_guard_no
    move.l a5,d0
    move.l #460,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_ow_guard_no
    movea.l 456(a5),a2
    cmpa.l 8(a4),a2
    bne.w s3x_ow_guard_no
    move.l a2,d0
    moveq #40,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_ow_guard_no
    cmpi.l #2,S3X_SESSION(a4)
    beq.s s3x_ow_screen
    cmpi.l #3,S3X_SESSION(a4)
    bne.w s3x_ow_guard_no
    tst.l d4
    beq.w s3x_ow_guard_no
s3x_ow_screen:
    move.l S3X_SESSION+4(a4),d0
    beq.w s3x_ow_guard_no
    cmp.l (a2),d0
    bne.w s3x_ow_guard_no
    cmp.l 12(a4),d0
    bne.w s3x_ow_guard_no
    move.l S3X_SESSION+12(a4),d0
    beq.w s3x_ow_guard_no
    cmp.l 4(a2),d0
    bne.w s3x_ow_guard_no
    move.l S3X_RESERVED(a4),d0
    beq.w s3x_ow_guard_no
    cmp.l 8(a2),d0
    bne.w s3x_ow_guard_no
    move.l #453,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_ow_guard_no
    movea.l S3X_RESERVED(a4),a6
    cmpi.w #39,20(a6)
    bcs.w s3x_ow_guard_no
    cmpi.w #453,18(a6)
    bcs.w s3x_ow_guard_no
    cmpi.w #1032,16(a6)
    bcs.w s3x_ow_guard_no
    ; Verify the caller's claimed mask against the actual six records.
    ; Full receipt/alias/palette verification is the caller's obligation.
    moveq #0,d6
    moveq #0,d3
    moveq #2,d2
    lea 52(a4),a0
s3x_ow_upper:
    move.l 96(a0),d0
    beq.s s3x_ow_upper_empty
    cmpi.l #64,d0
    bhi.w s3x_ow_guard_no
    cmp.l 12(a0),d7
    bne.w s3x_ow_guard_no
    cmp.l 20(a0),d2
    bne.w s3x_ow_guard_no
    cmpi.l #31,24(a0)
    bne.w s3x_ow_guard_no
    tst.l 32(a0)
    bne.w s3x_ow_guard_no
    moveq #1,d0
    cmpi.l #2,16(a0)
    beq.s s3x_ow_upper_mask
    cmpi.l #4,16(a0)
    bne.w s3x_ow_guard_no
    btst #0,d2
    bne.w s3x_ow_guard_no
    moveq #3,d0
s3x_ow_upper_mask:
    lsl.l d2,d0
    move.l d0,d1
    and.l d6,d1
    bne.w s3x_ow_guard_no
    or.l d0,d6
    addq.l #1,d3
    bra.s s3x_ow_upper_next
s3x_ow_upper_empty:
    movea.l a0,a1
    moveq #56,d1
s3x_ow_upper_zero:
    tst.l (a1)+
    bne.w s3x_ow_guard_no
    dbra d1,s3x_ow_upper_zero
s3x_ow_upper_next:
    lea 228(a0),a0
    addq.l #1,d2
    cmpi.l #8,d2
    bcs.w s3x_ow_upper
    cmp.l (a4),d3
    bne.w s3x_ow_guard_no
    cmp.l d5,d6
    bne.w s3x_ow_guard_no
    moveq #56,d1
s3x_ow_low1:
    tst.l (a0)+
    bne.w s3x_ow_guard_no
    dbra d1,s3x_ow_low1
    lea S3X_SLOT0(a4),a0
    moveq #56,d1
s3x_ow_low0:
    tst.l (a0)+
    bne.w s3x_ow_guard_no
    dbra d1,s3x_ow_low0
    moveq #1,d0
    rts

s3x_ow_cursor:
    move.l S3X_CURSOR(a4),d0
    cmpi.l #1,d0
    beq.s s3x_ow_cache
    cmpi.l #2,d0
    bne.w s3x_ow_guard_no
s3x_ow_cache:
    move.l a3,d0
    moveq #8,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_ow_guard_no
    move.l S3X_SESSION+8(a4),d0
    beq.w s3x_ow_guard_no
    cmp.l 36(a2),d0
    bne.w s3x_ow_guard_no
    cmp.l 4(a3),d0
    bne.w s3x_ow_guard_no
    moveq #82,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.s s3x_ow_guard_no
    movea.l 4(a3),a0
    move.l 46(a0),d0
    cmp.l (a2),d0
    bne.s s3x_ow_guard_no
    move.l (a3),d0
    cmp.l 74(a0),d0
    bne.s s3x_ow_guard_no
    cmpi.l #$10100000,78(a0)
    bne.s s3x_ow_guard_no
    moveq #72,d1
    bsr.l i3c16_s3f_type
    btst #1,d0
    beq.s s3x_ow_guard_no
    moveq #1,d0
    rts
s3x_ow_guard_no:
    moveq #0,d0
    rts
s3x_ow_yes:
    moveq #1,d0
    bra.s s3x_ow_out
s3x_ow_no:
    moveq #0,d0
    bra.s s3x_ow_out
s3x_ow_pending:
    bset #7,S3X_ALLOC_JOURNAL(a4)
    move.l #-211,d0
s3x_ow_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3x_ow_zero_plane:
    dcb.l 32,0
    even
