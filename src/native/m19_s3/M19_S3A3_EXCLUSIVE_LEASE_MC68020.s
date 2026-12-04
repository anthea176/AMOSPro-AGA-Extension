; AGA_NATIVE_MIN_CPU: MC68020
; I3c-owner lease: private v14 service, before public low records exist.
; P12 source 639d542c81c4aa0d80ab07fd74b3d2417c57297d.
; Exact parent owner SHA256 6e6870d886b75654c16fce2f796497b4622057526613a7e55db842ee47c9714b.
; A0 authenticated borrowed v14 root, A5 owning AMOS, A3 cursor cache.
; D0 action 0 initial lease, 1 reclaim after publication, 2 consume.
; D1 common width, D2=1 caller proof, D3 exact OS upper owned mask.
; Caller proves upper receipts, palette, allocation lifetimes, serialized
; private V40 progressive view and absence of alternate/IRQ writers.
; No actual pack or public record here. Action 2 is ONLY for a caller
; keeping task serialization across consume and subsequent detached pack.
; READY: 0 initial, 1 lease, 2 consumed (not a grant, no second pack).
; VIEWGEN and SAFEGEN are the existing reserved v14 LONGs. No new state.
; 1 accepted, 0 refusal, -211 uncertain: retain all resources, no retry.
; P11/P12 producer proof is conditional, not a physical DMA measurement.
; No waits under Forbid/Disable, no DMA/Copper/stream writes here.
; Reclaim calls I2h action2/proof2 only after two checked VBL advances.
; All except D0 preserved. This service is private and not yet callable
; through AMOS. V40 layout check is a private eligibility guard.
S3X_LE_SPECIAL equ 472
S3X_LE_DBLIST equ 476
S3X_LE_VBCOUNTER equ 500

AGSP_S3A3_LEASE:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d0,d4
    cmpi.l #2,d4
    bhi.w s3x_le_no
    cmpi.l #1,d2
    bne.w s3x_le_no
    move.l d1,d7
    cmpi.l #16,d7
    beq.s s3x_le_width
    cmpi.l #32,d7
    beq.s s3x_le_width
    cmpi.l #64,d7
    bne.w s3x_le_no
s3x_le_width:
    move.l d3,d5
    andi.l #$ffffff03,d3
    bne.w s3x_le_no
    movea.l a0,a4
    bsr.l s3x_ow_owner
    tst.l d0
    beq.w s3x_le_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_le_pending
    cmpi.l #1,d4
    beq.w s3x_le_reclaim
    bsr.l i3c16_s3f_lock
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_le_unlock_no
    tst.l d4
    bne.s s3x_le_consume
    move.l S3X_READY(a4),d0
    or.l S3X_VIEWGEN(a4),d0
    or.l S3X_SAFEGEN(a4),d0
    or.l S3X_SWAP+24(a4),d0
    or.l S3X_SWAP+28(a4),d0
    bne.w s3x_le_unlock_no
    bsr.w s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_le_unlock
    move.l d1,S3X_VIEWGEN(a4)
    move.l #1,S3X_READY(a4)
    bra.w s3x_le_unlock
s3x_le_consume:
    cmpi.l #1,S3X_READY(a4)
    bne.w s3x_le_unlock_no
    move.l S3X_SWAP+28(a4),d0
    cmpi.l #-1,d0
    beq.w s3x_le_unlock_no
    cmp.l S3X_SAFEGEN(a4),d0
    bne.w s3x_le_unlock_no
    bsr.w s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_le_unlock
    move.l #2,S3X_READY(a4)
    bra.w s3x_le_unlock

s3x_le_reclaim:
    ; The caller has consumed a lease and I2h has published exactly once.
    ; Keep the old bank pinned until the P11 fence and I2h reclaim pass.
    cmpi.l #2,S3X_SWAP(a4)
    bne.w s3x_le_no
    cmpi.l #2,S3X_READY(a4)
    bne.w s3x_le_no
    move.l S3X_SAFEGEN(a4),d0
    addq.l #1,d0
    beq.w s3x_le_no
    cmp.l S3X_SWAP+28(a4),d0
    bne.w s3x_le_no
    bsr.w s3x_le_check
    cmpi.l #1,d0
    bne.w s3x_le_out
    movea.l S3X_RESERVED(a4),a6
    move.l S3X_LE_VBCOUNTER(a6),d6
    moveq #1,d2
s3x_le_wait:
    movea.l S3X_RESERVED(a4),a6
    jsr -270(a6)
    bsr.w s3x_le_check
    cmpi.l #1,d0
    bne.w s3x_le_out
    movea.l S3X_RESERVED(a4),a6
    move.l S3X_LE_VBCOUNTER(a6),d0
    move.l d0,d1
    sub.l d6,d1
    beq.w s3x_le_no
    cmpi.l #16,d1
    bhi.w s3x_le_no
    move.l d0,d6
    dbra d2,s3x_le_wait
    ; Owner helper changes D6 (dispatch index), save VBlank snapshot.
    move.l d6,-(sp)
    moveq #2,d0
    moveq #2,d1
    bsr.l s3x_ow_swap_call
    move.l (sp)+,d6
    cmpi.l #-211,d0
    beq.w s3x_le_quarantine
    cmpi.l #1,d0
    bne.w s3x_le_out
    ; I2h has made the bank reclaimable internally; any subsequent
    ; uncertainty must not return a lease or permit a second reclaim.
    bsr.l i3c16_s3f_lock
    bsr.w s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_le_unlock_quarantine
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_le_unlock_quarantine
    cmpi.l #2,S3X_READY(a4)
    bne.w s3x_le_unlock_quarantine
    move.l S3X_SAFEGEN(a4),d0
    addq.l #1,d0
    beq.w s3x_le_unlock_quarantine
    cmp.l S3X_SWAP+28(a4),d0
    bne.w s3x_le_unlock_quarantine
    movea.l S3X_RESERVED(a4),a6
    move.l S3X_LE_VBCOUNTER(a6),d1
    sub.l d6,d1
    cmpi.l #2,d1
    bcs.w s3x_le_unlock_quarantine
    cmpi.l #16,d1
    bhi.w s3x_le_unlock_quarantine
    move.l d0,S3X_SAFEGEN(a4)
    move.l #1,S3X_READY(a4)
    moveq #1,d0
    bra.w s3x_le_unlock

s3x_le_check:
    bsr.l i3c16_s3f_lock
    bsr.w s3x_le_guard
    bsr.l i3c16_s3f_unlock
    rts
s3x_le_unlock_quarantine:
    bset #7,S3X_ALLOC_JOURNAL(a4)
    move.l #-211,d0
    bra.s s3x_le_unlock
s3x_le_unlock_no:
    moveq #0,d0
s3x_le_unlock:
    bsr.l i3c16_s3f_unlock
    bra.s s3x_le_out
s3x_le_quarantine:
    bset #7,S3X_ALLOC_JOURNAL(a4)
s3x_le_pending:
    move.l #-211,d0
    bra.s s3x_le_out
s3x_le_no:
    moveq #0,d0
s3x_le_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Guard with caller's Forbid. D1 returns the SpecialCounter on success.
; Recheck the real v14 borrow, actual four spans, strict current context,
; P12 V40 startup and the selected LOF through CEND, with IRQs enabled.
s3x_le_guard:
    movem.l d1-d7/a0-a6,-(sp)
    bsr.l s3x_ow_owner
    tst.l d0
    beq.w s3x_le_guard_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_le_guard_pending
    cmp.l S3X_ALLOC_JOURNAL(a4),d7
    bne.w s3x_le_guard_no
    bsr.l s3x_da_guard
    tst.l d0
    beq.w s3x_le_guard_no
    bsr.l s3x_ow_cursor
    tst.l d0
    beq.w s3x_le_guard_no
    cmpi.l #4,S3X_PAIR(a4)
    bne.w s3x_le_guard_no
    move.l S3X_SWAP(a4),d0
    cmpi.l #1,d0
    beq.s s3x_le_guard_phase
    cmpi.l #2,d0
    bne.w s3x_le_guard_no
s3x_le_guard_phase:
    bsr.w s3x_le_banks
    tst.l d0
    beq.w s3x_le_guard_no
    move.l S3X_RESERVED(a4),d0
    move.l #504,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_le_guard_no
    movea.l S3X_RESERVED(a4),a6
    cmpi.w #40,20(a6)
    bne.w s3x_le_guard_no
    cmpi.w #504,18(a6)
    bcs.w s3x_le_guard_no
    tst.l S3X_LE_DBLIST(a6)
    bne.w s3x_le_guard_no
    move.l S3X_LE_SPECIAL(a6),d3
    tst.l d4
    beq.s s3x_le_guard_context
    cmp.l S3X_VIEWGEN(a4),d3
    bne.w s3x_le_guard_no
s3x_le_guard_context:
    moveq #1,d0
    moveq #1,d6
    bsr.l s3x_ow_context_call
    cmpi.l #-211,d0
    beq.w s3x_le_guard_lost
    cmpi.l #1,d0
    bne.w s3x_le_guard_no
    movea.l S3X_RESERVED(a4),a6
    cmp.l S3X_LE_SPECIAL(a6),d3
    bne.w s3x_le_guard_no
    tst.l S3X_LE_DBLIST(a6)
    bne.w s3x_le_guard_no
    move.w $dff002,d0
    andi.w #$02a0,d0
    cmpi.w #$02a0,d0
    bne.w s3x_le_guard_no
    move.l 38(a6),d0
    move.l #164,d1
    bsr.l i3c16_s3f_type
    btst #1,d0
    beq.w s3x_le_guard_no
    movea.l 38(a6),a0
    bsr.w s3x_le_startup
    cmpi.l #1,d0
    bne.w s3x_le_guard_no
    movea.l S3X_WITNESS+20(a4),a0
    moveq #0,d1
    move.w 8(a0),d1
    movea.l S3X_WITNESS+24(a4),a0
    bsr.w s3x_le_other_ptrs
    cmpi.l #1,d0
    bne.w s3x_le_guard_no
    cmp.l S3X_LE_SPECIAL(a6),d3
    bne.w s3x_le_guard_no
    tst.l S3X_LE_DBLIST(a6)
    bne.w s3x_le_guard_no
    move.l d3,(sp)              ; return snapshot in saved D1
    moveq #1,d0
    bra.s s3x_le_guard_out
s3x_le_guard_lost:
    bset #7,S3X_ALLOC_JOURNAL(a4)
s3x_le_guard_pending:
    move.l #-211,d0
    bra.s s3x_le_guard_out
s3x_le_guard_no:
    moveq #0,d0
s3x_le_guard_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3x_le_banks:
    movem.l d1-d7/a0-a6,-(sp)
    lea S3X_PAIR(a4),a0
    cmpa.l S3X_SWAP+4(a4),a0
    bne.w s3x_le_banks_no
    move.l S3X_SWAP+24(a4),d0
    cmpi.l #1,d0
    bhi.w s3x_le_banks_no
    move.l S3X_SWAP+28(a4),d1
    andi.l #1,d1
    cmp.l d1,d0
    bne.w s3x_le_banks_no
    lea S3X_SWAP+8(a4),a3
    move.l (a3,d0.l*8),d1
    cmp.l S3X_PAIR+36(a4),d1
    bne.w s3x_le_banks_no
    move.l 4(a3,d0.l*8),d1
    cmp.l S3X_PAIR+40(a4),d1
    bne.w s3x_le_banks_no
    move.l d7,d5
    lsr.l #3,d5
    subq.l #1,d5
    move.l #4096,d6
    cmpi.l #64,d7
    bne.s s3x_le_banks_size
    move.l #8192,d6
s3x_le_banks_size:
    movea.l 4.w,a6
    moveq #3,d3
s3x_le_banks_next:
    bsr.l s3x_da_span
    tst.l d0
    beq.s s3x_le_banks_no
    addq.l #4,a3
    dbra d3,s3x_le_banks_next
    moveq #1,d0
    bra.s s3x_le_banks_out
s3x_le_banks_no:
    moveq #0,d0
s3x_le_banks_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Exact P12 producer scans, adapted only to v14 bank offsets/width.
s3x_le_startup:
        movem.l d1-d7/a0-a4,-(sp)
        move.l #4096,d4
        cmpi.l #64,d7
        bne.s s3x_le_ci_size
        move.l #8192,d4
s3x_le_ci_size:
        cmpi.l #$0c01fffe,152(a0)
        bne.w s3x_le_startup_no
        cmpi.l #$0c01fffe,156(a0)
        bne.w s3x_le_startup_no
        cmpi.l #$008a0000,160(a0)
        bne.w s3x_le_startup_no
        movea.l a0,a1
        moveq #21,d7
s3x_le_ci_prefix:
        move.w (a1),d0
        btst #0,d0
        bne.s s3x_le_ci_wait
        andi.w #$01fe,d0
        cmpi.w #$80,d0
        bcs.s s3x_le_ci_dma
        cmpi.w #$8a,d0
        bls.w s3x_le_startup_no
s3x_le_ci_dma:
        cmpi.w #$96,d0
        bne.s s3x_le_ci_sprite
        move.w 2(a1),d1
        btst #15,d1
        bne.s s3x_le_ci_next
        andi.w #$02a0,d1
        bne.w s3x_le_startup_no
        bra.s s3x_le_ci_next
s3x_le_ci_sprite:
        cmpi.w #$120,d0
        bcs.s s3x_le_ci_next
        cmpi.w #$13e,d0
        bls.w s3x_le_startup_no
        bra.s s3x_le_ci_next
s3x_le_ci_wait:
        btst #0,3(a1)
        bne.w s3x_le_startup_no
s3x_le_ci_next:
        addq.l #4,a1
        dbra d7,s3x_le_ci_prefix
        moveq #7,d7
        move.w #$120,d6
s3x_le_ci_pair:
        cmp.w (a1),d6
        bne.w s3x_le_startup_no
        addq.w #2,d6
        cmp.w 4(a1),d6
        bne.w s3x_le_startup_no
        addq.w #2,d6
        moveq #0,d0
        move.w 2(a1),d0
        swap d0
        move.w 6(a1),d0
        tst.l d0                    ; low WORD may be zero, pointer is LONG
        beq.w s3x_le_startup_no
        lea S3X_SWAP+8(a4),a2
        moveq #3,d5
s3x_le_ci_bank:
        move.l d0,d1
        sub.l (a2)+,d1
        cmp.l d4,d1
        bcs.w s3x_le_startup_no
        dbra d5,s3x_le_ci_bank
        addq.l #8,a1
        dbra d7,s3x_le_ci_pair
        moveq #1,d0
        bra.s s3x_le_startup_out
s3x_le_startup_no:
        moveq #0,d0
s3x_le_startup_out:
        movem.l (sp)+,d1-d7/a0-a4
        rts

; Selected LOF count is bounded and validated by the existing core.
; This experiment only accepts other sprite pointers from CopInit.
s3x_le_other_ptrs:
        movem.l d1-d2/a0,-(sp)
        tst.l d1
        beq.s s3x_le_other_no
        cmpi.l #8192,d1
        bhi.s s3x_le_other_no
s3x_le_other_loop:
        move.l (a0)+,d0
        cmpi.l #$fffffffe,d0
        beq.s s3x_le_other_yes
        swap d0
        btst #0,d0
        bne.s s3x_le_other_next
        andi.w #$01fe,d0
        cmpi.w #$128,d0
        bcs.s s3x_le_other_next
        cmpi.w #$13e,d0
        bls.s s3x_le_other_no
s3x_le_other_next:
        subq.l #1,d1
        bne.s s3x_le_other_loop
s3x_le_other_no:
        moveq #0,d0
        bra.s s3x_le_other_out
s3x_le_other_yes:
        moveq #1,d0
s3x_le_other_out:
        movem.l (sp)+,d1-d2/a0
        rts


    even
