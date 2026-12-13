; AGA_NATIVE_MIN_CPU: MC68020
; Hook after alpha.22 On's native mirror capture, before publishing PIN.
; A2 = PIN, A3 = ViewPort. Keep RGB4 path and its allocation-failure policy.
    movem.l d0-d7/a0-a6,-(sp)
    movea.l 8(a2),a1
    moveq #0,d3
    move.w 28(a1),d3
    cmpi.w #7,d3
    bcs.w rgb_legacy
    movea.l 12(a2),a4
    move.w 8(a4),d0
    cmpi.w #$0106,d0
    beq.s rgb_active
    cmpi.w #$f106,d0
    bne.w rgb_legacy
rgb_active:
    tst.l (sp)
    beq.w rgb_rollback
    movea.l 24(a2),a1
    movea.l 28(a2),a5
    cmpa.l 4(a1),a5
    bne.w rgb_rollback
    moveq #0,d1
    move.w 8(a1),d1
    beq.w rgb_rollback
    cmpi.w #8192,d1
    bhi.w rgb_rollback
    lsl.l #2,d1
    subq.l #1,d1
    movea.l a5,a1
    bsr.w g6_on_span
    tst.l d0
    beq.w rgb_rollback
    movea.l 24(a2),a1
    movea.l a3,a0
    movea.l a4,a2
    bsr.w rgb_verify
    tst.l d0
    beq.s rgb_rollback
rgb_legacy:
    movem.l (sp)+,d0-d7/a0-a6
    bra.s rgb_continue
rgb_rollback:
    movem.l (sp)+,d0-d7/a0-a6
    movem.l (sp)+,d0-d2/a0-a4/a6
    bsr.w g6_off
    moveq #0,d3
    moveq #0,d2
    rts
rgb_continue:
