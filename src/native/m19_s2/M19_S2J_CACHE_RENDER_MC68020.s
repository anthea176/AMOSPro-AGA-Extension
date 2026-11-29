; AGA_NATIVE_MIN_CPU: MC68020
; S2j-P2a: connect the qualified geometry/raster to the existing immutable
; S2f original and detached ExtSprite converter. No public token or DMA
; publication. Caller pins the owned cache and graphics.library.
; A0 cache, D0 exact size; D1 orientation, D2/D3 signed dx/dy,
; D4 packed unsigned WORD left/right, D5 packed unsigned WORD top/bottom.
; Local rectangle uses exclusive ends. These five LONGs are a complete
; representation key within one original cache identity. Empty masks may
; be canonicalized to all zeroes by the caller, independently of the
; object's logical orientation. No scratch on a full, normal frame.
; D0/D1 detached ExtSprite pointers or 0/0. Preserve D2-D7/A0-A6.
; Include after S2f cache, S2j geometry (R_* equates) and raw converter.

AGSP_S2J_CACHE_RENDER:
    movem.l d2-d7/a0-a6,-(sp)
    lea -44(sp),sp
    movea.l sp,a2
    movea.l a0,a4
    movea.l a6,a5
    suba.l a3,a3
    move.l d1,R_MODE(a2)
    move.l d2,R_DX(a2)
    move.l d3,R_DY(a2)
    moveq #0,d6
    move.w d4,d6
    move.l d6,R_R(a2)
    swap d4
    move.w d4,d6
    move.l d6,R_L(a2)
    move.w d5,d6
    move.l d6,R_B(a2)
    swap d5
    move.w d5,d6
    move.l d6,R_T(a2)
    bsr.w AGSP_S2F_CACHE_CHECK
    tst.l d0
    beq.w s2j_cr_bad
    move.l S2F_C_W(a4),d6
    move.l d6,R_W(a2)
    move.l S2F_C_H(a4),d7
    move.l d7,R_H(a2)
    cmpi.l #3,R_MODE(a2)
    bhi.w s2j_cr_bad
    ; Preflight all raster parameters before allocation.
    move.l R_DX(a2),d0
    move.l d6,d1
    neg.l d1
    cmp.l d1,d0
    ble.w s2j_cr_bad
    cmp.l d6,d0
    bge.w s2j_cr_bad
    move.l R_DY(a2),d1
    move.l d7,d2
    neg.l d2
    cmp.l d2,d1
    ble.w s2j_cr_bad
    cmp.l d7,d1
    bge.w s2j_cr_bad
    move.l R_R(a2),d2
    cmp.l d6,d2
    bhi.w s2j_cr_bad
    cmp.l R_L(a2),d2
    bcs.w s2j_cr_bad
    move.l R_B(a2),d3
    cmp.l d7,d3
    bhi.w s2j_cr_bad
    cmp.l R_T(a2),d3
    bcs.w s2j_cr_bad
    cmp.l R_L(a2),d2
    beq.w s2j_cr_scratch
    cmp.l R_T(a2),d3
    beq.w s2j_cr_scratch
    move.l R_L(a2),d4
    sub.l d0,d4
    bmi.w s2j_cr_bad
    move.l R_T(a2),d4
    sub.l d1,d4
    bmi.w s2j_cr_bad
    move.l d2,d4
    sub.l d0,d4
    cmp.l d6,d4
    bhi.w s2j_cr_bad
    move.l d3,d4
    sub.l d1,d4
    cmp.l d7,d4
    bhi.w s2j_cr_bad
    or.l d1,d0
    or.l R_MODE(a2),d0
    or.l R_L(a2),d0
    or.l R_T(a2),d0
    bne.w s2j_cr_scratch
    cmp.l d6,d2
    bne.w s2j_cr_scratch
    cmp.l d7,d3
    bne.w s2j_cr_scratch
    lea S2F_C_DATA(a4),a0
    bra.w s2j_cr_convert

s2j_cr_scratch:
    move.l R_W(a2),d6
    lsr.l #3,d6
    mulu.w R_H+2(a2),d6
    move.l d6,R_SRC(a2)
    move.l d6,R_DST(a2)
    move.l S2F_C_LEN(a4),d0
    subi.l #S2F_C_DATA,d0
    moveq #1,d1
    movea.l $0004.w,a6
    jsr S2F_C_ALLOC(a6)
    tst.l d0
    beq.w s2j_cr_bad
    movea.l d0,a3
    lea S2F_C_DATA(a4),a0
    movea.l a3,a1
    move.l S2F_C_DEPTH(a4),d7
    subq.w #1,d7
s2j_cr_planes:
    bsr.w AGSP_S2J_PLANE
    tst.l d0
    beq.w s2j_cr_scratch_bad
    adda.l d6,a0
    adda.l d6,a1
    dbra d7,s2j_cr_planes
    movea.l a3,a0
s2j_cr_convert:
    move.l S2F_C_LEN(a4),d0
    subi.l #S2F_C_DATA,d0
    move.l S2F_C_W(a4),d1
    move.l S2F_C_H(a4),d2
    move.l S2F_C_DEPTH(a4),d3
    movea.l a5,a6
    bsr.w AGSP_S2F_PREPARE_PLANES
    move.l d0,d6
    move.l d1,d7
    move.l a3,d0
    beq.w s2j_cr_result
    bra.w s2j_cr_free
s2j_cr_scratch_bad:
    moveq #0,d6
    moveq #0,d7
s2j_cr_free:
    movea.l a3,a1
    movea.l $0004.w,a6
    jsr S2F_C_FREE(a6)
s2j_cr_result:
    move.l d6,d0
    move.l d7,d1
    bra.w s2j_cr_return
s2j_cr_bad:
    moveq #0,d0
    moveq #0,d1
s2j_cr_return:
    lea 44(sp),sp
    movem.l (sp)+,d2-d7/a0-a6
    rts
