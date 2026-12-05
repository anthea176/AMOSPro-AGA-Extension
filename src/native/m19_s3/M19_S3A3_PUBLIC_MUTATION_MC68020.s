; AGA_NATIVE_MIN_CPU: MC68020
; Real AMOS Sprite-family public frame -> existing private logical service.
; All calls enter through the existing named v14 borrow. No independent
; registry, raw chip stream, alternate bank parser or persisted code ptr.
; XP_MODE is set ONLY by the exact typed audit.
; Source-built parent: public query c4dc1f3b462bd81b1d00dbab069e7e91e356ee615d47e66f951cc06b54edca78.
; First upper acquisition uses unchanged OS lifecycle; lower channels
; always use the source-linked transactional Copper backend.

; Called from the legacy public display checks with A0 the validated VP.
; A nonzero UCL is acceptable only for this exact borrowed overlay.
s3xp_ucl:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a6
    tst.l 20(a0)
    beq.w s3xp_ucl_yes
    tst.l XP_TYPED(a2)
    beq.w s3xp_ucl_no
    bsr.l p2i_live
    tst.l d0
    beq.w s3xp_ucl_no
    tst.l XP_MODE(a2)
    beq.w s3xp_ucl_no
    movea.l I_ROOT(a2),a0
    cmpi.l #4,1676(a0)
    bne.w s3xp_ucl_no
    move.l 1708(a0),d0
    beq.w s3xp_ucl_no
    cmp.l 20(a6),d0
    bne.w s3xp_ucl_no
s3xp_ucl_yes:
    moveq #1,d0
    bra.s s3xp_ucl_out
s3xp_ucl_no:
    moveq #0,d0
s3xp_ucl_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; New objects: test actual live palette mapping for each pair and call
; the same source-witnessed v14 planner as the already qualified CPU tests.
; D0=1 selected, W_CH physical, W_SLOT exact inline record, W_CWIDTH.
s3xp_pick_new:
    movem.l d2-d7/a0-a6,-(sp)
    moveq #0,d6
    moveq #2,d7
s3xp_pick_rgb:
    move.l d7,W_CH(a2)
    bsr.l s3a_palette_only
    tst.l d0
    beq.s s3xp_pick_rgb_next
    move.l d7,d0
    lsr.l #1,d0
    subq.l #1,d0
    bset d0,d6
s3xp_pick_rgb_next:
    addq.l #2,d7
    cmpi.l #8,d7
    bcs.s s3xp_pick_rgb
    clr.l W_CH(a2)
    bsr.l s3a_palette_only
    tst.l d0
    beq.s s3xp_pick_plan
    bset #3,d6
s3xp_pick_plan:
    move.l d6,d3
    movea.l I_ROOT(a2),a0
    move.l I_TYPE(a2),d0
    move.l W_LAYER(a2),d1
    movea.l I_GFX(a2),a6
    moveq #0,d2
    move.b 166(a6),d2
    move.l W_WIDTH(a2),d4
    move.l I_ID(a2),d5
    moveq #15,d6
    moveq #1,d7
    tst.l 96+1848(a0)
    bne.s s3xp_pick_overlay
    tst.l 96+1420(a0)
    beq.s s3xp_pick_call
s3xp_pick_overlay:
    moveq #2,d7
s3xp_pick_call:
    movea.l I_STATE(a2),a6
    adda.l #XP_PLAN_DELTA,a6
    jsr (a6)
    tst.l d0
    bmi.w s3xp_pick_no
    move.l d0,W_CH(a2)
    cmpi.l #2,d0
    bcs.s s3xp_pick_low
    ; A new OS acquisition on an already fused overlay is not proven
    ; by the static channel planner. Do not silently detach or migrate.
    ; Upper operations while the overlay is live remain refused.
    tst.l 1844(a0)
    bne.w s3xp_pick_no
    subq.l #2,d0
    mulu.w #228,d0
    lea 52(a0,d0.l),a4
    bra.s s3xp_pick_slot
s3xp_pick_low:
    tst.l d0
    beq.s s3xp_pick_zero
    lea 1420(a0),a4
    bra.s s3xp_pick_slot
s3xp_pick_zero:
    lea 1848(a0),a4
s3xp_pick_slot:
    move.l a4,W_SLOT(a2)
    clr.l W_CWIDTH(a2)
    tst.l (a0)
    beq.s s3xp_pick_yes
    move.l W_WIDTH(a2),W_CWIDTH(a2)
s3xp_pick_yes:
    moveq #1,d0
    bra.s s3xp_pick_out
s3xp_pick_no:
    moveq #0,d0
s3xp_pick_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; Permit physical zero only in the palette calculation. No OS Get(0).
s3xp_palette_base:
    tst.l d0
    bne.l AGSP_S3A2_PALETTE_BASE
    cmpi.l #2,d1
    beq.s s3xp_palette_zero
    cmpi.l #4,d1
    bne.s s3xp_palette_bad
s3xp_palette_zero:
    moveq #17,d0
    rts
s3xp_palette_bad:
    moveq #-1,d0
    rts

; Entry after the real public bank/image metadata resolution, before
; geometry changes I_X/Y or any ExtSprite allocation.
s3xp_new_low:
    clr.l XP_OP(a2)
    move.l W_WIDTH(a2),XP_WIDTH(a2)
    move.l W_SLOT(a2),XP_TARGET(a2)
    bsr.w s3xp_request_zero
    move.l I_ID(a2),XP_REQ(a2)
    move.l I_BANK(a2),XP_REQ+4(a2)
    move.l H_X(a2),XP_REQ+12(a2)
    move.l H_Y(a2),XP_REQ+16(a2)
    move.l W_CH(a2),XP_REQ+32(a2)
    bsr.w s3xp_make_cache
    tst.l d0
    beq.w s3xp_finish
    move.l W_CACHE(a2),XP_REQ+8(a2)
    bra.w s3xp_submit

; Entry after the typed lookup has authenticated the current record.
s3xp_active_low:
    tst.l W_LAYER(a2)
    bne.w p2i_end
    movea.l I_REC(a2),a4
    move.l a4,XP_TARGET(a2)
    move.l 12(a4),XP_WIDTH(a2)
    bsr.w s3xp_request_zero
    move.l I_ID(a2),XP_REQ(a2)
    move.l 100(a4),XP_REQ+4(a2)
    move.l 172(a4),XP_REQ+8(a2)
    move.l H_X(a2),XP_REQ+12(a2)
    move.l H_Y(a2),XP_REQ+16(a2)
    move.l 20(a4),XP_REQ+32(a2)
    clr.l XP_OP(a2)
    tst.l K_FLIP(a2)
    beq.s s3xp_active_image
    move.l #2,XP_OP(a2)
    move.l K_MODE(a2),XP_REQ+20(a2)
    bra.w s3xp_submit
s3xp_active_image:
    move.l I_IMAGE(a2),d0
    cmp.l 104(a4),d0
    beq.w s3xp_submit
    bsr.l s2d_pub_bank
    tst.l d0
    beq.w p2i_end
    movea.l I_REC(a2),a4
    move.l I_BANK(a2),d0
    cmp.l 100(a4),d0
    bne.w p2i_end
    move.l I_SNAPSHOT+16(a2),d0
    cmp.l 108(a4),d0
    bne.w p2i_end
    move.l W_WIDTH(a2),d0
    cmp.l 12(a4),d0
    bne.w p2i_end
    move.l W_HEIGHT(a2),d0
    cmp.l 60(a4),d0
    bne.w p2i_end
    move.l I_TYPE(a2),d0
    cmp.l 16(a4),d0
    bne.w p2i_end
    move.l W_COLORS(a2),d0
    cmp.l 116(a4),d0
    bne.w p2i_end
    lea W_PAL(a2),a0
    lea 120(a4),a1
    moveq #11,d0
s3xp_active_palette:
    cmpm.l (a0)+,(a1)+
    bne.w p2i_end
    dbra d0,s3xp_active_palette
    bsr.w s3xp_make_cache
    tst.l d0
    beq.w s3xp_finish
    move.l W_CACHE(a2),XP_REQ+8(a2)
    bra.w s3xp_submit

; Cache allocation is exactly the historical canonical bank helper.
; Return 1/0, W_CACHE owns new data until logical commit.
s3xp_make_cache:
    bsr.l s2d_pub_expect
    tst.l d0
    beq.s s3xp_cache_no
    movea.l I_SNAPSHOT+8(a2),a0
    move.l I_SNAPSHOT+12(a2),d0
    move.l I_IMAGE(a2),d1
    bsr.l AGSP_S2F_CACHE_CREATE
    move.l d0,W_CACHE(a2)
    move.l d1,W_CSIZE(a2)
    tst.l d0
    beq.s s3xp_cache_no
    bra.l s2d_pub_expect
s3xp_cache_no:
    moveq #0,d0
    rts

s3xp_request_zero:
    lea XP_REQ(a2),a0
    moveq #10,d0
s3xp_zero_request:
    clr.l (a0)+
    dbra d0,s3xp_zero_request
    rts

s3xp_off:
    move.l I_REC(a2),d0
    beq.w p2i_success
    movea.l d0,a4
    cmpi.l #$43505230,32(a4)
    bne.w s3xp_off_upper
    move.l #1,XP_OP(a2)
    move.l a4,XP_TARGET(a2)
    bsr.w s3xp_request_zero
    move.l I_ID(a2),XP_REQ(a2)
    bra.w s3xp_submit
s3xp_off_upper:
    ; The exact legacy retirement is available while no live pair is
    ; installed. The retained pair requires the existing Close proof.
    movea.l I_ROOT(a2),a0
    tst.l 1844(a0)
    bne.w p2i_end
    movea.l a4,a0
    bsr.w s3xp_retire_upper
    move.l d0,I_RESULT(a2)
    bra.w p2i_end

s3xp_free_bank:
    ; Do not partially retire a mixed bank while the overlay is live:
    ; the private low service delegates such a request to its caller.
    ; Before any effect check the complete upper set.
    movea.l I_ROOT(a2),a4
    lea 52(a4),a0
    moveq #5,d7
s3xp_bank_find_upper:
    tst.l 96(a0)
    beq.s s3xp_bank_find_next
    move.l I_BANK(a2),d0
    cmp.l 100(a0),d0
    bne.s s3xp_bank_find_next
    tst.l 1844(a4)
    bne.w p2i_end
s3xp_bank_find_next:
    lea 228(a0),a0
    dbra d7,s3xp_bank_find_upper
    lea 52(a4),a0
    moveq #5,d7
s3xp_bank_retire:
    tst.l 96(a0)
    beq.s s3xp_bank_retire_next
    move.l I_BANK(a2),d0
    cmp.l 100(a0),d0
    bne.s s3xp_bank_retire_next
    bsr.w s3xp_retire_upper
    cmpi.l #1,d0
    bne.w s3xp_bank_error
s3xp_bank_retire_next:
    lea 228(a0),a0
    dbra d7,s3xp_bank_retire
    tst.l 1844(a4)
    beq.w p2i_success
    move.l #3,XP_OP(a2)
    bsr.w s3xp_request_zero
    move.l I_BANK(a2),XP_REQ(a2)
    bra.w s3xp_submit
s3xp_bank_error:
    move.l #-211,I_RESULT(a2)
    bra.w p2i_end

; Native retirement/reclaim of one actual checked OS receipt.
; Keep the exclusive root linked even when its logical count reaches zero.
s3xp_retire_upper:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a4
    movea.l I_GFX(a2),a6
    bsr.l AGSP_S2D_EXT_RETIRE
    tst.l d0
    beq.s s3xp_retire_pending
    movea.l a4,a0
    bsr.l AGSP_S2D_EXT_RECLAIM
    tst.l d0
    beq.s s3xp_retire_pending
    movea.l a4,a0
    move.l #172,d0
    bsr.l s2f_reg_free
    movea.l a4,a0
    move.l #180,d0
    bsr.l s2f_reg_free
    movea.l a4,a0
    moveq #56,d0
s3xp_retire_clear:
    clr.l (a0)+
    dbra d0,s3xp_retire_clear
    movea.l I_ROOT(a2),a0
    subq.l #1,(a0)
    moveq #1,d0
    bra.s s3xp_retire_out
s3xp_retire_pending:
    move.l #-211,d0
s3xp_retire_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Real public Limit, same normalized desired rectangle and separate
; published geometry. This is purely logical and performs no Swap.
s3xp_limit_public:
    movea.l I_ROOT(a2),a0
    tst.l I_ID(a2)
    bne.s s3xp_limit_local
    move.l K_MLR(a2),1648(a0)
    move.l K_MTB(a2),1652(a0)
    bra.w p2i_success
s3xp_limit_local:
    move.l I_REC(a2),d0
    beq.w p2i_end
    movea.l d0,a0
    move.l K_MLR(a2),220(a0)
    move.l K_MTB(a2),224(a0)
    bra.w p2i_success

; A0 exact root and A1 request -> one source-linked CORE relay.
; AllocVec scratch is CPU-only, never a retained DMA pointer.
s3xp_submit:
    move.l #16384,d0
    moveq #1,d1
    movea.l 4.w,a6
    jsr -684(a6)
    move.l d0,XP_REQ+36(a2)
    beq.w s3xp_finish
    movea.l I_ROOT(a2),a0
    lea XP_REQ(a2),a1
    movea.l I_STATE(a2),a3
    adda.l #XP_CACHE_DELTA,a3
    movea.l I_STATE(a2),a6
    adda.l #XP_LOW_DELTA,a6
    move.l XP_OP(a2),d0
    move.l XP_WIDTH(a2),d1
    moveq #1,d2
    move.l XP_MASK(a2),d3
    jsr (a6)
    cmpi.l #1,d0
    bne.s s3xp_submit_pending
    clr.l W_CACHE(a2)
    moveq #1,d0
    bra.s s3xp_submit_save
s3xp_submit_pending:
    cmpi.l #-211,d0
    bne.s s3xp_submit_save
    ; Retain a possibly committed new cache in its exact slot journal.
    ; The sticky owner journal forbids a subsequent normal use.
    move.l W_CACHE(a2),d1
    beq.s s3xp_submit_save
    movea.l XP_TARGET(a2),a0
    cmp.l 172(a0),d1
    beq.s s3xp_pending_recorded
    move.l d1,180(a0)
s3xp_pending_recorded:
    clr.l W_CACHE(a2)
s3xp_submit_save:
    move.l d0,I_RESULT(a2)
    movea.l XP_REQ+36(a2),a1
    clr.l XP_REQ+36(a2)
    movea.l 4.w,a6
    jsr -690(a6)
s3xp_finish:
    movea.l a2,a0
    move.l #W_CACHE,d0
    bsr.l s2f_reg_free
    bra.w p2i_end

; Collision second-ID lookup from the same authenticated borrow.
; Classic path stays on the exact historical scanner.
s3xp_second_scan:
    tst.l XP_MODE(a2)
    beq.l AGSP_S2B_SCAN
    movem.l d2-d7/a1-a6,-(sp)
    lea 52(a0),a1
    moveq #6,d2
s3xp_second_loop:
    cmp.l 96(a1),d0
    beq.s s3xp_second_found
    lea 228(a1),a1
    dbra d2,s3xp_second_loop
    lea 1848(a0),a1
    cmp.l 96(a1),d0
    beq.s s3xp_second_found
    suba.l a1,a1
s3xp_second_found:
    move.l a1,d0
    moveq #0,d1
    movem.l (sp)+,d2-d7/a1-a6
    rts
    even

; I3c MIXED_MOVE_BEGIN
; Exact public mixed-move parent c9d346a1067d4738cdd638427aa0f03cc77d83832709f0d29caad3f5094e0623.
; Reuse S2j geometry, current raster key and S3a palette/neighbor check.
; The only OS effect is MoveSprite on an authenticated upper descriptor.
; Legacy LOF/SHF snapshots may predate fusion: never rewrite them just
; to pass the old guard. Instead use the current typed receipt audit
; plus the existing exact I2g context/selected-list witness before/after.
; No Get, Free, stage exchange, palette write or new low publication.
s3xp_upper_move:
    move.l #-206,I_PHASE(a2)
    cmpi.l #4,1676(a0)
    bne.w p2i_end
    tst.l K_FLIP(a2)
    bne.w p2i_end
    cmpi.l #31,24(a4)
    bne.w p2i_end
    move.l I_IMAGE(a2),d0
    cmp.l W_R_IMAGE(a4),d0
    bne.w p2i_end
    bsr.l s2g_pub_same_layer
    tst.l d0
    beq.w p2i_end
    move.l W_R_MODE(a4),K_MODE(a2)
    move.l 12(a4),W_WIDTH(a2)
    move.l 16(a4),I_TYPE(a2)
    move.l 20(a4),W_CH(a2)
    cmpi.l #2,W_CH(a2)
    bcs.w p2i_end
    move.l 60(a4),W_HEIGHT(a2)
    move.l W_R_HOT(a4),W_HOT(a2)
    move.l W_R_COLORS(a4),W_COLORS(a2)
    lea W_R_PAL(a4),a0
    lea W_PAL(a2),a1
    moveq #11,d0
s3xp_upper_pal:
    move.l (a0)+,(a1)+
    dbra d0,s3xp_upper_pal
    move.l #-128,I_PHASE(a2)
    bsr.l s2d_pub_geometry
    tst.l d0
    beq.w p2i_end
    movea.l I_REC(a2),a4
    move.l #-206,I_PHASE(a2)
    bsr.l s2j_current_key
    tst.l d0
    beq.w p2i_end
    move.l #-153,I_PHASE(a2)
    bsr.l s2d_pub_palette
    tst.l d0
    beq.w p2i_end
    move.l #-209,I_PHASE(a2)
    bsr.w s3xp_upper_guard
    cmpi.l #-211,d0
    beq.w s3xp_upper_pending
    cmpi.l #1,d0
    bne.w p2i_end
    ; OS MoveSprite ABI exactly as the qualified s2d_x_reveal.
    movea.l I_REC(a2),a4
    movea.l 36(a4),a0
    movea.l 52(a4),a1
    move.l I_X(a2),d0
    move.l I_Y(a2),d1
    movea.l I_GFX(a2),a6
    jsr -426(a6)
    ; A failure after the OS call is uncertain, not a clean refusal.
    ; Never enter the classical retire path while this pair is live.
    bsr.w s3xp_upper_guard
    cmpi.l #1,d0
    bne.w s3xp_upper_pending
    movea.l I_REC(a2),a4
    move.l I_X(a2),d0
    move.l I_Y(a2),d1
    movea.l 52(a4),a0
    cmp.w 6(a0),d0
    bne.w s3xp_upper_pending
    cmp.w 8(a0),d1
    bne.w s3xp_upper_pending
    cmpi.l #4,16(a4)
    bne.s s3xp_upper_moved
    movea.l 56(a4),a0
    cmp.w 6(a0),d0
    bne.w s3xp_upper_pending
    cmp.w 8(a0),d1
    bne.w s3xp_upper_pending
s3xp_upper_moved:
    bsr.l s2d_pub_palette
    tst.l d0
    beq.w s3xp_upper_pending
    bsr.l s2h_commit_anchor
    bra.w p2i_success
s3xp_upper_pending:
    movea.l I_ROOT(a2),a0
    bset #7,1844(a0)
    move.l #-211,I_RESULT(a2)
    bra.w p2i_end

; Strict context witness from the same existing CORE relay as owner.
; No new CORE entry. D0 result; preserve the public stack and registers.
; The generation/DB guard is the already-qualified P12 V40 layout.
s3xp_upper_guard:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l I_ROOT(a2),a4
    cmpi.l #4,1676(a4)
    bne.w s3xp_upper_guard_no
    move.l XP_WIDTH(a2),d7
    cmp.l 1844(a4),d7
    bne.w s3xp_upper_guard_no
    cmpi.l #2,1836(a4)
    bne.w s3xp_upper_guard_no
    cmpi.l #2,1796(a4)
    bne.w s3xp_upper_guard_no
    move.l 1832(a4),d0
    addq.l #1,d0
    beq.w s3xp_upper_guard_no
    cmp.l 1824(a4),d0
    bne.w s3xp_upper_guard_no
    movea.l I_GFX(a2),a0
    move.l #504,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_upper_guard_no
    cmpi.w #40,20(a0)
    bne.w s3xp_upper_guard_no
    cmpi.w #504,18(a0)
    bcs.w s3xp_upper_guard_no
    tst.l 476(a0)
    bne.w s3xp_upper_guard_no
    move.l 472(a0),d0
    cmp.l 1828(a4),d0
    bne.w s3xp_upper_guard_no
    ; Check the actual upper/low descriptors, cache spans and OS masks.
    movea.l I_STATE(a2),a3
    adda.l #XP_CACHE_DELTA,a3
    movea.l I_STATE(a2),a6
    adda.l #XP_CHECK_DELTA,a6
    movea.l a4,a0
    moveq #0,d0
    move.l d7,d1
    moveq #1,d2
    move.l XP_MASK(a2),d3
    jsr (a6)
    cmpi.l #1,d0
    bne.w s3xp_upper_guard_out
    ; Strict I2g action1 (no rebind/recovery). It scans the exact
    ; currently selected list, verifies cursor, front and DB witness.
    movea.l I_STATE(a2),a0
    adda.l #XP_BACK_DELTA,a0
    moveq #8,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_upper_guard_no
    movea.l a0,a6
    lea 1676(a4),a0
    lea 1732(a4),a1
    movea.l I_STATE(a2),a2
    moveq #1,d0
    moveq #1,d1
    moveq #1,d6
    jsr (a6)
    bra.s s3xp_upper_guard_out
s3xp_upper_guard_no:
    moveq #0,d0
s3xp_upper_guard_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
