; AGA_NATIVE_MIN_CPU: MC68020
; S2k-P2a current Sprite receipt -> P1 collision descriptor.
; A4 occupied v10 receipt, A1 private writable 56 bytes. Caller holds
; exact exclusive root borrow and has passed AGSP_S2B_SCAN. This proves
; current cache provenance and metadata, never reads the DMA payload.
; Return D0 1/0. Preserve D1-D7/A0-A6. Partial output on refusal is
; private scratch only, never consumed. No stage/desired limit reads.
s2k_sprite_desc:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #31,24(a4)
    bne.w s2k_sd_bad
    cmpi.l #2,80(a4)
    beq.w s2k_sd_bad
    movea.l W_R_CACHE(a4),a0
    move.l 12(a4),d4
    move.l 60(a4),d5
    move.l 16(a4),d6
    move.l d4,S2K_C_W(a1)
    move.l d5,S2K_C_H(a1)
    move.l d6,S2K_C_N(a1)
    move.l d4,d0
    lsr.l #3,d0
    move.l d0,S2K_C_STRIDE(a1)
    mulu.w d5,d0
    move.l d0,S2K_C_PLANE(a1)
    mulu.w d6,d0
    move.l d0,S2K_C_LEN(a1)
    lea S2F_C_DATA(a0),a3
    move.l a3,S2K_C_DATA(a1)
    move.l W_R_MODE(a4),d7
    cmpi.l #3,d7
    bhi.w s2k_sd_bad
    move.l d7,S2K_C_MODE(a1)
    move.l W_R_HOT(a4),d0
    move.l d0,d1
    swap d0
    ext.l d0
    ext.l d1
    btst #0,d7
    beq.s s2k_sd_hx
    neg.l d0
    add.l d4,d0
    subq.l #1,d0
s2k_sd_hx:
    btst #1,d7
    beq.s s2k_sd_hy
    neg.l d1
    add.l d5,d1
    subq.l #1,d1
s2k_sd_hy:
    move.l W_R_X(a4),d2
    sub.l d0,d2
    bvs.w s2k_sd_bad
    move.l W_R_Y(a4),d3
    sub.l d1,d3
    bvs.w s2k_sd_bad
    move.l d2,S2K_C_OX(a1)
    move.l d3,S2K_C_OY(a1)
    clr.l S2K_C_L(a1)
    clr.l S2K_C_T(a1)
    clr.l S2K_C_R(a1)
    clr.l S2K_C_B(a1)
    cmpi.l #$80000000,W_R_KEY(a4)
    bne.s s2k_sd_visible
    move.l W_R_MLR(a4),d0
    or.l W_R_MTB(a4),d0
    bne.w s2k_sd_bad
    bra.w s2k_sd_validate
s2k_sd_visible:
    ; Reconstruct the physical bounded origin exactly as S2j.
    ; Verify dx/dy against the PUBLISHED key; never read desired clip.
    move.l d2,d0
    bpl.s s2k_sd_px_nonnegative
    moveq #0,d0
s2k_sd_px_nonnegative:
    move.l #320,d1
    sub.l d4,d1
    cmp.l d1,d0
    ble.s s2k_sd_px
    move.l d1,d0
s2k_sd_px:
    move.l d3,d1
    bpl.s s2k_sd_py_nonnegative
    moveq #0,d1
s2k_sd_py_nonnegative:
    move.l #256,d6
    sub.l d5,d6
    cmp.l d6,d1
    ble.s s2k_sd_py
    move.l d6,d1
s2k_sd_py:
    sub.l d0,d2
    bvs.w s2k_sd_bad
    sub.l d1,d3
    bvs.w s2k_sd_bad
    move.l d2,d6
    neg.l d4
    cmp.l d4,d2
    ble.w s2k_sd_bad
    neg.l d4
    cmp.l d4,d2
    bge.w s2k_sd_bad
    neg.l d5
    cmp.l d5,d3
    ble.w s2k_sd_bad
    neg.l d5
    cmp.l d5,d3
    bge.w s2k_sd_bad
    swap d6
    move.w d3,d6
    cmp.l W_R_KEY(a4),d6
    bne.w s2k_sd_bad
    ; Unpack local exclusive bounds. Check the useful DMA dimensions
    ; before translating to world coordinates.
    moveq #0,d2
    move.w W_R_MLR(a4),d2
    moveq #0,d3
    move.w W_R_MLR+2(a4),d3
    cmp.l d4,d3
    bhi.w s2k_sd_bad
    cmp.l d2,d3
    bls.w s2k_sd_bad
    add.l d0,d2
    add.l d0,d3
    move.l d2,S2K_C_L(a1)
    move.l d3,S2K_C_R(a1)
    moveq #0,d2
    move.w W_R_MTB(a4),d2
    moveq #0,d3
    move.w W_R_MTB+2(a4),d3
    cmp.l d5,d3
    bhi.w s2k_sd_bad
    cmp.l d2,d3
    bls.w s2k_sd_bad
    add.l d1,d2
    add.l d1,d3
    move.l d2,S2K_C_T(a1)
    move.l d3,S2K_C_B(a1)
s2k_sd_validate:
    movea.l a1,a4
    bsr.w s2k_validate
    bra.s s2k_sd_return
s2k_sd_bad:
    moveq #0,d0
s2k_sd_return:
    movem.l (sp)+,d1-d7/a0-a6
    rts
