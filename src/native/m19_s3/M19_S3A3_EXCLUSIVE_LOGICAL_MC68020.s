; AGA_NATIVE_MIN_CPU: MC68020
; One private logical transaction in v14. Exact I3c-checked parent:
; 4807e59df3361a664ca982182f7ce6b14508c2b17ff3456965f15b5af8816cb9.
; Same two physical slots 0 and 1, same 228-byte records, tag CPR0.
; No OS ExtSprite pointers in CPR0. Full original S2FC cache retained.
; Gateway op6, A0 named borrow, A1 pinned 76-byte IN/OUT request,
; A3 cursor cache, A5 owner AMOS, D1 width, D2 proof1, D3 upper mask.
; Request contains desired channel0 and channel1, 32 bytes each:
; id, bank, cache, logical X, logical Y, flip, limitLR, limitTB.
; Empty descriptor = eight zero LONGs. ATTACH occupies slot0 only.
; +64 pinned 16384-byte detached work allocation, +68/+72 initially
; zero, return previous cache pointers no longer used on SUCCESS only.
; Caller owns newly supplied immutable caches until commit. Caller
; owns returned old caches and frees them once; unchanged pointer is
; never returned. Cache allocations never serve as DMA streams.
; Caller proves exact allocations and bank lifetime, no other writers,
; same calibration/context, and holds named borrow through all calls.
; Requires acquired hidden/live pair and valid lease (initial/reclaim
; performed here). No low-record update until successful I2h publication.
; Clean raster refusal discards unpublished frame with renewed lease
; proof; uncertainty retains banks, old records and caller's new caches.
; No second registry, no public API, no implicit OS acquisition.
; 1 commit, 0 clean refusal, -211 pending. Preserve all but D0.
LR_REQ equ 0
LR_R0 equ 16
LR_R1 equ LR_R0+228
LR_FRAME equ LR_R1+228
LR_STAGE equ LR_FRAME+52
LR_GEOM equ LR_STAGE+80
LR_XBASE equ LR_GEOM+32
LR_SIZE equ LR_XBASE+4
LR_WORK equ 16384

; Owner upper scan has counted and validated six legacy records.
; D3 upper count, A4 root, D7 width. Full cache/interval proof is
; performed in the checked gateway. Keep the allocator's empty guard.
s3x_lr_schema:
    movem.l d1-d7/a0-a6,-(sp)
    moveq #0,d6
    lea S3X_SLOT0(a4),a0
    moveq #0,d1
    bsr.w s3x_lr_shape
    tst.l d0
    beq.w s3x_lr_schema_no
    cmpi.l #2,d0
    bne.s s3x_lr_schema_one
    addq.l #1,d6
s3x_lr_schema_one:
    lea 52+6*228(a4),a0
    moveq #1,d1
    bsr.w s3x_lr_shape
    tst.l d0
    beq.w s3x_lr_schema_no
    cmpi.l #2,d0
    bne.s s3x_lr_schema_count
    addq.l #1,d6
    cmpi.l #4,S3X_SLOT0+16(a4)
    beq.w s3x_lr_schema_no
    move.l 96(a0),d0
    cmp.l S3X_SLOT0+96(a4),d0
    beq.w s3x_lr_schema_no
s3x_lr_schema_count:
    tst.l d6
    beq.s s3x_lr_schema_total
    cmpi.l #4,S3X_PAIR(a4)
    bne.w s3x_lr_schema_no
s3x_lr_schema_total:
    add.l d3,d6
    cmp.l (a4),d6
    bne.s s3x_lr_schema_no
    moveq #1,d0
    bra.s s3x_lr_schema_out
s3x_lr_schema_no:
    moveq #0,d0
s3x_lr_schema_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 1 empty, 2 occupied, 0 malformed. A0 exact inline slot.
s3x_lr_shape:
    movem.l d1-d7/a0-a6,-(sp)
    move.l 96(a0),d0
    bne.s s3x_lr_shape_used
    moveq #56,d2
    movea.l a0,a1
s3x_lr_shape_zero:
    tst.l (a1)+
    bne.w s3x_lr_shape_no
    dbra d2,s3x_lr_shape_zero
    moveq #1,d0
    bra.w s3x_lr_shape_out
s3x_lr_shape_used:
    cmpi.l #64,d0
    bhi.w s3x_lr_shape_no
    lea 52(a4),a1
    moveq #5,d2
s3x_lr_shape_id:
    cmp.l 96(a1),d0
    beq.w s3x_lr_shape_no
    lea 228(a1),a1
    dbra d2,s3x_lr_shape_id
    cmp.l 20(a0),d1
    bne.w s3x_lr_shape_no
    cmp.l 12(a0),d7
    bne.w s3x_lr_shape_no
    cmpi.l #31,24(a0)
    bne.w s3x_lr_shape_no
    cmpi.l #S3X_COPPER_RECORD,32(a0)
    bne.w s3x_lr_shape_no
    move.l S3X_RESERVED(a4),d0
    cmp.l (a0),d0
    bne.w s3x_lr_shape_no
    cmpi.l #5,100(a0)
    bcs.w s3x_lr_shape_no
    cmpi.l #65535,100(a0)
    bhi.w s3x_lr_shape_no
    move.l 104(a0),d0
    beq.w s3x_lr_shape_no
    cmpi.l #4096,d0
    bhi.w s3x_lr_shape_no
    tst.l 108(a0)
    beq.w s3x_lr_shape_no
    move.l 60(a0),d0
    beq.w s3x_lr_shape_no
    cmpi.l #256,d0
    bhi.w s3x_lr_shape_no
    cmpi.l #3,196(a0)
    bhi.w s3x_lr_shape_no
    tst.l 172(a0)
    beq.w s3x_lr_shape_no
    cmpi.l #2,16(a0)
    beq.s s3x_lr_shape_simple
    cmpi.l #4,16(a0)
    bne.w s3x_lr_shape_no
    tst.l d1
    bne.w s3x_lr_shape_no
    cmpi.l #4,116(a0)
    bcs.w s3x_lr_shape_no
    cmpi.l #15,116(a0)
    bhi.w s3x_lr_shape_no
    bra.s s3x_lr_shape_receipts
s3x_lr_shape_simple:
    cmpi.l #3,116(a0)
    bhi.w s3x_lr_shape_no
s3x_lr_shape_receipts:
    lea s3x_lr_zero_fields(pc),a1
    moveq #21,d2
s3x_lr_shape_receipt:
    moveq #0,d0
    move.b (a1)+,d0
    tst.l (a0,d0.l)
    bne.s s3x_lr_shape_no
    dbra d2,s3x_lr_shape_receipt
    moveq #2,d0
    bra.s s3x_lr_shape_out
s3x_lr_shape_no:
    moveq #0,d0
s3x_lr_shape_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
s3x_lr_zero_fields:
    dc.b 4,8,28,36,40,44,48,52,56,68,72,76,80,84,88,92,112,180,184,208,212,216
    even

; Runs at end of the actual upper audit, using its same interval
; ledger, under Forbid. All known current/desired caches, request
; and detached work must be disjoint; only same-slot same-ID cache
; reuse is allowed. No pixels or persistent memory changed here.
s3x_lr_ranges:
    movem.l d1-d7/a0-a6,-(sp)
    lea S3X_SLOT0(a4),a3
    bsr.w s3x_lr_current_cache
    tst.l d0
    beq.w s3x_lr_ranges_no
    lea 52+6*228(a4),a3
    bsr.w s3x_lr_current_cache
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l U_REQ(a2),d0
    beq.w s3x_lr_ranges_yes
    ; Protect the real live context, not only the registry/streams.
    move.l U_VIEW(a2),d0
    moveq #18,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l S3X_SESSION+4(a4),d0
    moveq #86,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l U_CM(a2),d0
    moveq #19,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l 8(a4),d0
    moveq #40,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l 4(a4),d0
    move.l #460,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l S3X_SESSION+8(a4),d0
    moveq #82,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l a2,d0
    move.l #U_SIZE,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l U_REQ(a2),d0
    moveq #76,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    movea.l U_REQ(a2),a6
    move.l 68(a6),d0
    or.l 72(a6),d0
    bne.w s3x_lr_ranges_no
    move.l 64(a6),d0
    move.l #LR_WORK,d1
    bsr.l s3x_up_span
    tst.l d0
    beq.w s3x_lr_ranges_no
    movea.l a6,a3
    lea S3X_SLOT0(a4),a0
    moveq #0,d6
    bsr.w s3x_lr_item
    tst.l d0
    beq.w s3x_lr_ranges_no
    move.l d0,d4
    lea 32(a6),a3
    lea 52+6*228(a4),a0
    moveq #1,d6
    bsr.w s3x_lr_item
    tst.l d0
    beq.w s3x_lr_ranges_no
    cmpi.l #1,d0
    beq.s s3x_lr_ranges_yes
    cmpi.l #4,d4
    beq.w s3x_lr_ranges_no
    move.l (a6),d0
    cmp.l 32(a6),d0
    beq.w s3x_lr_ranges_no
s3x_lr_ranges_yes:
    moveq #1,d0
    bra.s s3x_lr_ranges_out
s3x_lr_ranges_no:
    moveq #0,d0
s3x_lr_ranges_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
s3x_lr_current_cache:
    tst.l 96(a3)
    beq.s s3x_lr_current_empty
    move.l U_CM(a2),d0
    cmp.l 64(a3),d0
    bne.s s3x_lr_current_no
    bsr.l s3x_up_reg_validate
    tst.l d0
    beq.s s3x_lr_current_no
    move.l 172(a3),d0
    bra.l s3x_up_cache_span
s3x_lr_current_empty:
    moveq #1,d0
    rts
s3x_lr_current_no:
    moveq #0,d0
    rts

; Validate one desired item before reading any cache pixels.
; A0 old record, A3 item, D6 physical slot. D0 1 empty/2 simple/4 attach.
s3x_lr_item:
    movem.l d1-d7/a0-a6,-(sp)
    move.l (a3),d0
    bne.s s3x_lr_item_used
    movea.l a3,a1
    moveq #7,d1
s3x_lr_item_zero:
    tst.l (a1)+
    bne.w s3x_lr_item_no
    dbra d1,s3x_lr_item_zero
    moveq #1,d0
    bra.w s3x_lr_item_out
s3x_lr_item_used:
    cmpi.l #64,d0
    bhi.w s3x_lr_item_no
    lea 52(a4),a1
    moveq #5,d1
s3x_lr_item_peer:
    cmp.l 96(a1),d0
    beq.w s3x_lr_item_no
    lea 228(a1),a1
    dbra d1,s3x_lr_item_peer
    cmpi.l #5,4(a3)
    bcs.w s3x_lr_item_no
    cmpi.l #65535,4(a3)
    bhi.w s3x_lr_item_no
    cmpi.l #3,20(a3)
    bhi.w s3x_lr_item_no
    move.l 8(a3),d0
    moveq #84,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_lr_item_no
    movea.l 8(a3),a1
    cmpi.l #$53324643,(a1)
    bne.w s3x_lr_item_no
    cmp.l 8(a1),d7
    bne.w s3x_lr_item_no
    move.l 12(a1),d4
    beq.w s3x_lr_item_no
    cmpi.l #256,d4
    bhi.w s3x_lr_item_no
    move.l 16(a1),d5
    cmpi.l #2,d5
    beq.s s3x_lr_item_simple
    cmpi.l #4,d5
    bne.w s3x_lr_item_no
    tst.l d6
    bne.w s3x_lr_item_no
    cmpi.w #4,32(a1)
    bcs.w s3x_lr_item_no
    cmpi.w #15,32(a1)
    bhi.w s3x_lr_item_no
    bra.s s3x_lr_item_meta
s3x_lr_item_simple:
    cmpi.w #3,32(a1)
    bhi.w s3x_lr_item_no
s3x_lr_item_meta:
    cmpi.w #255,34(a1)
    bhi.w s3x_lr_item_no
    move.l 20(a1),d0
    beq.w s3x_lr_item_no
    cmpi.l #4096,d0
    bhi.w s3x_lr_item_no
    tst.l 24(a1)
    beq.w s3x_lr_item_no
    move.l d7,d1
    lsr.l #3,d1
    mulu.w d4,d1
    mulu.w d5,d1
    addi.l #84,d1
    cmp.l 4(a1),d1
    bne.w s3x_lr_item_no
    move.l a1,d0
    cmp.l 172(a0),d0
    bne.s s3x_lr_item_new
    move.l (a3),d0
    cmp.l 96(a0),d0
    bne.w s3x_lr_item_no
    move.l 4(a3),d0
    cmp.l 100(a0),d0
    bne.w s3x_lr_item_no
    bra.s s3x_lr_item_yes
s3x_lr_item_new:
    bsr.l s3x_up_span
    tst.l d0
    beq.s s3x_lr_item_no
s3x_lr_item_yes:
    move.l d5,d0
    bra.s s3x_lr_item_out
s3x_lr_item_no:
    moveq #0,d0
s3x_lr_item_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Live ColorMap mapping and all relevant RGB32 values. Same GET tags
; and opaque-count contract as alpha.14 public palette check. No SetRGB,
; VideoControl SET or task/IRQ lock. Caller excludes concurrent edits.
; A0 root, A1 desired request, current + proposed records checked.
s3x_lr_palette:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #224,sp
    movea.l a0,a4
    movea.l a1,a3
    movea.l S3X_RESERVED(a4),a6
    movea.l S3X_SESSION+4(a4),a0
    move.l 48(a0),d0
    moveq #19,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_lr_pal_no
    movea.l S3X_SESSION+4(a4),a0
    movea.l 48(a0),a5
    cmpi.b #1,18(a5)
    bne.w s3x_lr_pal_no
    move.l #$80000028,(sp)
    move.l #$6a5a5a5a,4(sp)
    move.l #$80000029,8(sp)
    move.l #$6a5a5a5a,12(sp)
    move.l #$80000032,16(sp)
    move.l #$6a5a5a5a,20(sp)
    move.l #$80000034,24(sp)
    move.l #$6a5a5a5a,28(sp)
    clr.l 32(sp)
    clr.l 36(sp)
    movea.l a5,a0
    movea.l sp,a1
    jsr -708(a6)
    tst.l d0
    bne.w s3x_lr_pal_no
    cmpi.l #16,4(sp)
    bne.w s3x_lr_pal_no
    cmpi.l #16,12(sp)
    bne.w s3x_lr_pal_no
    cmpi.l #255,20(sp)
    bne.w s3x_lr_pal_no
    cmpi.l #4,28(sp)
    bne.w s3x_lr_pal_no
    movea.l a5,a0
    moveq #17,d0
    moveq #15,d1
    lea 40(sp),a1
    jsr -900(a6)
    lea 40(sp),a2
    lea 52(a4),a5
    moveq #6,d7
s3x_lr_pal_current:
    bsr.w s3x_lr_pal_record
    tst.l d0
    beq.w s3x_lr_pal_no
    lea 228(a5),a5
    dbra d7,s3x_lr_pal_current
    lea S3X_SLOT0(a4),a5
    bsr.w s3x_lr_pal_record
    tst.l d0
    beq.w s3x_lr_pal_no
    moveq #0,d7
s3x_lr_pal_new:
    tst.l (a3)
    beq.s s3x_lr_pal_new_next
    movea.l 8(a3),a0
    move.l 16(a0),d1
    moveq #0,d2
    move.w 32(a0),d2
    lea 39(a0),a0
    move.l d7,d0
    bsr.w s3x_lr_rgb
    tst.l d0
    beq.w s3x_lr_pal_no
s3x_lr_pal_new_next:
    lea 32(a3),a3
    addq.l #1,d7
    cmpi.l #2,d7
    bcs.s s3x_lr_pal_new
    moveq #1,d0
    bra.s s3x_lr_pal_out
s3x_lr_pal_no:
    moveq #0,d0
s3x_lr_pal_out:
    adda.w #224,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
s3x_lr_pal_record:
    tst.l 96(a5)
    beq.s s3x_lr_pal_empty
    move.l 20(a5),d0
    move.l 16(a5),d1
    move.l 116(a5),d2
    lea 123(a5),a0
    bra.s s3x_lr_rgb
s3x_lr_pal_empty:
    moveq #1,d0
    rts
s3x_lr_rgb:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a2,a1
    cmpi.l #2,d1
    bne.s s3x_lr_rgb_att
    andi.l #$fffffffe,d0
    mulu.w #24,d0
    adda.l d0,a1
    moveq #3,d2
    bra.s s3x_lr_rgb_compare
s3x_lr_rgb_att:
    cmpi.l #4,d1
    bne.s s3x_lr_rgb_no
    cmpi.l #4,d2
    bcs.s s3x_lr_rgb_no
    cmpi.l #15,d2
    bhi.s s3x_lr_rgb_no
s3x_lr_rgb_compare:
    mulu.w #3,d2
    subq.w #1,d2
s3x_lr_rgb_loop:
    move.b (a0)+,d0
    cmp.b (a1),d0
    bne.s s3x_lr_rgb_no
    addq.l #4,a1
    dbra d2,s3x_lr_rgb_loop
    moveq #1,d0
    bra.s s3x_lr_rgb_out
s3x_lr_rgb_no:
    moveq #0,d0
s3x_lr_rgb_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

AGSP_S3A3_LOGICAL:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #LR_SIZE,sp
    movea.l sp,a2
    move.l a1,LR_REQ(a2)
    move.l a1,d0
    beq.w s3x_lr_no
    move.l d1,d7
    move.l d3,d5
    movea.l a0,a4
    moveq #6,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_lr_out
    cmpi.l #4,S3X_PAIR(a4)
    bne.w s3x_lr_no
    ; Request/work must not alias our own private frame either.
    move.l LR_REQ(a2),d0
    moveq #76,d1
    move.l a2,d2
    move.l #LR_SIZE,d3
    bsr.l s3x_ow_disjoint
    tst.l d0
    beq.w s3x_lr_no
    movea.l LR_REQ(a2),a0
    move.l 64(a0),d0
    move.l #LR_WORK,d1
    bsr.l s3x_ow_disjoint
    tst.l d0
    beq.w s3x_lr_no
    movea.l a4,a0
    movea.l LR_REQ(a2),a1
    bsr.w s3x_lr_palette
    tst.l d0
    beq.w s3x_lr_no
    ; Exact neutral channel1 witness established by owner Move(20,96).
    ; Decode raw horizontal origin from its pinned POS/CTL; no constant
    ; X offset imported from a probe. Recheck after publication.
    bsr.w s3x_lr_xbase
    tst.l d0
    beq.w s3x_lr_no
    move.l d1,LR_XBASE(a2)
    ; Both new records and bodies prepared before lease consumption.
    move.l #2,LR_FRAME(a2)
    movea.l LR_REQ(a2),a6
    lea LR_R0(a2),a1
    lea LR_FRAME+4(a2),a0
    moveq #0,d6
    bsr.w s3x_lr_stage_record
    tst.l d0
    beq.w s3x_lr_no
    movea.l LR_REQ(a2),a6
    lea 32(a6),a6
    lea LR_R1(a2),a1
    lea LR_FRAME+28(a2),a0
    moveq #1,d6
    bsr.w s3x_lr_stage_record
    tst.l d0
    beq.w s3x_lr_no
    cmpi.l #4,LR_R0+16(a2)
    bne.s s3x_lr_lease
    move.l #4,LR_FRAME(a2)
    lea LR_FRAME+4(a2),a0
    lea LR_FRAME+28(a2),a1
    moveq #3,d0
s3x_lr_attach_copy:
    move.l (a0)+,(a1)+
    dbra d0,s3x_lr_attach_copy
    move.l LR_FRAME+24(a2),LR_FRAME+48(a2)
s3x_lr_lease:
    move.l S3X_READY(a4),d0
    cmpi.l #1,d0
    beq.s s3x_lr_send
    tst.l d0
    beq.s s3x_lr_initial
    cmpi.l #2,d0
    bne.w s3x_lr_no
    moveq #1,d0
    bra.s s3x_lr_take
s3x_lr_initial:
    moveq #0,d0
s3x_lr_take:
    movea.l a4,a0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l AGSP_S3A3_LEASE
    cmpi.l #1,d0
    bne.w s3x_lr_out
s3x_lr_send:
    movea.l a4,a0
    lea LR_FRAME(a2),a1
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    moveq #0,d0
    bsr.l AGSP_S3A3_FRAME
    cmpi.l #-211,d0
    beq.w s3x_lr_out
    cmpi.l #1,d0
    bne.w s3x_lr_discard
    ; New front already published. Old records remain intact until
    ; all postchecks succeed; the new cache pointers still caller-owned.
    movea.l a4,a0
    movea.l LR_REQ(a2),a1
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    moveq #6,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_lr_pending
    bsr.w s3x_lr_palette
    tst.l d0
    beq.w s3x_lr_pending
    bsr.w s3x_lr_xbase
    tst.l d0
    beq.w s3x_lr_pending
    cmp.l LR_XBASE(a2),d1
    bne.w s3x_lr_pending
    bsr.l i3c16_s3f_lock
    cmpi.l #2,S3X_READY(a4)
    bne.w s3x_lr_unlock_pending
    cmpi.l #2,S3X_SWAP(a4)
    bne.w s3x_lr_unlock_pending
    move.l S3X_SAFEGEN(a4),d0
    addq.l #1,d0
    beq.w s3x_lr_unlock_pending
    cmp.l S3X_SWAP+28(a4),d0
    bne.w s3x_lr_unlock_pending
    movea.l LR_REQ(a2),a6
    lea S3X_SLOT0(a4),a0
    lea LR_R0(a2),a1
    lea 68(a6),a6
    bsr.w s3x_lr_commit
    lea 52+6*228(a4),a0
    lea LR_R1(a2),a1
    addq.l #4,a6
    bsr.w s3x_lr_commit
    moveq #1,d0
    bsr.l i3c16_s3f_unlock
    bra.w s3x_lr_out

s3x_lr_discard:
    cmpi.l #1,S3X_READY(a4)
    beq.w s3x_lr_no
    cmpi.l #3,S3X_READY(a4)
    bne.w s3x_lr_pending
    bsr.l i3c16_s3f_lock
    moveq #2,d4
    bsr.l s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_lr_unlock_pending
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_lr_unlock_pending
    move.l S3X_SWAP+28(a4),d0
    cmp.l S3X_SAFEGEN(a4),d0
    bne.w s3x_lr_unlock_pending
    ; The old front is still selected; detached packed bytes may be
    ; overwritten with a DIFFERENT logical request. No blind retry.
    move.l #1,S3X_READY(a4)
    moveq #0,d0
    bsr.l i3c16_s3f_unlock
    bra.s s3x_lr_out
s3x_lr_unlock_pending:
    bsr.l i3c16_s3f_unlock
s3x_lr_pending:
    bset #7,S3X_ALLOC_JOURNAL(a4)
    move.l #-211,d0
    bra.s s3x_lr_out
s3x_lr_no:
    moveq #0,d0
s3x_lr_out:
    adda.w #LR_SIZE,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; A0 old inline record, A1 complete new stack record, A6 returned
; retired cache field. Called only after final publication proof.
s3x_lr_commit:
    move.l 172(a0),d0
    cmp.l 172(a1),d0
    beq.s s3x_lr_commit_count
    move.l d0,(a6)
s3x_lr_commit_count:
    tst.l 96(a0)
    beq.s s3x_lr_commit_new
    subq.l #1,(a4)
s3x_lr_commit_new:
    tst.l 96(a1)
    beq.s s3x_lr_commit_copy
    addq.l #1,(a4)
s3x_lr_commit_copy:
    moveq #56,d0
s3x_lr_commit_next:
    move.l (a1)+,(a0)+
    dbra d0,s3x_lr_commit_next
    rts

s3x_lr_xbase:
    movem.l d2-d7/a0-a6,-(sp)
    move.l S3X_PAIR+20(a4),d0
    moveq #16,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.s s3x_lr_x_no
    movea.l S3X_PAIR+20(a4),a0
    cmpi.w #1,10(a0)
    bne.s s3x_lr_x_no
    move.l (a0),d0
    cmp.l S3X_PAIR+24(a4),d0
    bne.s s3x_lr_x_no
    moveq #4,d1
    bsr.l i3c16_s3f_type
    btst #1,d0
    beq.s s3x_lr_x_no
    movea.l S3X_PAIR+24(a4),a0
    move.l S3X_PAIR+44(a4),d0
    addi.l #96,d0
    cmp.b (a0),d0
    bne.s s3x_lr_x_no
    addi.l #16,d0
    cmp.b 2(a0),d0
    bne.s s3x_lr_x_no
    move.b 3(a0),d0
    andi.b #$e6,d0
    bne.s s3x_lr_x_no
    moveq #0,d1
    move.b 1(a0),d1
    add.l d1,d1
    btst #0,3(a0)
    beq.s s3x_lr_x_calc
    addq.l #1,d1
s3x_lr_x_calc:
    subi.l #20,d1
    moveq #1,d0
    bra.s s3x_lr_x_out
s3x_lr_x_no:
    moveq #0,d0
s3x_lr_x_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; A6 request item, A1 complete destination record, A0 frame descriptor,
; D6 physical channel, A2 private frame. Call exact I2e.1/S2j staging.
s3x_lr_stage_record:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a1,a3
    movea.l a0,a5
    movea.l a3,a0
    moveq #56,d0
s3x_lr_record_zero:
    clr.l (a0)+
    dbra d0,s3x_lr_record_zero
    movea.l LR_REQ(a2),a0
    move.l 64(a0),d4
    addi.l #8192,d4
    tst.l d6
    beq.s s3x_lr_body
    addi.l #4096,d4
s3x_lr_body:
    clr.l (a5)
    clr.l 4(a5)
    move.l #1,8(a5)
    clr.l 12(a5)
    move.l d4,16(a5)
    move.l d7,d0
    lsr.l #2,d0
    move.l d0,20(a5)
    tst.l (a6)
    beq.w s3x_lr_stage_yes
    movea.l 8(a6),a1
    move.l S3X_RESERVED(a4),(a3)
    move.l d7,12(a3)
    move.l 16(a1),16(a3)
    move.l d6,20(a3)
    move.l #31,24(a3)
    move.l #S3X_COPPER_RECORD,32(a3)
    move.l 12(a1),60(a3)
    movea.l S3X_SESSION+4(a4),a0
    move.l 48(a0),64(a3)
    move.l (a6),96(a3)
    move.l 4(a6),100(a3)
    move.l 20(a1),104(a3)
    move.l 24(a1),108(a3)
    moveq #0,d0
    move.w 32(a1),d0
    move.l d0,116(a3)
    lea 36(a1),a0
    lea 120(a3),a1
    moveq #11,d0
s3x_lr_record_rgb:
    move.l (a0)+,(a1)+
    dbra d0,s3x_lr_record_rgb
    movea.l 8(a6),a1
    move.l 28(a1),168(a3)
    move.l a1,172(a3)
    move.l 12(a6),188(a3)
    move.l 16(a6),192(a3)
    move.l 20(a6),196(a3)
    move.l 24(a6),220(a3)
    move.l 28(a6),224(a3)
    lea LR_STAGE(a2),a0
    move.l 188(a3),(a0)
    move.l 192(a3),4(a0)
    move.l 168(a3),d0
    swap d0
    ext.l d0
    move.l d0,8(a0)
    move.w 170(a3),d0
    ext.l d0
    move.l d0,12(a0)
    move.l d7,16(a0)
    move.l 60(a3),20(a0)
    move.l 196(a3),24(a0)
    clr.l 28(a0)
    clr.l 32(a0)
    move.l #320,36(a0)
    move.l #256,40(a0)
    move.l 1648(a4),d0
    move.l 1652(a4),d1
    bsr.l s3x_lr_intersect
    tst.l d0
    beq.w s3x_lr_stage_no
    move.l 220(a3),d0
    move.l 224(a3),d1
    bsr.l s3x_lr_intersect
    tst.l d0
    beq.w s3x_lr_stage_no
    move.l 16(a3),44(a0)
    movea.l 172(a3),a1
    lea 84(a1),a1
    move.l a1,48(a0)
    movea.l 172(a3),a1
    move.l 4(a1),d0
    subi.l #84,d0
    move.l d0,52(a0)
    movea.l LR_REQ(a2),a1
    move.l 64(a1),56(a0)
    move.l d0,60(a0)
    move.l 16(a5),64(a0)
    clr.l 68(a0)
    cmpi.l #4,16(a3)
    bne.s s3x_lr_stage_body
    move.l 16(a5),d0
    addi.l #4096,d0
    move.l d0,68(a0)
s3x_lr_stage_body:
    move.l d7,d0
    lsr.l #2,d0
    mulu.w 62(a3),d0
    move.l d0,72(a0)
    move.l d0,20(a5)
    lea LR_GEOM(a2),a1
    move.l a1,76(a0)
    moveq #1,d0
    bsr.l i2e_stage
    tst.l d0
    beq.w s3x_lr_stage_no
    move.l 60(a3),8(a5)
    cmpi.l #3,d0
    beq.s s3x_lr_stage_hidden
    move.l #1,(a5)
    move.l LR_GEOM+4(a2),4(a5)
    move.l LR_GEOM(a2),d0
    add.l LR_XBASE(a2),d0
    cmpi.l #511,d0
    bhi.w s3x_lr_stage_no
    move.l d0,12(a5)
    move.l LR_GEOM+8(a2),d0
    swap d0
    move.w LR_GEOM+14(a2),d0
    move.l d0,176(a3)
    move.l LR_GEOM+16(a2),d0
    swap d0
    move.w LR_GEOM+26(a2),d0
    move.l d0,200(a3)
    move.l LR_GEOM+20(a2),d0
    swap d0
    move.w LR_GEOM+30(a2),d0
    move.l d0,204(a3)
    bra.s s3x_lr_stage_yes
s3x_lr_stage_hidden:
    move.l #$80000000,176(a3)
s3x_lr_stage_yes:
    moveq #1,d0
    bra.s s3x_lr_stage_out
s3x_lr_stage_no:
    moveq #0,d0
s3x_lr_stage_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
