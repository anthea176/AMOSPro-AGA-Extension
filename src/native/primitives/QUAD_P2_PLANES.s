; AGA_NATIVE_MIN_CPU: MC68020
; Four planes only. One width decision for all four BFINS writes.
    ifd HWARF_DPF2G
    ; Long spans only. Short spans retain exact F backend.
    cmpi.w #48,d2
    blo.w p2_g_short
    include "src/native/primitives/QUAD_P2G_PLANES.s"
p2_g_short:
    endc
    movem.l 8(a2),a0-a1
    movem.l 16(a2),a4/a6
    adda.l d0,a0
    adda.l d0,a1
    adda.l d0,a4
    adda.l d0,a6
p2_chunk:
    moveq #32,d1
    cmp.w d1,d2
    bhi.s p2_write
    move.w d2,d1
p2_write:
    move.l 112(sp),d0
    bfins d0,(a0){d3:d1}
    move.l 116(sp),d0
    bfins d0,(a1){d3:d1}
    move.l 120(sp),d0
    bfins d0,(a4){d3:d1}
    move.l 124(sp),d0
    bfins d0,(a6){d3:d1}
    sub.w d1,d2
    beq.w pq_next
    addq.l #4,a0
    addq.l #4,a1
    addq.l #4,a4
    addq.l #4,a6
    bra.s p2_chunk
