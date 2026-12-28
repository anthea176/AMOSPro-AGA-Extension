; AGA_NATIVE_MIN_CPU: MC68020
; G3A2: selected safe DPF descriptor, authenticated R84 capture emitter.
; All AMOS args consumed on every exit. No owner mutation on capture.
m21_g3a_capture_v1:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #20,d7
    bra.s g3a_capture_entry
m21_g3a_capture_versioned:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #24,d7
g3a_capture_entry:
    move.l d3,-(sp)
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.w g3a_capture_bad
    movea.l a0,a4
    cmpi.l #3,(a4)
    bne.w g3a_capture_bad
    cmpi.l #1,M21A36D_DBSTATE(a4)
    bne.w g3a_capture_bad
    cmpi.l #1,96(a4)
    bne.w g3a_capture_bad
    move.l 100(a4),d0
    beq.w g3a_capture_bad
    lea 108(a4),a2
    lea 144(a4),a1
    cmp.l 28(a2),d0
    bne.w g3a_capture_bad
    cmp.l 28(a1),d0
    bne.w g3a_capture_bad
    move.l M21_LOG1(a4),d5
    cmpi.l #1,M21A36D_SELECT(a4)
    beq.s g3a_capture_selected
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.w g3a_capture_bad
    tst.l 192(a4)
    bne.w g3a_capture_bad
    exg a2,a1
    move.l M21_LOG2(a4),d5
g3a_capture_selected:
    cmpi.l #1,32(a2)
    bne.w g3a_capture_bad
    cmpi.l #1,d5
    blo.w g3a_capture_bad
    cmpi.l #4,d5
    bhi.w g3a_capture_bad
    cmp.l 12(a2),d5
    bhi.w g3a_capture_bad
    move.l a3,-(sp)
    movea.l a1,a3
    bsr.w m21db_disjoint
    movea.l (sp)+,a3
    tst.l d0
    beq.w g3a_capture_bad
    ; G2 palette/tag witness also verifies the real owner/ColorMap.
    move.l a2,-(sp)
    movea.l M21_GFX(a4),a6
    moveq #0,d0
    bsr.w m21o_palette_index
    movea.l (sp)+,a1
    tst.l d0
    beq.w g3a_capture_bad
    movea.l a0,a2
    movea.l a4,a0
    move.l d2,d4
    move.l (sp)+,d3
    cmpi.l #24,d7
    beq.s g3a_capture_v2_call
    ; v1 has transparent index in D3; synthesize R84 six prior args.
    lea 20(a3),a4
    move.l a4,-(sp)            ; caller's consumed A3
    lea -24(sp),sp
    movea.l sp,a3
    move.l d3,(a3)
    movea.l 24(sp),a4
    lea -20(a4),a4
    move.l (a4)+,4(a3)
    move.l (a4)+,8(a3)
    move.l (a4)+,12(a3)
    move.l (a4)+,16(a3)
    move.l (a4)+,20(a3)
    moveq #1,d3
    bsr.w g3a_capture_body
    lea 24(sp),sp
    movea.l (sp)+,a3
    bra.s g3a_capture_done
g3a_capture_v2_call:
    bsr.w g3a_capture_body
    bra.s g3a_capture_done
g3a_capture_bad:
    addq.l #4,sp
    adda.l d7,a3
    moveq #0,d3
g3a_capture_done:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Pointer v1 API (Start, Length, X, Y, Mode): validate managed header,
; exact live AMOS bank identity and size before delegating to bank decoder.
m21_g3a_image_ptr:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    move.l 12(a3),d4
    move.l 8(a3),d5
    cmpi.l #24,d4
    bls.w g3a_ptr_bad
    btst #0,d4
    bne.w g3a_ptr_bad
    cmpi.l #32,d5
    blo.w g3a_ptr_bad
    cmpi.l #$1000000,d5
    bhi.w g3a_ptr_bad
    move.l d4,d0
    add.l d5,d0
    bcs.w g3a_ptr_bad
    subq.l #1,d0
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -534(a6)
    tst.l d0
    beq.w g3a_ptr_bad
    movea.l d4,a1
    suba.w #24,a1
    jsr -534(a6)
    tst.l d0
    beq.w g3a_ptr_bad
    movea.l d4,a0
    move.l -16(a0),d6
    cmpi.l #5,d6
    blo.w g3a_ptr_bad
    cmpi.l #65535,d6
    bhi.w g3a_ptr_bad
    move.l d6,d0
    move.l a3,-(sp)
    dc.w $fe11,$f700,$031d      ; Bnk.GetAdr
    movea.l (sp)+,a3
    cmpa.l d4,a0
    bne.w g3a_ptr_bad
    move.l -20(a0),d0
    subi.l #16,d0
    cmp.l d5,d0
    bne.w g3a_ptr_bad
    cmpi.w #1,6(a0)             ; pointer form deliberately v1 only
    bne.w g3a_ptr_bad
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.w g3a_ptr_bad
    cmpi.l #3,(a0)
    bne.w g3a_ptr_bad
    cmpi.l #1,M21A36D_DBSTATE(a0)
    bne.w g3a_ptr_bad
    movea.l M21_GFX(a0),a6
    jsr -228(a6)                ; WaitBlit before CPU painter
    ; Make a private three-argument frame. No writes to AMOS arg memory.
    move.l a3,-(sp)
    lea 16(a3),a0
    move.l a0,(sp)
    lea -12(sp),sp
    move.l (a3),(sp)
    move.l 4(a3),4(sp)
    move.l d6,8(sp)
    movea.l sp,a3
    move.l d7,d3
    bsr.w m21_image_bank
    lea 12(sp),sp
    movea.l (sp)+,a3
    bra.s g3a_ptr_done
g3a_ptr_bad:
    adda.w #16,a3
    moveq #0,d3
g3a_ptr_done:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

g3a_capture_body:
    incbin "m21_g3a_capture.bin"
