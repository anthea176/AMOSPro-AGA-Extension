; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 I1e.1: private, UNPUBLISHED pair-0/1 simple 16px stream/UCL builder.
; Sources: positive P1b aa85257e4cc2c7f4a68c1e57b86eebb7e33ea302
; and P3a.1 2047c4e4f28c3c955392aee4f4d7661f62f25d5d.
; Graphics Autodocs c67b2348eb66ed9f6994b1c87abd367febd54e4f,
; V40 copper.h 5cc9e66d7897b21a9017e25117d416b977d8d2f6.
; D0=1 caller proof: detached, owned and pinned extents, task serialization,
; actual CHIP for both outputs, public clear UCL, calibrated OS coordinates,
; width 16 / FMODE and compatible screen verified outside this helper.
; No live OS descriptor used as a destination. A0 points to 28-byte request:
; top.l (calibrated raster origin 0..64), src0.l, src1.l, dst0.l, dst1.l,
; ucl.l, gfx.l. Inputs: 68 bytes each (POS/CTL + 16 interleaved rows).
; Outputs: 4096 bytes each (72 useful incl. terminator, zero guard).
; Caller owns allocations. Source/destination/request/UCL spans disjoint;
; caller proves disjointness from stack, code, library and other live state.
; Default: independent simple positions. I2a separately assembles this
; exact shared body with S3A3_PAIR16_ATTACH defined: even header must be
; nonattached, odd header must equal even header OR $80, including X/Y.
; All span, Copper, copy and error paths remain common. The default binary
; is required to stay byte-identical to I1e.1 by CI.
; Initial conservative low-eight-bit vertical
; test window: VSTART >= top+96, <=239, height 16; not a public restriction.
; D0=1 prepared detached UCL+streams; 0 clean refusal, -211 incomplete
; detached UCL: caller retains header and any allocated CopList for cleanup.
; No attach, merge, DMA, palette, allocation of streams, or OS reservation.
; CINIT may allocate CopList; no stream writes before complete list witness.
; Preserve D1-D7/A0-A6 and A7. No AMOS/AP20 export.

    bra.w AGSP_S3A3_PREPARE_PAIR16

AGSP_S3A3_PREPARE_PAIR16:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #48,sp
    cmpi.l #1,d0
    bne.w s3e_no
    movea.l a0,a5
    move.l a5,d0
    moveq #28,d1
    bsr.w s3e_span
    tst.l d1
    beq.w s3e_no
    movea.l sp,a3
    move.l d0,(a3)+
    move.l d1,(a3)+
    lea 4(a5),a1
    lea s3e_lengths(pc),a2
    moveq #4,d7
s3e_spans:
    move.l (a1)+,d0
    move.l (a2)+,d1
    bsr.w s3e_span
    tst.l d1
    beq.w s3e_no
    move.l d0,(a3)+
    move.l d1,(a3)+
    dbra d7,s3e_spans
    ; Check all 15 pairs of half-open intervals.
    movea.l sp,a1
    moveq #5,d7
s3e_outer:
    move.l (a1),d2
    move.l 4(a1),d3
    lea 8(a1),a2
    move.w d7,d6
s3e_inner:
    cmp.l 4(a2),d2
    bcc.s s3e_next
    cmp.l (a2),d3
    bhi.w s3e_no
s3e_next:
    addq.l #8,a2
    subq.w #1,d6
    bne.s s3e_inner
    addq.l #8,a1
    subq.w #1,d7
    bne.s s3e_outer
    ifd S3A3_PAIR_WIDE
    move.l 12(a5),d0
    or.l 16(a5),d0
    andi.l #S3W_ALIGN_MASK,d0
    bne.w s3e_no
    endc
    move.l (a5),d5
    cmpi.l #64,d5
    bhi.w s3e_no
    addi.w #96,d5
    lea 4(a5),a1
    ifd S3A3_PAIR16_ATTACH
    moveq #0,d6                  ; qualify even; exact odd check below
    else
    moveq #1,d6                  ; two independent simple headers
    endc
s3e_header:
    movea.l (a1)+,a0
    move.w 2(a0),d1
    andi.w #$e6,d1
    bne.w s3e_no
    btst #7,1(a0)
    bne.w s3e_no
    moveq #0,d0
    move.w (a0),d0
    lsr.w #8,d0
    cmp.w d5,d0
    bcs.w s3e_no
    cmpi.w #239,d0
    bhi.w s3e_no
    addi.w #16,d0
    move.w 2(a0),d1
    lsr.w #8,d1
    cmp.w d0,d1
    bne.w s3e_no
    dbra d6,s3e_header
    ifd S3A3_PAIR16_ATTACH
    ; Exact equality except ATTACH: no mismatched position, height,
    ; scan or vertical-extension bits and no ATTACH on the even half.
    move.l (a0),d0
    ori.l #$80,d0
    movea.l 8(a5),a0
    cmp.l (a0),d0
    bne.w s3e_no
    endc
    movea.l 20(a5),a4
    tst.l (a4)
    bne.w s3e_no
    tst.l 4(a4)
    bne.w s3e_no
    tst.l 8(a4)
    bne.w s3e_no
    move.l 24(a5),d0
    moveq #34,d1
    bsr.w s3e_span
    tst.l d1
    beq.w s3e_no
    cmpi.l #594,d0
    bcs.w s3e_no
    movea.l d0,a6
    cmpi.w #594,16(a6)
    bcs.w s3e_no
    cmpi.w #34,18(a6)
    bcs.w s3e_no
    cmpi.w #39,20(a6)
    bcs.w s3e_no
    ; VSTART=VSTOP on the line after the relative WAIT.
    move.l (a5),d7
    addi.w #33,d7
    lsl.w #8,d7
    movea.l a4,a0
    moveq #12,d0
    jsr -594(a6)
    tst.l d0
    bne.s s3e_init_ok
    tst.l (a4)
    bne.w s3e_pending
    tst.l 4(a4)
    bne.w s3e_pending
    tst.l 8(a4)
    bne.w s3e_pending
    bra.w s3e_no
s3e_init_ok:
    movea.l d0,a3
    cmp.l 4(a4),d0
    bne.w s3e_pending
    cmp.l 8(a4),d0
    bne.w s3e_pending
    ; CINIT returned the first CopList, not the UCopList.
    moveq #32,d1
    bsr.w s3e_span
    tst.l d1
    beq.w s3e_pending
    tst.l (a3)
    bne.w s3e_pending
    tst.w 28(a3)
    bne.w s3e_pending
    cmpi.w #12,30(a3)
    bcs.w s3e_pending
    moveq #32,d0
    moveq #$40,d1
    bsr.w s3e_wait
    move.l #$dff120,d0
    move.l 12(a5),d1
    swap d1
    andi.l #$ffff,d1
    bsr.w s3e_move
    move.l #$dff122,d0
    move.l 12(a5),d1
    andi.l #$ffff,d1
    bsr.w s3e_move
    move.l #$dff124,d0
    move.l 16(a5),d1
    swap d1
    andi.l #$ffff,d1
    bsr.w s3e_move
    move.l #$dff126,d0
    move.l 16(a5),d1
    andi.l #$ffff,d1
    bsr.w s3e_move
    move.l #$dff140,d0
    move.l d7,d1
    bsr.w s3e_move
    move.l #$dff142,d0
    move.l d7,d1
    bsr.w s3e_move
    move.l #$dff148,d0
    move.l d7,d1
    bsr.w s3e_move
    move.l #$dff14a,d0
    move.l d7,d1
    bsr.w s3e_move
    move.l #10000,d0
    move.l #255,d1
    bsr.w s3e_wait
    ; V39/V40 CMove/CWait do not have a reliable return value.
    ; Check the complete single-block intermediate list, not D0.
    tst.l (a4)
    bne.w s3e_pending
    cmpa.l 4(a4),a3
    bne.w s3e_pending
    cmpa.l 8(a4),a3
    bne.w s3e_pending
    tst.l (a3)
    bne.w s3e_pending
    cmpi.w #10,28(a3)
    bne.w s3e_pending
    cmpi.w #12,30(a3)
    bcs.w s3e_pending
    ; Check actual intermediate CopIns values before copying streams.
    move.l 12(a3),d0
    moveq #60,d1
    bsr.w s3e_span
    tst.l d1
    beq.w s3e_pending
    movea.l d0,a0
    cmpi.w #1,(a0)+
    bne.w s3e_pending
    cmpi.l #$00200040,(a0)+
    bne.w s3e_pending
    move.l 12(a5),d2
    move.l 16(a5),d3
    move.w #$120,d4
    swap d2
    swap d3
    move.w d2,d5
    bsr.w s3e_check_move
    swap d2
    move.w d2,d5
    bsr.w s3e_check_move
    move.w d3,d5
    bsr.w s3e_check_move
    swap d3
    move.w d3,d5
    bsr.w s3e_check_move
    move.w d7,d5
    move.w #$140,d4
    bsr.w s3e_check_move
    bsr.w s3e_check_move
    move.w #$148,d4
    bsr.w s3e_check_move
    bsr.w s3e_check_move
    cmpi.w #1,(a0)+
    bne.w s3e_pending
    cmpi.l #$271000ff,(a0)
    bne.w s3e_pending
    movea.l 4(a5),a0
    movea.l 12(a5),a1
    bsr.w s3e_copy
    movea.l 8(a5),a0
    movea.l 16(a5),a1
    bsr.w s3e_copy
    moveq #1,d0
    bra.s s3e_exit
s3e_pending:
    move.l #-211,d0
    bra.s s3e_exit
s3e_no:
    moveq #0,d0
s3e_exit:
    adda.w #48,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 base, D1 length -> D1 exclusive end, or zero. D0 unchanged.
s3e_span:
    tst.l d0
    beq.s s3e_bad_span
    btst #0,d0
    bne.s s3e_bad_span
    add.l d0,d1
    bcs.s s3e_bad_span
    rts
s3e_bad_span:
    moveq #0,d1
    rts

s3e_move:
    movea.l a4,a1
    jsr -372(a6)
    bra.s s3e_bump
s3e_wait:
    movea.l a4,a1
    jsr -378(a6)
s3e_bump:
    movea.l a4,a1
    jsr -366(a6)
    rts

; Compare one intermediate MOVE; destination low nine bits are hardware
; register offset. Drop only the known helper return on mismatch.
s3e_check_move:
    tst.w (a0)+
    bne.s s3e_bad_move
    move.w (a0)+,d0
    andi.w #$01ff,d0
    cmp.w d4,d0
    bne.s s3e_bad_move
    cmp.w (a0)+,d5
    bne.s s3e_bad_move
    addq.w #2,d4
    rts
s3e_bad_move:
    addq.l #4,sp
    bra.w s3e_pending

s3e_copy:
    ifd S3A3_PAIR_WIDE
    ; Packed source POS/CTL followed by interleaved plane rows.
    ; Match P3b/P3c DMA layout, CTL at +4 or +8, zero guard.
    move.l (a0)+,d1
    move.l d1,(a1)+
    ifd S3A3_PAIR_WIDE64
    clr.l (a1)+
    endc
    move.w d1,(a1)+
    clr.w (a1)+
    ifd S3A3_PAIR_WIDE64
    clr.l (a1)+
    endc
    move.w #(S3W_BODY/4)-1,d0
s3e_copy_wide:
    move.l (a0)+,(a1)+
    dbra d0,s3e_copy_wide
    move.w #((S3W_ALLOC-S3W_TAIL)/4)-1,d0
s3e_zero_wide:
    clr.l (a1)+
    dbra d0,s3e_zero_wide
    rts
    else
    moveq #16,d0
s3e_copy_body:
    move.l (a0)+,(a1)+
    dbra d0,s3e_copy_body
    move.w #1006,d0
s3e_zero_tail:
    clr.l (a1)+
    dbra d0,s3e_zero_tail
    rts
    endc

s3e_lengths:
    ifd S3A3_PAIR_WIDE
    dc.l S3W_BODY+4,S3W_BODY+4,S3W_ALLOC,S3W_ALLOC,12
    else
    dc.l 68,68,4096,4096,12
    endc
