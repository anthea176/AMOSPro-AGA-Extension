; AGA_NATIVE_MIN_CPU: MC68020
; Opaque convex Quad. Private prevalidated ABI from PRIMITIVES_MC68020.
; Integer samples, [top,bottom) and [ceil(left),ceil(right)).
; Four stack edges {y0,y1,x0,dx,dy} WORD, ascending y. CPU needs no Chip scratch.
; Optional PRIM_BLITTER build: A4 separate Chip arena, D5 capacity (bytes).
    ifd PRIM_BLITTER
PQB_MASK     equ 44
PQB_CAP      equ 48
PQB_GFX      equ 52
PQB_PITCH    equ 56
PQB_LEFT     equ 58
PQB_DEST     equ 60
PQB_SIZE     equ 64
PQB_TOP      equ 66
PQB_LAST     equ 68
PQB_FRAME    equ 72
    ifd PRIM_HYBRID
PQB_ACTIVE   equ 128
PQB_OWNED    equ 132
    endc
    endc
    ifd PRIM_BLITTER
    ifd PRIM_HYBRID
PQ_CPU equ 1
    endc
    else
PQ_CPU equ 1
    endc
prim_quad:
    movem.l d2-d7/a2-a6,-(sp)
    ifd PRIM_P2
    ifd PRIM_HYBRID
    lea -136(sp),sp
    else
    lea -128(sp),sp          ; 72 common + 4 auxiliary edge records + 4 pen masks
    endc
    else
    ifd PRIM_BLITTER
    lea -PQB_FRAME(sp),sp
    else
    lea -44(sp),sp
    endc
    endc
    ifd PRIM_BLITTER
    move.l a4,PQB_MASK(sp)
    move.l d5,PQB_CAP(sp)
    move.l a6,PQB_GFX(sp)
    ifd PRIM_HYBRID
    clr.w PQB_ACTIVE(sp)
    clr.l PQB_OWNED(sp)
    endc

    endc
    movea.l a0,a2
    movea.l d1,a5
    move.l d2,d6
    move.l d0,d4
    ifnd PRIM_BLITTER
    move.l a1,-(sp)
    jsr -228(a6)             ; finish prior DMA before direct writes
    movea.l (sp)+,a1
    endc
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
    ble.s pq_bounds
    move.l d5,d6
pq_bounds:
    ifd PRIM_BLITTER
    movea.l sp,a3
    bsr.w pqb_begin
    ifd PRIM_HYBRID
    move.w d0,PQB_ACTIVE(sp)
    tst.l d0
    bne.s pq_dma_ready
    ; No destination writes on refusal. Fence prior DMA for CPU fallback.
    movea.l PQB_GFX(sp),a6
    jsr -228(a6)
pq_dma_ready:
    else
    tst.l d0
    beq.w pq_bad
    endc
    endc
    ifd PRIM_P2
    include "src/native/primitives/QUAD_P2_EDGES.s"
    else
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
    endc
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
    ifd PRIM_P2
    ble.w pq_next
    else
    ble.s pq_next
    endc
    move.l #1,40(sp)
    ifd PRIM_BLITTER
    ifd PRIM_HYBRID
    tst.w PQB_ACTIVE(sp)
    beq.s pq_cpu_span
    endc
    ; One exclusive-fill toggle at right-1 and another at left-1.
    ; At the first pixel of a row no second toggle is needed.
    move.w d7,d0
    sub.w PQB_TOP(sp),d0
    mulu.w PQB_PITCH(sp),d0
    movea.l PQB_MASK(sp),a0
    adda.l d0,a0
    sub.w PQB_LEFT(sp),d3
    add.w d3,d2
    subq.w #1,d2
    moveq #7,d0
    sub.w d2,d0
    lsr.w #3,d2
    bset d0,(a0,d2.w)
    subq.w #1,d3
    ifd PRIM_HYBRID
    bmi.w pq_next
    else
    bmi.s pq_next
    endc
    moveq #7,d0
    sub.w d3,d0
    lsr.w #3,d3
    bset d0,(a0,d3.w)
    ifd PRIM_HYBRID
    bra.w pq_next
pq_cpu_span:
    endc
    endc
    ifd PQ_CPU
    move.w d7,d0
    mulu.w (a2),d0
    moveq #0,d1
    move.w d3,d1
    lsr.w #3,d1
    add.l d1,d0
    andi.l #7,d3
    ifd PRIM_P2
    cmpi.b #4,5(a2)
    bne.w pq_generic
    include "src/native/primitives/QUAD_P2_PLANES.s"
pq_generic:
    endc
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
    endc
pq_next:
    addq.l #1,d7
    bra.w pq_row
pq_bad:
    clr.l 40(sp)
pq_done:
    move.l 40(sp),d0
    ifd PRIM_BLITTER
    ifd PRIM_HYBRID
    tst.w PQB_ACTIVE(sp)
    beq.s pqb_exit
    endc
    tst.l d0
    beq.s pqb_exit
    movea.l sp,a3
    bsr.w pqb_finish
    moveq #1,d0
pqb_exit:
    ifd PRIM_MANAGED
    ; No outstanding DMA on any exit. Release only this call's allocation.
    move.l PQB_OWNED(sp),d1
    beq.s pq_release_done
    move.l d0,-(sp)
    movea.l PQB_MASK+4(sp),a1
    move.l d1,d0
    movea.l 4.w,a6
    jsr -210(a6)            ; FreeMem(A1,D0)
    move.l (sp)+,d0
pq_release_done:
    endc
    endc
    ifd PRIM_P2
    ifd PRIM_HYBRID
    lea 136(sp),sp
    else
    lea 128(sp),sp
    endc
    else
    ifd PRIM_BLITTER
    lea PQB_FRAME(sp),sp
    else
    lea 44(sp),sp
    endc
    endc
    movem.l (sp)+,d2-d7/a2-a6
    rts
    ifd PRIM_BLITTER
    include "src/native/primitives/QUAD_BLITTER_MC68020.s"
    endc
