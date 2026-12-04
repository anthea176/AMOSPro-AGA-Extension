; AGA_NATIVE_MIN_CPU: MC68020
; I2e.1 private detached sprite image staging, no DMA, OS or AP20.
; Exact S2j source e6509f85faa2e50db3ab5f129b718587e564eebb.
; A0 pinned 80-byte request, D0=1 caller proof: all declared spans
; valid, owned, pinned, detached from DMA and other live state.
; +0..43 exact S2j geometry request (anchor, hotspot, W/H, flip, limit).
; +44 planes 2/4, +48 source, +52 source bytes, +56 scratch,
; +60 scratch bytes, +64 low body, +68 high body (NULL for simple),
; +72 exact bytes per body, +76 geometry result (32o).
; Source is contiguous plane-major MSB-first; source/scratch bytes =
; (W/8)*H*planes, body bytes = 2*(W/8)*H, even addresses.
; All five/six spans disjoint; no writes to the request or source.
; Output bodies interleave the two planes per raster row, as P2/P3.
; No header, terminator or DMA pointer; caller must calibrate/pack later.
; D0 1 full, 2 clipped, 3 outside (zero bodies/geometry), 0 refusal.
; On refusal output bodies/geometry untouched; scratch may be dirty
; after an unexpected internal plane failure. Preserve D1-D7/A0-A6/A7.
; 16/32/64 widths, height 1..256, 2/4 planes. No change of live mode,
; no color conversion or palette mutation. This proves pixels only.

    bra.w i2e_stage
i2e_stage:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #144,sp
    cmpi.l #1,d0
    bne.w i2e_no
    movea.l a0,a5
    movea.l sp,a3
    move.l a5,d0
    moveq #80,d1
    bsr.w i2e_add
    tst.l d1
    beq.w i2e_no
    move.l 16(a5),d4
    cmpi.l #16,d4
    beq.s i2e_width
    cmpi.l #32,d4
    beq.s i2e_width
    cmpi.l #64,d4
    bne.w i2e_no
i2e_width:
    move.l 20(a5),d5
    beq.w i2e_no
    cmpi.l #256,d5
    bhi.w i2e_no
    move.l 44(a5),d6
    cmpi.l #2,d6
    beq.s i2e_planes
    cmpi.l #4,d6
    bne.w i2e_no
i2e_planes:
    lsr.l #3,d4
    move.l d4,124(sp)
    mulu.w d5,d4
    move.l d4,128(sp)
    move.l d4,d0
    mulu.w d6,d0
    move.l d0,132(sp)
    cmp.l 52(a5),d0
    bne.w i2e_no
    cmp.l 60(a5),d0
    bne.w i2e_no
    add.l d4,d4
    move.l d4,140(sp)
    cmp.l 72(a5),d4
    bne.w i2e_no
    move.l 48(a5),d0
    move.l 132(sp),d1
    bsr.w i2e_add
    tst.l d1
    beq.w i2e_no
    move.l 56(a5),d0
    move.l 132(sp),d1
    bsr.w i2e_add
    tst.l d1
    beq.w i2e_no
    move.l 64(a5),d0
    move.l 140(sp),d1
    bsr.w i2e_add
    tst.l d1
    beq.w i2e_no
    moveq #4,d7
    cmpi.l #4,44(a5)
    bne.s i2e_simple
    move.l 68(a5),d0
    move.l 140(sp),d1
    bsr.w i2e_add
    tst.l d1
    beq.w i2e_no
    moveq #5,d7
    bra.s i2e_result
i2e_simple:
    tst.l 68(a5)
    bne.w i2e_no
i2e_result:
    move.l 76(a5),d0
    moveq #32,d1
    bsr.w i2e_add
    tst.l d1
    beq.w i2e_no
    ; Check every pair of half-open spans before any scratch write.
    movea.l sp,a1
i2e_outer:
    move.l (a1),d2
    move.l 4(a1),d3
    lea 8(a1),a2
    move.w d7,d6
i2e_inner:
    cmp.l 4(a2),d2
    bcc.s i2e_next
    cmp.l (a2),d3
    bhi.w i2e_no
i2e_next:
    addq.l #8,a2
    subq.w #1,d6
    bne.s i2e_inner
    addq.l #8,a1
    subq.w #1,d7
    bne.s i2e_outer
    movea.l a5,a0
    lea 48(sp),a1
    bsr.w AGSP_S2J_GEOMETRY
    tst.l d0
    beq.w i2e_no
    move.l d0,136(sp)
    cmpi.l #3,d0
    beq.s i2e_outside
    ; Exact S2j single-plane request: geometry already checked.
    move.l 16(a5),80(sp)
    move.l 20(a5),84(sp)
    move.l 24(a5),88(sp)
    move.l 56(sp),92(sp)
    move.l 60(sp),96(sp)
    move.l 64(sp),100(sp)
    move.l 68(sp),104(sp)
    move.l 72(sp),108(sp)
    move.l 76(sp),112(sp)
    move.l 128(sp),116(sp)
    move.l 128(sp),120(sp)
    movea.l 48(a5),a0
    movea.l 56(a5),a1
    lea 80(sp),a2
    move.l 44(a5),d7
    subq.w #1,d7
i2e_plane:
    bsr.w AGSP_S2J_PLANE
    cmpi.l #1,d0
    bne.w i2e_no
    adda.l 128(sp),a0
    adda.l 128(sp),a1
    dbra d7,i2e_plane
    bra.s i2e_pack_both
i2e_outside:
    movea.l 56(a5),a1
    move.l 132(sp),d7
    lsr.l #2,d7
    subq.w #1,d7
i2e_zero:
    clr.l (a1)+
    dbra d7,i2e_zero
i2e_pack_both:
    movea.l 56(a5),a0
    movea.l a0,a1
    adda.l 128(sp),a1
    movea.l 64(a5),a2
    move.l 124(sp),d6
    lsr.l #1,d6
    move.l 20(a5),d7
    subq.w #1,d7
    bsr.s i2e_pack
    cmpi.l #4,44(a5)
    bne.s i2e_publish
    ; A1 advanced to the third plane; pair it with the fourth.
    movea.l a1,a0
    adda.l 128(sp),a1
    movea.l 68(a5),a2
    move.l 20(a5),d7
    subq.w #1,d7
    bsr.s i2e_pack
i2e_publish:
    lea 48(sp),a0
    movea.l 76(a5),a1
    moveq #7,d7
i2e_geometry:
    move.l (a0)+,(a1)+
    dbra d7,i2e_geometry
    move.l 136(sp),d0
    bra.s i2e_done
i2e_no:
    moveq #0,d0
i2e_done:
    adda.w #144,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 base, D1 length, A3 next half-open span. D1=0 invalid.
i2e_add:
    tst.l d0
    beq.s i2e_add_bad
    btst #0,d0
    bne.s i2e_add_bad
    add.l d0,d1
    bcs.s i2e_add_bad
    move.l d0,(a3)+
    move.l d1,(a3)+
    rts
i2e_add_bad:
    moveq #0,d1
    rts

; A0/A1 planes, A2 body, D6 words per plane row, D7 height-1.
i2e_pack:
    move.w d6,d5
    subq.w #1,d5
i2e_lo:
    move.w (a0)+,(a2)+
    dbra d5,i2e_lo
    move.w d6,d5
    subq.w #1,d5
i2e_hi:
    move.w (a1)+,(a2)+
    dbra d5,i2e_hi
    dbra d7,i2e_pack
    rts

    include "M19_S2J_GEOMETRY_MC68020.s"
