; AGA_NATIVE_MIN_CPU: MC68020
; Selected PF Fast Icon / FICHIP / AGPC. Reuse checked G3C1 owner/alias helpers.
; No bank allocation or implicit publication.
C2_ICON equ C1_FRAME
C2_SLOT equ C2_ICON+4
C2_COUNT equ C2_SLOT+4
C2_SX equ C2_COUNT+4
C2_SY equ C2_SX+4
C2_DX equ C2_SY+4
C2_DY equ C2_DX+4
C2_CW equ C2_DY+4
C2_CH equ C2_CW+4
C2_RP equ C2_CH+4
C2_FRAME equ C2_RP+128
; action: 0 FICON draw, 1 FICHIP draw, 2 FICON capture, 3 AGPC draw.
m21_g3c2_icon:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -C2_FRAME(sp),sp
    movea.l sp,a2
    clr.l C1_ACTION(a2)
    bra.s c2_draw_icon
m21_g3c2_blit:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -C2_FRAME(sp),sp
    movea.l sp,a2
    move.l #1,C1_ACTION(a2)
c2_draw_icon:
    move.l d3,C1_METHOD(a2)
    move.l (a3)+,C1_Y(a2)
    move.l (a3)+,C1_X(a2)
    move.l (a3)+,C2_ICON(a2)
    bra.s c2_enter
m21_g3c2_capture:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -C2_FRAME(sp),sp
    movea.l sp,a2
    move.l #2,C1_ACTION(a2)
    clr.l C1_METHOD(a2)
    move.l d3,C1_Y(a2)
    move.l (a3)+,C1_X(a2)
    move.l (a3)+,C2_ICON(a2)
    bra.s c2_enter
m21_g3c2_cache:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -C2_FRAME(sp),sp
    movea.l sp,a2
    move.l #3,C1_ACTION(a2)
    move.l d3,C1_METHOD(a2)
    move.l (a3)+,C1_Y(a2)
    move.l (a3)+,C1_X(a2)
    move.l #1,C2_ICON(a2)
c2_enter:
    move.l (a3)+,C1_BANK(a2)
    clr.l C1_OWNER(a2)
    cmpi.l #1,C1_METHOD(a2)
    bhi.w c2_fail
    cmpi.l #5,C1_BANK(a2)
    blo.w c2_fail
    cmpi.l #65535,C1_BANK(a2)
    bhi.w c2_fail
    cmpi.l #1,C2_ICON(a2)
    blo.w c2_fail
    cmpi.l #4096,C2_ICON(a2)
    bhi.w c2_fail
    move.l C1_X(a2),d0
    cmpi.l #-32768,d0
    blt.w c2_fail
    cmpi.l #32767,d0
    bgt.w c2_fail
    move.l C1_Y(a2),d0
    cmpi.l #-32768,d0
    blt.w c2_fail
    cmpi.l #32767,d0
    bgt.w c2_fail
    bsr.l g3c_owner
    tst.l d0
    beq.w c2_fail
    movea.l C1_DESC(a2),a0
    move.l 4(a0),C1_W(a2)
    move.l 8(a0),C1_H(a2)
    cmpi.l #3,C1_ACTION(a2)
    beq.s c2_size_ok
    cmpi.l #4096,C1_W(a2)
    bhi.w c2_fail
    cmpi.l #4096,C1_H(a2)
    bhi.w c2_fail
c2_size_ok:
    bsr.l g3c_getbank
    move.l a0,C1_BASE(a2)
    bsr.w c2_bank
    tst.l d0
    beq.w c2_fail
    movea.l C1_OWNER(a2),a4
    lea 108(a4),a0
    bsr.l g3c_noalias
    tst.l d0
    beq.w c2_fail
    lea 144(a4),a0
    bsr.l g3c_noalias
    tst.l d0
    beq.w c2_fail
    ; Clip in signed long arithmetic, source coordinates within 16x16.
    move.l C1_X(a2),d0
    move.l C1_W(a2),d1
    bsr.w c2_clip
    move.l d2,C2_SX(a2)
    move.l d3,C2_DX(a2)
    move.l d4,C2_CW(a2)
    move.l C1_Y(a2),d0
    move.l C1_H(a2),d1
    bsr.w c2_clip
    move.l d2,C2_SY(a2)
    move.l d3,C2_DY(a2)
    move.l d4,C2_CH(a2)
    cmpi.l #2,C1_ACTION(a2)
    bne.s c2_draw_check
    cmpi.l #16,C2_CW(a2)
    bne.w c2_fail
    cmpi.l #16,C2_CH(a2)
    bne.w c2_fail
    bra.w c2_ready
c2_draw_check:
    ; Check entire slot even if clipped/masked/offscreen.
    bsr.w c2_pixels
    tst.l d0
    beq.w c2_fail
    tst.l C2_CW(a2)
    beq.w c2_ok
    tst.l C2_CH(a2)
    beq.w c2_ok
    tst.l C1_METHOD(a2)
    beq.s c2_ready
    bsr.w c2_coverage
    tst.l d0
    beq.w c2_ok
c2_ready:
    ; Detached selected bitmap, no higher physical planes.
    lea C1_SCREEN(a2),a1
    bsr.l g3c_zero_bitmap
    movea.l C1_DESC(a2),a0
    movea.l (a0),a0
    move.l (a0),(a1)
    move.b C1_DEPTH+3(a2),5(a1)
    lea 8(a0),a0
    lea 8(a1),a1
    move.l C1_DEPTH(a2),d7
    subq.l #1,d7
c2_planes:
    move.l (a0)+,(a1)+
    dbf d7,c2_planes
    movea.l C1_GFX(a2),a6
    jsr -228(a6)
    cmpi.l #2,C1_ACTION(a2)
    beq.w c2_capture
    tst.l C1_ACTION(a2)
    bne.w c2_dma
    ; Source-emitted G2 CPU core: logical depth, real stride, signed clip.
    move.l C1_X(a2),d0
    move.l C1_Y(a2),d1
    moveq #0,d2
    move.w C1_SCREEN(a2),d2
    move.l C1_METHOD(a2),d3
    move.l C1_W(a2),d4
    move.l C1_H(a2),d5
    move.l C1_DEPTH(a2),d6
    movea.l C2_SLOT(a2),a0
    lea C1_SCREEN+8(a2),a1
    bsr.w c2_icon_core
    tst.l d3
    beq.w c2_fail
    bra.w c2_dirty

; Signed coordinate D0, extent D1 -> clipped src D2, dst D3, len D4.
c2_clip:
    moveq #0,d2
    moveq #0,d3
    moveq #0,d4
    cmp.l d1,d0
    bge.s c2_clip_out
    cmpi.l #-16,d0
    ble.s c2_clip_out
    tst.l d0
    bpl.s c2_clip_pos
    move.l d0,d2
    neg.l d2
    bra.s c2_clip_size
c2_clip_pos:
    move.l d0,d3
c2_clip_size:
    moveq #16,d4
    sub.l d2,d4
    sub.l d3,d1
    cmp.l d1,d4
    ble.s c2_clip_out
    move.l d1,d4
c2_clip_out:
    rts

; TypeOfMem on D0, Chip required on DMA payloads; header only addressable.
c2_mem:
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -534(a6)
    rts
c2_data_mem:
    bsr.s c2_mem
    cmpi.l #1,C1_ACTION(a2)
    beq.s c2_chip_only
    cmpi.l #3,C1_ACTION(a2)
    bne.s c2_mem_out
c2_chip_only:
    andi.l #2,d0
c2_mem_out:
    rts

; Native envelope and exact bank format -> selected slot.
c2_bank:
    move.l C1_BASE(a2),d6
    cmpi.l #24,d6
    blo.w c2_no
    btst #0,d6
    bne.w c2_no
    move.l d6,d0
    subi.l #24,d0
    bsr.w c2_mem
    tst.l d0
    beq.w c2_no
    move.l d6,d0
    bsr.w c2_data_mem
    tst.l d0
    beq.w c2_no
    movea.l d6,a0
    move.l -20(a0),d7
    cmpi.l #28,d7
    blo.w c2_no
    subi.l #16,d7
    cmpi.l #1183756,d7         ; 12+289*4096
    bhi.w c2_no
    move.l d7,C1_LENGTH(a2)
    move.l d6,d0
    add.l d7,d0
    bcs.w c2_no
    move.l d0,C1_END(a2)
    subq.l #1,d0
    bsr.w c2_data_mem
    tst.l d0
    beq.w c2_no
    movea.l d6,a0
    move.l -16(a0),d0
    cmp.l C1_BANK(a2),d0
    bne.w c2_no
    move.w -12(a0),d0
    beq.s c2_flags
    andi.w #$fffd,d0
    cmpi.w #1,d0
    bne.w c2_no
c2_flags:
    cmpi.l #3,C1_ACTION(a2)
    beq.w c2_agpc
    cmpi.l #1,C1_ACTION(a2)
    beq.s c2_fichip
    cmpi.l #$4649434f,-8(a0)
    bne.w c2_no
    cmpi.l #$4e382020,-4(a0)
    bne.w c2_no
    move.l #288,d5
    bra.s c2_fheader
c2_fichip:
    cmpi.l #$46494348,-8(a0)
    bne.w c2_no
    cmpi.l #$49503820,-4(a0)
    bne.w c2_no
    move.l #289,d5
c2_fheader:
    cmp.l (a0),d7
    bne.w c2_no
    moveq #0,d0
    move.w 4(a0),d0
    cmpi.l #1,d0
    blo.w c2_no
    cmpi.l #4096,d0
    bhi.w c2_no
    cmp.l C2_ICON(a2),d0
    blo.w c2_no
    move.l d0,C2_COUNT(a2)
    mulu.w d5,d0
    addi.l #12,d0
    cmp.l d7,d0
    bne.w c2_no
    cmpi.l #$00100010,6(a0)
    bne.w c2_no
    cmpi.w #8,10(a0)
    bne.w c2_no
    move.l C2_ICON(a2),d0
    subq.l #1,d0
    mulu.w #288,d0
    addi.l #12,d0
    add.l d6,d0
    move.l d0,C2_SLOT(a2)
    cmpi.l #1,C1_ACTION(a2)
    bne.w c2_yes
    move.l C2_COUNT(a2),d0
    mulu.w #288,d0
    addi.l #12,d0
    add.l C2_ICON(a2),d0
    subq.l #1,d0
    movea.l d6,a0
    cmpi.b #1,(a0,d0.l)
    bne.w c2_no
    bra.w c2_dma_mem
c2_agpc:
    cmpi.l #360,d7
    bne.w c2_no
    cmpi.l #$41475043,-8(a0)
    bne.w c2_no
    cmpi.l #$41434845,-4(a0)
    bne.w c2_no
    cmpi.l #$41475043,(a0)
    bne.w c2_no
    cmpi.l #$00010003,4(a0)
    bne.w c2_no
    cmpi.l #$00100010,8(a0)
    bne.w c2_no
    cmpi.l #$00080002,12(a0)
    bne.w c2_no
    move.l 16(a0),d0
    cmpi.l #-1,d0
    beq.s c2_mode_ok
    movea.l C1_OWNER(a2),a1
    cmp.l 60(a1),d0
    bne.w c2_no
c2_mode_ok:
    cmpi.l #72,20(a0)
    bne.w c2_no
    cmpi.l #104,24(a0)
    bne.w c2_no
    cmpi.l #360,28(a0)
    bne.w c2_no
    tst.l 32(a0)
    beq.w c2_no
    tst.l 36(a0)
    bne.w c2_no
    addi.l #72,d6
    move.l d6,C2_SLOT(a2)
c2_dma_mem:
    ; Verify each plane and mask endpoints as real Chip RAM.
    move.l C2_SLOT(a2),d6
    moveq #8,d7
c2_dma_mem_loop:
    move.l d6,d0
    bsr.w g3c_chip
    tst.l d0
    beq.w c2_no
    move.l d6,d0
    addi.l #31,d0
    bsr.w g3c_chip
    tst.l d0
    beq.w c2_no
    addi.l #32,d6
    dbf d7,c2_dma_mem_loop
c2_yes:
    moveq #1,d0
    rts
c2_no:
    moveq #0,d0
    rts

; All eight planes, sixteen rows. Canonical mask for FICON/FICHIP,
; independent mask for AGPC. No lossy truncation, even masked high bits.
c2_pixels:
    movea.l C2_SLOT(a2),a0
    moveq #15,d7
c2_pix_row:
    moveq #0,d4
    moveq #0,d5
    moveq #0,d6
    tst.l C1_ACTION(a2)
    bne.s c2_pix_planar
    lea 2(a0),a1
    moveq #2,d1
    bra.s c2_pix_loop
c2_pix_planar:
    lea 32(a0),a1
    moveq #32,d1
c2_pix_loop:
    move.w (a1),d0
    or.w d0,d4
    cmp.l C1_DEPTH(a2),d5
    blo.s c2_pix_low
    tst.w d0
    bne.s c2_no
c2_pix_low:
    adda.l d1,a1
    addq.l #1,d5
    cmpi.l #8,d5
    blo.s c2_pix_loop
    cmpi.l #3,C1_ACTION(a2)
    beq.s c2_pix_next
    tst.l C1_ACTION(a2)
    bne.s c2_pix_mask
    not.w d4
c2_pix_mask:
    cmp.w (a0),d4
    bne.s c2_no
c2_pix_next:
    tst.l C1_ACTION(a2)
    bne.s c2_pix_step2
    lea 18(a0),a0
    bra.s c2_pix_step
c2_pix_step2:
    addq.l #2,a0
c2_pix_step:
    dbf d7,c2_pix_row
    bra.s c2_yes

; Mode1, any visible bit in clipped rectangle? Masked empty is no-op.
c2_coverage:
    moveq #2,d6
    tst.l C1_ACTION(a2)
    bne.s c2_cov_start
    moveq #18,d6
c2_cov_start:
    move.l C2_SY(a2),d0
    mulu.w d6,d0
    movea.l C2_SLOT(a2),a0
    adda.l d0,a0
    move.l C2_SX(a2),d0
    move.l C2_CW(a2),d1
    move.l C2_CH(a2),d7
    subq.l #1,d7
    moveq #1,d5
    lsl.l d1,d5
    subq.l #1,d5
c2_cov_row:
    bfextu (a0){d0:d1},d4
    tst.l C1_ACTION(a2)
    bne.s c2_cov_positive
    eor.l d5,d4
c2_cov_positive:
    tst.l d4
    bne.w c2_yes
    adda.l d6,a0
    dbf d7,c2_cov_row
    bra.w c2_no

; Capture: write D words then zero the remainder and regenerate preserve mask.
; Exact 16x16 geometry prevalidated. No rejecting operation after first write.
c2_capture:
    movea.l C2_SLOT(a2),a1
    moveq #0,d6
    move.w C1_SCREEN(a2),d6
    move.l C1_Y(a2),d0
    mulu.l d6,d0
    move.l d0,C1_PITCH(a2)
    moveq #15,d7
c2_cap_row:
    lea C1_SCREEN+8(a2),a0
    addq.l #2,a1
    moveq #0,d5
    moveq #0,d4
c2_cap_plane:
    moveq #0,d2
    cmp.l C1_DEPTH(a2),d5
    bhs.s c2_cap_word
    movea.l (a0)+,a4
    adda.l C1_PITCH(a2),a4
    move.l C1_X(a2),d0
    bfextu (a4){d0:16},d2
    or.w d2,d4
c2_cap_word:
    move.w d2,(a1)+
    addq.l #1,d5
    cmpi.l #8,d5
    blo.s c2_cap_plane
    not.w d4
    move.w d4,-18(a1)
    add.l d6,C1_PITCH(a2)
    dbf d7,c2_cap_row
    bra.w c2_ok

; Shared FICHIP/AGPC DMA: same plane-major payload, distinct mask validation.
c2_dma:
    lea C1_BLOCK(a2),a1
    bsr.l g3c_zero_bitmap
    move.l #$00020010,(a1)
    move.b C1_DEPTH+3(a2),5(a1)
    movea.l C2_SLOT(a2),a0
    lea 32(a0),a0
    lea 8(a1),a1
    move.l C1_DEPTH(a2),d7
    subq.l #1,d7
c2_dma_planes:
    move.l a0,(a1)+
    lea 32(a0),a0
    dbf d7,c2_dma_planes
    lea C2_RP(a2),a1
    movea.l C1_GFX(a2),a6
    jsr -198(a6)
    lea C2_RP(a2),a1
    lea C1_SCREEN(a2),a0
    move.l a0,4(a1)
    lea C1_BLOCK(a2),a0
    move.l C2_SX(a2),d0
    move.l C2_SY(a2),d1
    move.l C2_DX(a2),d2
    move.l C2_DY(a2),d3
    move.l C2_CW(a2),d4
    move.l C2_CH(a2),d5
    tst.l C1_METHOD(a2)
    beq.s c2_dma_opaque
    move.l a2,-(sp)
    movea.l C2_SLOT(a2),a2
    move.l #$e0,d6
    jsr -636(a6)
    movea.l (sp)+,a2
    bra.s c2_dma_wait
c2_dma_opaque:
    move.l #$c0,d6
    jsr -606(a6)
c2_dma_wait:
    movea.l C1_GFX(a2),a6
    jsr -228(a6)
c2_dirty:
    movea.l C1_OWNER(a2),a4
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.s c2_dirty1
    move.l #1,188(a4)
    bra.s c2_ok
c2_dirty1:
    move.l C2_DX(a2),d0
    move.l C2_DY(a2),d1
    move.l C2_CW(a2),d2
    move.l C2_CH(a2),d3
    bsr.l m21f_mark_size
c2_ok:
    moveq #1,d3
    bra.s c2_out
c2_fail:
    moveq #0,d3
c2_out:
    lea C2_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
c2_icon_core:
    incbin "m21_g3c2_icon.bin"
