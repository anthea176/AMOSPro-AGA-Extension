; AGA_NATIVE_MIN_CPU: MC68020
; G2b, appended to the exact G2a island. Source contracts: R30/R31
; AGAPAL init/capture, R36 RGB32 cycle, R28/R29 palette-only ILBM.
; All mutable state belongs to this synchronous call; A4 = frame.
B_OP        equ 0
B_BANK      equ 4
B_SLOT      equ 8
B_FIRST     equ 12
B_CAP       equ 16
B_CM        equ 20
B_VP        equ 24
B_GFX       equ 28
B_START     equ 32
B_LEN       equ 36
B_DESC      equ 40
B_RGB       equ 44
B_TMP       equ 48
B_STR       equ 52
B_NAME      equ 56
B_DOS       equ 60
B_FH        equ 64
B_BUF       equ 68
B_SIZE      equ 72
B_OPENFLAG  equ 76
B_W         equ 80
B_H         equ 84
B_DEPTH     equ 88
B_RESULT    equ 92
B_LOCAL0    equ 96
B_LOCAL1    equ 100
B_DIR       equ 104
B_HEADER    equ 108
B_FRAME     equ 120

; 0 init number, 2 init pointer; 1 capture number, 3 capture pointer.
; 4 cycle, 5 load, 6 save. Same AMOS ABI as G2a.
m21_g2b_init:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #0,d7
    bra.s g2b_entry
m21_g2b_init_ptr:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #2,d7
    bra.s g2b_entry
m21_g2b_capture:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #1,d7
    bra.s g2b_entry
m21_g2b_capture_ptr:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #3,d7
    bra.s g2b_entry
m21_g2b_cycle:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #4,d7
    bra.s g2b_entry
m21_g2b_load:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #5,d7
    bra.s g2b_entry
m21_g2b_save:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #6,d7
g2b_entry:
    lea -B_FRAME(sp),sp
    movea.l sp,a4
    movea.l a4,a0
    moveq #B_FRAME/4-1,d0
g2b_zero:
    clr.l (a0)+
    dbf d0,g2b_zero
    move.l d7,B_OP(a4)
    cmpi.l #4,d7
    beq.w g2b_cycle_args
    bhi.w g2b_iff_args
    move.l d3,B_SLOT(a4)
    move.l (a3)+,B_BANK(a4)
    btst #0,d7
    bne.s g2b_capture_args
    ; Init has no screen dependency, even if DPF owner is uncertain.
    tst.l d3
    beq.w g2b_fail
    cmpi.l #256,d3
    bhi.w g2b_fail
    bra.s g2b_bank
g2b_capture_args:
    cmpi.l #255,d3
    bhi.w g2b_fail
    bsr.w g2b_owner
    tst.l d0
    beq.w g2b_fail
g2b_bank:
    ; Prove pointer API identity by resolving the native header bank number.
    move.l B_BANK(a4),d4
    btst #1,B_OP+3(a4)
    beq.s g2b_lookup
    cmpi.l #24,d4
    bls.w g2b_fail
    btst #0,d4
    bne.w g2b_fail
    move.l d4,B_START(a4)
    movea.l d4,a1
    suba.w #24,a1
    movea.l 4.w,a6
    jsr -534(a6)
    tst.l d0
    beq.w g2b_fail
    movea.l d4,a0
    move.l -16(a0),d4
g2b_lookup:
    cmpi.l #5,d4
    blo.w g2b_fail
    cmpi.l #65535,d4
    bhi.w g2b_fail
    move.l d4,d0
    move.l a3,-(sp)
    dc.w $fe11,$f700,$031d       ; Bnk.GetAdr #797, relocatable
    movea.l (sp)+,a3
    move.l a0,d0
    cmpi.l #24,d0
    bls.w g2b_fail
    btst #0,d0
    bne.w g2b_fail
    tst.l B_START(a4)
    beq.s g2b_live
    cmp.l B_START(a4),d0
    bne.w g2b_fail
g2b_live:
    move.l d0,B_START(a4)
    movea.l d0,a1
    suba.w #24,a1
    movea.l 4.w,a6
    jsr -534(a6)
    tst.l d0
    beq.w g2b_fail
    movea.l B_START(a4),a0
    cmp.l -16(a0),d4
    bne.w g2b_fail
    moveq #0,d0
    move.w -12(a0),d0
    andi.w #$fffd,d0
    cmpi.w #1,d0
    bne.w g2b_fail
    move.l -20(a0),d6
    cmpi.l #32,d6
    blo.w g2b_fail
    subi.l #16,d6
    cmpi.l #16+776*256,d6
    bhi.w g2b_fail
    move.l d6,B_LEN(a4)
    move.l a0,d0
    add.l d6,d0
    bcs.w g2b_fail
    subq.l #1,d0
    movea.l d0,a1
    jsr -534(a6)
    tst.l d0
    beq.w g2b_fail
    movea.l B_START(a4),a0
    btst #0,B_OP+3(a4)
    bne.w g2b_capture_validate

    ; R30: reinitialization of exact permanent DATA allocation allowed.
    move.l B_SLOT(a4),d5
    move.l d5,d0
    mulu.w #776,d0
    addi.l #16,d0
    cmp.l B_LEN(a4),d0
    bne.w g2b_fail
    move.l #$41474150,-8(a0)
    move.l #$414c2020,-4(a0)
    move.l #$41474150,(a0)
    move.l #$414c0001,4(a0)
    move.w d5,8(a0)
    clr.w 10(a0)
    clr.l 12(a0)
    move.l d5,d6
    lsl.l #3,d6
    addi.l #16,d6
    lea 16(a0),a1
    move.l d5,d7
g2b_init_desc:
    move.l d6,(a1)+
    clr.l (a1)+
    addi.l #768,d6
    subq.l #1,d7
    bne.s g2b_init_desc
    mulu.w #192,d5
g2b_init_clear:
    clr.l (a1)+
    subq.l #1,d5
    bne.s g2b_init_clear
    bra.w g2b_ok

g2b_capture_validate:
    cmpi.l #$41474150,-8(a0)
    bne.w g2b_fail
    cmpi.l #$414c2020,-4(a0)
    bne.w g2b_fail
    cmpi.l #$41474150,(a0)
    bne.w g2b_fail
    cmpi.l #$414c0001,4(a0)
    bne.w g2b_fail
    tst.w 10(a0)
    bne.w g2b_fail
    tst.l 12(a0)
    bne.w g2b_fail
    moveq #0,d5
    move.w 8(a0),d5
    beq.w g2b_fail
    cmpi.l #256,d5
    bhi.w g2b_fail
    move.l d5,d0
    mulu.w #776,d0
    addi.l #16,d0
    cmp.l B_LEN(a4),d0
    bne.w g2b_fail
    move.l B_SLOT(a4),d1
    cmp.l d5,d1
    bhs.w g2b_fail
    lea 16(a0,d1.l*8),a1
    lsl.l #3,d5
    addi.l #16,d5
    mulu.w #768,d1
    add.l d1,d5
    cmp.l (a1),d5
    bne.w g2b_fail
    cmpi.w #256,4(a1)
    bhi.w g2b_fail
    tst.w 6(a1)
    bne.w g2b_fail
    move.l a1,B_DESC(a4)
    lea (a0,d5.l),a1
    move.l a1,B_RGB(a4)
    move.l B_CAP(a4),d0
    mulu.w #12,d0
    bsr.w g2b_alloc_tmp
    tst.l d0
    beq.w g2b_fail
    movea.l d0,a1
    movea.l B_CM(a4),a0
    movea.l B_GFX(a4),a6
    move.l B_FIRST(a4),d0
    move.l B_CAP(a4),d1
    jsr -900(a6)
    ; All fallible operations complete, commit exactly selected slot.
    movea.l B_TMP(a4),a0
    movea.l B_RGB(a4),a1
    move.l B_CAP(a4),d5
    mulu.w #3,d5
    move.l d5,d6
g2b_capture_copy:
    move.b (a0),(a1)+
    addq.l #4,a0
    subq.l #1,d5
    bne.s g2b_capture_copy
    move.l #768,d0
    sub.l d6,d0
g2b_capture_clear:
    clr.b (a1)+
    subq.l #1,d0
    bne.s g2b_capture_clear
    movea.l B_DESC(a4),a0
    move.l B_CAP(a4),d0
    move.w d0,4(a0)
    bra.w g2b_ok

; Owner range helper reuses exactly the single-pen M21 state/tag witness.
; A4 restored to frame, D0=1/0. Snapshot geometry for palette-only BMHD.
g2b_owner:
    move.l a4,-(sp)
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.s g2b_owner_no
    movea.l a0,a4
    movea.l M21_GFX(a4),a6
    moveq #0,d0
    bsr.w m21o_palette_index
    tst.l d0
    beq.s g2b_owner_no
    movea.l (sp)+,a1
    move.l d2,B_FIRST(a1)
    move.l a0,B_CM(a1)
    move.l a2,B_VP(a1)
    move.l a6,B_GFX(a1)
    move.l M21_LOG1(a4),d0
    move.l 36(a4),B_W(a1)
    move.l 40(a4),B_H(a1)
    tst.l d2
    beq.s g2b_owner_depth
    move.l M21_LOG2(a4),d0
    move.l 48(a4),B_W(a1)
    move.l 52(a4),B_H(a1)
g2b_owner_depth:
    move.l d0,B_DEPTH(a1)
    moveq #1,d1
    lsl.l d0,d1
    move.l d1,B_CAP(a1)
    movea.l a1,a4
    moveq #1,d0
    rts
g2b_owner_no:
    movea.l (sp)+,a4
    moveq #0,d0
    rts

g2b_cycle_args:
    move.l d3,B_DIR(a4)
    move.l (a3)+,B_LOCAL1(a4)
    move.l (a3)+,B_LOCAL0(a4)
    cmpi.l #1,d3
    beq.s g2b_cycle_owner
    cmpi.l #-1,d3
    bne.w g2b_fail
g2b_cycle_owner:
    bsr.w g2b_owner
    tst.l d0
    beq.w g2b_fail
    move.l B_LOCAL1(a4),d0
    cmp.l B_CAP(a4),d0
    bhs.w g2b_fail
    move.l B_LOCAL0(a4),d1
    cmp.l d0,d1
    bhs.w g2b_fail
    add.l d1,B_FIRST(a4)
    sub.l d1,d0
    addq.l #1,d0
    move.l d0,d7
    mulu.w #12,d0
    addq.l #8,d0
    bsr.w g2b_alloc_tmp
    tst.l d0
    beq.w g2b_fail
    movea.l d0,a2
    move.l d7,d0
    swap d0
    or.l B_FIRST(a4),d0
    move.l d0,(a2)
    lea 4(a2),a1
    movea.l B_CM(a4),a0
    move.l B_FIRST(a4),d0
    move.l d7,d1
    movea.l B_GFX(a4),a6
    jsr -900(a6)
    move.l d7,d0
    mulu.w #12,d0
    lea 4(a2,d0.l),a1
    clr.l (a1)
    subq.l #1,d7
    cmpi.l #1,B_DIR(a4)
    beq.s g2b_cycle_right
    lea 4(a2),a0
    lea 12(a0),a1
    movem.l (a0),d4-d6
g2b_cycle_left_loop:
    move.l (a1)+,(a0)+
    move.l (a1)+,(a0)+
    move.l (a1)+,(a0)+
    subq.l #1,d7
    bne.s g2b_cycle_left_loop
    movem.l d4-d6,(a0)
    bra.s g2b_cycle_apply
g2b_cycle_right:
    lea -12(a1),a0
    movem.l (a0),d4-d6
g2b_cycle_right_loop:
    move.l -(a0),-(a1)
    move.l -(a0),-(a1)
    move.l -(a0),-(a1)
    subq.l #1,d7
    bne.s g2b_cycle_right_loop
    movem.l d4-d6,(a0)
g2b_cycle_apply:
    movea.l B_VP(a4),a0
    movea.l a2,a1
    jsr -882(a6)
    bra.w g2b_ok

; Public IFF palette only. R28 permits palette-only ILBM with no BMHD
; or BODY. R29 writes BMHD+CMAP, no BODY, overwrite semantics.
g2b_iff_args:
    move.l d3,B_STR(a4)
    bsr.w g2b_owner
    tst.l d0
    beq.w g2b_fail
    cmpi.l #6,B_OP(a4)
    bne.s g2b_filename
    move.l B_W(a4),d0
    beq.w g2b_fail
    cmpi.l #32767,d0
    bhi.w g2b_fail
    move.l B_H(a4),d0
    beq.w g2b_fail
    cmpi.l #32767,d0
    bhi.w g2b_fail
g2b_filename:
    movea.l B_STR(a4),a2
    cmpa.w #0,a2
    beq.w g2b_fail
    moveq #0,d4
    move.w (a2)+,d4
    beq.w g2b_fail
    cmpi.l #6,B_OP(a4)
    bne.s g2b_name_alloc
    cmpi.l #255,d4
    bhi.w g2b_fail
g2b_name_alloc:
    move.l d4,d0
    addq.l #1,d0
    moveq #1,d1
    movea.l 4.w,a6
    jsr -684(a6)
    tst.l d0
    beq.w g2b_fail
    move.l d0,B_NAME(a4)
    movea.l d0,a1
g2b_name_copy:
    move.b (a2)+,d0
    beq.w g2b_fail                  ; embedded NUL must not alias another path
    move.b d0,(a1)+
    subq.l #1,d4
    bne.s g2b_name_copy
    clr.b (a1)
    lea g2b_dosname(pc),a1
    moveq #0,d0
    jsr -552(a6)
    tst.l d0
    beq.w g2b_fail
    move.l d0,B_DOS(a4)
    cmpi.l #6,B_OP(a4)
    beq.w g2b_save_data
    movea.l d0,a6
    move.l B_NAME(a4),d1
    move.l #1005,d2
    jsr -30(a6)
    tst.l d0
    beq.w g2b_fail
    move.l d0,B_FH(a4)
    move.l d0,d1
    lea B_HEADER(a4),a0
    move.l a0,d2
    moveq #12,d3
    jsr -42(a6)
    cmpi.l #12,d0
    bne.w g2b_fail
    cmpi.l #$464f524d,B_HEADER(a4)
    bne.w g2b_fail
    cmpi.l #$494c424d,B_HEADER+8(a4)
    bne.w g2b_fail
    move.l B_HEADER+4(a4),d4
    cmpi.l #4,d4
    blo.w g2b_fail
    cmpi.l #$7ffffff7,d4
    bhi.w g2b_fail
    addq.l #8,d4
    move.l d4,B_SIZE(a4)
    move.l d4,d0
    moveq #1,d1
    movea.l 4.w,a6
    jsr -684(a6)
    tst.l d0
    beq.w g2b_fail
    move.l d0,B_BUF(a4)
    movea.l d0,a2
    move.l B_HEADER(a4),(a2)
    move.l B_HEADER+4(a4),4(a2)
    move.l B_HEADER+8(a4),8(a2)
    lea 12(a2),a0
    move.l a0,d2
    move.l B_FH(a4),d1
    subi.l #12,d4
    move.l d4,d3
    movea.l B_DOS(a4),a6
    jsr -42(a6)
    cmp.l d4,d0
    bne.w g2b_fail
    ; Close before any palette changes; short read/close fail atomically.
    bsr.w g2b_close
    tst.l d0
    beq.w g2b_fail
    lea 12(a2),a0
    move.l d4,d7
g2b_scan:
    tst.l d7
    beq.w g2b_scan_done
    cmpi.l #8,d7
    blo.w g2b_fail
    move.l (a0)+,d3
    move.l (a0)+,d2
    subq.l #8,d7
    cmp.l d7,d2
    bhi.w g2b_fail
    move.l d2,d1
    andi.l #1,d1
    add.l d2,d1
    cmp.l d7,d1
    bhi.w g2b_fail
    sub.l d1,d7
    cmpi.l #$434d4150,d3
    bne.s g2b_scan_next
    tst.l B_RGB(a4)
    bne.w g2b_fail
    tst.l d2
    beq.w g2b_fail
    cmpi.l #48,d2
    bhi.w g2b_fail
    move.l d2,d0
    divu.w #3,d0
    move.l d0,d5
    swap d5
    tst.w d5
    bne.w g2b_fail
    andi.l #$ffff,d0
    cmp.l B_CAP(a4),d0
    bhi.w g2b_fail
    move.l d0,B_SLOT(a4)         ; validated source count
    move.l a0,B_RGB(a4)
g2b_scan_next:
    adda.l d1,a0
    bra.w g2b_scan
g2b_scan_done:
    tst.l B_RGB(a4)
    beq.w g2b_fail
    move.l B_SLOT(a4),d0
    mulu.w #12,d0
    addq.l #8,d0
    bsr.w g2b_alloc_tmp
    tst.l d0
    beq.w g2b_fail
    movea.l d0,a1
    move.l B_SLOT(a4),d7
    move.l d7,d0
    swap d0
    or.l B_FIRST(a4),d0
    move.l d0,(a1)+
    movea.l B_RGB(a4),a0
    mulu.w #3,d7
g2b_load_rgb:
    moveq #0,d0
    move.b (a0)+,d0
    mulu.l #$01010101,d0
    move.l d0,(a1)+
    subq.l #1,d7
    bne.s g2b_load_rgb
    clr.l (a1)
    movea.l B_VP(a4),a0
    movea.l B_TMP(a4),a1
    movea.l B_GFX(a4),a6
    jsr -882(a6)
    jsr -270(a6)                 ; R28 Load waits once; Apply/Cycle do not
    bra.w g2b_ok

g2b_save_data:
    ; File length = 48+3*N+pad. All logical counts here are even.
    move.l B_CAP(a4),d7
    move.l d7,d0
    mulu.w #3,d0
    move.l d0,d5
    andi.l #1,d5
    add.l d5,d0
    addi.l #48,d0
    move.l d0,B_SIZE(a4)
    move.l #$10001,d1
    movea.l 4.w,a6
    jsr -684(a6)
    tst.l d0
    beq.w g2b_fail
    move.l d0,B_BUF(a4)
    movea.l d0,a2
    move.l #$464f524d,(a2)
    move.l B_SIZE(a4),d0
    subq.l #8,d0
    move.l d0,4(a2)
    move.l #$494c424d,8(a2)
    move.l #$424d4844,12(a2)
    move.l #20,16(a2)
    move.l B_W(a4),d0
    move.w d0,20(a2)
    move.w d0,36(a2)
    move.l B_H(a4),d0
    move.w d0,22(a2)
    move.w d0,38(a2)
    move.l B_DEPTH(a4),d0
    move.b d0,28(a2)
    move.w #$0101,34(a2)
    move.l #$434d4150,40(a2)
    move.l d7,d0
    mulu.w #3,d0
    move.l d0,44(a2)
    move.l d7,d0
    mulu.w #12,d0
    bsr.w g2b_alloc_tmp
    tst.l d0
    beq.w g2b_fail
    movea.l d0,a1
    movea.l B_CM(a4),a0
    move.l B_FIRST(a4),d0
    move.l d7,d1
    movea.l B_GFX(a4),a6
    jsr -900(a6)
    movea.l B_TMP(a4),a0
    lea 48(a2),a1
    mulu.w #3,d7
g2b_save_rgb:
    move.b (a0),(a1)+
    addq.l #4,a0
    subq.l #1,d7
    bne.s g2b_save_rgb
    ; All allocations and readback complete before overwriting destination.
    movea.l B_DOS(a4),a6
    move.l B_NAME(a4),d1
    move.l #1006,d2
    jsr -30(a6)
    tst.l d0
    beq.w g2b_fail
    move.l d0,B_FH(a4)
    move.l #1,B_OPENFLAG(a4)
    move.l d0,d1
    move.l B_BUF(a4),d2
    move.l B_SIZE(a4),d3
    jsr -48(a6)
    cmp.l B_SIZE(a4),d0
    bne.w g2b_fail
    bsr.w g2b_close
    tst.l d0
    beq.w g2b_fail
    bra.w g2b_ok

g2b_alloc_tmp:
    moveq #1,d1
    movea.l 4.w,a6
    jsr -684(a6)
    move.l d0,B_TMP(a4)
    rts
g2b_close:
    movea.l B_DOS(a4),a6
    move.l B_FH(a4),d1
    clr.l B_FH(a4)               ; Close consumes handle even if it fails
    jsr -36(a6)
    rts
g2b_dosname: dc.b "dos.library",0
    even
g2b_ok:
    move.l #1,B_RESULT(a4)
g2b_fail:
    tst.l B_FH(a4)
    beq.s g2b_no_handle
    bsr.s g2b_close
g2b_no_handle:
    tst.l B_OPENFLAG(a4)
    beq.s g2b_no_delete
    tst.l B_RESULT(a4)
    bne.s g2b_no_delete
    movea.l B_DOS(a4),a6
    move.l B_NAME(a4),d1
    jsr -72(a6)
g2b_no_delete:
    movea.l 4.w,a6
    move.l B_TMP(a4),d0
    beq.s g2b_no_tmp
    movea.l d0,a1
    jsr -690(a6)
g2b_no_tmp:
    move.l B_BUF(a4),d0
    beq.s g2b_no_buf
    movea.l d0,a1
    jsr -690(a6)
g2b_no_buf:
    move.l B_NAME(a4),d0
    beq.s g2b_no_name
    movea.l d0,a1
    jsr -690(a6)
g2b_no_name:
    move.l B_DOS(a4),d0
    beq.s g2b_out
    movea.l d0,a1
    jsr -414(a6)
g2b_out:
    move.l B_RESULT(a4),d3
    lea B_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
