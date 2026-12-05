; AGA_NATIVE_MIN_CPU: MC68020
; Source-linked mixed upper frame transaction.
; Exact parent SHA256 82377ab37d2990c39c50d75a6d8590f85b38a1d1fca0a9fd1c531ddc7592630e.
; Reuse historical S2j staging/metadata and S2d ExtSprite LVO ABI.
; All current/staged extents are pinned and disjoint by typed audit.
; Only the target upper channel(s) can change. No direct CHIP/Copper
; write, no new registry, no rebind of old LOF/SHF snapshots.
; Before effect full audit; during state15/stage2, strict I2g witness
; and exact target refs (old or new). After metadata commit full audit.
; Failure after effect quarantines and keeps both owned frame sets.
; Old stage can be reclaimed only after qualified phase1/3 proof.
; Same two hidden TOF checks as S2d, plus exact live context.
; This is CPU qualification, not universal physical DMA proof.

; Return Z iff not a mixed transaction. Preserve every register.
s3xp_is_mixed:
    tst.l XP_MODE(a2)
    beq.s s3xp_is_mixed_out
    move.l a0,-(sp)
    movea.l I_ROOT(a2),a0
    tst.l 1844(a0)
    movea.l (sp)+,a0
s3xp_is_mixed_out:
    rts

s3xp_frame_active:
    clr.l XP_OP(a2)
    move.l #-209,I_PHASE(a2)
    bsr.l s3xp_upper_guard
    cmpi.l #-211,d0
    beq.l s3xp_upper_pending
    cmpi.l #1,d0
    bne.w p2i_end
    bra.l s3xp_active_legacy

; Legacy metadata code commits anchor immediately after exchange.
; For mixed operations defer it until the final typed postcheck.
s3xp_frame_anchor:
    bsr.w s3xp_is_mixed
    beq.l s2h_commit_anchor
    rts

s3xp_frame_finish:
    tst.l XP_OP(a2)
    bne.s s3xp_frame_final
    ; Reached only if the existing S2j current raster key matched.
    ; A no-op Flip is the same-raster move, not a second transaction.
    clr.l K_FLIP(a2)
    movea.l I_ROOT(a2),a0
    movea.l I_REC(a2),a4
    bra.l s3xp_upper_move
s3xp_frame_final:
    bsr.l s3xp_upper_guard
    cmpi.l #1,d0
    bne.l s3xp_upper_pending
    bsr.l s2d_pub_palette
    tst.l d0
    beq.l s3xp_upper_pending
    bsr.l s2h_commit_anchor
    bra.w p2i_success

s3xp_frame_failure:
    tst.l XP_OP(a2)
    bne.l s3xp_upper_pending
    cmpi.l #-211,I_RESULT(a2)
    beq.l s3xp_upper_pending
    bra.w p2i_end

; A0 selected pinned descriptor, D0 physical upper channel, D1 visible
; (0 = hidden sentinel, 1 = target origin). Check exact OS references
; after strict current pair context; never follow a foreign table entry.
s3xp_frame_ref:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a4
    move.l d0,d6
    move.l d1,d5
    bsr.l s3xp_upper_pair_only
    cmpi.l #1,d0
    bne.w s3xp_ref_no
    cmpi.l #2,d6
    bcs.w s3xp_ref_no
    cmpi.l #7,d6
    bhi.w s3xp_ref_no
    cmp.w 10(a4),d6
    bne.w s3xp_ref_no
    movea.l I_REC(a2),a3
    movea.l I_GFX(a2),a6
    move.l 208(a6),d0
    cmp.l 48(a3),d0
    bne.w s3xp_ref_no
    movea.l d0,a1
    cmpa.l (a1,d6.l*4),a4
    bne.w s3xp_ref_no
    move.l 38(a6),d0
    cmp.l 44(a3),d0
    bne.w s3xp_ref_no
    movea.l d0,a0
    move.l d0,d4
    addi.l #176,d4
    moveq #0,d2
    move.l #257,d3
    tst.l d5
    beq.s s3xp_ref_pos
    move.l (a4),d4
    move.l I_X(a2),d2
    move.l I_Y(a2),d3
s3xp_ref_pos:
    cmp.w 6(a4),d2
    bne.s s3xp_ref_no
    cmp.w 8(a4),d3
    bne.s s3xp_ref_no
    lea 88(a0,d6.l*8),a0
    move.l d6,d0
    lsl.l #2,d0
    addi.w #$120,d0
    cmp.w (a0),d0
    bne.s s3xp_ref_no
    addq.w #2,d0
    cmp.w 4(a0),d0
    bne.s s3xp_ref_no
    moveq #0,d0
    move.w 2(a0),d0
    swap d0
    move.w 6(a0),d0
    cmp.l d4,d0
    bne.s s3xp_ref_no
    moveq #1,d0
    bra.s s3xp_ref_out
s3xp_ref_no:
    moveq #0,d0
s3xp_ref_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 field offset 52 (current) or 72 (stage); D1 hidden/visible.
s3xp_frame_refs:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d0,d7
    move.l d1,d5
    movea.l I_REC(a2),a3
    movea.l (a3,d7.w),a0
    move.l 20(a3),d0
    bsr.w s3xp_frame_ref
    cmpi.l #1,d0
    bne.s s3xp_frame_refs_out
    cmpi.l #4,16(a3)
    bne.s s3xp_frame_refs_out
    addq.l #4,d7
    movea.l (a3,d7.w),a0
    move.l 20(a3),d0
    addq.l #1,d0
    move.l d5,d1
    bsr.w s3xp_frame_ref
s3xp_frame_refs_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 descriptor field offset, D1 hidden/visible.
s3xp_frame_move_os:
    movea.l I_REC(a2),a3
    movea.l (a3,d0.w),a1
    movea.l 36(a3),a0
    movea.l I_GFX(a2),a6
    tst.l d1
    bne.s s3xp_frame_move_visible
    moveq #0,d0
    move.l #257,d1
    bra.s s3xp_frame_move_call
s3xp_frame_move_visible:
    move.l I_X(a2),d0
    move.l I_Y(a2),d1
s3xp_frame_move_call:
    jsr -426(a6)
    rts

; D0 current descriptor offset, D1 new descriptor offset.
; Exact historical ChangeExtSpriteA uses explicit empty TagItem list.
s3xp_frame_change:
    movea.l I_REC(a2),a3
    movea.l (a3,d0.w),a1
    move.l a2,-(sp)
    movea.l (a3,d1.w),a2
    movea.l (a3),a6
    bsr.l s2d_c_change
    movea.l (sp)+,a2
    rts

; D0 first descriptor field. Legacy all-eight unreferenced scanner,
; after exact context check. No read through foreign pointers.
s3xp_frame_unreferenced:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d0,d6
    bsr.l s3xp_upper_pair_only
    cmpi.l #1,d0
    bne.s s3xp_frame_unref_out
    movea.l I_REC(a2),a3
    move.l 12(a3),d4
    lsr.l #4,d4
    move.l 60(a3),d7
    movea.l (a3,d6.w),a0
    bsr.l s2d_x_unreferenced
    tst.l d0
    beq.s s3xp_frame_unref_out
    cmpi.l #4,16(a3)
    bne.s s3xp_frame_unref_out
    addq.l #4,d6
    movea.l (a3,d6.w),a0
    bsr.l s2d_x_unreferenced
s3xp_frame_unref_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; A0 receipt, A6 graphics, D0/D1 target, A2 public frame.
; Public S2j already resolved and staged all exact metadata.
s3xp_frame_exchange:
    bsr.w s3xp_is_mixed
    beq.l AGSP_S2D_EXT_EXCHANGE
    movem.l d2-d7/a0-a6,-(sp)
    bsr.l s3xp_upper_guard
    cmpi.l #-211,d0
    beq.w s3xp_exchange_pending
    cmpi.l #1,d0
    bne.w s3xp_exchange_no
    movea.l I_REC(a2),a4
    cmpi.l #1,80(a4)
    beq.s s3xp_exchange_stage
    cmpi.l #3,80(a4)
    bne.w s3xp_exchange_no
s3xp_exchange_stage:
    moveq #72,d0
    bsr.w s3xp_frame_unreferenced
    tst.l d0
    beq.w s3xp_exchange_no
    ; Mark BEFORE the first OS effect. Neither old nor new can be
    ; freed until both halves and all native references are proved.
    move.l #1,XP_OP(a2)
    move.l #15,24(a4)
    move.l #2,80(a4)
    moveq #52,d0
    moveq #0,d1
    bsr.w s3xp_frame_move_os
    moveq #52,d0
    moveq #0,d1
    bsr.w s3xp_frame_refs
    cmpi.l #1,d0
    bne.w s3xp_exchange_pending
    movea.l I_GFX(a2),a6
    move.l 500(a6),d6
    moveq #1,d7
s3xp_exchange_fence:
    movea.l I_GFX(a2),a6
    jsr -270(a6)
    moveq #52,d0
    moveq #0,d1
    bsr.w s3xp_frame_refs
    cmpi.l #1,d0
    bne.w s3xp_exchange_pending
    ; Exact P12 V40 counter contract: each wait must advance 1..16.
    movea.l I_GFX(a2),a6
    move.l 500(a6),d0
    move.l d0,d1
    sub.l d6,d1
    beq.w s3xp_exchange_pending
    cmpi.l #16,d1
    bhi.w s3xp_exchange_pending
    move.l d0,d6
    dbra d7,s3xp_exchange_fence
    movea.l I_REC(a2),a4
    cmpi.l #4,16(a4)
    bne.s s3xp_exchange_even
    moveq #56,d0
    moveq #76,d1
    bsr.w s3xp_frame_change
    tst.l d0
    beq.w s3xp_exchange_pending
    movea.l 76(a4),a0
    move.l 20(a4),d0
    addq.l #1,d0
    moveq #0,d1
    bsr.w s3xp_frame_ref
    cmpi.l #1,d0
    bne.w s3xp_exchange_pending
    movea.l 52(a4),a0
    move.l 20(a4),d0
    moveq #0,d1
    bsr.w s3xp_frame_ref
    cmpi.l #1,d0
    bne.w s3xp_exchange_pending
s3xp_exchange_even:
    moveq #52,d0
    moveq #72,d1
    bsr.w s3xp_frame_change
    tst.l d0
    beq.w s3xp_exchange_pending
    moveq #72,d0
    moveq #0,d1
    bsr.w s3xp_frame_refs
    cmpi.l #1,d0
    bne.w s3xp_exchange_pending
    moveq #72,d0
    moveq #1,d1
    bsr.w s3xp_frame_move_os
    moveq #72,d0
    moveq #1,d1
    bsr.w s3xp_frame_refs
    cmpi.l #1,d0
    bne.w s3xp_exchange_pending
    moveq #52,d0
    bsr.w s3xp_frame_unreferenced
    cmpi.l #1,d0
    bne.w s3xp_exchange_pending
    ; The public S2j continuation swaps cache/image/raster metadata
    ; immediately after this descriptor commit. No free in between.
    movea.l I_REC(a2),a4
    move.l 52(a4),d0
    move.l 72(a4),52(a4)
    move.l d0,72(a4)
    move.l 56(a4),d0
    move.l 76(a4),56(a4)
    move.l d0,76(a4)
    move.l #3,80(a4)
    move.l #31,24(a4)
    moveq #1,d0
    moveq #0,d1
    bra.s s3xp_exchange_out
s3xp_exchange_pending:
    move.l #1,XP_OP(a2)
    moveq #0,d0
    moveq #2,d1
    bra.s s3xp_exchange_out
s3xp_exchange_no:
    moveq #0,d0
    moveq #1,d1
s3xp_exchange_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; Retire only already-detached (1) or already-fenced (3) stage.
; The public continuation clears the old stage metadata/cache.
s3xp_frame_drop:
    bsr.w s3xp_is_mixed
    beq.l AGSP_S2D_EXT_DROP_STAGE
    movem.l d2-d7/a0-a6,-(sp)
    bsr.l s3xp_upper_guard
    cmpi.l #-211,d0
    beq.s s3xp_drop_pending
    cmpi.l #1,d0
    bne.s s3xp_drop_no
    movea.l I_REC(a2),a4
    cmpi.l #1,80(a4)
    beq.s s3xp_drop_stage
    cmpi.l #3,80(a4)
    bne.s s3xp_drop_no
s3xp_drop_stage:
    moveq #72,d0
    bsr.w s3xp_frame_unreferenced
    cmpi.l #1,d0
    bne.s s3xp_drop_no
    move.l a2,-(sp)
    movea.l 72(a4),a2
    clr.l 72(a4)
    movea.l (a4),a6
    jsr -1032(a6)
    movea.l (sp)+,a2
    bsr.l s3xp_upper_pair_only
    cmpi.l #1,d0
    bne.s s3xp_drop_pending
    tst.l 76(a4)
    beq.s s3xp_drop_commit
    move.l a2,-(sp)
    movea.l 76(a4),a2
    clr.l 76(a4)
    movea.l (a4),a6
    jsr -1032(a6)
    movea.l (sp)+,a2
    bsr.l s3xp_upper_pair_only
    cmpi.l #1,d0
    bne.s s3xp_drop_pending
s3xp_drop_commit:
    clr.l 80(a4)
    moveq #1,d0
    moveq #0,d1
    bra.s s3xp_drop_out
s3xp_drop_pending:
    move.l #-211,I_RESULT(a2)
s3xp_drop_no:
    moveq #0,d0
    moveq #1,d1
s3xp_drop_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts
    even
