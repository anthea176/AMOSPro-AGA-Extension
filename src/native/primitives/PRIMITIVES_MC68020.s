; AGA_NATIVE_MIN_CPU: MC68020
; Private relocatable Gate A ABI. Caller owns live standard BitMap A0 and
; packed signed LONG vertices A1, D0 pen, D1/D2 logical width/height,
; D3=1 only for acquired Safe clean back page. A6 pinned graphics V39+.
; Entry +0 Line / +4 Quad. No AP20 token, bank, swap or page acquisition.
    bra.w prim_checked_line
    bra.w prim_checked_quad
prim_checked_line:
    movem.l d2-d7/a0-a6,-(sp)
    moveq #3,d4
    bra.s prim_check
prim_checked_quad:
    movem.l d2-d7/a0-a6,-(sp)
    moveq #7,d4
prim_check:
    cmpi.l #1,d3
    bne.w prim_bad
    move.l a0,d3
    cmpi.l #4096,d3
    blo.w prim_bad
    btst #0,d3
    bne.w prim_bad
    move.l a1,d3
    cmpi.l #4096,d3
    blo.w prim_bad
    move.l a6,d3
    cmpi.l #4096,d3
    blo.w prim_bad
    cmpi.w #39,20(a6)
    blo.w prim_bad
    cmpi.w #960,16(a6)
    blo.w prim_bad
    movea.l a0,a2
    movea.l a1,a3
    move.l d0,d5
    move.l d1,d6
    move.l d2,d7
    subq.l #1,d1
    cmpi.l #32766,d1
    bhi.w prim_bad
    subq.l #1,d2
    cmpi.l #32766,d2
    bhi.w prim_bad
    move.l d4,d3
prim_coord:
    move.l (a1)+,d0
    addi.l #16383,d0
    cmpi.l #32766,d0
    bhi.w prim_bad
    dbf d3,prim_coord
    moveq #12,d1
    jsr -960(a6)                ; BMA_FLAGS
    andi.l #10,d0
    cmpi.l #10,d0
    bne.w prim_bad
    movea.l a2,a0
    moveq #8,d1
    jsr -960(a6)
    cmp.l d6,d0
    blo.w prim_bad
    movea.l a2,a0
    moveq #0,d1
    jsr -960(a6)
    cmp.l d7,d0
    blo.w prim_bad
    movea.l a2,a0
    moveq #4,d1
    jsr -960(a6)
    cmpi.l #1,d0
    blo.w prim_bad
    cmpi.l #8,d0
    bhi.w prim_bad
    cmp.b 5(a2),d0
    bne.w prim_bad
    move.l d5,d1
    lsr.l d0,d1
    bne.w prim_bad
    move.l d0,d3
    subq.w #1,d3
    cmp.w 2(a2),d7
    bhi.w prim_bad
    moveq #0,d2
    move.w (a2),d2
    btst #0,d2
    bne.w prim_bad
    move.l d6,d0
    addi.l #15,d0
    lsr.l #4,d0
    add.l d0,d0                ; full final word for Line DMA
    cmp.l d0,d2
    blo.w prim_bad
    move.l d7,d1
    subq.l #1,d1
    mulu.w d1,d2
    add.l d0,d2
    subq.l #1,d2
    lea 8(a2),a4
    movea.l a6,a5
    movea.l 4.w,a6
prim_chip:
    move.l (a4)+,d0
    beq.s prim_bad
    btst #0,d0
    bne.s prim_bad
    movea.l d0,a1
    jsr -534(a6)
    btst #1,d0
    beq.s prim_bad
    move.l -4(a4),d0
    add.l d2,d0
    bcs.s prim_bad
    movea.l d0,a1
    jsr -534(a6)
    btst #1,d0
    beq.s prim_bad
    dbf d3,prim_chip
    movea.l a5,a6
    movea.l a2,a0
    movea.l a3,a1
    move.l d5,d0
    move.l d6,d1
    move.l d7,d2
    cmpi.w #3,d4
    bne.s prim_do_quad
    bsr.w prim_line
    bra.s prim_out
prim_do_quad:
    ifd PRIM_BLITTER
    ifd PRIM_MANAGED
    suba.l a4,a4
    moveq #0,d5
    else
    ; Original caller-owned scratch descriptor from entry MOVEM.
    movea.l 40(sp),a4           ; D2-D7 then A0-A3 precede A4
    move.l 12(sp),d5            ; capacity in bytes
    endc
    endc
    bsr.w prim_quad
    bra.s prim_out
prim_bad:
    moveq #0,d0
prim_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts
    include "src/native/primitives/QUAD_MC68020.s"
    include "src/native/primitives/LINE_MC68020.s"
