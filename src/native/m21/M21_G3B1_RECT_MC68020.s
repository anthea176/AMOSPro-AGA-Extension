; AGA_NATIVE_MIN_CPU: MC68020
; G3B1: CPU planar operations on the selected, owner-confirmed safe page.
; No implicit publication. Scratch AllocVec (one scanline or RGB32 table).
B1_MODE equ 0
B1_X equ 4
B1_Y equ 8
B1_DX equ 12
B1_DY equ 16
B1_W equ 20
B1_H equ 24
B1_PEN equ 28
B1_DESC equ 32
B1_DEPTH equ 36
B1_SCRATCH equ 40
B1_VP equ 44
B1_BASE equ 48
B1_ROW equ 52
B1_STEP equ 56
B1_PLANE equ 60
B1_FRAME equ 64

m21_g3b_copy:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -B1_FRAME(sp),sp
    clr.l B1_MODE(sp)
    move.l 16(a3),B1_X(sp)
    move.l 12(a3),B1_Y(sp)
    move.l 8(a3),B1_DX(sp)
    move.l 4(a3),B1_DY(sp)
    move.l (a3),B1_W(sp)
    move.l d3,B1_H(sp)
    lea 20(a3),a3
    bra.s g3b_enter
m21_g3b_fill:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -B1_FRAME(sp),sp
    move.l #1,B1_MODE(sp)
    move.l d3,B1_PEN(sp)
    bra.s g3b_instruction
m21_g3b_pattern:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -B1_FRAME(sp),sp
    move.l #2,B1_MODE(sp)
    clr.l B1_PEN(sp)
g3b_instruction:
    move.l d3,B1_X(sp)          ; original instruction D3
g3b_enter:
    clr.l B1_SCRATCH(sp)
    move.l a3,-(sp)
    bsr.l g3b_resolve
    movea.l (sp)+,a3
    tst.l d0
    beq.w g3b_bad
    movea.l sp,a5
    move.l a2,B1_DESC(a5)
    move.l d5,B1_DEPTH(a5)
    move.l d2,B1_BASE(a5)
    move.l a1,B1_VP(a5)
    tst.l B1_MODE(a5)
    bne.w g3b_fill_prepare
    ; Validate both whole rectangles without signed addition overflow.
    move.l 4(a2),d0
    sub.l B1_W(a5),d0
    bmi.w g3b_bad
    tst.l B1_W(a5)
    ble.w g3b_bad
    cmp.l B1_X(a5),d0
    blo.w g3b_bad
    cmp.l B1_DX(a5),d0
    blo.w g3b_bad
    move.l 8(a2),d0
    sub.l B1_H(a5),d0
    bmi.w g3b_bad
    tst.l B1_H(a5)
    ble.w g3b_bad
    cmp.l B1_Y(a5),d0
    blo.w g3b_bad
    cmp.l B1_DY(a5),d0
    blo.w g3b_bad
    move.l B1_X(a5),d0
    cmp.l B1_DX(a5),d0
    bne.s g3b_copy_alloc
    move.l B1_Y(a5),d0
    cmp.l B1_DY(a5),d0
    beq.w g3b_ok
g3b_copy_alloc:
    move.l B1_W(a5),d0
    addi.l #15,d0
    lsr.l #4,d0
    add.l d0,d0
    bsr.w g3b_alloc
    tst.l d0
    beq.w g3b_bad
    moveq #1,d0
    clr.l B1_ROW(a5)
    move.l B1_DY(a5),d1
    cmp.l B1_Y(a5),d1
    bls.s g3b_copy_order
    move.l B1_Y(a5),d2
    add.l B1_H(a5),d2
    cmp.l d2,d1
    bhs.s g3b_copy_order
    moveq #-1,d0
    move.l B1_H(a5),B1_ROW(a5)
    subq.l #1,B1_ROW(a5)
g3b_copy_order:
    move.l d0,B1_STEP(a5)
    jsr -228(a6)
    clr.l B1_PLANE(a5)
g3b_copy_plane:
    movea.l B1_DESC(a5),a2
    movea.l (a2),a0
    move.l B1_PLANE(a5),d0
    movea.l 8(a0,d0.l*4),a2
    move.l B1_ROW(a5),d7
g3b_copy_row:
    movea.l B1_DESC(a5),a0
    move.l 16(a0),d6
    move.l B1_Y(a5),d0
    add.l d7,d0
    mulu.l d6,d0
    lea (a2,d0.l),a0
    movea.l B1_SCRATCH(a5),a1
    move.l B1_X(a5),d0
    move.l B1_W(a5),d4
g3b_extract:
    moveq #16,d1
    cmp.l d1,d4
    bhs.s g3b_extract_chunk
    move.l d4,d1
g3b_extract_chunk:
    bfextu (a0){d0:d1},d2
    move.w d2,(a1)+
    add.l d1,d0
    sub.l d1,d4
    bne.s g3b_extract
    move.l B1_DY(a5),d0
    add.l d7,d0
    mulu.l d6,d0
    lea (a2,d0.l),a0
    movea.l B1_SCRATCH(a5),a1
    move.l B1_DX(a5),d0
    move.l B1_W(a5),d4
g3b_insert:
    moveq #16,d1
    cmp.l d1,d4
    bhs.s g3b_insert_chunk
    move.l d4,d1
g3b_insert_chunk:
    moveq #0,d2
    move.w (a1)+,d2
    bfins d2,(a0){d0:d1}
    add.l d1,d0
    sub.l d1,d4
    bne.s g3b_insert
    add.l B1_STEP(a5),d7
    cmp.l B1_H(a5),d7
    blo.s g3b_copy_row
    addq.l #1,B1_PLANE(a5)
    move.l B1_PLANE(a5),d0
    cmp.l B1_DEPTH(a5),d0
    blo.w g3b_copy_plane
    bra.w g3b_commit

g3b_fill_prepare:
    move.l 4(a2),B1_W(a5)
    move.l 8(a2),B1_H(a5)
    clr.l B1_DX(a5)
    clr.l B1_DY(a5)
    moveq #1,d6
    lsl.l d5,d6
    cmpi.l #2,B1_MODE(a5)
    beq.s g3b_pattern_prepare
    cmp.l B1_PEN(a5),d6
    bls.w g3b_bad
    bra.s g3b_fill_begin
g3b_pattern_prepare:
    move.l d6,d0
    mulu.w #12,d0
    addq.l #8,d0
    bsr.w g3b_alloc
    tst.l d0
    beq.w g3b_bad
    movea.l d0,a1
    move.l d6,d0
    swap d0
    or.l B1_BASE(a5),d0
    move.l d0,(a1)+
    move.l d6,d5
    subq.l #1,d5
    moveq #0,d4
g3b_palette_loop:
    move.l d4,d0
    mulu.w #255,d0
    divu.w d5,d0
    andi.l #255,d0
    move.l d0,d1
    mulu.l #$01010101,d0
    move.l d0,(a1)+
    eori.l #255,d1
    mulu.l #$01010101,d1
    move.l d1,(a1)+
    move.l #$30303030,(a1)+
    addq.l #1,d4
    cmp.l d6,d4
    blo.s g3b_palette_loop
    clr.l (a1)
g3b_fill_begin:
    jsr -228(a6)
    clr.l B1_PLANE(a5)
g3b_fill_plane:
    movea.l B1_DESC(a5),a0
    move.l 16(a0),d6
    movea.l (a0),a0
    move.l B1_PLANE(a5),d5
    movea.l 8(a0,d5.l*4),a2
    moveq #0,d7
g3b_fill_row:
    move.l B1_PEN(a5),d2
    cmpi.l #2,B1_MODE(a5)
    bne.s g3b_fill_color
    move.l d7,d2
    move.l B1_DEPTH(a5),d0
    lsl.l d0,d2
    divu.w B1_H+2(a5),d2
    andi.l #$ffff,d2
g3b_fill_color:
    btst d5,d2
    sne d2
    ext.w d2
    ext.l d2
    movea.l a2,a0
    move.l B1_W(a5),d4
    lsr.l #4,d4
    beq.s g3b_fill_tail
g3b_fill_words:
    move.w d2,(a0)+
    subq.l #1,d4
    bne.s g3b_fill_words
g3b_fill_tail:
    move.l B1_W(a5),d1
    andi.l #15,d1
    beq.s g3b_fill_next
    moveq #0,d0
    bfins d2,(a0){d0:d1}
g3b_fill_next:
    adda.l d6,a2
    addq.l #1,d7
    cmp.l B1_H(a5),d7
    blo.s g3b_fill_row
    addq.l #1,B1_PLANE(a5)
    move.l B1_PLANE(a5),d0
    cmp.l B1_DEPTH(a5),d0
    blo.s g3b_fill_plane
    cmpi.l #2,B1_MODE(a5)
    bne.s g3b_commit
    movea.l B1_VP(a5),a0
    movea.l B1_SCRATCH(a5),a1
    jsr -882(a6)
g3b_commit:
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.s g3b_dirty1
    move.l #1,188(a4)
    bra.s g3b_ok
g3b_dirty1:
    move.l B1_DX(a5),d0
    move.l B1_DY(a5),d1
    move.l B1_W(a5),d2
    move.l B1_H(a5),d3
    bsr.l m21f_mark_size
g3b_ok:
    moveq #1,d3
    bra.s g3b_out
g3b_bad:
    moveq #0,d3
g3b_out:
    move.l B1_SCRATCH(sp),d0
    beq.s g3b_no_free
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -690(a6)
g3b_no_free:
    tst.l B1_MODE(sp)
    beq.s g3b_result
    move.l B1_X(sp),d3
    lea B1_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    rts
g3b_result:
    lea B1_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
g3b_alloc:
    moveq #1,d1
    movea.l 4.w,a6
    jsr -684(a6)
    move.l d0,B1_SCRATCH(a5)
    movea.l M21_GFX(a4),a6
    rts

; D0 status, A4 owner, A2 descriptor, D5 logical depth, A6 graphics,
; A1 verified ViewPort, D2 local palette base.
g3b_resolve:
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.w g3b_resolve_bad
    movea.l a0,a4
    cmpi.l #3,(a4)
    bne.w g3b_resolve_bad
    cmpi.l #1,M21A36D_DBSTATE(a4)
    bne.w g3b_resolve_bad
    cmpi.l #1,96(a4)
    bne.w g3b_resolve_bad
    move.l 100(a4),d0
    beq.w g3b_resolve_bad
    lea 108(a4),a2
    lea 144(a4),a3
    cmp.l 28(a2),d0
    bne.w g3b_resolve_bad
    cmp.l 28(a3),d0
    bne.w g3b_resolve_bad
    move.l M21_LOG1(a4),d5
    cmpi.l #1,M21A36D_SELECT(a4)
    beq.s g3b_selected
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.w g3b_resolve_bad
    tst.l 192(a4)
    bne.w g3b_resolve_bad
    exg a2,a3
    move.l M21_LOG2(a4),d5
g3b_selected:
    cmpi.l #1,32(a2)
    bne.w g3b_resolve_bad
    cmpi.l #1,d5
    blo.w g3b_resolve_bad
    cmpi.l #4,d5
    bhi.w g3b_resolve_bad
    cmp.l 12(a2),d5
    bhi.w g3b_resolve_bad
    bsr.l m21db_disjoint
    tst.l d0
    beq.w g3b_resolve_bad
    move.l 36(a4),d0
    cmp.l 4(a2),d0
    bne.w g3b_resolve_bad
    cmp.l 4(a3),d0
    bne.w g3b_resolve_bad
    move.l 40(a4),d0
    cmp.l 8(a2),d0
    bne.w g3b_resolve_bad
    cmp.l 8(a3),d0
    bne.w g3b_resolve_bad
    movea.l M21_GFX(a4),a6
    move.l a6,d0
    cmpi.l #4096,d0
    blo.w g3b_resolve_bad
    btst #0,d0
    bne.w g3b_resolve_bad
    cmpi.w #39,20(a6)
    blo.w g3b_resolve_bad
    cmpi.w #960,16(a6)
    blo.w g3b_resolve_bad
    bsr.w g3b_physical
    tst.l d0
    beq.w g3b_resolve_bad
    exg a2,a3
    bsr.w g3b_physical
    exg a2,a3
    tst.l d0
    beq.s g3b_resolve_bad
    ; Last local pen proves full local palette range, not just pen zero.
    moveq #1,d0
    lsl.l d5,d0
    subq.l #1,d0
    move.l d0,d6
    move.l a2,-(sp)
    bsr.l m21o_palette_index
    movea.l a2,a1
    movea.l (sp)+,a2
    tst.l d0
    beq.s g3b_resolve_bad
    sub.l d6,d2
    ; The attached ViewPort must still report the exact owner's DPF mode.
    move.l a1,-(sp)
    movea.l a1,a0
    jsr -792(a6)
    movea.l (sp)+,a1
    cmp.l 60(a4),d0
    bne.s g3b_resolve_bad
    moveq #1,d0
    rts
g3b_resolve_bad:
    moveq #0,d0
    rts

; Check actual graphics attributes, internal aliases and Chip endpoints.
g3b_physical:
    movem.l d4-d7/a3-a5,-(sp)
    movea.l (a2),a3
    movea.l a3,a0
    moveq #12,d1
    jsr -960(a6)
    andi.l #10,d0
    cmpi.l #10,d0
    bne.w g3b_phys_bad
    movea.l a3,a0
    moveq #8,d1
    jsr -960(a6)
    cmp.l 4(a2),d0
    blo.w g3b_phys_bad
    movea.l a3,a0
    moveq #0,d1
    jsr -960(a6)
    cmp.l 20(a2),d0
    bne.w g3b_phys_bad
    movea.l a3,a0
    moveq #4,d1
    jsr -960(a6)
    cmp.l 12(a2),d0
    bne.w g3b_phys_bad
    movea.l a6,a5
    movea.l 4.w,a6
    move.l a6,d0
    cmpi.l #4096,d0
    blo.s g3b_phys_restore_bad
    btst #0,d0
    bne.s g3b_phys_restore_bad
    cmpi.w #690,16(a6)
    blo.s g3b_phys_restore_bad
    lea 8(a3),a3
    move.l 12(a2),d7
g3b_phys_plane:
    move.l (a3)+,d4
    move.l d4,d5
    add.l 24(a2),d5
    movea.l a3,a4
    move.l d7,d6
    subq.l #1,d6
    beq.s g3b_phys_chip
g3b_phys_alias:
    move.l (a4)+,d0
    cmp.l d5,d0
    bhs.s g3b_phys_next_alias
    add.l 24(a2),d0
    cmp.l d0,d4
    blo.s g3b_phys_restore_bad
g3b_phys_next_alias:
    subq.l #1,d6
    bne.s g3b_phys_alias
g3b_phys_chip:
    movea.l d4,a1
    jsr -534(a6)
    btst #1,d0
    beq.s g3b_phys_restore_bad
    subq.l #1,d5
    movea.l d5,a1
    jsr -534(a6)
    btst #1,d0
    beq.s g3b_phys_restore_bad
    subq.l #1,d7
    bne.s g3b_phys_plane
    movea.l a5,a6
    moveq #1,d0
    bra.s g3b_phys_out
g3b_phys_restore_bad:
    movea.l a5,a6
g3b_phys_bad:
    moveq #0,d0
g3b_phys_out:
    movem.l (sp)+,d4-d7/a3-a5
    rts
