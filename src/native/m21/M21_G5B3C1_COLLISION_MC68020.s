; AGA_NATIVE_MIN_CPU: MC68020
; G5B3c1: read-only PF1 collision of two live registered objects.
; AP20 function: D3=mode, (A3)+=B, (A3)+=A; -1 invalid, 0 miss, 1 hit.
; No page/variant changes; only existing bank staging may allocate.
G5B3C1_IDS equ 116
G5B3C1_MODE equ 124
G5B3C1_I equ 128
G5B3C1_BANK equ 132
G5B3C1_DESC equ 136
G5B3C1_LEFT equ 264
G5B3C1_TOP equ 268
G5B3C1_RIGHT equ 272
G5B3C1_BOTTOM equ 276
G5B3C1_FRAME equ 288

m21_g5b3c1_col:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l (a3)+,d5
    move.l (a3)+,d6
    move.l a3,-(sp)
    lea -G5B3C1_FRAME(sp),sp
    movea.l sp,a3
    move.l d3,G5B3C1_MODE(a3)
    cmpi.l #1,d3
    bhi.w g5b3c1_bad
    subq.l #1,d5
    subq.l #1,d6
    cmpi.l #63,d5
    bhi.w g5b3c1_bad
    cmpi.l #63,d6
    bhi.w g5b3c1_bad
    cmp.l d5,d6
    beq.w g5b3c1_bad
    move.l d6,G5B3C1_IDS(a3)
    move.l d5,G5B3C1_IDS+4(a3)
    bsr.l g5b3a_context
    tst.l d0
    beq.w g5b3c1_bad
    ; Check both identities before staging either bank.
    clr.l G5B3C1_I(a3)
g5b3c1_pre:
    bsr.w g5b3c1_slot
    tst.l d3
    beq.w g5b3c1_bad
    addq.l #1,G5B3C1_I(a3)
    cmpi.l #2,G5B3C1_I(a3)
    blo.s g5b3c1_pre
    clr.l G5B3C1_I(a3)
g5b3c1_stage:
    bsr.w g5b3c1_slot
    tst.l d3
    beq.w g5b3c1_bad
    moveq #0,d3
    move.w (a2),d3
    tst.l G5B3C1_I(a3)
    beq.s g5b3c1_first_bank
    cmp.l G5B3C1_BANK(a3),d3
    beq.s g5b3c1_stage_next
    bra.s g5b3c1_stage_bank
g5b3c1_first_bank:
    move.l d3,G5B3C1_BANK(a3)
g5b3c1_stage_bank:
    movea.l M21_BOB_BASE(a4),a0
    move.l a4,-(sp)
    movea.l M21_GFX(a4),a4
    lea (a3),a1
    jsr DPF_BOB_P2B_RESOLVE_ENTRY(a0)
    movea.l (sp)+,a4
    tst.l d3
    beq.w g5b3c1_bad
g5b3c1_stage_next:
    addq.l #1,G5B3C1_I(a3)
    cmpi.l #2,G5B3C1_I(a3)
    blo.s g5b3c1_stage
    ; No further cache stages after pointers have been resolved.
    clr.l G5B3C1_I(a3)
g5b3c1_resolve:
    bsr.w g5b3c1_slot
    tst.l d3
    beq.w g5b3c1_bad
    bsr.w g5b3c1_desc
    moveq #0,d3
    move.w (a2),d3
    moveq #0,d0
    move.w 2(a2),d0
    movea.l M21_BOB_BASE(a4),a0
    jsr DPF_BOB_EXPLICIT_IMAGE_RESOLVE_ENTRY(a0)
    tst.l d3
    beq.w g5b3c1_bad
    move.l 20(a1),d0
    cmp.l M21_LOG1(a4),d0
    bhi.w g5b3c1_bad
    move.w 4(a2),d0
    ext.l d0
    move.l d0,36(a1)
    move.w 6(a2),d1
    ext.l d1
    move.l d1,40(a1)
    move.l d0,d4
    add.l 8(a1),d4
    move.l d1,d5
    add.l 12(a1),d5
    tst.l d0
    bpl.s g5b3c1_clip_x
    moveq #0,d0
g5b3c1_clip_x:
    tst.l d1
    bpl.s g5b3c1_clip_y
    moveq #0,d1
g5b3c1_clip_y:
    cmp.l 36(a4),d4
    ble.s g5b3c1_clip_r
    move.l 36(a4),d4
g5b3c1_clip_r:
    cmp.l 40(a4),d5
    ble.s g5b3c1_clip_b
    move.l 40(a4),d5
g5b3c1_clip_b:
    bsr.l g5b3a_clip
    move.l G5B2_IDX(a3),d0
    moveq #0,d1
    move.b G5B3B2_MODES(a4,d0.l),d1
    move.l d1,60(a1)
    addq.l #1,G5B3C1_I(a3)
    cmpi.l #2,G5B3C1_I(a3)
    blo.w g5b3c1_resolve
    clr.l G5B3C1_I(a3)
g5b3c1_recheck:
    bsr.w g5b3c1_slot
    tst.l d3
    beq.w g5b3c1_bad
    addq.l #1,G5B3C1_I(a3)
    cmpi.l #2,G5B3C1_I(a3)
    blo.s g5b3c1_recheck
    lea G5B3C1_DESC(a3),a0
    lea 64(a0),a1
    move.l 44(a0),d0
    cmp.l 44(a1),d0
    bge.s g5b3c1_left
    move.l 44(a1),d0
g5b3c1_left:
    move.l d0,G5B3C1_LEFT(a3)
    move.l 48(a0),d1
    cmp.l 48(a1),d1
    bge.s g5b3c1_top
    move.l 48(a1),d1
g5b3c1_top:
    move.l d1,G5B3C1_TOP(a3)
    move.l 52(a0),d4
    cmp.l 52(a1),d4
    ble.s g5b3c1_right
    move.l 52(a1),d4
g5b3c1_right:
    move.l d4,G5B3C1_RIGHT(a3)
    cmp.l d0,d4
    ble.w g5b3c1_miss
    move.l 56(a0),d5
    cmp.l 56(a1),d5
    ble.s g5b3c1_bottom
    move.l 56(a1),d5
g5b3c1_bottom:
    move.l d5,G5B3C1_BOTTOM(a3)
    cmp.l d1,d5
    ble.w g5b3c1_miss
    tst.l G5B3C1_MODE(a3)
    beq.s g5b3c1_hit
    tst.l 4(a0)
    bne.s g5b3c1_pixel
    tst.l 4(a1)
    beq.s g5b3c1_hit
g5b3c1_pixel:
    lea G5B3C1_DESC(a3),a0
    bsr.w g5b3c1_mask
    tst.l d3
    beq.s g5b3c1_advance
    lea G5B3C1_DESC+64(a3),a0
    bsr.w g5b3c1_mask
    tst.l d3
    bne.s g5b3c1_hit
g5b3c1_advance:
    addq.l #1,d0
    cmp.l G5B3C1_RIGHT(a3),d0
    blt.s g5b3c1_pixel
    move.l G5B3C1_LEFT(a3),d0
    addq.l #1,d1
    cmp.l G5B3C1_BOTTOM(a3),d1
    blt.s g5b3c1_pixel
g5b3c1_miss:
    moveq #0,d3
    bra.s g5b3c1_exit
g5b3c1_hit:
    moveq #1,d3
    bra.s g5b3c1_exit
g5b3c1_bad:
    moveq #-1,d3
g5b3c1_exit:
    lea G5B3C1_FRAME(a3),sp
    movea.l (sp)+,a3
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

g5b3c1_mask:
    movea.l 4(a0),a2
    move.l a2,d3
    beq.s g5b3c1_opaque
    move.l d0,d4
    sub.l 36(a0),d4
    move.l d1,d5
    sub.l 40(a0),d5
    btst #0,63(a0)
    beq.s g5b3c1_mask_y
    move.l 8(a0),d6
    subq.l #1,d6
    sub.l d4,d6
    move.l d6,d4
g5b3c1_mask_y:
    btst #1,63(a0)
    beq.s g5b3c1_mask_addr
    move.l 12(a0),d6
    subq.l #1,d6
    sub.l d5,d6
    move.l d6,d5
g5b3c1_mask_addr:
    move.l 16(a0),d6
    mulu.l d6,d5
    move.l d4,d6
    lsr.l #3,d6
    add.l d6,d5
    adda.l d5,a2
    andi.l #7,d4
    moveq #7,d7
    sub.l d4,d7
    moveq #0,d3
    btst d7,(a2)
    beq.s g5b3c1_mask_out
g5b3c1_opaque:
    moveq #1,d3
g5b3c1_mask_out:
    rts

g5b3c1_slot:
    move.l G5B3C1_I(a3),d0
    lsl.l #2,d0
    move.l G5B3C1_IDS(a3,d0.l),G5B2_IDX(a3)
    bsr.l g5b2_current_slot
    tst.w (a2)
    beq.s g5b3c1_slot_no
    bra.l g5b2_slot_live
g5b3c1_slot_no:
    moveq #0,d3
    rts
g5b3c1_desc:
    move.l G5B3C1_I(a3),d0
    lsl.l #6,d0
    lea G5B3C1_DESC(a3,d0.l),a1
    rts
