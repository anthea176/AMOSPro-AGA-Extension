; AGA_NATIVE_MIN_CPU: MC68020
; I2e.2 private bounded ATTACH16 publication; NOT linked to AMOS.
; Derived from P4c 4c3eb24505b7f064257cd4d83bec28673b150483.
; Entry +0 publish, +4 fusion, +8 context, +12 raster (private).
; D0=1 caller proof, A0 receipt56, A1 witness64 already valid,
; A2 legacy State40, A3 cursor cache8, A4 pinned request24.
; Request: flags (0 move/1 frame), even POSCTL, odd POSCTL,
; body0 ptr, body1 ptr, bytes each (0 or 64).
; Caller proves exact allocations, disjoint owned/pinned extents,
; immutable source and calibrated headers, ordinary unlocked task
; context, no concurrent mutation and no implicit Swap/rebuild.
; 16x16 ATTACH only, same conservative raster window as I2a/b.
; Two full software context checks before bounded Disable; inside
; recheck fixed identities and beam, no wait/alloc/scan/loop under IRQ.
; Copy 8 or 136 bytes max, post beam check, immediate Enable.
; No rollback once written. Post-write context loss => state3/-211.
; D0=1 accepted, 0 clean refusal/no write, -211 pending, retain all.
; Timing/focus/DMA still need native measurement, no hardware proof.
; Preserve D1-D7/A0-A6/A7.

    bra.w i2p_publish
    bra.w i2b_fusion
    bra.w i2b_context
    bra.w i2b_raster

i2p_publish:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #260,sp
    cmpi.l #1,d0
    bne.w i2p_no
    movem.l a0-a4,(sp)
    movea.l a0,a5
    lea 188(sp),a3
    movea.l sp,a2
    lea i2p_lengths(pc),a1
    moveq #4,d7
i2p_input:
    move.l (a2)+,d0
    move.l (a1)+,d1
    bsr.w i2p_add
    tst.l d1
    beq.w i2p_no
    dbra d7,i2p_input
    cmpi.l #3,(a5)
    beq.w i2p_pending
    cmpi.l #4,(a5)
    bne.w i2p_no
    move.l 44(a5),176(sp)
    move.l 36(a5),d0
    move.l d0,20(sp)
    move.l #4096,d1
    bsr.w i2p_add
    tst.l d1
    beq.w i2p_no
    move.l 40(a5),d0
    move.l d0,24(sp)
    move.l #4096,d1
    bsr.w i2p_add
    tst.l d1
    beq.w i2p_no
    movea.l 16(sp),a4
    move.l (a4),d0
    cmpi.l #1,d0
    bhi.w i2p_no
    move.l d0,28(sp)
    move.l 4(a4),32(sp)
    move.l 8(a4),36(sp)
    tst.l d0
    bne.s i2p_frame
    move.l 12(a4),d0
    or.l 16(a4),d0
    or.l 20(a4),d0
    bne.w i2p_no
    moveq #6,d7
    bra.s i2p_spans
i2p_frame:
    cmpi.l #64,20(a4)
    bne.w i2p_no
    move.l 12(a4),d0
    move.l d0,180(sp)
    moveq #64,d1
    bsr.w i2p_add
    tst.l d1
    beq.w i2p_no
    move.l 16(a4),d0
    move.l d0,184(sp)
    moveq #64,d1
    bsr.w i2p_add
    tst.l d1
    beq.w i2p_no
    moveq #8,d7
i2p_spans:
    lea 188(sp),a1
i2p_outer:
    move.l (a1),d2
    move.l 4(a1),d3
    lea 8(a1),a2
    move.w d7,d6
i2p_inner:
    cmp.l 4(a2),d2
    bcc.s i2p_next
    cmp.l (a2),d3
    bhi.w i2p_no
i2p_next:
    addq.l #8,a2
    subq.w #1,d6
    bne.s i2p_inner
    addq.l #8,a1
    subq.w #1,d7
    bne.s i2p_outer
    move.l 176(sp),d0
    move.l 32(sp),d1
    move.l 36(sp),d2
    moveq #0,d3
    moveq #-1,d4
    bsr.w i2b_raster
    cmpi.l #1,d0
    bne.w i2p_no
    tst.l 28(sp)
    beq.s i2p_before_wait
    ; Snapshot all source pixels into private stack, before waiting/IRQ.
    movea.l 180(sp),a0
    movea.l 184(sp),a1
    lea 40(sp),a2
    moveq #15,d7
i2p_stage:
    move.l (a0)+,(a2)+
    move.l (a1)+,(a2)+
    dbra d7,i2p_stage
i2p_before_wait:
    movem.l (sp),a0-a3
    moveq #1,d0
    moveq #1,d1
    bsr.w i2b_context
    cmpi.l #1,d0
    bne.w i2p_out
    movea.l 4(a5),a6
    move.l 208(a6),172(sp)
    jsr -270(a6)                ; WaitTOF, interrupts enabled
    movem.l (sp),a0-a3
    moveq #1,d0
    moveq #1,d1
    bsr.w i2b_context
    cmpi.l #1,d0
    bne.w i2p_out
    movea.l 4.w,a6
    jsr -120(a6)                ; Disable, no waits until Enable
    bsr.w i2p_identity
    tst.l d0
    beq.w i2p_lost_irq
    jsr -384(a6)                ; VBeamPos, read only
    move.l 176(sp),d1
    addi.l #16,d1
    cmp.l d1,d0
    bhi.w i2p_late
    move.l d0,168(sp)
    movea.l 20(sp),a2
    movea.l 24(sp),a3
    move.l 32(sp),(a2)+
    move.l 36(sp),(a3)+
    tst.l 28(sp)
    beq.w i2p_post
    lea 40(sp),a4
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
    move.l (a4)+,(a2)+
    move.l (a4)+,(a3)+
i2p_post:
    jsr -384(a6)
    cmp.l 168(sp),d0
    bcs.s i2p_lost_irq
    move.l 176(sp),d1
    addi.l #32,d1
    cmp.l d1,d0
    bcc.s i2p_lost_irq
    bsr.s i2p_enable
    ; Any loss after a write is pending, even a DB pending refusal.
    movem.l (sp),a0-a3
    moveq #1,d0
    moveq #1,d1
    bsr.w i2b_context
    cmpi.l #1,d0
    beq.s i2p_out
    move.l #3,(a5)
    bra.s i2p_pending
i2p_late:
    bsr.s i2p_enable
    bra.s i2p_no
i2p_lost_irq:
    move.l #3,(a5)
    bsr.s i2p_enable
i2p_pending:
    move.l #-211,d0
    bra.s i2p_out
i2p_no:
    moveq #0,d0
i2p_out:
    adda.w #260,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
i2p_enable:
    movea.l 4.w,a6
    jsr -126(a6)
    rts

; Add validated half-open interval to stack; no allocation implied.
i2p_add:
    move.l d0,d2
    bsr.w s3f_type
    tst.l d0
    beq.s i2p_add_bad
    add.l d2,d1
    bcs.s i2p_add_bad
    move.l d2,(a3)+
    move.l d1,(a3)+
    rts
i2p_add_bad:
    moveq #0,d1
    rts

; Fixed identity comparisons only. A6 returns exact GfxBase.
; All pointers dereferenced here were witnessed by the preceding scan
; and are caller-pinned. No new list traversal or TypeOfMem under IRQ.
; Stack offsets include this subroutine's return address.
i2p_identity:
    cmpi.l #4,(a5)
    bne.w i2p_identity_no
    movea.l 8(sp),a4
    movea.l 12(sp),a3
    movea.l 16(sp),a2
    cmpi.l #1,(a4)
    bne.w i2p_identity_no
    cmpa.l 4(a4),a5
    bne.w i2p_identity_no
    cmpa.l 8(a4),a3
    bne.w i2p_identity_no
    move.l 24(sp),d0
    cmp.l 36(a5),d0
    bne.w i2p_identity_no
    move.l 28(sp),d0
    cmp.l 40(a5),d0
    bne.w i2p_identity_no
    move.l 180(sp),d0
    cmp.l 44(a5),d0
    bne.w i2p_identity_no
    movea.l 4(a5),a6
    cmpa.l 8(a3),a6
    bne.w i2p_identity_no
    cmpi.w #1,444(a6)
    bne.w i2p_identity_no
    tst.w 446(a6)
    bne.w i2p_identity_no
    cmpi.b #1,448(a6)
    bne.w i2p_identity_no
    move.b 452(a6),d0
    andi.b #3,d0
    bne.w i2p_identity_no
    move.l 28(a5),d0
    ori.b #3,d0
    cmp.b 166(a6),d0
    bne.w i2p_identity_no
    movea.l 176(sp),a0
    cmpa.l 208(a6),a0
    bne.w i2p_identity_no
    move.l 20(a5),d0
    cmp.l 4(a0),d0
    bne.w i2p_identity_no
    move.l 28(a4),d0
    cmp.l 38(a6),d0
    bne.w i2p_identity_no
    movea.l 16(a4),a0
    cmpa.l 34(a6),a0
    bne.w i2p_identity_no
    tst.l 8(a0)
    bne.w i2p_identity_no
    btst #2,17(a0)
    bne.w i2p_identity_no
    btst #2,159(a6)
    bne.w i2p_identity_no
    move.l 52(a4),d0
    cmp.l 12(a0),d0
    bne.w i2p_identity_no
    movea.l 16(a5),a1
    cmpa.l (a0),a1
    bne.w i2p_identity_no
    move.l 20(a4),d0
    cmp.l 4(a0),d0
    bne.w i2p_identity_no
    movea.l d0,a0
    tst.l (a0)
    bne.w i2p_identity_no
    move.l 24(a4),d0
    cmp.l 4(a0),d0
    bne.w i2p_identity_no
    cmp.l 50(a6),d0
    bne.w i2p_identity_no
    btst #5,32(a1)
    bne.w i2p_identity_no
    move.l 60(a4),d0
    cmp.l 20(a1),d0
    bne.w i2p_identity_no
    cmp.l 32(a5),d0
    bne.w i2p_identity_no
    move.l 48(a4),d0
    cmp.l 28(a1),d0
    bne.w i2p_identity_no
    movea.l 32(a4),a0
    cmpa.l 36(a1),a0
    bne.w i2p_identity_no
    move.l 40(a4),d0
    cmp.l 4(a0),d0
    bne.w i2p_identity_no
    move.l 56(a4),d0
    cmp.l 8(a0),d0
    bne.w i2p_identity_no
    movea.l 12(a4),a0
    cmpa.l 36(a3),a0
    bne.w i2p_identity_no
    movea.l 12(a5),a1
    cmpa.l (a3),a1
    bne.w i2p_identity_no
    cmpa.l 46(a0),a1
    bne.w i2p_identity_no
    cmpa.l 4(a1),a0
    bne.w i2p_identity_no
    tst.l (a0)
    bne.w i2p_identity_no
    tst.l 36(a0)
    bne.w i2p_identity_no
    tst.w 44(a0)
    bne.w i2p_identity_no
    move.l 24(a0),d0
    andi.l #$e000,d0
    cmpi.l #$2000,d0
    bne.w i2p_identity_no
    cmpa.l 4(a2),a0
    bne.w i2p_identity_no
    move.l (a2),d0
    cmp.l 74(a0),d0
    bne.w i2p_identity_no
    cmpi.l #$10100000,78(a0)
    bne.w i2p_identity_no
    move.l 36(a4),d0
    cmp.l 32(a3),d0
    bne.s i2p_identity_no
    tst.l d0
    beq.s i2p_identity_yes
    movea.l d0,a0
    tst.l 20(a0)
    bne.s i2p_identity_no
    move.l 44(a4),d0
    cmp.l 8(a0),d0
    bne.s i2p_identity_no
i2p_identity_yes:
    moveq #1,d0
    rts
i2p_identity_no:
    moveq #0,d0
    rts

i2p_lengths:
    dc.l 56,64,40,8,24

    include "M19_S3A3_EXCLUSIVE_ATTACH16_WITNESS_MC68020.s"
