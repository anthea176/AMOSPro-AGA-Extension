; AGA_NATIVE_MIN_CPU: MC68020
; G2a: selected-PF palette apply/fade. No direct hardware or bitmap writes.
; Source contracts: R32 AGAPAL, R33 RGB24 DDA, R82 AGAPIC v2 + G5 geometry,
; M21 owner palette index/ColorMap witness. Original mono routes unchanged.
; Frame is private to the synchronous call. A4 frame after owner check.
G2_OP       equ 0
G2_BANK     equ 4
G2_SLOT     equ 8
G2_VBL      equ 12
G2_FIRST    equ 16
G2_CAP      equ 20
G2_CM       equ 24
G2_VP       equ 28
G2_GFX      equ 32
G2_START    equ 36
G2_TARGET   equ 40        ; 48 bytes (RGB24 snapshot)
G2_FRAME    equ 88

; D7 operation: 0 apply number, 1 fade number, 2 apply pointer,
; 3 fade pointer, 4 black, 5 white. AMOS D3 final arg; A3 prior args.
m21_g2_apply:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #0,d7
    bra.s g2_entry
m21_g2_fade:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #1,d7
    bra.s g2_entry
m21_g2_apply_ptr:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #2,d7
    bra.s g2_entry
m21_g2_fade_ptr:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #3,d7
    bra.s g2_entry
m21_g2_black:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #4,d7
    bra.s g2_entry
m21_g2_white:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #5,d7
g2_entry:
    lea -G2_FRAME(sp),sp
    move.l d7,G2_OP(sp)
    clr.l G2_VBL(sp)
    clr.l G2_START(sp)
    cmpi.l #4,d7
    bhs.s g2_solid_arg
    move.l d3,G2_SLOT(sp)
    btst #0,d7
    beq.s g2_bank_arg
    move.l d3,G2_VBL(sp)
    move.l (a3)+,G2_SLOT(sp)
g2_bank_arg:
    move.l (a3)+,G2_BANK(sp)
    cmpi.l #255,G2_SLOT(sp)
    bhi.w g2_fail
    btst #0,d7
    beq.s g2_owner
    bra.s g2_duration
g2_solid_arg:
    move.l d3,G2_VBL(sp)
g2_duration:
    tst.l G2_VBL(sp)
    beq.w g2_fail
    cmpi.l #255,G2_VBL(sp)
    bhi.w g2_fail
g2_owner:
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.w g2_fail
    movea.l a0,a4
    movea.l M21_GFX(a4),a6
    moveq #0,d0
    bsr.w m21o_palette_index     ; validates owner, tag witness and local pen 0
    tst.l d0
    beq.w g2_fail
    move.l d2,G2_FIRST(sp)
    move.l a0,G2_CM(sp)
    move.l a2,G2_VP(sp)
    move.l a6,G2_GFX(sp)
    move.l M21_LOG1(a4),d0
    tst.l d2
    beq.s g2_depth
    move.l M21_LOG2(a4),d0
g2_depth:
    moveq #1,d7
    lsl.l d0,d7
    move.l d7,G2_CAP(sp)
    movea.l sp,a4
    cmpi.l #4,G2_OP(a4)
    blo.s g2_bank
    ; Entire logical palette, including local pen zero.
    lea G2_TARGET(a4),a1
    moveq #0,d0
    cmpi.l #5,G2_OP(a4)
    bne.s g2_solid_fill
    moveq #-1,d0
g2_solid_fill:
    move.l d7,d1
    mulu.w #3,d1
g2_solid_loop:
    move.b d0,(a1)+
    subq.l #1,d1
    bne.s g2_solid_loop
    bra.w g2_paint

; Resolve bank by number, or prove that legacy Start points at the live
; bank returned by the same Bnk.GetAdr service. Never change bank data.
g2_bank:
    move.l G2_BANK(a4),d4
    btst #1,G2_OP+3(a4)
    beq.s g2_lookup
    cmpi.l #24,d4
    bls.w g2_fail
    btst #0,d4
    bne.w g2_fail
    move.l d4,G2_START(a4)
    movea.l d4,a1
    suba.w #24,a1
    movea.l 4.w,a6
    jsr -534(a6)
    tst.l d0
    beq.w g2_fail
    movea.l d4,a0
    move.l -16(a0),d4
g2_lookup:
    cmpi.l #5,d4
    blo.w g2_fail
    cmpi.l #65535,d4
    bhi.w g2_fail
    move.l d4,d0
    ; Same relocatable AMOS main library Bnk.GetAdr #797 as R82.
    move.l a3,-(sp)
    dc.w $fe11,$f700,$031d
    movea.l (sp)+,a3
    move.l a0,d0
    cmpi.l #24,d0
    bls.w g2_fail
    btst #0,d0
    bne.w g2_fail
    tst.l G2_START(a4)
    beq.s g2_start_ok
    cmp.l G2_START(a4),d0
    bne.w g2_fail
g2_start_ok:
    move.l d0,G2_START(a4)
    movea.l d0,a1
    suba.w #24,a1
    movea.l 4.w,a6
    jsr -534(a6)
    tst.l d0
    beq.w g2_fail
    movea.l G2_START(a4),a0
    cmp.l -16(a0),d4
    bne.w g2_fail
    cmpi.l #$41474150,-8(a0)
    bne.w g2_fail
    move.l -20(a0),d6            ; native length includes 16-byte header
    cmpi.l #32,d6
    blo.w g2_fail
    subi.l #16,d6
    cmpi.l #$01000000,d6
    bhi.w g2_fail
    move.l a0,d0
    add.l d6,d0
    bcs.w g2_fail
    subq.l #1,d0
    movea.l d0,a1
    jsr -534(a6)
    tst.l d0
    beq.w g2_fail
    movea.l G2_START(a4),a0
    cmpi.l #$41474150,(a0)
    bne.w g2_fail
    cmpi.l #$414c2020,-4(a0)
    bne.w g2_image
    moveq #0,d0
    move.w -12(a0),d0
    andi.w #$fffd,d0
    cmpi.w #1,d0
    bne.w g2_fail
    cmpi.l #$414c0001,4(a0)
    bne.w g2_fail
    tst.w 10(a0)
    bne.w g2_fail
    tst.l 12(a0)
    bne.w g2_fail
    moveq #0,d5
    move.w 8(a0),d5
    beq.w g2_fail
    cmpi.l #256,d5
    bhi.w g2_fail
    move.l d5,d0
    mulu.w #776,d0
    addi.l #16,d0
    cmp.l d6,d0
    bne.w g2_fail
    move.l G2_SLOT(a4),d1
    cmp.l d5,d1
    bhs.w g2_fail
    lea 16(a0,d1.l*8),a1
    lsl.l #3,d5
    addi.l #16,d5
    mulu.w #768,d1
    add.l d1,d5
    cmp.l (a1),d5
    bne.w g2_fail
    moveq #0,d7
    move.w 4(a1),d7
    beq.w g2_fail
    cmp.l G2_CAP(a4),d7
    bhi.w g2_fail
    tst.w 6(a1)
    bne.w g2_fail
    lea (a0,d5.l),a2
    bra.w g2_snapshot

; Strict AGAPIC v2: number API only, slot 0, full embedded palette.
; Matches R82 and widened G5 geometry; no row decoding/pixel mutation.
g2_image:
    btst #1,G2_OP+3(a4)
    bne.w g2_fail
    cmpi.l #$49432020,-4(a0)
    bne.w g2_fail
    tst.l G2_SLOT(a4)
    bne.w g2_fail
    cmpi.l #64,d6
    blo.w g2_fail
    moveq #0,d0
    move.w -12(a0),d0
    beq.s g2_img_flags
    andi.w #$fffd,d0
    cmpi.w #1,d0
    bne.w g2_fail
g2_img_flags:
    cmpi.l #$49430002,4(a0)
    bne.w g2_fail
    moveq #0,d0
    move.w 8(a0),d0
    cmpi.w #2,d0
    blo.w g2_fail
    cmpi.w #3,d0
    bhi.w g2_fail
    andi.l #1,d0
    cmpi.w #1,10(a0)
    bne.w g2_fail
    moveq #0,d1
    move.w 12(a0),d1
    beq.w g2_fail
    moveq #0,d2
    move.w 14(a0),d2
    beq.w g2_fail
    mulu.w d2,d1
    cmpi.l #$00400000,d1
    bhi.w g2_fail
    moveq #0,d5
    move.w 16(a0),d5
    beq.w g2_fail
    cmpi.l #4,d5
    bhi.w g2_fail
    add.l d5,d0
    add.l d0,d0
    cmp.w 18(a0),d0
    bne.w g2_fail
    cmp.l 28(a0),d6
    bne.w g2_fail
    move.l 32(a0),d0
    beq.w g2_fail
    cmpi.l #-1,d0
    beq.w g2_fail
    moveq #1,d7
    lsl.l d5,d7
    cmp.l G2_CAP(a4),d7           ; preserve strict source depth match
    bne.w g2_fail
    cmp.w 36(a0),d7
    bne.w g2_fail
    cmpi.w #1,38(a0)
    bne.w g2_fail
    cmpi.l #64,40(a0)
    bne.w g2_fail
    cmpi.l #64,48(a0)
    bne.w g2_fail
    move.l d7,d5
    mulu.w #3,d5
    cmp.l 44(a0),d5
    bne.w g2_fail
    tst.l 52(a0)
    bne.w g2_fail
    tst.l 56(a0)
    bne.w g2_fail
    tst.l 60(a0)
    bne.w g2_fail
    addi.l #64,d5
    move.l d5,d0
    addq.l #3,d0
    andi.l #$fffffffc,d0
    cmp.l 20(a0),d0
    bne.w g2_fail
    cmp.l d6,d0
    bhi.w g2_fail
    lea (a0,d5.l),a1
g2_padding:
    cmp.l d0,d5
    beq.s g2_rows
    tst.b (a1)+
    bne.w g2_fail
    addq.l #1,d5
    bra.s g2_padding
g2_rows:
    moveq #0,d2
    move.w 14(a0),d2
    move.l d2,d1
    addq.l #1,d1
    lsl.l #2,d1
    add.l d0,d1
    cmp.l 24(a0),d1
    bne.w g2_fail
    cmp.l d6,d1
    bhi.w g2_fail
    lea (a0,d0.l),a1
    move.l (a1)+,d5
    cmp.l d1,d5
    bne.w g2_fail
g2_row_loop:
    move.l (a1)+,d0
    cmp.l d5,d0
    bls.w g2_fail
    cmp.l d6,d0
    bhi.w g2_fail
    move.l d0,d5
    subq.l #1,d2
    bne.s g2_row_loop
    cmp.l d6,d5
    bne.w g2_fail
    move.l 32(a0),d5
    lea 64(a0),a2
    movea.l G2_VP(a4),a0
    movea.l G2_GFX(a4),a6
    jsr -792(a6)                 ; GetVPModeID (same R82 authority)
    cmp.l d5,d0
    bne.w g2_fail
g2_snapshot:
    lea G2_TARGET(a4),a1
    move.l d7,d0
    mulu.w #3,d0
g2_snapshot_loop:
    move.b (a2)+,(a1)+
    subq.l #1,d0
    bne.s g2_snapshot_loop

; One scratch allocation, source snapshot + signed 8.8 DDA (R33).
; D7 count, D6 duration, D4 remaining; A2 scratch owner, A4 frame.
g2_paint:
    move.l G2_VBL(a4),d6
    move.l d7,d0
    tst.l d6
    bne.s g2_alloc_fade
    mulu.w #12,d0
    bra.s g2_alloc
g2_alloc_fade:
    mulu.w #42,d0
g2_alloc:
    addq.l #8,d0
    moveq #1,d1
    movea.l 4.w,a6
    jsr -684(a6)
    tst.l d0
    beq.w g2_fail
    movea.l d0,a2
    move.l d7,d0
    swap d0
    or.l G2_FIRST(a4),d0
    move.l d0,(a2)
    movea.l G2_GFX(a4),a6
    cmpi.l #1,d6
    bls.s g2_frames
    move.l d7,d0
    mulu.w #12,d0
    lea 8(a2,d0.l),a1
    movea.l G2_CM(a4),a0
    move.l G2_FIRST(a4),d0
    move.l d7,d1
    jsr -900(a6)
    move.l d7,d0
    mulu.w #12,d0
    lea 8(a2,d0.l),a0
    lea 8(a2,d0.l*2),a1
    lea G2_TARGET(a4),a5         ; temporary, original AMOS A5 saved
    move.l d7,d5
    mulu.w #3,d5
g2_dda_init:
    moveq #0,d0
    move.b (a0),d0
    addq.l #4,a0
    lsl.l #8,d0
    move.l d0,(a1)+
    moveq #0,d1
    move.b (a5)+,d1
    lsl.l #8,d1
    sub.l d0,d1
    divs.w d6,d1
    move.w d1,(a1)+
    subq.l #1,d5
    bne.s g2_dda_init
g2_frames:
    move.l d6,d4
    beq.s g2_exact
g2_frame:
    jsr -270(a6)
    cmpi.l #1,d4
    beq.s g2_exact
    move.l d7,d0
    mulu.w #24,d0
    lea 8(a2,d0.l),a0
    lea 4(a2),a1
    move.l d7,d5
    mulu.w #3,d5
g2_step:
    move.l (a0),d0
    move.w 4(a0),d1
    ext.l d1
    add.l d1,d0
    move.l d0,(a0)
    addq.l #6,a0
    lsr.l #8,d0
    mulu.l #$01010101,d0
    move.l d0,(a1)+
    subq.l #1,d5
    bne.s g2_step
    bra.s g2_load
g2_exact:
    lea G2_TARGET(a4),a0
    lea 4(a2),a1
    move.l d7,d5
    mulu.w #3,d5
g2_exact_loop:
    moveq #0,d0
    move.b (a0)+,d0
    mulu.l #$01010101,d0
    move.l d0,(a1)+
    subq.l #1,d5
    bne.s g2_exact_loop
g2_load:
    clr.l (a1)
    movea.l G2_VP(a4),a0
    movea.l a2,a1
    jsr -882(a6)
    tst.l d4
    beq.s g2_free
    subq.l #1,d4
    bne.w g2_frame
g2_free:
    movea.l a2,a1
    movea.l 4.w,a6
    jsr -690(a6)
    moveq #1,d3
    bra.s g2_out
g2_fail:
    moveq #0,d3
g2_out:
    lea G2_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
