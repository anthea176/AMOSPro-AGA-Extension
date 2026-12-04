; AGA_NATIVE_MIN_CPU: MC68020
; I2e.3: detached complete sprite DMA stream packing, NOT publication.
; Sources: exact P2/P3 wide layout and I2c/d s3e_copy.
; A0 request44, D0=1 caller proof: owned, pinned, detached extents,
; no overlap with stack, code or any live/DMA state. Caller calibrates
; the raw low-res POS/CTL; no absolute raster eligibility is implied.
; +0 W (16/32/64), +4 H (1..256), +8 planes (2/4),
; +12 visible (0/1), +16 even POSCTL (zero for hidden),
; +20 src0, +24 src1, +28 dst0, +32 dst1,
; +36 exact body bytes (W/4*H), +40 exact allocation (4096/8192).
; Each body is preinterleaved by I2e.1. For 2 planes src1/dst1 must
; be zero. For 4 planes the odd header is derived (ATTACH bit only).
; POS/CTL low-res 9-bit vertical range: VSTOP-VSTART=H.
; High vertical bits 9 and fine horizontal bits are deliberately not
; accepted by this detached PAL helper; not a public API restriction.
; 32/64 header duplicate CTL at +4/+8; all other pad and tail zero.
; Hidden streams are wholly zero; source is not read. All spans checked
; and disjoint before writes. Return D0=1 packed or 0 no write.
; Preserve D1-D7/A0-A6/A7. No OS, Copper, IRQ, DMA, AP20 or timing proof.

    bra.w i2k_pack
i2k_pack:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #40,sp
    cmpi.l #1,d0
    bne.w i2k_no
    movea.l a0,a5
    movea.l sp,a3
    move.l a5,d0
    moveq #44,d1
    bsr.w i2k_span
    tst.l d1
    beq.w i2k_no
    move.l (a5),d4
    move.l #4096,d7
    cmpi.l #16,d4
    beq.s i2k_width
    cmpi.l #32,d4
    beq.s i2k_width
    cmpi.l #64,d4
    bne.w i2k_no
    move.l #8192,d7
i2k_width:
    cmp.l 40(a5),d7
    bne.w i2k_no
    move.l 4(a5),d5
    beq.w i2k_no
    cmpi.l #256,d5
    bhi.w i2k_no
    move.l 8(a5),d6
    cmpi.l #2,d6
    beq.s i2k_depth
    cmpi.l #4,d6
    bne.w i2k_no
i2k_depth:
    move.l d4,d0
    lsr.l #2,d0
    mulu.w d5,d0
    cmp.l 36(a5),d0
    bne.w i2k_no
    ; Alignment follows the existing I2c/d wide layout.
    move.l d4,d0
    lsr.l #3,d0
    subq.l #1,d0
    move.l 28(a5),d1
    or.l 32(a5),d1
    and.l d0,d1
    bne.w i2k_no
    cmpi.l #1,12(a5)
    bhi.w i2k_no
    beq.s i2k_visible
    tst.l 16(a5)
    bne.w i2k_no
    bra.s i2k_buffers
i2k_visible:
    move.l 16(a5),d0
    move.l d0,d1
    andi.w #$f8,d1
    bne.w i2k_no
    ; Decode only the documented low-res 9-bit vertical fields.
    move.l d0,d2
    swap d2
    lsr.w #8,d2
    andi.l #$ff,d2
    btst #2,d0
    beq.s i2k_vstart
    ori.l #$100,d2
i2k_vstart:
    move.l d0,d3
    lsr.w #8,d3
    andi.l #$ff,d3
    btst #1,d0
    beq.s i2k_vstop
    ori.l #$100,d3
i2k_vstop:
    sub.l d2,d3
    cmp.l d5,d3
    bne.w i2k_no
i2k_buffers:
    move.l 20(a5),d0
    move.l 36(a5),d1
    bsr.w i2k_span
    tst.l d1
    beq.w i2k_no
    move.l 28(a5),d0
    move.l 40(a5),d1
    bsr.w i2k_span
    tst.l d1
    beq.w i2k_no
    cmpi.l #4,d6
    beq.s i2k_attach
    move.l 24(a5),d0
    or.l 32(a5),d0
    bne.w i2k_no
    moveq #2,d7
    bra.s i2k_check
i2k_attach:
    move.l 24(a5),d0
    move.l 36(a5),d1
    bsr.w i2k_span
    tst.l d1
    beq.w i2k_no
    move.l 32(a5),d0
    move.l 40(a5),d1
    bsr.w i2k_span
    tst.l d1
    beq.w i2k_no
    moveq #4,d7
i2k_check:
    movea.l sp,a2
i2k_outer:
    move.l (a2),d2
    move.l 4(a2),d3
    lea 8(a2),a3
    move.w d7,d6
i2k_inner:
    cmp.l 4(a3),d2
    bcc.s i2k_next
    cmp.l (a3),d3
    bhi.w i2k_no
i2k_next:
    addq.l #8,a3
    subq.w #1,d6
    bne.s i2k_inner
    addq.l #8,a2
    subq.w #1,d7
    bne.s i2k_outer
    ; All checks complete; the following writes are detached.
    movea.l 20(a5),a0
    movea.l 28(a5),a1
    move.l 16(a5),d0
    bsr.s i2k_one
    cmpi.l #4,8(a5)
    bne.s i2k_yes
    movea.l 24(a5),a0
    movea.l 32(a5),a1
    move.l 16(a5),d0
    ori.l #$80,d0
    bsr.s i2k_one
i2k_yes:
    moveq #1,d0
    bra.s i2k_done
i2k_no:
    moveq #0,d0
i2k_done:
    adda.w #40,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 base, D1 length; D1=end or zero, A3 next span.
i2k_span:
    tst.l d0
    beq.s i2k_span_no
    btst #0,d0
    bne.s i2k_span_no
    add.l d0,d1
    bcs.s i2k_span_no
    move.l d0,(a3)+
    move.l d1,(a3)+
    rts
i2k_span_no:
    moveq #0,d1
    rts

; A0 body, A1 destination, D0 header, D4 width. A5 request.
i2k_one:
    move.l 40(a5),d1
    tst.l 12(a5)
    beq.s i2k_zero
    move.l d0,(a1)+
    cmpi.l #16,d4
    beq.s i2k_body
    cmpi.l #64,d4
    bne.s i2k_ctl
    clr.l (a1)+
i2k_ctl:
    move.w d0,(a1)+
    clr.w (a1)+
    cmpi.l #64,d4
    bne.s i2k_body
    clr.l (a1)+
i2k_body:
    move.l d4,d2
    lsr.l #2,d2
    sub.l d2,d1
    move.l 36(a5),d2
    sub.l d2,d1
    lsr.l #2,d2
    subq.w #1,d2
i2k_copy:
    move.l (a0)+,(a1)+
    dbra d2,i2k_copy
i2k_zero:
    lsr.l #2,d1
    subq.w #1,d1
i2k_zero_loop:
    clr.l (a1)+
    dbra d1,i2k_zero_loop
    rts
