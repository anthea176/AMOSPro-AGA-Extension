; AGA_NATIVE_MIN_CPU: MC68020
; Mixed upper Off / Bank Free on the exact qualified frame parent
; 827d9ceceeaf9117b4f5264a5fc70ca863a20dfea612e2e1a9966d672eb2b4e1.
; One named borrow. All allocations authenticated by the typed audit.
; Consume the exact old OS ownership bits before FreeSprite. A changed
; upper mask is derived from the target receipt, never inferred from
; an arbitrary OS mask. Keep the low pair, cursor and front unchanged.
; Strict I2g + P12 producer checks and legacy all-eight reference
; proof after each release and each of two real VBlank counter steps.
; Reuse legacy reclaim only after the record reaches proven state20.
; On uncertainty retain all possibly referenced resources, sticky -211.
; Bank Free matching both engines retires upper first, then one low
; transaction. Any failure after partial retirement is sticky -211,
; never advertised as a clean refusal or automatic rollback.
; No bank Erase, no new CORE relay, no direct Copper writes.
; Pair10 rearm is deliberately NOT part of this tranche.

s3xp_off_mixed:
    movea.l a4,a0
    bsr.w s3xp_retire_mixed
    move.l d0,I_RESULT(a2)
    bra.w p2i_end

s3xp_bank_mixed:
    ; The old pre-scan found a matching upper. Require a live, proven
    ; pair before any effect (a retained state10 is not live).
    bsr.l s3xp_upper_guard
    cmpi.l #-211,d0
    beq.l s3xp_upper_pending
    cmpi.l #1,d0
    bne.w p2i_end
    clr.l XP_TARGET(a2)
    movea.l I_ROOT(a2),a4
    lea 52(a4),a0
    moveq #5,d7
s3xp_bank_mixed_next:
    tst.l 96(a0)
    beq.s s3xp_bank_mixed_skip
    move.l I_BANK(a2),d0
    cmp.l 100(a0),d0
    bne.s s3xp_bank_mixed_skip
    bsr.w s3xp_retire_mixed
    cmpi.l #1,d0
    bne.s s3xp_bank_mixed_fail
    move.l #1,XP_TARGET(a2)
s3xp_bank_mixed_skip:
    lea 228(a0),a0
    dbra d7,s3xp_bank_mixed_next
    move.l #3,XP_OP(a2)
    bsr.l s3xp_request_zero
    move.l I_BANK(a2),XP_REQ(a2)
    bra.l s3xp_submit
s3xp_bank_mixed_fail:
    tst.l XP_TARGET(a2)
    bne.l s3xp_upper_pending
    move.l d0,I_RESULT(a2)
    bra.w p2i_end

; Scratch allocation or clean low refusal after an upper retirement
; is not a clean all-bank refusal. No retry through the normal API.
s3xp_bank_partial:
    cmpi.l #3,XP_OP(a2)
    bne.s s3xp_bank_partial_out
    cmpi.l #1,XP_TARGET(a2)
    bne.s s3xp_bank_partial_out
    cmpi.l #1,I_RESULT(a2)
    beq.s s3xp_bank_partial_out
    movea.l I_ROOT(a2),a0
    bset #7,1844(a0)
    move.l #-211,I_RESULT(a2)
s3xp_bank_partial_out:
    rts

; A0 exact occupied upper receipt. Preserve all except D0.
s3xp_retire_mixed:
    movem.l d1-d7/a0-a6,-(sp)
    move.l a0,I_REC(a2)
    movea.l a0,a4
    bsr.l s3xp_upper_guard
    cmpi.l #-211,d0
    beq.w s3xp_ret_pending
    cmpi.l #1,d0
    bne.w s3xp_ret_no
    bsr.w s3xp_ret_proof
    cmpi.l #-211,d0
    beq.w s3xp_ret_pending
    cmpi.l #1,d0
    bne.w s3xp_ret_no
    cmpi.l #31,24(a4)
    bne.w s3xp_ret_no
    move.l 20(a4),d6
    cmpi.l #2,d6
    bcs.w s3xp_ret_no
    cmpi.l #7,d6
    bhi.w s3xp_ret_no
    cmpi.l #4,16(a4)
    bne.s s3xp_ret_simple
    move.l #$80000003,84(a4)
    move.l #5,24(a4)
    addq.l #1,d6
    bsr.w s3xp_ret_release
    cmpi.l #1,d0
    bne.w s3xp_ret_pending
    subq.l #1,d6
    bra.s s3xp_ret_even
s3xp_ret_simple:
    move.l #$80000001,84(a4)
s3xp_ret_even:
    move.l #4,24(a4)
    bsr.w s3xp_ret_release
    cmpi.l #1,d0
    bne.w s3xp_ret_pending
    moveq #1,d0
    bsr.w s3xp_ret_refs
    cmpi.l #1,d0
    bne.w s3xp_ret_pending
    movea.l I_GFX(a2),a6
    move.l 500(a6),d6
    moveq #1,d7
s3xp_ret_wait:
    movea.l I_GFX(a2),a6
    jsr -270(a6)
    bsr.w s3xp_ret_proof
    cmpi.l #1,d0
    bne.w s3xp_ret_pending
    moveq #1,d0
    bsr.w s3xp_ret_refs
    cmpi.l #1,d0
    bne.w s3xp_ret_pending
    movea.l I_GFX(a2),a6
    move.l 500(a6),d0
    move.l d0,d1
    sub.l d6,d1
    beq.w s3xp_ret_pending
    cmpi.l #16,d1
    bhi.w s3xp_ret_pending
    move.l d0,d6
    dbra d7,s3xp_ret_wait
    ; Only now license the exact historical reclaim operation.
    move.l #20,24(a4)
    movea.l a4,a0
    movea.l I_GFX(a2),a6
    bsr.l AGSP_S2D_EXT_RECLAIM
    tst.l d0
    beq.w s3xp_ret_pending
    movea.l a4,a0
    move.l #172,d0
    bsr.l s2f_reg_free
    movea.l a4,a0
    move.l #180,d0
    bsr.l s2f_reg_free
    movea.l a4,a0
    moveq #56,d0
s3xp_ret_zero:
    clr.l (a0)+
    dbra d0,s3xp_ret_zero
    movea.l I_ROOT(a2),a0
    subq.l #1,(a0)
    bsr.l s3xp_upper_guard
    cmpi.l #1,d0
    bne.s s3xp_ret_pending
    moveq #1,d0
    bra.s s3xp_ret_out
s3xp_ret_pending:
    movea.l I_ROOT(a2),a0
    bset #7,1844(a0)
    move.l #-211,d0
    bra.s s3xp_ret_out
s3xp_ret_no:
    moveq #0,d0
s3xp_ret_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D6 selected channel. Caller consumed its receipt bit. Do not copy
; an arbitrary post-OS mask into the persistent pair identity.
s3xp_ret_release:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l I_ROOT(a2),a3
    move.l XP_MASK(a2),d5
    cmp.l 1704(a3),d5
    bne.w s3xp_ret_release_no
    btst d6,d5
    beq.w s3xp_ret_release_no
    bclr d6,d5
    move.l d6,d0
    movea.l I_GFX(a2),a6
    jsr -414(a6)
    move.l d5,d0
    ori.b #3,d0
    cmp.b 166(a6),d0
    bne.s s3xp_ret_release_no
    move.l d5,1704(a3)
    move.l d5,XP_MASK(a2)
    bsr.w s3xp_ret_proof
    cmpi.l #1,d0
    bne.s s3xp_ret_release_no
    moveq #0,d0
    bsr.w s3xp_ret_refs
    bra.s s3xp_ret_release_out
s3xp_ret_release_no:
    moveq #0,d0
s3xp_ret_release_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0=1 also exclude all of the target's used descriptor/stream
; extents from all eight sampled slots. Exact S2d retirement helpers.
; A2 remains public frame; legacy helpers use A3=record, A5=Gfx.
s3xp_ret_refs:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d0,-(sp)
    movea.l I_REC(a2),a3
    movea.l I_GFX(a2),a5
    movea.l a5,a6
    bsr.l s2d_r_validate
    tst.l d0
    beq.s s3xp_ret_refs_out
    bsr.l s2d_r_mask
    tst.l d0
    beq.s s3xp_ret_refs_out
    bsr.l s2d_r_slots
    tst.l d0
    beq.s s3xp_ret_refs_out
    moveq #0,d0
    bsr.l s2d_r_one
    tst.l d0
    beq.s s3xp_ret_refs_out
    moveq #1,d0
    bsr.l s2d_r_one
    tst.l d0
    beq.s s3xp_ret_refs_out
    tst.l (sp)
    beq.s s3xp_ret_refs_out
    bsr.l s2d_r_no_refs
s3xp_ret_refs_out:
    addq.l #4,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Strict I2g witness + source-identical P12 producer scanners.
; A mapped CopInit prefix and selected LOF are necessary: old upper
; pointers must have no independent producers in the merged list.
s3xp_ret_proof:
    movem.l d1-d7/a0-a6,-(sp)
    bsr.l s3xp_upper_pair_only
    cmpi.l #1,d0
    bne.w s3xp_ret_proof_out
    movea.l I_ROOT(a2),a4
    movea.l I_GFX(a2),a6
    move.w $dff002,d0
    andi.w #$02a0,d0
    cmpi.w #$02a0,d0
    bne.w s3xp_ret_proof_no
    movea.l 38(a6),a0
    move.l #164,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_ret_proof_no
    move.l XP_WIDTH(a2),d7
    bsr.l s3xp_ret_startup
    cmpi.l #1,d0
    bne.w s3xp_ret_proof_no
    movea.l 1752(a4),a0
    moveq #10,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_ret_proof_no
    moveq #0,d1
    move.w 8(a0),d1
    beq.w s3xp_ret_proof_no
    cmpi.l #8192,d1
    bhi.w s3xp_ret_proof_no
    movea.l 1756(a4),a0
    cmpa.l 50(a6),a0
    bne.w s3xp_ret_proof_no
    move.l d1,d0
    lsl.l #2,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_ret_proof_no
    bsr.l s3xp_ret_other_ptrs
    cmpi.l #1,d0
    bne.w s3xp_ret_proof_no
    move.l 472(a6),d0
    cmp.l 1828(a4),d0
    bne.w s3xp_ret_proof_no
    tst.l 476(a6)
    bne.w s3xp_ret_proof_no
    moveq #1,d0
    bra.s s3xp_ret_proof_out
s3xp_ret_proof_no:
    moveq #0,d0
s3xp_ret_proof_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
