; AGA_NATIVE_MIN_CPU: MC68020
; Read-only typed public lookup, entered only after the actual named
; Enter and p2i_live identity/owner checks. A2 existing public stack,
; A3 validated root. No registry mutation, allocation or DMA effect.
; The CORE coordinates are emitted from exact source label witnesses.
; Only transient code addresses in registers; never stored in root.
s3xp_query_live:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a3,a4
    cmpi.l #2,1656(a4)
    bne.w s3xp_query_no
    move.l 1844(a4),d7
    bmi.w s3xp_query_no
    moveq #0,d5
    lea 52(a4),a0
    moveq #2,d6
s3xp_query_mask:
    tst.l 96(a0)
    beq.s s3xp_query_next
    tst.l d7
    bne.s s3xp_query_width
    move.l 12(a0),d7
s3xp_query_width:
    cmp.l 12(a0),d7
    bne.w s3xp_query_no
    moveq #1,d0
    cmpi.l #2,16(a0)
    beq.s s3xp_query_bits
    cmpi.l #4,16(a0)
    bne.w s3xp_query_no
    btst #0,d6
    bne.w s3xp_query_no
    moveq #3,d0
s3xp_query_bits:
    lsl.l d6,d0
    move.l d5,d1
    and.l d0,d1
    bne.w s3xp_query_no
    or.l d0,d5
s3xp_query_next:
    lea 228(a0),a0
    addq.l #1,d6
    cmpi.l #8,d6
    bcs.s s3xp_query_mask
    tst.l d7
    bne.s s3xp_query_bridge
    moveq #16,d7
s3xp_query_bridge:
    ; The State/cell identity has already been checked by p2i_context.
    ; Match a private code-layout stamp before using any offset.
    move.l I_STATE(a2),d0
    addi.l #XP_STAMP_DELTA,d0
    bcs.w s3xp_query_no
    movea.l d0,a0
    moveq #4,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_query_no
    cmpi.l #$53335131,(a0)
    bne.w s3xp_query_no
    move.l I_STATE(a2),d0
    addi.l #XP_CACHE_DELTA,d0
    bcs.w s3xp_query_no
    movea.l d0,a0
    moveq #8,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_query_no
    movea.l a0,a3
    move.l I_STATE(a2),d0
    addi.l #XP_CHECK_DELTA,d0
    bcs.w s3xp_query_no
    movea.l d0,a0
    moveq #8,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_query_no
    movea.l a0,a6
    movea.l a4,a0
    moveq #0,d0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    jsr (a6)
    cmpi.l #1,d0
    bne.s s3xp_query_no
    ; Only the successful typed audit permits these record reads.
    move.l I_ID(a2),d0
    lea 52(a4),a0
    moveq #6,d6
s3xp_query_find:
    cmp.l 96(a0),d0
    beq.s s3xp_query_found
    lea 228(a0),a0
    dbra d6,s3xp_query_find
    lea 1848(a4),a0
    cmp.l 96(a0),d0
    beq.s s3xp_query_found
    suba.l a0,a0
s3xp_query_found:
    move.l a0,I_REC(a2)
    moveq #1,d0
    bra.s s3xp_query_out
s3xp_query_no:
    moveq #0,d0
s3xp_query_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
