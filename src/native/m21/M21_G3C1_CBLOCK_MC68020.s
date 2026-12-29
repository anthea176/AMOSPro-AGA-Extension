; AGA_NATIVE_MIN_CPU: MC68020
; Selected safe DPF CBlock, existing AGACBLK1 format and three copy methods.
; No implicit publication. Frame owns two detached logical BitMaps.
C1_ACTION equ 0
C1_METHOD equ 4
C1_BANK equ 8
C1_X equ 12
C1_Y equ 16
C1_W equ 20
C1_H equ 24
C1_OWNER equ 28
C1_DESC equ 32
C1_DEPTH equ 36
C1_GEN equ 40
C1_BASE equ 44
C1_LENGTH equ 48
C1_PITCH equ 52
C1_PLANE equ 56
C1_TOTAL equ 60
C1_NEW equ 64
C1_GFX equ 68
C1_END equ 72
C1_SNAP equ 76             ; 72 bytes: both owner descriptors
C1_BMS equ 148             ; two physical BitMap headers (40 each)
C1_SCREEN equ 228          ; private logical screen BitMap
C1_BLOCK equ 268           ; private bank BitMap
C1_FRAME equ 308

m21_g3c_capture:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -C1_FRAME(sp),sp
    movea.l sp,a2
    clr.l C1_ACTION(a2)
    move.l d3,C1_METHOD(a2)
    move.l (a3)+,C1_H(a2)
    move.l (a3)+,C1_W(a2)
    move.l (a3)+,C1_Y(a2)
    move.l (a3)+,C1_X(a2)
    bra.s g3c_enter
m21_g3c_draw:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -C1_FRAME(sp),sp
    movea.l sp,a2
    move.l #1,C1_ACTION(a2)
    move.l d3,C1_METHOD(a2)
    move.l (a3)+,C1_Y(a2)
    move.l (a3)+,C1_X(a2)
    bra.s g3c_enter
m21_g3c_restore:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -C1_FRAME(sp),sp
    movea.l sp,a2
    move.l #2,C1_ACTION(a2)
    move.l d3,C1_METHOD(a2)
g3c_enter:
    move.l (a3)+,C1_BANK(a2)
    clr.l C1_NEW(a2)
    clr.l C1_OWNER(a2)
    cmpi.l #2,C1_METHOD(a2)
    bhi.w g3c_fail
    cmpi.l #5,C1_BANK(a2)
    blo.w g3c_fail
    cmpi.l #65535,C1_BANK(a2)
    bhi.w g3c_fail
    bsr.w g3c_owner
    tst.l d0
    beq.w g3c_fail
    bsr.w g3c_getbank
    move.l a0,C1_BASE(a2)
    tst.l C1_ACTION(a2)
    beq.s g3c_geometry
    bsr.w g3c_bank_header
    tst.l d0
    beq.w g3c_fail
    movea.l C1_BASE(a2),a0
    move.l 24(a0),C1_W(a2)
    move.l 28(a0),C1_H(a2)
    cmpi.l #2,C1_ACTION(a2)
    bne.s g3c_geometry
    move.l 16(a0),C1_X(a2)
    move.l 20(a0),C1_Y(a2)
g3c_geometry:
    ; Fully inside logical rectangle; unsigned comparisons reject negatives.
    movea.l C1_DESC(a2),a0
    move.l C1_W(a2),d0
    beq.w g3c_fail
    cmpi.l #32767,d0
    bhi.w g3c_fail
    move.l 4(a0),d1
    sub.l d0,d1
    bcs.w g3c_fail
    cmp.l C1_X(a2),d1
    blo.w g3c_fail
    move.l C1_H(a2),d0
    beq.w g3c_fail
    cmpi.l #32767,d0
    bhi.w g3c_fail
    move.l 8(a0),d1
    sub.l d0,d1
    bcs.w g3c_fail
    cmp.l C1_Y(a2),d1
    blo.w g3c_fail
    moveq #7,d0
    cmpi.l #1,C1_METHOD(a2)
    bne.s g3c_align
    moveq #15,d0
g3c_align:
    move.l C1_X(a2),d1
    or.l C1_W(a2),d1
    and.l d0,d1
    bne.w g3c_fail
    move.l C1_W(a2),d0
    addi.l #15,d0
    lsr.l #4,d0
    add.l d0,d0
    move.l d0,C1_PITCH(a2)
    mulu.w C1_H+2(a2),d0
    move.l d0,C1_PLANE(a2)
    mulu.l C1_DEPTH(a2),d0    ; <= 4 * 4096 * 32767, no overflow
    addi.l #40,d0
    cmpi.l #1048576,d0
    bhi.w g3c_fail
    move.l d0,C1_TOTAL(a2)
    tst.l C1_BASE(a2)
    bne.s g3c_existing
    tst.l C1_ACTION(a2)
    bne.w g3c_fail
    ; Reserve cannot silently erase an existing bank.
    bsr.w g3c_getbank
    cmpa.w #0,a0
    bne.w g3c_fail
    move.l C1_BANK(a2),d0
    moveq #3,d1
    move.l C1_TOTAL(a2),d2
    lea g3c_name(pc),a0
    movem.l a2-a3,-(sp)
    dc.w $fe11,$f700,$0330     ; Bnk.Reserve
    movem.l (sp)+,a2-a3
    tst.l d0
    beq.w g3c_fail
    move.l d0,C1_BASE(a2)
    move.l #1,C1_NEW(a2)
    ; Re-resolve both owner descriptors and their real plane identities.
    bsr.w g3c_owner
    tst.l d0
    beq.w g3c_fail
    bsr.w g3c_getbank
    cmpa.l C1_BASE(a2),a0
    bne.w g3c_fail
    bra.s g3c_validate
g3c_existing:
    bsr.w g3c_getbank
    cmpa.l C1_BASE(a2),a0
    bne.w g3c_fail
g3c_validate:
    bsr.w g3c_bank_header
    tst.l d0
    beq.w g3c_fail
    move.l C1_LENGTH(a2),d0
    cmp.l C1_TOTAL(a2),d0
    bne.w g3c_fail
    tst.l C1_NEW(a2)
    bne.s g3c_alias_check
    movea.l C1_BASE(a2),a0
    move.l 24(a0),d0
    cmp.l C1_W(a2),d0
    bne.w g3c_fail
    move.l 28(a0),d0
    cmp.l C1_H(a2),d0
    bne.w g3c_fail
    move.l 32(a0),d0
    cmp.l C1_PITCH(a2),d0
    bne.w g3c_fail
    move.l 36(a0),d0
    cmp.l C1_PLANE(a2),d0
    bne.w g3c_fail
g3c_alias_check:
    ; Entire native node (including header) must not alias either PF.
    movea.l C1_OWNER(a2),a4
    lea 108(a4),a0
    bsr.w g3c_noalias
    tst.l d0
    beq.w g3c_fail
    lea 144(a4),a0
    bsr.w g3c_noalias
    tst.l d0
    beq.w g3c_fail
    ; Logical bitmap with zero unused planes; physical bitmap unmodified.
    lea C1_SCREEN(a2),a1
    bsr.w g3c_zero_bitmap
    movea.l C1_DESC(a2),a0
    movea.l (a0),a0
    move.l (a0),(a1)
    move.b C1_DEPTH+3(a2),5(a1)
    lea 8(a0),a0
    lea 8(a1),a1
    move.l C1_DEPTH(a2),d7
    subq.l #1,d7
g3c_screen_planes:
    move.l (a0)+,(a1)+
    dbf d7,g3c_screen_planes
    lea C1_BLOCK(a2),a1
    bsr.w g3c_zero_bitmap
    move.w C1_PITCH+2(a2),(a1)
    move.w C1_H+2(a2),2(a1)
    move.b C1_DEPTH+3(a2),5(a1)
    move.l C1_BASE(a2),d6
    addi.l #40,d6
    moveq #0,d7
g3c_bank_planes:
    move.l d6,d0
    bsr.w g3c_chip
    tst.l d0
    beq.w g3c_fail
    move.l d6,d0
    add.l C1_PLANE(a2),d0
    subq.l #1,d0
    bsr.w g3c_chip
    tst.l d0
    beq.w g3c_fail
    move.l d6,C1_BLOCK+8(a2,d7.l*4)
    add.l C1_PLANE(a2),d6
    addq.l #1,d7
    cmp.l C1_DEPTH(a2),d7
    blo.s g3c_bank_planes
    ; Everything is validated. No mutable owner/geometry calls beyond here.
    movea.l C1_GFX(a2),a6
    jsr -228(a6)              ; WaitBlit before CPU or queued DMA
    tst.l C1_NEW(a2)
    beq.s g3c_copy
    ; Zero new bank so the odd-byte row padding has deterministic contents.
    movea.l C1_BASE(a2),a0
    lea 40(a0),a0
    move.l C1_TOTAL(a2),d0
    subi.l #40,d0
    lsr.l #1,d0
g3c_clear:
    clr.w (a0)+
    subq.l #1,d0
    bne.s g3c_clear
g3c_copy:
    tst.l C1_ACTION(a2)
    bne.s g3c_copy_draw
    lea C1_SCREEN(a2),a0
    lea C1_BLOCK(a2),a1
    move.l C1_X(a2),d0
    move.l C1_Y(a2),d1
    moveq #0,d2
    moveq #0,d3
    bra.s g3c_copy_call
g3c_copy_draw:
    lea C1_BLOCK(a2),a0
    lea C1_SCREEN(a2),a1
    moveq #0,d0
    moveq #0,d1
    move.l C1_X(a2),d2
    move.l C1_Y(a2),d3
g3c_copy_call:
    move.l C1_W(a2),d4
    move.l C1_H(a2),d5
    move.l C1_METHOD(a2),d6
    bsr.w g3c_copy_core
    tst.l d3                  ; core rejects only BEFORE any transfer
    beq.w g3c_fail
    tst.l C1_ACTION(a2)
    bne.s g3c_dirty
    movea.l C1_BASE(a2),a0
    move.l #$41474143,(a0)    ; AGACBLK1
    move.l #$424c4b31,4(a0)
    move.l #$00280001,8(a0)
    move.w C1_DEPTH+2(a2),12(a0)
    clr.w 14(a0)
    move.l C1_X(a2),16(a0)
    move.l C1_Y(a2),20(a0)
    move.l C1_W(a2),24(a0)
    move.l C1_H(a2),28(a0)
    move.l C1_PITCH(a2),32(a0)
    move.l C1_PLANE(a2),36(a0)
    movem.l a2-a3,-(sp)
    dc.w $fe11,$f700,$0333     ; Bnk.Change, after complete capture
    movem.l (sp)+,a2-a3
    bra.s g3c_success
g3c_dirty:
    movea.l C1_OWNER(a2),a4
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.s g3c_dirty1
    move.l #1,188(a4)
    bra.s g3c_success
g3c_dirty1:
    move.l C1_X(a2),d0
    move.l C1_Y(a2),d1
    move.l C1_W(a2),d2
    move.l C1_H(a2),d3
    bsr.l m21f_mark_size
g3c_success:
    moveq #1,d3
    bra.s g3c_out
g3c_fail:
    tst.l C1_NEW(a2)
    beq.s g3c_reject
    bsr.w g3c_getbank
    cmpa.l C1_BASE(a2),a0
    bne.s g3c_reject
    move.l C1_BANK(a2),d0
    movem.l a2-a3,-(sp)
    dc.w $fe11,$f700,$0320     ; Bnk.Eff, only newly reserved bank
    movem.l (sp)+,a2-a3
g3c_reject:
    moveq #0,d3
g3c_out:
    lea C1_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Frame in A2, original AMOS A5/A3 preserved.
g3c_owner:
    movem.l a2-a3,-(sp)
    bsr.l g3b_resolve
    movea.l a2,a1
    movem.l (sp)+,a2-a3
    tst.l d0
    beq.w g3c_no
    ; Actual selected physical bitmap must be separate planar, not interleaved.
    movea.l (a1),a0
    btst #2,4(a0)             ; BMB_INTERLEAVED
    bne.w g3c_no
    moveq #0,d0
    move.w 2(a0),d0
    cmp.l 20(a1),d0
    bne.w g3c_no
    move.l a1,-(sp)          ; V39 GetBitMapAttr BMA_FLAGS is authoritative
    moveq #12,d1
    jsr -960(a6)
    movea.l (sp)+,a1
    btst #2,d0               ; BMF_INTERLEAVED
    bne.w g3c_no
    ; Exact chosen owner, generation + selection, not just same dimensions.
    tst.l C1_OWNER(a2)
    bne.s g3c_owner_again
    move.l a4,C1_OWNER(a2)
    move.l a1,C1_DESC(a2)
    move.l d5,C1_DEPTH(a2)
    move.l 100(a4),C1_GEN(a2)
    move.l a6,C1_GFX(a2)
    lea 108(a4),a0
    lea C1_SNAP(a2),a1
    moveq #17,d7
g3c_save_desc:
    move.l (a0)+,(a1)+
    dbf d7,g3c_save_desc
    movea.l 108(a4),a0
    moveq #9,d7
g3c_save_bm1:
    move.l (a0)+,(a1)+
    dbf d7,g3c_save_bm1
    movea.l 144(a4),a0
    moveq #9,d7
g3c_save_bm2:
    move.l (a0)+,(a1)+
    dbf d7,g3c_save_bm2
    bra.s g3c_yes
g3c_owner_again:
    cmpa.l C1_OWNER(a2),a4
    bne.s g3c_no
    cmpa.l C1_DESC(a2),a1
    bne.s g3c_no
    cmp.l C1_DEPTH(a2),d5
    bne.s g3c_no
    move.l 100(a4),d0
    cmp.l C1_GEN(a2),d0
    bne.s g3c_no
    cmpa.l C1_GFX(a2),a6
    bne.s g3c_no
    lea 108(a4),a0
    lea C1_SNAP(a2),a1
    moveq #17,d7
g3c_compare_desc:
    cmpm.l (a0)+,(a1)+
    bne.s g3c_no
    dbf d7,g3c_compare_desc
    movea.l 108(a4),a0
    moveq #9,d7
g3c_compare_bm1:
    cmpm.l (a0)+,(a1)+
    bne.s g3c_no
    dbf d7,g3c_compare_bm1
    movea.l 144(a4),a0
    moveq #9,d7
g3c_compare_bm2:
    cmpm.l (a0)+,(a1)+
    bne.s g3c_no
    dbf d7,g3c_compare_bm2
g3c_yes:
    moveq #1,d0
    rts
g3c_no:
    moveq #0,d0
    rts

g3c_getbank:
    move.l C1_BANK(a2),d0
    movem.l a2-a3,-(sp)
    dc.w $fe11,$f700,$031d     ; Bnk.GetAdr
    movem.l (sp)+,a2-a3
    rts

; D0 address -> D0 status, preserves callee-save registers.
g3c_chip:
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -534(a6)
    andi.l #2,d0
    rts

; Validate AMOS node before reading user payload. New bank has no payload
; header yet; validate actual allocation and bank name/flags regardless.
g3c_bank_header:
    move.l C1_BASE(a2),d6
    cmpi.l #24,d6
    blo.w g3c_no
    btst #0,d6
    bne.w g3c_no
    move.l d6,d0
    subi.l #24,d0
    bsr.s g3c_chip
    tst.l d0
    beq.w g3c_no
    move.l d6,d0
    bsr.s g3c_chip
    tst.l d0
    beq.w g3c_no
    movea.l d6,a0
    move.l -20(a0),d7
    cmpi.l #56,d7
    blo.w g3c_no
    subi.l #16,d7
    cmpi.l #1048576,d7
    bhi.w g3c_no
    move.l d7,C1_LENGTH(a2)
    move.l d6,d0
    add.l d7,d0
    bcs.w g3c_no
    move.l d0,C1_END(a2)
    subq.l #1,d0
    bsr.s g3c_chip
    tst.l d0
    beq.w g3c_no
    movea.l d6,a0
    move.l -16(a0),d0
    cmp.l C1_BANK(a2),d0
    bne.w g3c_no
    move.w -12(a0),d0
    beq.s g3c_flags
    andi.w #$fffd,d0
    cmpi.w #1,d0
    bne.w g3c_no
g3c_flags:
    cmpi.l #$41474143,-8(a0)
    bne.w g3c_no
    cmpi.l #$424c4b20,-4(a0)
    bne.w g3c_no
    tst.l C1_NEW(a2)
    bne.w g3c_yes
    cmpi.l #$41474143,(a0)
    bne.w g3c_no
    cmpi.l #$424c4b31,4(a0)
    bne.w g3c_no
    cmpi.l #$00280001,8(a0)
    bne.w g3c_no
    move.w 12(a0),d0
    cmp.w C1_DEPTH+2(a2),d0
    bne.w g3c_no
    tst.w 14(a0)
    bne.w g3c_no
    bra.w g3c_yes

; A0 descriptor, reject overlap of full native bank interval and any plane.
g3c_noalias:
    move.l C1_BASE(a2),d4
    subi.l #24,d4
    move.l C1_END(a2),d5
    move.l 24(a0),d6
    move.l 12(a0),d7
    subq.l #1,d7
    movea.l (a0),a1
    lea 8(a1),a1
g3c_alias_loop:
    move.l (a1)+,d0
    cmp.l d5,d0
    bhs.s g3c_alias_next
    add.l d6,d0
    cmp.l d0,d4
    blo.w g3c_no
g3c_alias_next:
    dbf d7,g3c_alias_loop
    bra.w g3c_yes

g3c_zero_bitmap:
    movea.l a1,a0
    moveq #9,d0
g3c_zero_loop:
    clr.l (a0)+
    dbf d0,g3c_zero_loop
    rts
g3c_name:
    dc.b "AGACBLK "
    even
g3c_copy_core:
    incbin "m21_g3c1_copy.bin"
