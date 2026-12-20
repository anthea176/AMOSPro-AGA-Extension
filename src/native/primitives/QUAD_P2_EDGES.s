; AGA_NATIVE_MIN_CPU: MC68020
; Exact incremental ceil. q=floor(dx/dy), r=dx-q*dy in [0,dy).
; X=ceil(real), error=(real-X)*dy in (-dy,0]. Error+r fits signed WORD.
; Skip inactive/horizontal edges. Only an edge crossing y=0 needs a seed divide.
    cmp.l d6,d7
    bge.w pq_done
    ifnd PRIM_BLITTER
    cmpi.b #4,5(a2)
    bne.s p2_edges
    move.l d4,d0
    lea 112(sp),a0
    moveq #3,d5
p2_mask:
    lsr.l #1,d0
    subx.l d1,d1
    move.l d1,(a0)+
    dbf d5,p2_mask
    endc
p2_edges:
    movea.l sp,a3
    moveq #3,d5
p2_init:
    move.w 8(a3),d2
    beq.s p2_skip
    cmp.w 2(a3),d7
    bge.s p2_skip
    clr.w 72(a3)
    move.w 6(a3),d0
    ext.l d0
    move.w d7,d1
    sub.w (a3),d1
    ble.s p2_slope
    muls.w d0,d1
    divs.w d2,d1
    add.w d1,4(a3)
    swap d1
    tst.w d1
    ble.s p2_seed
    addq.w #1,4(a3)
    sub.w d2,d1
p2_seed:
    move.w d1,72(a3)
p2_slope:
    divs.w d2,d0
    move.w d0,6(a3)
    swap d0
    tst.w d0
    bpl.s p2_store
    subq.w #1,6(a3)
    add.w d2,d0
p2_store:
    move.w d0,74(a3)
p2_skip:
    lea 10(a3),a3
    dbf d5,p2_init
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
    move.w 4(a3),d1
    move.w 6(a3),d0
    add.w d0,4(a3)
    move.w 74(a3),d0
    add.w d0,72(a3)
    ble.s p2_ready
    addq.w #1,4(a3)
    move.w 8(a3),d0
    sub.w d0,72(a3)
p2_ready:
