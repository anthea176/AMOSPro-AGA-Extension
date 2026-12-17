; AGA_NATIVE_MIN_CPU: MC68020
; Private line kernel, VASM -m68020 -no-opt. No AP20 entry or Swap.
; Caller owns Safe standard planar Chip BitMap A0, coordinates in A1
; (x1,y1,x2,y2 LONG, bounded to +/-16383), D0 indexed pen, D1/D2
; logical width/height, A6 graphics.library. All validated upstream.
; D0 = 1 if drawn, 0 if outside. Preserves D2-D7/A2-A6.
; HRM 3rd ed. ch.6, line mode, pp.190-192. One launch per plane.
; Ties stay on the original minor coordinate (R41 raster convention).
prim_line:
    movem.l d2-d7/a2-a5,-(sp)
    movea.l a0,a2
    movea.l d1,a3
    movea.l d2,a4
    move.l d0,d5
    move.l (a1),d6
    move.l 4(a1),d7
    move.l 8(a1),d3
    sub.l d6,d3
    move.l 12(a1),d4
    sub.l d7,d4
    moveq #1,d2                 ; LINE, no ONEDOT
    move.l d3,d0
    bpl.s pl_abs_y
    neg.l d3
    ori.w #4,d2                 ; AUL for negative X if X-major
pl_abs_y:
    tst.l d4
    bpl.s pl_order
    neg.l d4
    ori.w #8,d2                 ; SUL for negative Y if X-major
pl_order:
    cmp.l d4,d3
    bcs.s pl_y_major
    ori.w #16,d2                ; SUD: X always, Y sometimes
    bra.s pl_bounds
pl_y_major:
    exg d3,d4
    move.w d2,d0
    andi.w #12,d0
    beq.s pl_bounds
    cmpi.w #12,d0
    beq.s pl_bounds
    eori.w #12,d2               ; exchange AUL/SUL
pl_bounds:
    ; Unsigned comparisons reject negative coordinates as well.
    cmp.l a3,d6
    bcc.w pl_cpu
    cmp.l a4,d7
    bcc.w pl_cpu
    move.l 8(a1),d0
    cmp.l a3,d0
    bcc.w pl_cpu
    move.l 12(a1),d0
    cmp.l a4,d0
    bcc.w pl_cpu
    cmpi.l #1023,d3             ; BLTSIZE count 0 encodes 1024
    bhi.w pl_cpu
    move.w (a2),d0
    bmi.w pl_cpu                ; signed BLTCMOD
    btst #0,d0
    bne.w pl_cpu

    ; Word-aligned byte offset and initial A shift.
    mulu.w d0,d7
    move.l d6,d1
    lsr.l #4,d6
    add.l d6,d6
    add.l d7,d6
    move.w d1,d7
    ror.w #4,d7
    andi.w #$f000,d7
    ori.w #$0b00,d7             ; channels A,C,D
    lea $dff000,a3
    lea 8(a2),a4
    moveq #0,d0
    move.b 5(a2),d0
    movea.l d0,a5
    jsr -456(a6)                ; OwnBlitter, task context
    jsr -228(a6)                ; WaitBlit before touching registers
    move.w (a2),$60(a3)         ; BLTCMOD
    move.w (a2),$66(a3)         ; BLTDMOD
    move.l #-1,$44(a3)          ; BLTAFWM / BLTALWM
    lsl.w #2,d4
    move.w d4,$62(a3)           ; BLTBMOD = 4*minor
    move.w d3,d0
    lsl.w #2,d0
    move.w d4,d1
    sub.w d0,d1
    move.w d1,$64(a3)           ; BLTAMOD = 4*(minor-major)
    lsr.w #1,d0
    sub.w d0,d4
    subq.w #2,d4                ; initial error biased by one even unit:
    ext.l d4                    ; HW nonnegative step becomes strict >0
    bpl.s pl_size
    ori.w #$40,d2               ; SIGN
pl_size:
    addq.w #1,d3
    lsl.w #6,d3
    ori.w #2,d3
pl_plane:
    move.w d7,d0
    ori.w #$0a,d0               ; C AND NOT A for pen bit 0
    lsr.l #1,d5
    bcc.s pl_control
    ori.w #$f0,d0               ; C OR A for pen bit 1
pl_control:
    move.w d0,$40(a3)
    move.w d2,$42(a3)
    move.w #$8000,$74(a3)
    move.w #$ffff,$72(a3)
    move.l d4,$50(a3)
    move.l (a4)+,d1
    add.l d6,d1
    move.l d1,$48(a3)
    move.l d1,$54(a3)
    move.w d3,$58(a3)           ; BLTSIZE last
    jsr -228(a6)
    subq.l #1,a5
    move.l a5,d0
    bne.s pl_plane
    jsr -462(a6)                ; DisownBlitter after last WaitBlit
    moveq #1,d0
    bra.w pl_done

    ; Preserve original Bresenham phase for clipped lines. Coordinates
    ; are checked before every store. No hardware addresses on this path.
pl_cpu:
    jsr -228(a6)
    clr.w -(sp)                 ; any pixel
    move.w d3,-(sp)             ; inclusive major-step counter
    move.l d4,d0
    add.l d0,d0
    sub.l d3,d0
    movea.l d0,a5               ; error = 2*minor - major
    add.l d3,d3
    add.l d4,d4
pl_pixel:
    cmp.l a3,d6
    bcc.s pl_next
    cmp.l a4,d7
    bcc.s pl_next
    move.w #1,2(sp)
    movem.l d2-d4,-(sp)
    move.l d7,d0
    mulu.w (a2),d0
    move.l d6,d1
    lsr.l #3,d1
    add.l d1,d0
    moveq #7,d1
    sub.l d6,d1                 ; memory bit number modulo 8
    moveq #0,d2
    move.b 5(a2),d2
    subq.w #1,d2
    move.l d5,d3
    lea 8(a2),a0
pl_cpu_plane:
    movea.l (a0)+,a1
    lsr.l #1,d3
    bcc.s pl_clear
    bset d1,0(a1,d0.l)
    bra.s pl_cpu_more
pl_clear:
    bclr d1,0(a1,d0.l)
pl_cpu_more:
    dbf d2,pl_cpu_plane
    movem.l (sp)+,d2-d4
pl_next:
    subq.w #1,(sp)
    bmi.s pl_result
    moveq #1,d0
    btst #2,d2
    beq.s pl_major
    neg.l d0
pl_major:
    moveq #0,d1
    cmpa.l #0,a5
    ble.s pl_advance
    suba.l d3,a5
    moveq #1,d1
    btst #3,d2
    beq.s pl_advance
    neg.l d1
pl_advance:
    adda.l d4,a5
    btst #4,d2
    bne.s pl_xy
    exg d0,d1
pl_xy:
    add.l d0,d6
    add.l d1,d7
    bra.w pl_pixel
pl_result:
    addq.l #2,sp
    moveq #0,d0
    move.w (sp)+,d0
pl_done:
    movem.l (sp)+,d2-d7/a2-a5
    rts
