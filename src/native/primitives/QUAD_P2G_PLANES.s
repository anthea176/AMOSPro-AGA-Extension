; AGA_NATIVE_MIN_CPU: MC68020
; Opaque 4-plane exact span, >=48 pixels. No Chip allocation/DMA change.
; D0 row byte offset, D3 bit offset (0..7), D2 width, 112..124(sp)
; each plane mask = 0 or -1. Plane and stride word-aligned, validated.
; Align down to an even address, preserve edge pixels via BFINS,
; interior full words/longs via pure stores (no destination read).
; No changes to edge walker, pen, logical bounds, or other depths.
    btst #0,d0
    beq.s p2g_aligned
    subq.l #1,d0
    addq.w #8,d3
p2g_aligned:
    movem.l 8(a2),a0-a1
    movem.l 16(a2),a4/a6
    adda.l d0,a0
    adda.l d0,a1
    adda.l d0,a4
    adda.l d0,a6
    tst.w d3
    beq.s p2g_bulk
    moveq #16,d1
    sub.w d3,d1
    move.l 112(sp),d0
    bfins d0,(a0){d3:d1}
    move.l 116(sp),d0
    bfins d0,(a1){d3:d1}
    move.l 120(sp),d0
    bfins d0,(a4){d3:d1}
    move.l 124(sp),d0
    bfins d0,(a6){d3:d1}
    addq.l #2,a0
    addq.l #2,a1
    addq.l #2,a4
    addq.l #2,a6
    sub.w d1,d2
p2g_bulk:
    cmpi.w #32,d2
    blo.s p2g_word
    move.l 112(sp),(a0)+
    move.l 116(sp),(a1)+
    move.l 120(sp),(a4)+
    move.l 124(sp),(a6)+
    subi.w #32,d2
    bra.s p2g_bulk
p2g_word:
    cmpi.w #16,d2
    blo.s p2g_tail
    move.w 112(sp),(a0)+
    move.w 116(sp),(a1)+
    move.w 120(sp),(a4)+
    move.w 124(sp),(a6)+
    subi.w #16,d2
p2g_tail:
    tst.w d2
    beq.w pq_next
    move.l 112(sp),d0
    bfins d0,(a0){0:d2}
    move.l 116(sp),d0
    bfins d0,(a1){0:d2}
    move.l 120(sp),d0
    bfins d0,(a4){0:d2}
    move.l 124(sp),d0
    bfins d0,(a6){0:d2}
    bra.w pq_next
