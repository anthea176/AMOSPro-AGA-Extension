; AGA_NATIVE_MIN_CPU: MC68020
; S3a.1 P2a: shared v11 registry checks, included by the source overlay.
; The named root must be exclusively borrowed. No DMA/OS mutation here.
; State 15/31 are logical publication phases. In v11 a simple owns only
; bit 0 RELATIVE to its slot, even when its physical channel is odd.
; P2b must not interpret the low bits of these phases as a pair mask.
; 4/5 and 20 can carry the sticky retirement journal; state 4 without
; journal is the inherited pre-Get uncertain-reference path.
s3a_reg_header:
    move.l a2,d0
    subi.l #56,d0
    bcs.w s3a_reg_no
    movea.l d0,a0
    moveq #55,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a_reg_no
    cmpi.l #$41475350,48(a0)
    bne.w s3a_reg_no
    cmpi.l #$000b05cc,52(a0)
    bne.w s3a_reg_no
    move.l #1483,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a_reg_no
    move.l 16(a2),d0
    beq.w s3a_reg_no
    cmp.l 40(a0),d0
    bne.w s3a_reg_no
    cmpi.w #1,14(a0)
    bne.w s3a_reg_no
    moveq #1,d0
    rts

; A3 record, depth and physical slot already checked. D0/D1 volatile.
s3a_reg_state:
    move.l 32(a3),d0
    or.l 68(a3),d0
    bne.w s3a_reg_no
    move.l 24(a3),d0
    beq.s s3a_reg_clean_state
    cmpi.l #4,d0
    beq.s s3a_reg_partial
    cmpi.l #5,d0
    beq.s s3a_reg_partial
    cmpi.l #7,d0
    bne.s s3a_reg_visible
    cmpi.l #4,16(a3)
    bne.w s3a_reg_no
    bra.s s3a_reg_clean_state
s3a_reg_visible:
    cmpi.l #15,d0
    beq.s s3a_reg_clean_state
    cmpi.l #31,d0
    beq.s s3a_reg_clean_state
    cmpi.l #20,d0
    bne.w s3a_reg_no
    tst.l 84(a3)
    beq.w s3a_reg_no
s3a_reg_partial:
    move.l 84(a3),d1
    beq.s s3a_reg_yes
    andi.l #$fffffffc,d1
    cmpi.l #$80000000,d1
    bne.w s3a_reg_no
    move.l 84(a3),d1
    andi.l #3,d1
    cmpi.l #2,d1
    beq.w s3a_reg_no
    cmpi.l #2,16(a3)
    bne.s s3a_reg_mask_ok
    cmpi.l #1,d1
    bhi.w s3a_reg_no
s3a_reg_mask_ok:
    cmpi.l #5,d0
    bne.s s3a_reg_yes
    btst #0,d1
    beq.w s3a_reg_no
    bra.s s3a_reg_yes
s3a_reg_clean_state:
    tst.l 84(a3)
    bne.w s3a_reg_no
s3a_reg_yes:
    moveq #1,d0
    rts
s3a_reg_no:
    moveq #0,d0
    rts

; A2 borrowed root. Scan ALL known used descriptor/Chip/cache spans
; before any record can be retired. Each interval is [start,end).
; 6 records * (6 descriptors * 2 spans + 2 caches) + named root <=85.
; ExtSprite's inherited 12-byte used header and stream extent are
; checked, not an invented allocator extent. TypeOfMem endpoints
; remain necessary but do NOT prove exact allocation provenance.
; The owner must guarantee the actual allocations remain pinned.
s3a_reg_ranges:
    movem.l d2-d7/a0-a6,-(sp)
    lea -680(sp),sp
    movea.l sp,a4
    moveq #0,d6
    move.l a2,d0
    subi.l #56,d0
    move.l #1484,d1
    bsr.w s3a_range_add
    tst.l d0
    beq.w s3a_range_bad
    lea 52(a2),a3
s3a_range_record:
    tst.l W_R_ID(a3)
    beq.w s3a_range_next_record
    lea s2d_reg_ptrs(pc),a5
    moveq #0,d7
s3a_range_pointer:
    moveq #0,d0
    move.b (a5)+,d0
    move.l 0(a3,d0.w),d5
    beq.w s3a_range_next_pointer
    cmpi.w #6,d7
    bcc.w s3a_range_cache
    movea.l d5,a0
    moveq #11,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a_range_bad
    move.l d5,d0
    moveq #12,d1
    bsr.w s3a_range_add
    tst.l d0
    beq.w s3a_range_bad
    moveq #1,d3
    cmpi.w #2,d7
    bcs.s s3a_range_height
    move.l 60(a3),d3
s3a_range_height:
    cmp.w 4(a0),d3
    bne.w s3a_range_bad
    move.l (a0),d5
    move.l 12(a3),d4
    lsr.l #3,d4
    subq.l #1,d4
    and.l d5,d4
    bne.w s3a_range_bad
    addq.l #2,d3
    mulu.w 14(a3),d3
    lsr.l #2,d3
    movea.l d5,a0
    move.l d3,d0
    subq.l #1,d0
    bsr.w s2d_c_span
    btst #1,d0
    beq.w s3a_range_bad
    move.l d5,d0
    move.l d3,d1
    bra.s s3a_range_submit
s3a_range_cache:
    ; s2f_reg_validate has already checked exact cache header/metadata.
    move.l 12(a3),d1
    lsr.l #3,d1
    mulu.w 62(a3),d1
    mulu.w 18(a3),d1
    addi.l #84,d1
    move.l d5,d0
s3a_range_submit:
    bsr.w s3a_range_add
    tst.l d0
    beq.w s3a_range_bad
s3a_range_next_pointer:
    addq.w #1,d7
    cmpi.w #8,d7
    bcs.w s3a_range_pointer
s3a_range_next_record:
    lea W_REC_BYTES(a3),a3
    move.l a3,d0
    sub.l a2,d0
    cmpi.l #1420,d0
    bcs.w s3a_range_record
    moveq #1,d0
    bra.s s3a_range_return
s3a_range_bad:
    moveq #0,d0
s3a_range_return:
    lea 680(sp),sp
    movem.l (sp)+,d2-d7/a0-a6
    rts

; D0 base, D1 positive length, A4 scratch, D6 used interval count.
; Preserve D1-D5/A0-A1; D6 increments only on success.
s3a_range_add:
    movem.l d1-d5/a0-a1,-(sp)
    tst.l d0
    beq.s s3a_range_add_no
    tst.l d1
    beq.s s3a_range_add_no
    cmpi.l #85,d6
    bcc.s s3a_range_add_no
    move.l d0,d2
    move.l d0,d3
    add.l d1,d3
    bcs.s s3a_range_add_no
    movea.l a4,a0
    move.l d6,d4
    beq.s s3a_range_append
    subq.w #1,d4
s3a_range_compare:
    cmp.l (a0),d3
    bls.s s3a_range_disjoint
    cmp.l 4(a0),d2
    bcs.s s3a_range_add_no
s3a_range_disjoint:
    lea 8(a0),a0
    dbra d4,s3a_range_compare
s3a_range_append:
    move.l d2,(a0)
    move.l d3,4(a0)
    addq.l #1,d6
    moveq #1,d0
    bra.s s3a_range_add_return
s3a_range_add_no:
    moveq #0,d0
s3a_range_add_return:
    movem.l (sp)+,d1-d5/a0-a1
    rts
