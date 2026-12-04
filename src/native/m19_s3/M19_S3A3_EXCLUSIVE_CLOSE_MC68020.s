; AGA_NATIVE_MIN_CPU: MC68020
; Close/End adapter for the actual CORE pre/post/failed-close hooks.
; The named borrow is held by p2f_gate / p2g_closed. The caller passes
; A0 exact root, A2 State, A3 legacy cursor cache, A5 AMOS, A6 transient
; CORE cursor_apply callback. Never save a code address in a receipt.
; D0 7 preclose, 8 actual positive CloseScreen, 9 CloseScreen false.
; Only 8 may dispose the retained pair; live retirement never frees it.
; Preserve all except D0. No automatic recovery after uncertain close.
CL_CB equ 0
CL_OP equ 4
CL_SIZE equ 8

AGSP_S3A3_CLOSE:
    movem.l d1-d7/a0-a6,-(sp)
    subq.l #CL_SIZE,sp
    move.l a6,CL_CB(sp)
    move.l d0,CL_OP(sp)
    movea.l a0,a4
    cmpi.l #8,d0
    bne.s s3x_cl_not_post
    tst.l S3X_SESSION(a4)
    beq.w s3x_cl_yes
s3x_cl_not_post:
    bsr.w s3x_cl_common
    tst.l d0
    beq.w s3x_cl_no
    move.l CL_OP(sp),d0
    cmpi.l #7,d0
    beq.w s3x_cl_pre
    cmpi.l #8,d0
    beq.w s3x_cl_post
    cmpi.l #9,d0
    bne.w s3x_cl_no
    ; A failed real CloseScreen consumed the Window, but not Screen.
    cmpi.l #2,S3X_SESSION(a4)
    bne.w s3x_cl_no
    tst.l 36(a2)
    bne.w s3x_cl_no
    bsr.w s3x_cl_drained
    tst.l d0
    beq.w s3x_cl_no
    tst.l S3X_CURSOR(a4)
    bne.w s3x_cl_no
    move.l #3,S3X_SESSION(a4)
    clr.l S3X_SESSION+8(a4)
    bra.w s3x_cl_yes

s3x_cl_pre:
    move.l S3X_SESSION+8(a4),d0
    cmp.l 36(a2),d0
    bne.w s3x_cl_no
    cmpi.l #2,S3X_SESSION(a4)
    bne.s s3x_cl_pre_pending_window
    tst.l d0
    beq.w s3x_cl_no
    bra.s s3x_cl_pre_route
s3x_cl_pre_pending_window:
    tst.l d0
    bne.w s3x_cl_no
s3x_cl_pre_route:
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_cl_no
    bsr.w s3x_cl_drained
    tst.l d0
    bne.w s3x_cl_restore
    cmpi.l #2,S3X_SESSION(a4)
    bne.w s3x_cl_no
    tst.l (a4)
    bne.s s3x_cl_have_work
    tst.l S3X_ALLOC_JOURNAL(a4)
    beq.w s3x_cl_no
s3x_cl_have_work:
    ; Mask comes from the actual six records, not an OS bit interpreted
    ; as ownership. Audit every receipt/cache/span before any effect.
    move.l S3X_ALLOC_JOURNAL(a4),d7
    moveq #0,d5
    lea 52(a4),a0
    moveq #2,d6
s3x_cl_mask:
    tst.l 96(a0)
    beq.s s3x_cl_mask_next
    tst.l d7
    bne.s s3x_cl_mask_width
    move.l 12(a0),d7
s3x_cl_mask_width:
    cmp.l 12(a0),d7
    bne.w s3x_cl_no
    moveq #1,d0
    cmpi.l #2,16(a0)
    beq.s s3x_cl_mask_set
    cmpi.l #4,16(a0)
    bne.w s3x_cl_no
    btst #0,d6
    bne.w s3x_cl_no
    moveq #3,d0
s3x_cl_mask_set:
    lsl.l d6,d0
    move.l d5,d1
    and.l d0,d1
    bne.w s3x_cl_no
    or.l d0,d5
s3x_cl_mask_next:
    lea 228(a0),a0
    addq.l #1,d6
    cmpi.l #8,d6
    bcs.s s3x_cl_mask
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    movea.l a4,a0
    moveq #0,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_cl_no
    ; DB operations are outside this helper. Pending Safe/Disp or
    ; alternative selected list -> refuse before detach. Do not equate
    ; WaitTOF with Safe. The legacy Close retains its normal DB drain.
    move.l 32(a2),d0
    beq.s s3x_cl_pre_pair
    moveq #24,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_cl_no
    movea.l 32(a2),a0
    tst.l 20(a0)
    bne.w s3x_cl_no
s3x_cl_pre_pair:
    tst.l S3X_ALLOC_JOURNAL(a4)
    bne.s s3x_cl_pair_guard
    bsr.w s3x_cl_overlay_zero
    tst.l d0
    beq.w s3x_cl_no
    bra.s s3x_cl_start
s3x_cl_pair_guard:
    ; Exact live list, CopInit, both banks, progressive view and DB.
    ; Action0 reads current generation; retirement never consumes a lease.
    bsr.l i3c16_s3f_lock
    moveq #0,d4
    bsr.l s3x_le_guard
    bsr.l i3c16_s3f_unlock
    cmpi.l #1,d0
    bne.w s3x_cl_no
    cmp.l S3X_PAIR+28(a4),d5
    bne.w s3x_cl_no
s3x_cl_start:
    ; Sticky BEFORE first effect, also for an upper-only retirement.
    move.l d7,S3X_ALLOC_JOURNAL(a4)
    bset #7,S3X_ALLOC_JOURNAL(a4)
    tst.l S3X_PAIR(a4)
    beq.s s3x_cl_upper
    clr.l S3X_READY(a4)
    moveq #1,d0
    moveq #1,d1
    moveq #1,d2
    moveq #0,d3
    moveq #3,d6
    lea S3X_PAIR(a4),a0
    bsr.l s3x_backend_dispatch
    cmpi.l #1,d0
    bne.w s3x_cl_no
    cmpi.l #10,S3X_PAIR(a4)
    bne.w s3x_cl_no
    ; Low caches are CPU-only immutable allocations. The DMA streams
    ; remain pinned in pair/swap, and no low record is cleared until
    ; the actual owned UCL and reservation1 are retired.
    lea S3X_SLOT0(a4),a3
    bsr.w s3x_cl_drop_record
    lea 52+6*228(a4),a3
    bsr.w s3x_cl_drop_record
s3x_cl_upper:
    ; Same qualified alpha.14 native upper Retire and Reclaim bodies.
    ; Full interval ledger above proves each exact allocation and
    ; distinct cache before releasing anything. No legacy scan bypass.
    movea.l S3X_RESERVED(a4),a6
    lea 52(a4),a3
    moveq #5,d6
s3x_cl_upper_loop:
    tst.l 96(a3)
    beq.s s3x_cl_upper_next
    movea.l a3,a0
    bsr.l AGSP_S2D_EXT_RETIRE
    tst.l d0
    beq.w s3x_cl_no
    movea.l a3,a0
    bsr.l AGSP_S2D_EXT_RECLAIM
    tst.l d0
    beq.w s3x_cl_no
    bsr.w s3x_cl_drop_record
s3x_cl_upper_next:
    lea 228(a3),a3
    dbra d6,s3x_cl_upper_loop
    tst.l (a4)
    bne.w s3x_cl_no
    cmpi.b #1,166(a6)
    bne.w s3x_cl_no
    clr.l 1648(a4)
    clr.l 1652(a4)
    tst.l S3X_PAIR(a4)
    beq.s s3x_cl_upper_only
    ; All six confirmed released, not merely absent from registry.
    ; The retained pair's post-close context now expects mask0.
    clr.l S3X_PAIR+28(a4)
    move.l d7,S3X_ALLOC_JOURNAL(a4)
    bra.s s3x_cl_restore
s3x_cl_upper_only:
    clr.l S3X_ALLOC_JOURNAL(a4)
s3x_cl_restore:
    tst.l S3X_CURSOR(a4)
    beq.w s3x_cl_yes
    cmpi.l #2,S3X_SESSION(a4)
    bne.w s3x_cl_no
    movea.l CL_CB(sp),a6
    moveq #0,d0
    jsr (a6)
    cmpi.l #1,d0
    bne.w s3x_cl_no
    tst.l S3X_CURSOR(a4)
    bne.w s3x_cl_no
    bra.w s3x_cl_yes

s3x_cl_post:
    ; Only reached after actual CloseScreen returned TRUE. The old
    ; Screen value is still an identity in State; never dereference it.
    tst.l 36(a2)
    bne.w s3x_cl_post_bad
    tst.l 32(a2)
    bne.w s3x_cl_post_bad
    bsr.w s3x_cl_drained
    tst.l d0
    beq.w s3x_cl_post_bad
    tst.l S3X_CURSOR(a4)
    bne.w s3x_cl_post_bad
    tst.l S3X_ALLOC_JOURNAL(a4)
    beq.s s3x_cl_post_clear
    movea.l a4,a0
    moveq #2,d0
    move.l S3X_ALLOC_JOURNAL(a4),d1
    moveq #2,d2
    moveq #0,d3
    bsr.l AGSP_S3A3_OWNER
    cmpi.l #1,d0
    bne.s s3x_cl_post_bad
s3x_cl_post_clear:
    lea S3X_SESSION(a4),a0
    clr.l (a0)+
    clr.l (a0)+
    clr.l (a0)+
    clr.l (a0)
    clr.l S3X_RESERVED(a4)
    bra.w s3x_cl_yes
s3x_cl_post_bad:
    ; Actual OS close consumed the screen. Do not permit a second
    ; CloseScreen or any use of its dead pointer. CORE clears State
    ; screen and returns without CloseLibrary; durable root stays pinned.
    move.l #4,S3X_SESSION(a4)
    bra.w s3x_cl_no

; This proof intentionally does not dereference Screen or Window.
; The historical CORE held named borrow, identity and State before
; dispatch. Keep old lifetime proof semantics for an empty exclusive.
s3x_cl_common:
    cmpi.l #$41475350,-8(a4)
    bne.w s3x_cl_false
    cmpi.l #$000e0854,-4(a4)
    bne.w s3x_cl_false
    move.l 16(a4),d0
    beq.w s3x_cl_false
    cmp.l 48(a4),d0
    bne.w s3x_cl_false
    cmp.l -16(a4),d0
    bne.w s3x_cl_false
    cmpi.w #1,-42(a4)
    bne.w s3x_cl_false
    cmpa.l 4(a4),a5
    bne.w s3x_cl_false
    cmpa.l 8(a4),a2
    bne.w s3x_cl_false
    cmpa.l 456(a5),a2
    bne.w s3x_cl_false
    move.l S3X_SESSION(a4),d0
    cmpi.l #2,d0
    bcs.w s3x_cl_false
    cmpi.l #3,d0
    bhi.w s3x_cl_false
    move.l S3X_SESSION+4(a4),d0
    beq.w s3x_cl_false
    cmp.l (a2),d0
    bne.w s3x_cl_false
    cmp.l 12(a4),d0
    bne.w s3x_cl_false
    move.l S3X_SESSION+12(a4),d0
    beq.w s3x_cl_false
    cmp.l 4(a2),d0
    bne.w s3x_cl_false
    move.l S3X_RESERVED(a4),d0
    beq.w s3x_cl_false
    cmp.l 8(a2),d0
    bne.w s3x_cl_false
    moveq #1,d0
    rts

; No active records or global limits; cursor can be pending on a live
; screen for the existing idempotent restore path. Pair10 is the only
; retained state allowed to reach real CloseScreen.
s3x_cl_drained:
    tst.l (a4)
    bne.w s3x_cl_false
    lea 52(a4),a0
    move.w #400,d1
s3x_cl_record_zero:
    tst.l (a0)+
    bne.w s3x_cl_false
    dbra d1,s3x_cl_record_zero
    lea S3X_SLOT0(a4),a0
    moveq #56,d1
s3x_cl_slot0_zero:
    tst.l (a0)+
    bne.w s3x_cl_false
    dbra d1,s3x_cl_slot0_zero
    move.l S3X_CURSOR(a4),d0
    beq.s s3x_cl_drained_pair
    cmpi.l #4,d0
    bhi.w s3x_cl_false
    cmpi.l #2,S3X_SESSION(a4)
    bne.w s3x_cl_false
s3x_cl_drained_pair:
    move.l S3X_ALLOC_JOURNAL(a4),d0
    beq.s s3x_cl_overlay_zero
    cmpi.l #16,d0
    beq.s s3x_cl_retired
    cmpi.l #32,d0
    beq.s s3x_cl_retired
    cmpi.l #64,d0
    bne.w s3x_cl_false
s3x_cl_retired:
    cmpi.l #10,S3X_PAIR(a4)
    bne.w s3x_cl_false
    move.l S3X_PAIR+28(a4),d0
    or.l S3X_PAIR+32(a4),d0
    or.l S3X_READY(a4),d0
    bne.w s3x_cl_false
    moveq #1,d0
    rts
s3x_cl_overlay_zero:
    lea S3X_PAIR(a4),a0
    moveq #((S3X_RESERVED-S3X_PAIR)/4)-1,d1
s3x_cl_overlay_loop:
    tst.l (a0)+
    bne.s s3x_cl_false
    dbra d1,s3x_cl_overlay_loop
    moveq #1,d0
    rts
s3x_cl_false:
    moveq #0,d0
    rts

; The caller already proved exact allocation provenance and spans.
; Consume the fields BEFORE FreeVec. No descriptor free here.
s3x_cl_drop_record:
    tst.l 96(a3)
    beq.s s3x_cl_drop_out
    move.l 172(a3),d0
    clr.l 172(a3)
    bsr.s s3x_cl_free_cache
    move.l 180(a3),d0
    clr.l 180(a3)
    bsr.s s3x_cl_free_cache
    movea.l a3,a0
    moveq #56,d0
s3x_cl_drop_zero:
    clr.l (a0)+
    dbra d0,s3x_cl_drop_zero
    subq.l #1,(a4)
s3x_cl_drop_out:
    rts
s3x_cl_free_cache:
    tst.l d0
    beq.s s3x_cl_free_out
    movem.l d1/a6,-(sp)
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -690(a6)
    movem.l (sp)+,d1/a6
s3x_cl_free_out:
    rts
s3x_cl_yes:
    moveq #1,d0
    bra.s s3x_cl_out
s3x_cl_no:
    move.l #-211,d0
s3x_cl_out:
    addq.l #CL_SIZE,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
