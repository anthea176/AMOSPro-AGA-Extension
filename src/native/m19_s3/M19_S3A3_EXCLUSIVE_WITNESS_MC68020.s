; AGA_NATIVE_MIN_CPU: MC68020
; I1e.4 private context/raster witnesses, source-only. Assemble with the
; exact I1e.2 fusion source below, not with a disassembled Lib.
; Source refs: I1e.2 27661f29a20336b0ec7682c9a88167203ee5d636,
; I1d 7aa5c6da210f84ed3fda1d756f5b5a25693f45f9,
; P4c 4c3eb24505b7f064257cd4d83bec28673b150483,
; legacy DB allocation 319be79452028596c15ffa569dd7a8500e093551,
; legacy Swap 51edc6aaf5ba721ef3c1d3008b0a410d1a656afc.
; V40 intuition.i 090eaaca5fa9716d66ed68addc0ef299af59f9e6,
; view.i a866e7899d8bffef7de7164a33ebec66ffecc75d.
; D0 action: 0 initial witness, 1 strict recheck, 2 after exactly one
; successful legacy Swap and caller's Safe+Disp drain. D1=1 proof.
; A0 I1e.2 receipt 56o; A1 private witness 64o (zero initially);
; A2 exact legacy State 40o; A3 exact legacy cursor cache 8o.
; Caller pins extents, disjoint owned buffers, exclusive unshared screen
; family, task-level serialization, cursor armed and no foreign APIs.
; No I/O consumption, allocation, publication, Swap or interrupt hook.
; D0=1 snapshot matches/accepted, 0 clean refusal or DB replies pending,
; -211 loss of witness (sticky receipt state3, no implicit reactivation).
; This is a point-in-time witness, NOT proof when AMOS is not calling.
; Preserve D1-D7/A0-A6/A7. Forbid only bounded read/receipt checks.
; Witness longs: valid, receipt, State, Window, View, CPR, LOF, copinit,
; RasInfo, DBState, visible BitMap, index(-1 if no DB), VP offsets,
; View offsets, RasInfo offsets, UCL. Post-Swap only CPR/LOF/bitmap/index
; can change, full selected-list scan still required. No new public ABI.

    bra.w AGSP_S3A3_CONTEXT_WITNESS
    bra.w AGSP_S3A3_RASTER_WITNESS

AGSP_S3A3_CONTEXT_WITNESS:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #64,sp
    cmpi.l #1,d1
    bne.w s3w_no
    cmpi.l #2,d0
    bhi.w s3w_no
    move.l d0,d7
    movea.l a0,a5
    movea.l a1,a4
    move.l a3,d6
    movea.l a2,a3
    move.l a5,d0
    moveq #56,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_no
    cmpi.l #3,(a5)
    beq.w s3w_pending
    cmpi.l #4,(a5)
    bne.w s3w_no
    move.l a4,d0
    moveq #64,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_no
    move.l a4,d0
    move.l a5,d1
    cmp.l d1,d0
    bcs.s s3w_before
    sub.l d1,d0
    cmpi.l #56,d0
    bcs.w s3w_no
    bra.s s3w_witness
s3w_before:
    sub.l d0,d1
    cmpi.l #64,d1
    bcs.w s3w_no
s3w_witness:
    tst.l d7
    bne.s s3w_existing
    movea.l a4,a0
    moveq #15,d0
s3w_zero:
    tst.l (a0)+
    bne.w s3w_no
    dbra d0,s3w_zero
    bra.s s3w_check
s3w_existing:
    cmpi.l #1,(a4)
    bne.w s3w_no
    cmpa.l 4(a4),a5
    bne.w s3w_no
    cmpa.l 8(a4),a3
    bne.w s3w_no
s3w_check:
    bsr.w s3f_lock
    movea.l 4(a5),a6
    moveq #3,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3w_lost
    move.l a3,d0
    moveq #40,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    move.l 12(a5),d0
    cmp.l (a3),d0
    bne.w s3w_lost
    move.l 8(a5),d0
    cmp.l 4(a3),d0
    bne.w s3w_lost
    cmpa.l 8(a3),a6
    bne.w s3w_lost
    move.l 36(a3),d0
    moveq #82,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    movea.l 36(a3),a0
    movea.l 12(a5),a1
    cmpa.l 46(a0),a1
    bne.w s3w_lost
    cmpa.l 4(a1),a0
    bne.w s3w_lost
    tst.l (a0)
    bne.w s3w_lost
    tst.l 36(a0)
    bne.w s3w_lost
    tst.w 44(a0)
    bne.w s3w_lost
    move.l 24(a0),d0
    andi.l #$0000e000,d0
    cmpi.l #$00002000,d0
    bne.w s3w_lost
    move.l a0,12(sp)
    move.l d6,d0
    moveq #8,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    movea.l d6,a1
    cmpa.l 4(a1),a0
    bne.w s3w_lost
    move.l (a1),d0
    cmp.l 74(a0),d0
    bne.w s3w_lost
    cmpi.l #$10100000,78(a0)
    bne.w s3w_lost
    moveq #72,d1
    bsr.w s3f_type
    btst #1,d0
    beq.w s3w_lost
    ; A configured cursor is only a software witness, not actual DMA.
    movea.l 16(a5),a0
    moveq #15,d6
s3w_tail:
    move.l (a0),d0
    beq.s s3w_tail_ok
    cmp.l 16(a5),d0
    beq.w s3w_lost
    cmpa.l d0,a0
    beq.w s3w_lost
    moveq #40,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    movea.l (a0),a0
    btst #5,32(a0)
    beq.w s3w_lost
    dbra d6,s3w_tail
    tst.l (a0)
    bne.w s3w_lost
s3w_tail_ok:
    ; Reuse the exact bounded I1e.2 actual merged-list scanner.
    movem.l d1-d7/a0-a4,-(sp)
    bsr.w s3f_scan
    movem.l (sp)+,d1-d7/a0-a4
    tst.l d0
    beq.w s3w_lost
    move.l #1,(sp)
    move.l a5,4(sp)
    move.l a3,8(sp)
    movea.l 34(a6),a0
    move.l a0,16(sp)
    move.l 4(a0),20(sp)
    move.l 50(a6),24(sp)
    move.l 38(a6),28(sp)
    move.l 12(a0),52(sp)
    movea.l 16(a5),a0
    move.l 28(a0),48(sp)
    move.l 20(a0),60(sp)
    move.l 36(a0),d0
    moveq #12,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    movea.l 36(a0),a1
    tst.l (a1)
    bne.w s3w_lost
    move.l a1,32(sp)
    move.l 4(a1),40(sp)
    move.l 8(a1),56(sp)
    move.l 32(a3),d0
    move.l d0,36(sp)
    move.l #-1,44(sp)
    tst.l d0
    beq.w s3w_bitmap
    moveq #48,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    movea.l 32(a3),a1
    move.l 8(a1),d0
    cmpi.l #1,d0
    bhi.w s3w_lost
    move.l d0,44(sp)
    move.l 12(a1),d0
    beq.w s3w_lost
    cmp.l 16(a1),d0
    beq.w s3w_lost
    tst.l 16(a1)
    beq.w s3w_lost
    move.l 20(a1),d0
    cmpi.l #3,d0
    bhi.w s3w_lost
    ; Before any page identity comparison, preserve legitimate Safe/Disp
    ; pending. Do not drain messages or interpret a WaitTOF as Safe.
    tst.l d0
    bne.w s3w_unlock_no
    move.l (a1),d0
    cmp.l 4(a1),d0
    beq.w s3w_lost
    moveq #8,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    move.l 4(a1),d0
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    movea.l (a1),a0
    movea.l 4(a1),a2
    move.l 4(a0),d0
    beq.w s3w_lost
    cmp.l 4(a2),d0
    beq.w s3w_lost
    tst.l 4(a2)
    beq.w s3w_lost
    move.l (a0),d2
    move.l (a2),d3
    cmp.l d2,d3
    beq.w s3w_lost
    tst.l 44(sp)
    beq.s s3w_page0
    exg d2,d3
s3w_page0:
    cmp.l 40(sp),d2
    bne.w s3w_lost
    cmpi.l #2,d7
    bne.s s3w_bitmap
    cmp.l 40(a4),d3
    bne.w s3w_lost
s3w_bitmap:
    move.l 40(sp),d0
    moveq #40,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3w_lost
    movea.l 40(sp),a0
    cmpi.w #40,(a0)
    bcs.w s3w_lost
    cmpi.w #256,2(a0)
    bcs.w s3w_lost
    cmpi.b #8,5(a0)
    bne.w s3w_lost
    tst.l d7
    beq.w s3w_publish
    cmpi.l #2,d7
    bne.s s3w_compare
    tst.l 36(sp)
    beq.w s3w_lost
    move.l 44(a4),d0
    cmpi.l #1,d0
    bhi.w s3w_lost
    eori.l #1,d0
    cmp.l 44(sp),d0
    bne.w s3w_lost
s3w_compare:
    movea.l sp,a0
    movea.l a4,a1
    moveq #0,d6
s3w_compare_next:
    cmpi.l #2,d7
    bne.s s3w_compare_word
    cmpi.w #5,d6
    beq.s s3w_compare_skip
    cmpi.w #6,d6
    beq.s s3w_compare_skip
    cmpi.w #10,d6
    beq.s s3w_compare_skip
    cmpi.w #11,d6
    beq.s s3w_compare_skip
s3w_compare_word:
    cmpm.l (a0)+,(a1)+
    bne.w s3w_lost
    bra.s s3w_compare_step
s3w_compare_skip:
    addq.l #4,a0
    addq.l #4,a1
s3w_compare_step:
    addq.w #1,d6
    cmpi.w #16,d6
    bcs.s s3w_compare_next
    cmpi.l #1,d7
    beq.s s3w_yes_locked
s3w_publish:
    movea.l sp,a0
    movea.l a4,a1
    moveq #15,d6
s3w_copy:
    move.l (a0)+,(a1)+
    dbra d6,s3w_copy
s3w_yes_locked:
    bsr.w s3f_unlock
    moveq #1,d0
    bra.s s3w_out
s3w_lost:
    move.l #3,(a5)
    bsr.w s3f_unlock
s3w_pending:
    move.l #-211,d0
    bra.s s3w_out
s3w_unlock_no:
    bsr.w s3f_unlock
s3w_no:
    moveq #0,d0
s3w_out:
    adda.w #64,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Separate pure raster witness, entry at +4 in this private test module.
; D0 calibrated top 0..64; D1,D2 packed POS/CTL of both proposed simple
; 16x16 sprites; D3 observed beam line; D4=-1 pre, else pre-copy beam.
; P4c-derived conservative sample window: pre <=top+16, post <top+32
; and no wrap. Initial I1e.1 geometry only: VSTART >=top+96, <=239.
; 1 admissible sample, 0 pre refusal, -211 after-write uncertainty.
; NOT a timed copy, real raster measurement or full-height API limit.
AGSP_S3A3_RASTER_WITNESS:
    movem.l d1-d7,-(sp)
    cmpi.l #64,d0
    bhi.s s3w_raster_bad
    move.l d0,d6
    addi.l #96,d6
    move.l d1,d5
    bsr.s s3w_header
    tst.l d5
    beq.s s3w_raster_bad
    move.l d2,d5
    bsr.s s3w_header
    tst.l d5
    beq.s s3w_raster_bad
    move.l d0,d6
    addi.l #16,d6
    cmpi.l #-1,d4
    bne.s s3w_raster_post
    cmp.l d6,d3
    bhi.s s3w_raster_bad
    bra.s s3w_raster_yes
s3w_raster_post:
    cmp.l d6,d4
    bhi.s s3w_raster_bad
    cmp.l d4,d3
    bcs.s s3w_raster_bad
    addi.l #16,d6
    cmp.l d6,d3
    bcc.s s3w_raster_bad
s3w_raster_yes:
    moveq #1,d0
    bra.s s3w_raster_out
s3w_raster_bad:
    cmpi.l #-1,d4
    bne.s s3w_raster_pending
    moveq #0,d0
    bra.s s3w_raster_out
s3w_raster_pending:
    move.l #-211,d0
s3w_raster_out:
    movem.l (sp)+,d1-d7
    rts
s3w_header:
    btst #23,d5
    bne.s s3w_header_bad
    move.w d5,d7
    andi.w #$e6,d7
    bne.s s3w_header_bad
    moveq #0,d7
    move.w d5,d7
    lsr.w #8,d7
    swap d5
    lsr.w #8,d5
    andi.l #$ff,d5
    cmp.l d6,d5
    bcs.s s3w_header_bad
    cmpi.l #239,d5
    bhi.s s3w_header_bad
    addi.l #16,d5
    cmp.l d7,d5
    bne.s s3w_header_bad
    moveq #1,d5
    rts
s3w_header_bad:
    moveq #0,d5
    rts

    include "M19_S3A3_EXCLUSIVE_FUSION_MC68020.s"
