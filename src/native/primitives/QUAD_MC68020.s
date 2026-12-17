; AGA_NATIVE_MIN_CPU: MC68020
; Opaque convex Quad. Private prevalidated ABI from PRIMITIVES_MC68020.
; Integer samples, [top,bottom) and [ceil(left),ceil(right)).
; Four stack edges {y0,y1,x0,dx,dy} WORD, ascending y. No Chip scratch.
prim_quad:
    movem.l d2-d7/a2-a6,-(sp)
    lea -44(sp),sp
    movea.l a0,a2
    movea.l d1,a5
    move.l d2,d6
    move.l d0,d4
    move.l a1,-(sp)
    jsr -228(a6)             ; finish prior DMA before direct writes
    movea.l (sp)+,a1
    movea.l sp,a3
    moveq #0,d7
    move.w d6,d7
    moveq #0,d5
    moveq #0,d3
    moveq #0,d2
    clr.l 40(sp)             ; any visible span?
pq_edge:
    move.l d2,d0
    addq.l #8,d0
    andi.l #31,d0
    lea (a1,d0.w),a0
    addq.l #8,d0
    andi.l #31,d0
    lea (a1,d0.w),a4
    lea (a1,d2.w),a6
    ; Cross of consecutive edges. Absolute bound 2 * 32766^2 < INT_MAX.
    move.l (a0),d0
    sub.l (a6),d0
    move.l 4(a4),d1
    sub.l 4(a0),d1
    muls.w d1,d0
    move.l 4(a0),d1
    sub.l 4(a6),d1
    move.l (a4),d2
    sub.l (a0),d2
    muls.w d2,d1
    move.l a6,d2
    sub.l a1,d2
    sub.l d1,d0
    beq.w pq_bad
    tst.l d3
    beq.s pq_first
    eor.l d3,d0
    bmi.w pq_bad
    bra.s pq_order
pq_first:
    move.l d0,d3
pq_order:
    move.l 4(a6),d0
    cmp.l 4(a0),d0
    ble.s pq_sorted
    exg a0,a6
pq_sorted:
    move.l 4(a6),d0
    move.l 4(a0),d1
    cmp.l d7,d0
    bge.s pq_top
    move.l d0,d7
pq_top:
    cmp.l d5,d1
    ble.s pq_bottom
    move.l d1,d5
pq_bottom:
    move.w d0,(a3)+
    move.w d1,(a3)+
    move.w 2(a6),(a3)+
    sub.w d0,d1
    move.l (a0),d0
    sub.l (a6),d0
    move.w d0,(a3)+
    move.w d1,(a3)+
    addq.l #8,d2
    cmpi.l #32,d2
    blo.w pq_edge
    tst.l d7
    bpl.s pq_ymin
    moveq #0,d7
pq_ymin:
    cmp.l d5,d6
    ble.s pq_row
    move.l d5,d6
pq_row:
    cmp.l d6,d7
    bge.w pq_done
    movea.l sp,a3
    move.w #32767,d3
    move.w #-32768,d2
    moveq #3,d5
pq_intersect:
    cmp.w (a3),d7
    blt.s pq_skip
    cmp.w 2(a3),d7
    bge.s pq_skip
    move.w d7,d0
    sub.w (a3),d0
    muls.w 6(a3),d0
    divs.w 8(a3),d0         ; active dy positive, |quotient| <= 32766
    move.w d0,d1
    swap d0
    tst.w d0
    ble.s pq_ceil
    addq.w #1,d1
pq_ceil:
    add.w 4(a3),d1
    cmp.w d3,d1
    bge.s pq_max
    move.w d1,d3
pq_max:
    cmp.w d2,d1
    ble.s pq_skip
    move.w d1,d2
pq_skip:
    lea 10(a3),a3
    dbf d5,pq_intersect
    tst.w d3
    bpl.s pq_clip
    clr.w d3
pq_clip:
    move.l a5,d0
    cmp.w d0,d2
    ble.s pq_span
    move.w d0,d2
pq_span:
    sub.w d3,d2
    ble.s pq_next
    move.l #1,40(sp)
    move.w d7,d0
    mulu.w (a2),d0
    moveq #0,d1
    move.w d3,d1
    lsr.w #3,d1
    add.l d1,d0
    andi.l #7,d3
    lea 8(a2),a4
    moveq #0,d5
    move.b 5(a2),d5
    subq.w #1,d5
pq_plane:
    movea.l (a4,d5.w*4),a0
    adda.l d0,a0
    moveq #0,d1
    move.w d2,d1
    btst d5,d4
    ; Iterate memory planes backwards to match the bit index.
    beq.s pq_clear
pq_set32:
    cmpi.w #32,d1
    bls.s pq_set_tail
    bfset (a0){d3:32}
    addq.l #4,a0
    subi.w #32,d1
    bra.s pq_set32
pq_set_tail:
    bfset (a0){d3:d1}
    bra.s pq_more
pq_clear:
    cmpi.w #32,d1
    bls.s pq_clr_tail
    bfclr (a0){d3:32}
    addq.l #4,a0
    subi.w #32,d1
    bra.s pq_clear
pq_clr_tail:
    bfclr (a0){d3:d1}
pq_more:
    dbf d5,pq_plane
pq_next:
    addq.l #1,d7
    bra.w pq_row
pq_bad:
    clr.l 40(sp)
pq_done:
    move.l 40(sp),d0
    lea 44(sp),sp
    movem.l (sp)+,d2-d7/a2-a6
    rts
