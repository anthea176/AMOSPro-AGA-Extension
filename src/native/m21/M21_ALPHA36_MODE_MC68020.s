; AGA_NATIVE_MIN_CPU: MC68020
; Alpha.36 integration: generic, read-only qualification of a P1b context.
; A0 = pinned 96-byte context, A6 = pinned graphics.library V39+.
; D0=1/0, D1=0 success / 1 invalid argument or ABI / 2 unsupported
; legacy bridge / 3 missing or incompatible OS mode / 4 geometry /
; 5 depth or chipset. D2-D7/A0-A6 preserved. Context unchanged.
; Both IDs must be supplied by the caller and verified in the database.
; This does not open a screen, allocate memory or publish a ViewPort.
M21A36_MODE:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    moveq #1,d1
    move.l a4,d0
    cmpi.l #4096,d0
    blo.w m21a36_no
    btst #0,d0
    bne.w m21a36_no
    move.l a6,d0
    cmpi.l #4096,d0
    blo.w m21a36_no
    btst #0,d0
    bne.w m21a36_no
    cmpi.w #39,20(a6)
    blo.w m21a36_no
    cmpi.w #756,16(a6)
    blo.w m21a36_no
    move.l 44(a4),d4
    move.l 56(a4),d5
    cmpi.l #1,d4
    blo.w m21a36_no
    cmpi.l #4,d4
    bhi.w m21a36_no
    cmpi.l #1,d5
    blo.w m21a36_no
    cmpi.l #4,d5
    bhi.w m21a36_no
    ; AGA odd slots PF1, even slots PF2; count the highest occupied slot.
    ; For unequal depths do not assume that the sum equals DMA slots.
    add.l d4,d4
    subq.l #1,d4
    add.l d5,d5
    cmp.l d5,d4
    bhs.s m21a36_slots
    move.l d5,d4
m21a36_slots:
    moveq #5,d1
    cmpi.l #6,d4
    bls.s m21a36_chip_ok
    move.b 236(a6),d0
    andi.b #$0c,d0
    cmpi.b #$0c,d0
    bne.w m21a36_no
m21a36_chip_ok:
    moveq #4,d1
    lea 36(a4),a2
    moveq #1,d3
m21a36_size1:
    move.l (a2)+,d0
    cmpi.l #1,d0
    blo.w m21a36_no
    cmpi.l #32767,d0
    bhi.w m21a36_no
    dbf d3,m21a36_size1
    move.l 48(a4),d0
    cmp.l 36(a4),d0
    blo.w m21a36_no
    cmpi.l #32767,d0
    bhi.w m21a36_no
    move.l 52(a4),d0
    cmp.l 40(a4),d0
    blo.w m21a36_no
    cmpi.l #32767,d0
    bhi.w m21a36_no
    moveq #2,d1
    move.l 32(a4),d6
    move.l 60(a4),d7
    move.l d6,d0
    or.l d7,d0
    swap d0
    tst.w d0
    bne.w m21a36_no
    move.l d6,d0
    andi.l #$0440,d0
    bne.w m21a36_no
    move.l d6,d0
    ori.l #$0440,d0
    cmp.l d7,d0
    bne.w m21a36_no
    ; Qualify STANDARD with PF1 depth, then DPF with physical slot count.
    lea -88(sp),sp
    movea.l sp,a2
    move.l d6,d2
    move.l 44(a4),d5
    moveq #0,d3
    bsr.w m21a36_query
    tst.l d0
    beq.s m21a36_frame_out
    move.l d7,d6
    move.l d4,d5
    moveq #1,d3
    bsr.w m21a36_query
m21a36_frame_out:
    lea 88(sp),sp
    bra.s m21a36_out
m21a36_no:
    moveq #0,d0
m21a36_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; D6 ID, D5 required depth, D3=0 standard / 1 DPF, A2 scratch.
m21a36_query:
    suba.l a0,a0
    movea.l a2,a1
    moveq #64,d0
    move.l #$80000000,d1
    move.l d6,d2
    jsr -756(a6)
    moveq #3,d1
    cmpi.l #22,d0
    blo.w m21a36_qno
    cmpi.l #64,d0
    bhi.w m21a36_qno
    cmpi.l #$80000000,(a2)
    bne.w m21a36_qno
    tst.w 16(a2)
    bne.w m21a36_qno
    move.l 18(a2),d0
    move.l d0,d2
    andi.l #$80001008,d2
    bne.w m21a36_qno
    andi.l #6,d0
    tst.l d3
    beq.s m21a36_std
    cmpi.l #6,d0
    bne.w m21a36_qno
    bra.s m21a36_dims
m21a36_std:
    tst.l d0
    bne.w m21a36_qno
m21a36_dims:
    suba.l a0,a0
    movea.l a2,a1
    moveq #88,d0
    move.l #$80001000,d1
    move.l d6,d2
    jsr -756(a6)
    moveq #3,d1
    cmpi.l #26,d0
    blo.w m21a36_qno
    cmpi.l #88,d0
    bhi.w m21a36_qno
    cmpi.l #$80001000,(a2)
    bne.w m21a36_qno
    moveq #5,d1
    moveq #0,d0
    move.w 16(a2),d0
    cmp.l d5,d0
    blo.w m21a36_qno
    moveq #4,d1
    ; DimensionInfo MinRasterWidth/Height, MaxRasterWidth/Height.
    moveq #0,d0
    move.w 18(a2),d0
    cmp.l 36(a4),d0
    bhi.s m21a36_qno
    move.w 20(a2),d0
    cmp.l 40(a4),d0
    bhi.s m21a36_qno
    move.w 22(a2),d0
    cmp.l 36(a4),d0
    blo.s m21a36_qno
    tst.l d3
    beq.s m21a36_height
    cmp.l 48(a4),d0
    blo.s m21a36_qno
m21a36_height:
    move.w 24(a2),d0
    cmp.l 40(a4),d0
    blo.s m21a36_qno
    tst.l d3
    beq.s m21a36_yes
    cmp.l 52(a4),d0
    blo.s m21a36_qno
m21a36_yes:
    moveq #0,d1
    moveq #1,d0
    rts
m21a36_qno:
    moveq #0,d0
    rts
