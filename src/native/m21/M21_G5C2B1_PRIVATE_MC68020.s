; AGA_NATIVE_MIN_CPU: MC68020
; Private, unreferenced proof capsule. No AMOS token or dispatcher route.
; A0 pinned 116-byte record (first 96 S3a2, +96 logical ID, +100 layer,
; +104 9 RGB bytes, extends to +113 -> 116-byte allocation).
; A1 pinned fresh G5C2a3 receipt (184 bytes) captured under SAME exclusive
; registry borrow. Caller owns all exact detached allocations and pins
; owner/Screen/View/VP/CMap/Gfx; active receipt refresh/borrow integration
; is G5C2b2, not provided by this capsule. Not an arbitrary pointer API.
; A6 Gfx, A5 AMOS. D0 op 0 claim / 1 show / 2 move / 3 retire+reclaim.
; D1,D2 physical top-left (after caller's checked hotspot) for show/move.
; D0/D1 result: 1/0 success, 0/1 refusal, 0/2 retain journal/pending.
; No writes except existing lifecycle receipt and stack. No RGB writes.
    bra.w b1_private
    bra.w b1_plan
    bra.w b1_prepare

; +4 read-only planner: A0 fresh receipt, D0 layer 0..3, D1 ID 1..64.
; Return physical channel 3/5/7 or 0; vacancy is NOT a grant.
b1_plan:
    movem.l d1-d4,-(sp)
    cmpi.l #3,d0
    bhi.w b1_plan_no
    cmpi.l #1,d1
    blo.w b1_plan_no
    cmpi.l #64,d1
    bhi.w b1_plan_no
    cmpi.l #$440,28(a0)
    bne.w b1_plan_no
    cmpi.l #16,68(a0)
    bne.w b1_plan_no
    cmpi.l #32,72(a0)
    bne.w b1_plan_no
    cmpi.l #1,84(a0)
    bne.w b1_plan_no
    tst.l 88(a0)
    bne.w b1_plan_no
    move.l 140(a0),d2
    move.l 136(a0),d3
    not.l d3
    and.l d3,d2
    andi.l #$a8,d2
    beq.s b1_plan_no
    tst.l d0
    beq.s b1_plan_auto
    add.l d0,d0
    addq.l #1,d0
    btst d0,d2
    beq.s b1_plan_no
    bra.s b1_plan_done
b1_plan_auto:
    moveq #3,d0
b1_plan_next:
    btst d0,d2
    bne.s b1_plan_done
    addq.l #2,d0
    cmpi.l #7,d0
    bls.s b1_plan_next
b1_plan_no:
    moveq #0,d0
b1_plan_done:
    movem.l (sp)+,d1-d4
    rts

b1_private:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a3
    movea.l a1,a4
    move.l d0,d7
    move.l d1,d5
    move.l d2,d6
    cmpi.l #3,d7
    bhi.w b1_bad
    cmpa.l (a3),a6
    bne.w b1_bad
    cmpi.l #16,12(a3)
    bne.w b1_bad
    cmpi.l #2,16(a3)
    bne.w b1_bad
    move.l 20(a3),d4
    cmpi.l #3,d4
    blo.w b1_bad
    cmpi.l #7,d4
    bhi.w b1_bad
    btst #0,d4
    beq.w b1_bad
    ; Never admit a staged or attached resource.
    move.l 8(a3),d0
    or.l 56(a3),d0
    or.l 72(a3),d0
    or.l 76(a3),d0
    or.l 80(a3),d0
    bne.w b1_bad
    move.l 96(a3),d0
    cmpi.l #1,d0
    blo.w b1_bad
    cmpi.l #64,d0
    bhi.w b1_bad
    move.l 100(a3),d0
    beq.s b1_layer_ok
    move.l d4,d1
    lsr.l #1,d1
    cmp.l d1,d0
    bne.w b1_bad
b1_layer_ok:
    move.l 60(a3),d0
    beq.w b1_bad
    cmpi.l #256,d0
    bhi.w b1_bad
    ; Retirement cannot depend on the palette continuing to match.
    cmpi.l #3,d7
    beq.w b1_retire
    bsr.w b1_context
    tst.l d0
    beq.w b1_bad
    bsr.w b1_rgb
    tst.l d0
    beq.w b1_bad
    bsr.w b1_context
    tst.l d0
    beq.w b1_bad
    tst.l d7
    bne.w b1_display
    tst.l 24(a3)
    bne.w b1_bad
    btst d4,166(a6)
    bne.w b1_bad
    btst d4,452(a6)
    bne.w b1_bad
    movea.l 48(a3),a0
    tst.l (a0,d4.l*4)
    bne.w b1_bad
    cmpi.l #16,28(a3)
    bne.w b1_bad
    movea.l a3,a0
    bsr.w AGSP_S2D_EXT_RETIRE
    cmpi.l #2,d0
    bne.w b1_bad
    bsr.w b1_context
    tst.l d0
    beq.w b1_bad
    bsr.w b1_rgb
    tst.l d0
    beq.w b1_bad
    bsr.w b1_context
    tst.l d0
    beq.w b1_bad
    btst d4,166(a6)
    bne.w b1_bad
    btst d4,452(a6)
    bne.w b1_bad
    movea.l 48(a3),a0
    tst.l (a0,d4.l*4)
    bne.w b1_bad
    movea.l a3,a0
    bsr.w AGSP_S2D_ACQUIRE_BLANK_PAIR
    tst.l d0
    bne.s b1_after
    tst.l 24(a3)
    bne.w b1_pending
    bra.w b1_bad
b1_display:
    cmpi.l #304,d5
    bhi.w b1_bad
    move.l #256,d0
    sub.l 60(a3),d0
    cmp.l d0,d6
    bhi.w b1_bad
    movea.l a3,a0
    move.l d5,d0
    move.l d6,d1
    cmpi.l #1,d7
    bne.s b1_move
    bsr.w AGSP_S2D_EXT_FIRST_SHOW
    bra.s b1_after_result
b1_move:
    bsr.w AGSP_S2D_EXT_MOVE
b1_after_result:
    tst.l d0
    beq.w b1_done
b1_after:
    ; Reobservation of essential context and colors after yielding OS calls.
    ; If lost, retain the exact ownership journal, no speculative free.
    bsr.w b1_context
    tst.l d0
    beq.w b1_pending
    bsr.w b1_rgb
    tst.l d0
    beq.w b1_pending
    bsr.w b1_context
    tst.l d0
    beq.w b1_pending
    moveq #1,d0
    moveq #0,d1
    bra.w b1_done
b1_retire:
    cmpi.w #39,20(a6)
    blo.w b1_bad
    cmpi.w #40,20(a6)
    bhi.w b1_bad
    cmpi.w #453,18(a6)
    blo.w b1_bad
    cmpi.w #1032,16(a6)
    blo.w b1_bad
    ; The pinned record is the authority for cleanup even after palette loss.
    cmpi.l #32,24(a3)
    bne.s b1_retire_start
    move.l 4(a3),d0
    or.l 52(a3),d0
    bne.w b1_bad
    bra.s b1_retired
b1_retire_start:
    movea.l a3,a0
    bsr.w AGSP_S2D_EXT_RETIRE
    tst.l d0
    beq.w b1_done
    movea.l a3,a0
    bsr.w AGSP_S2D_EXT_RECLAIM
    tst.l d0
    beq.w b1_done
b1_retired:
    moveq #1,d0
    moveq #0,d1
    bra.w b1_done
b1_bad:
    moveq #0,d0
    moveq #1,d1
    bra.s b1_done
b1_pending:
    moveq #0,d0
    moveq #2,d1
b1_done:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; Pinned receipt is from the private owner observer, not user data. Check
; identity/phase and current pointers; do not infer a grant from vacancy.
b1_context:
    cmpi.w #39,20(a6)
    blo.w b1_ctx_no
    cmpi.w #40,20(a6)
    bhi.w b1_ctx_no
    cmpi.w #453,18(a6)
    blo.w b1_ctx_no
    cmpi.w #1032,16(a6)
    blo.w b1_ctx_no
    cmpi.w #1,444(a6)
    bne.w b1_ctx_no
    tst.w 446(a6)
    bne.w b1_ctx_no
    cmpa.l 24(a4),a6
    bne.w b1_ctx_no
    cmpi.l #$440,28(a4)
    bne.w b1_ctx_no
    cmpi.l #16,68(a4)
    bne.w b1_ctx_no
    cmpi.l #32,72(a4)
    bne.w b1_ctx_no
    move.l 36(a3),d0
    cmp.l 16(a4),d0
    bne.w b1_ctx_no
    move.l 64(a3),d0
    cmp.l 20(a4),d0
    bne.w b1_ctx_no
    move.l 40(a3),d0
    cmp.l 116(a4),d0
    bne.w b1_ctx_no
    cmp.l 34(a6),d0
    bne.w b1_ctx_no
    movea.l d0,a0
    move.l (a0),d0
    cmp.l 36(a3),d0
    bne.w b1_ctx_no
    move.l 4(a0),d0
    cmp.l 120(a4),d0
    bne.w b1_ctx_no
    move.l 8(a0),d0
    cmp.l 124(a4),d0
    bne.w b1_ctx_no
    move.l 128(a4),d0
    cmp.l 50(a6),d0
    bne.w b1_ctx_no
    move.l 132(a4),d0
    tst.l 124(a4)
    beq.s b1_progressive
    cmp.l 54(a6),d0
    bne.w b1_ctx_no
b1_progressive:
    move.l 48(a3),d0
    cmp.l 108(a4),d0
    bne.w b1_ctx_no
    cmp.l 208(a6),d0
    bne.w b1_ctx_no
    move.l 44(a3),d0
    cmp.l 38(a6),d0
    bne.w b1_ctx_no
    movea.l 456(a5),a0
    cmpa.l 4(a4),a0
    bne.w b1_ctx_no
    movea.l 64926(a0),a0
    cmpa.l (a4),a0
    bne.w b1_ctx_no
    cmpa.l 552(a0),a5
    bne.w b1_ctx_no
    cmpi.l #1,96(a0)
    bne.w b1_ctx_no
    cmpi.l #$440,60(a0)
    bne.w b1_ctx_no
    cmpi.l #320,36(a0)
    bne.w b1_ctx_no
    cmpi.l #256,40(a0)
    bne.w b1_ctx_no
    move.l 12(a0),d0
    cmp.l 36(a3),d0
    bne.w b1_ctx_no
    move.l 512(a0),d0
    cmp.l 64(a3),d0
    bne.w b1_ctx_no
    move.l 572(a0),d0
    cmp.l 32(a4),d0
    bne.w b1_ctx_no
    cmpi.l #2,d0
    beq.s b1_pf1_ok
    cmpi.l #4,d0
    bne.w b1_ctx_no
b1_pf1_ok:
    move.l 576(a0),d0
    cmp.l 36(a4),d0
    bne.w b1_ctx_no
    cmpi.l #2,d0
    beq.s b1_pf2_ok
    cmpi.l #4,d0
    bne.w b1_ctx_no
b1_pf2_ok:
    move.l 100(a0),d0
    cmp.l 8(a4),d0
    bne.w b1_ctx_no
    cmpi.l #2,8332(a0)
    bne.w b1_ctx_no
    cmpi.l #16,8336(a0)
    bne.w b1_ctx_no
    cmpi.l #1,180(a0)
    bne.w b1_ctx_no
    move.l 744(a0),d0
    or.l 760(a0),d0
    or.l 3052(a0),d0
    bne.w b1_ctx_no
    move.l 192(a0),d0
    cmp.l 168(a4),d0
    bne.w b1_ctx_no
    move.l 620(a0),d0
    cmp.l 48(a4),d0
    bne.w b1_ctx_no
    moveq #1,d0
    rts
b1_ctx_no:
    moveq #0,d0
    rts

; Requery actual bases and RGB, not just stale palette observation.
b1_rgb:
    lea -48(sp),sp
    movea.l sp,a1
    move.l #$80000028,(a1)
    move.l #$6a5a5a5a,4(a1)
    move.l #$80000029,8(a1)
    move.l #$6a5a5a5a,12(a1)
    clr.l 16(a1)
    clr.l 20(a1)
    movea.l 64(a3),a0
    jsr -708(a6)
    tst.l d0
    bne.s b1_rgb_no
    cmpi.l #$8000002c,(sp)
    bne.s b1_rgb_no
    cmpi.l #16,4(sp)
    bne.s b1_rgb_no
    cmpi.l #$8000002d,8(sp)
    bne.s b1_rgb_no
    cmpi.l #32,12(sp)
    bne.s b1_rgb_no
    move.l d4,d0
    andi.l #$fffffffe,d0
    add.l d0,d0
    addi.l #33,d0
    moveq #3,d1
    movea.l sp,a1
    movea.l 64(a3),a0
    jsr -900(a6)
    movea.l sp,a0
    lea 104(a3),a1
    moveq #8,d0
b1_rgb_loop:
    cmpm.b (a0)+,(a1)+
    bne.s b1_rgb_no
    addq.l #3,a0
    dbra d0,b1_rgb_loop
    moveq #1,d0
    bra.s b1_rgb_return
b1_rgb_no:
    moveq #0,d0
b1_rgb_return:
    lea 48(sp),sp
    rts

; +8 detached preparation. A0 record, A1 pinned AGSP payload, D0 exact
; extent, D1 image ID (distinct from logical sprite ID). Caller owns source.
; Only allocate after validator, shape and RGB witness. No Get here.
b1_prepare:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a3
    movea.l a1,a4
    move.l d0,d4
    move.l d1,d5
    cmpa.l (a3),a6
    bne.w b1_p_bad
    cmpi.w #39,20(a6)
    blo.w b1_p_bad
    cmpi.w #40,20(a6)
    bhi.w b1_p_bad
    cmpi.w #453,18(a6)
    blo.w b1_p_bad
    cmpi.w #1032,16(a6)
    blo.w b1_p_bad
    cmpi.l #16,12(a3)
    bne.w b1_p_bad
    cmpi.l #2,16(a3)
    bne.w b1_p_bad
    move.l 4(a3),d0
    or.l 8(a3),d0
    or.l 24(a3),d0
    or.l 52(a3),d0
    or.l 56(a3),d0
    or.l 72(a3),d0
    or.l 76(a3),d0
    or.l 80(a3),d0
    or.l 84(a3),d0
    bne.w b1_p_bad
    cmpi.l #1,d5
    blo.w b1_p_bad
    cmpi.l #4096,d5
    bhi.w b1_p_bad
    movea.l a4,a0
    move.l d4,d0
    bsr.w AGSP_P1C_VALIDATE
    tst.l d0
    beq.w b1_p_bad
    tst.l d1
    beq.w b1_p_bad
    lea 32(a4),a2
    subq.l #1,d1
b1_p_find:
    cmp.w (a2),d5
    beq.s b1_p_found
    adda.w #48,a2
    dbra d1,b1_p_find
    bra.w b1_p_bad
b1_p_found:
    cmpi.w #16,2(a2)
    bne.w b1_p_bad
    cmpi.w #2,6(a2)
    bne.w b1_p_bad
    moveq #0,d0
    move.w 4(a2),d0
    cmp.l 60(a3),d0
    bne.w b1_p_bad
    movea.l a4,a0
    adda.l 20(a2),a0
    addq.l #3,a0
    lea 104(a3),a1
    moveq #8,d0
b1_p_rgb:
    cmpm.b (a0)+,(a1)+
    dbne d0,b1_p_rgb
    bne.w b1_p_bad
    movea.l a4,a0
    move.l d4,d0
    move.l d5,d1
    bsr.w AGSP_S2D_PREPARE_EXT
    tst.l d0
    beq.w b1_p_bad
    move.l d0,52(a3)
    move.l d0,d6
    moveq #16,d0
    moveq #2,d1
    bsr.w AGSP_S2D_ALLOC_BLANK_PAIR
    tst.l d0
    beq.s b1_p_rollback
    move.l d0,4(a3)
    cmp.l d6,d0
    bne.s b1_p_yes
    ; Incoherent allocator, retain both pointer witnesses, never free twice.
    moveq #0,d0
    moveq #2,d1
    bra.s b1_p_done
b1_p_rollback:
    clr.l 52(a3)
    movea.l d6,a2
    jsr -1032(a6)
b1_p_bad:
    moveq #0,d0
    moveq #1,d1
    bra.s b1_p_done
b1_p_yes:
    moveq #1,d0
    moveq #0,d1
b1_p_done:
    movem.l (sp)+,d2-d7/a0-a6
    rts
