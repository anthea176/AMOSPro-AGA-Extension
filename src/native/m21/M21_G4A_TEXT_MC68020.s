; AGA_NATIVE_MIN_CPU: MC68020
; Selected DPF, default graphics.library mono bitmap font, JAM1.
; C1 owner snapshot and detached logical BitMap; no persistent font state.
G4_RP equ C1_FRAME
G4_EXT equ G4_RP+128
G4_RECT equ G4_EXT+12
G4_FRAME equ G4_RECT+16

m21_g4a_text:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -G4_FRAME(sp),sp
    movea.l sp,a2
    move.l d3,C1_BASE(a2)
    move.l (a3)+,C1_METHOD(a2)
    move.l (a3)+,C1_Y(a2)
    move.l (a3)+,C1_X(a2)
    clr.l C1_OWNER(a2)
    bsr.l g3c_owner
    tst.l d0
    beq.w g4_no
    movea.l C1_DESC(a2),a0
    move.l C1_X(a2),d0
    cmpi.l #32767,d0
    bhi.w g4_no
    cmp.l 4(a0),d0
    bhs.w g4_no
    move.l C1_Y(a2),d0
    cmpi.l #32767,d0
    bhi.w g4_no
    cmp.l 8(a0),d0
    bhs.w g4_no
    moveq #1,d0
    move.l C1_DEPTH(a2),d1
    lsl.l d1,d0
    cmp.l C1_METHOD(a2),d0
    bls.w g4_no
    move.l C1_BASE(a2),d6
    cmpi.l #4096,d6
    blo.w g4_no
    btst #0,d6
    bne.w g4_no
    move.l d6,d0
    bsr.w g4_mem
    tst.l d0
    beq.w g4_no
    move.l d6,d0
    addq.l #1,d0
    bsr.w g4_mem
    tst.l d0
    beq.w g4_no
    movea.l d6,a0
    moveq #0,d7
    move.w (a0),d7
    beq.w g4_no
    cmpi.l #32767,d7
    bhi.w g4_no
    addq.l #2,d6
    bcs.w g4_no
    move.l d6,C1_BASE(a2)
    move.l d7,C1_LENGTH(a2)
    move.l d6,d0
    add.l d7,d0
    bcs.w g4_no
    subq.l #1,d0
    bsr.w g4_mem
    tst.l d0
    beq.w g4_no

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
g4_planes:
    move.l (a0)+,(a1)+
    dbf d7,g4_planes
    ; Zero all local storage, InitRastPort installs system default font.
    lea G4_RP(a2),a0
    moveq #31,d0
g4_zero:
    clr.l (a0)+
    dbf d0,g4_zero
    movea.l C1_GFX(a2),a6
    lea G4_RP(a2),a1
    ifd M21_G4B1
    bsr.w g4b_init_rp           ; same 4 bytes, SetFont before metrics
    else
    jsr -198(a6)
    endc
    lea C1_SCREEN(a2),a0
    move.l a0,G4_RP+4(a2)
    movea.l G4_RP+52(a2),a0
    cmpa.w #0,a0
    beq.w g4_no
    btst #6,22(a0)             ; FSF_COLORFONT
    bne.w g4_no
    moveq #0,d0
    move.w 20(a0),d0
    beq.w g4_no
    cmpi.l #32767,d0
    bhi.w g4_no
    cmp.w 26(a0),d0
    bls.w g4_no
    moveq #0,d0
    move.w 24(a0),d0
    beq.w g4_no
    cmpi.l #32767,d0
    bhi.w g4_no
    ; Bound all glyph metrics before TextExtent performs WORD arithmetic.
    ; System-owned font tables; include fallback at hi-lo+1.
    movea.l 40(a0),a1
    cmpa.w #0,a1
    beq.w g4_no
    moveq #0,d4
    move.b 32(a0),d4
    moveq #0,d5
    move.b 33(a0),d5
    cmp.l d4,d5
    blo.w g4_no
    sub.l d4,d5
    addq.l #1,d5
    move.l a3,-(sp)
    movea.l 44(a0),a3
    movea.l 48(a0),a4
    move.l a3,d1
    move.l a4,d0
    or.l d0,d1
    beq.s g4_fixed
    move.l a3,d1
    beq.w g4_metric_no
    move.l a4,d1
    beq.w g4_metric_no
g4_fixed:
    movea.l C1_BASE(a2),a0
    moveq #0,d6
    move.l C1_LENGTH(a2),d7
    subq.l #1,d7
    ; A3 is AMOS argument pointer: saved/restored around font table walk.
g4_chars:
    moveq #0,d0
    move.b (a0)+,d0
    sub.l d4,d0
    bcs.s g4_fallback
    cmp.l d5,d0
    blo.s g4_index
g4_fallback:
    move.l d5,d0
g4_index:
    moveq #0,d1
    move.w 2(a1,d0.l*4),d1
    add.l d1,d6
    move.l a3,d1
    beq.s g4_fixed_add
    move.w (a3,d0.l*2),d1
    ext.l d1
    bpl.s g4_space
    neg.l d1
g4_space:
    add.l d1,d6
    move.w (a4,d0.l*2),d1
    ext.l d1
    bpl.s g4_kern
    neg.l d1
g4_kern:
    add.l d1,d6
    bra.s g4_bound
g4_fixed_add:
    movea.l G4_RP+52(a2),a4
    moveq #0,d1
    move.w 24(a4),d1
    add.l d1,d6
g4_bound:
    cmpi.l #32767,d6
    bhi.w g4_metric_no
    dbf d7,g4_chars
    ; Restore AMOS argument register before owner revalidation.
    move.l C1_X(a2),d0
    add.l d6,d0
    cmpi.l #32767,d0
    bhi.w g4_metric_no
    movea.l (sp)+,a3
    movea.l C1_GFX(a2),a6
    lea G4_RP(a2),a1
    movea.l C1_BASE(a2),a0
    move.l C1_LENGTH(a2),d0
    move.l a2,-(sp)
    lea G4_EXT(a2),a2
    jsr -690(a6)
    movea.l (sp)+,a2
    tst.w G4_EXT(a2)
    ble.w g4_no
    tst.w G4_EXT+2(a2)
    ble.w g4_no
    ; Translate inclusive TextExtent rectangle in LONG arithmetic.
    lea G4_EXT+4(a2),a0
    lea G4_RECT(a2),a1
    moveq #1,d7
g4_rect:
    move.w (a0)+,d0
    ext.l d0
    add.l C1_X(a2),d0
    bmi.w g4_no
    move.l d0,(a1)+
    move.w (a0)+,d0
    ext.l d0
    add.l C1_Y(a2),d0
    bmi.w g4_no
    move.l d0,(a1)+
    dbf d7,g4_rect
    movea.l C1_DESC(a2),a0
    move.l G4_RECT+8(a2),d0
    cmp.l G4_RECT(a2),d0
    blo.w g4_no
    cmp.l 4(a0),d0
    bhs.w g4_no
    move.l G4_RECT+12(a2),d0
    cmp.l G4_RECT+4(a2),d0
    blo.w g4_no
    cmp.l 8(a0),d0
    bhs.w g4_no
    bsr.l g3c_owner
    tst.l d0
    beq.w g4_no
    cmpi.l #1,M21A36D_SELECT(a4)
    bne.s g4_draw
    tst.l M21SC+SC_ENABLED(a4)
    beq.s g4_draw
    move.l M21SC_Y(a4),d0
    cmp.l G4_RECT+12(a2),d0
    bhi.s g4_draw
    add.l M21SC+SC_HEIGHT(a4),d0
    cmp.l G4_RECT+4(a2),d0
    bhi.w g4_no
g4_draw:
    movea.l C1_GFX(a2),a6
    jsr -228(a6)
    lea G4_RP(a2),a1
    move.l C1_METHOD(a2),d0
    jsr -342(a6)
    lea G4_RP(a2),a1
    moveq #0,d0
    jsr -354(a6)
    lea G4_RP(a2),a1
    move.l C1_X(a2),d0
    move.l C1_Y(a2),d1
    jsr -240(a6)
    lea G4_RP(a2),a1
    movea.l C1_BASE(a2),a0
    move.l C1_LENGTH(a2),d0
    jsr -60(a6)
    jsr -228(a6)
    movea.l C1_OWNER(a2),a4
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.s g4_dirty1
    move.l #1,188(a4)
    bra.s g4_yes
g4_dirty1:
    move.l G4_RECT(a2),d0
    move.l G4_RECT+4(a2),d1
    move.l G4_RECT+8(a2),d2
    sub.l d0,d2
    addq.l #1,d2
    move.l G4_RECT+12(a2),d3
    sub.l d1,d3
    addq.l #1,d3
    bsr.l m21f_mark_size
g4_yes:
    moveq #1,d3
    bra.s g4_out
g4_metric_no:
    movea.l (sp)+,a3
g4_no:
    moveq #0,d3
g4_out:
    lea G4_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
g4_mem:
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -534(a6)
    rts
