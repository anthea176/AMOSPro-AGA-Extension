; AGA_NATIVE_MIN_CPU: MC68020
; CORE only. Reached on rejected RGB verification, before Off.
; The saved D1 at SP is the validated last byte offset, never reread
; capacity or pointer from a mutable OS descriptor to size the copy.
    lea g6_pin(pc),a6
    move.w d2,52(a6)
    movea.l 28(a6),a0
    suba.l a0,a5
    move.w a5,54(a6)
    movea.l a6,a4
    movea.l a0,a5
    move.l (sp),d2
    addq.l #1,d2
    move.l d2,d0
    moveq #0,d1
    movea.l 4.w,a6
    jsr -198(a6)
    tst.l d0
    beq.s d24_done
    move.l d0,44(a4)
    move.l d2,48(a4)
    movea.l d0,a1
    lsr.l #2,d2
    subq.w #1,d2
d24_copy:
    move.l (a5)+,d0
    move.l d0,(a1)+
    cmpi.l #$fffffffe,d0
    dbeq d2,d24_copy
d24_done:
