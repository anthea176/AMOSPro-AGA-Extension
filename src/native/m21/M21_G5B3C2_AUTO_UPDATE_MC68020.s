; AGA_NATIVE_MIN_CPU: MC68020
; Owner-local optional PF1 prepublication. Snapshot READY != fresh turn.
G5B3C2_AUTO equ 8324
G5B3C2_FRESH equ 8328

m21_g5b3c2_auto:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    cmpi.l #1,d7
    bhi.w g5b3c2_no
    bsr.l g5b3a_context
    tst.l d0
    beq.w g5b3c2_no
    bsr.l g5b2_page
    tst.l (a0)
    bne.w g5b3c2_no
    move.l d7,G5B3C2_AUTO(a4)
    clr.l G5B3C2_FRESH(a4)
    moveq #1,d3
    bra.w g5b3c2_return

; Same zero-argument ABI as G5B2. Mode zero is a pure historical call.
; D7 operation; D6 marks a prevalidated owner/page. Old routines preserve
; D4-D7/A4. Failure in a valid auto context drops only its freshness.
m21_g5b3c2_draw:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #0,d7
    bra.w g5b3c2_manual
m21_g5b3c2_clear:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #1,d7
    bra.w g5b3c2_manual
m21_g5b3c2_update:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #2,d7
g5b3c2_manual:
    moveq #0,d6
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.w g5b3c2_do_manual
    cmpi.l #1,G5B3C2_AUTO(a0)
    bne.w g5b3c2_do_manual
    bsr.l g5b3a_context
    tst.l d0
    beq.w g5b3c2_do_manual
    moveq #1,d6
g5b3c2_do_manual:
    tst.l d7
    bne.w g5b3c2_manual_not_draw
    bsr.l m21_g5b2_draw
    bra.w g5b3c2_manual_done
g5b3c2_manual_not_draw:
    cmpi.l #1,d7
    bne.w g5b3c2_manual_update
    bsr.l m21_g5b2_clear
    bra.w g5b3c2_manual_done
g5b3c2_manual_update:
    bsr.l m21_g5b2_update
g5b3c2_manual_done:
    tst.l d6
    beq.w g5b3c2_return
    bsr.w g5b3c2_mark
    bra.w g5b3c2_return

; D3 result, A4 owner, valid page index. Don't replace any snapshot state.
g5b3c2_mark:
    bsr.l g5b2_page
    move.l M21DB_STAGEIDX(a4),d1
    move.l G5B3C2_FRESH(a4),d0
    bclr d1,d0
    cmpi.l #1,d3
    bne.w g5b3c2_mark_store
    tst.l (a0)
    beq.w g5b3c2_mark_store
    bset d1,d0
g5b3c2_mark_store:
    move.l d0,G5B3C2_FRESH(a4)
    rts

m21_g5b3c2_swap:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.w g5b3c2_swap_manual
    tst.l G5B3C2_AUTO(a0)
    beq.w g5b3c2_swap_manual
    cmpi.l #1,G5B3C2_AUTO(a0)
    bne.w g5b3c2_no
    bsr.l g5b3a_context
    tst.l d0
    beq.w g5b3c2_no
    move.l M21DB_STAGEIDX(a4),d7
    bsr.l g5b2_page
    tst.l (a0)
    beq.w g5b3c2_clean
    move.l G5B3C2_FRESH(a4),d0
    btst d7,d0
    bne.w g5b3c2_publish
    bra.w g5b3c2_prepare
g5b3c2_clean:
    ; No active slots and no old image: no Update and no allocation.
    lea G5B1_SLOTS(a4),a2
    moveq #63,d0
g5b3c2_scan:
    tst.w (a2)
    bne.w g5b3c2_prepare
    lea G5B1_SLOT_BYTES(a2),a2
    dbf d0,g5b3c2_scan
    bra.w g5b3c2_publish
g5b3c2_prepare:
    bsr.l m21_g5b2_update
    bsr.w g5b3c2_mark
    cmpi.l #1,d3
    bne.w g5b3c2_return
g5b3c2_publish:
    bsr.l m21_g5b2_swap
    ; A late PF2 failure may return zero AFTER confirmed PF1 publication.
    ; Consume the bit if parity advanced, independent of public result.
    cmp.l M21DB_STAGEIDX(a4),d7
    beq.w g5b3c2_return
    move.l G5B3C2_FRESH(a4),d0
    bclr d7,d0
    move.l d0,G5B3C2_FRESH(a4)
    bra.w g5b3c2_return
g5b3c2_swap_manual:
    bsr.l m21_g5b2_swap
    bra.w g5b3c2_return
g5b3c2_no:
    moveq #0,d3
g5b3c2_return:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
