; AGA_NATIVE_MIN_CPU: MC68020
; Owner-local priority and half-open limits. Zero rectangle means disabled.
G5B3A_PRIORITY equ 3056
G5B3A_LIMITS equ 3060
G5B3A_CTX equ 4100

; Public priority D3=mode. Preserve all non-return registers.
m21_g5b3a_priority:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    cmpi.l #3,d7
    bhi.s g5b3a_priority_no
    bsr.w g5b3a_context
    tst.l d0
    beq.s g5b3a_priority_no
    move.l d7,G5B3A_PRIORITY(a4)
    moveq #1,d3
    bra.s g5b3a_priority_out
g5b3a_priority_no:
    moveq #0,d3
g5b3a_priority_out:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; H in D3; W,Y,X,N on A3. Metadata only, even when page READY.
; All 1..64 IDs may be configured before SET, same as legacy.
m21_g5b3a_limit:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -20(sp),sp
    move.l d3,12(sp)
    move.l (a3)+,8(sp)
    move.l (a3)+,4(sp)
    move.l (a3)+,(sp)
    move.l (a3)+,16(sp)
    cmpi.l #64,16(sp)
    bhi.s g5b3a_limit_no
    move.l 8(sp),d0
    ble.s g5b3a_limit_reset
    move.l 12(sp),d1
    ble.s g5b3a_limit_no
    add.l (sp),d0
    bvs.s g5b3a_limit_no
    add.l 4(sp),d1
    bvs.s g5b3a_limit_no
    move.l d0,8(sp)
    move.l d1,12(sp)
    bra.s g5b3a_limit_check
g5b3a_limit_reset:
    move.l (sp),d0
    or.l 4(sp),d0
    or.l 8(sp),d0
    or.l 12(sp),d0
    bne.s g5b3a_limit_no
g5b3a_limit_check:
    bsr.w g5b3a_context
    tst.l d0
    beq.s g5b3a_limit_no
    move.l 16(sp),d0
    lsl.l #4,d0
    lea G5B3A_LIMITS(a4,d0.l),a0
    move.l (sp),(a0)+
    move.l 4(sp),(a0)+
    move.l 8(sp),(a0)+
    move.l 12(sp),(a0)
    moveq #1,d3
    bra.s g5b3a_limit_out
g5b3a_limit_no:
    moveq #0,d3
g5b3a_limit_out:
    lea 20(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Guard live PF1 DB context. Only D0 and A4 used by public caller afterwards.
g5b3a_context:
    movem.l d4-d7,-(sp)
    bsr.l m21_bob_check
    tst.l d0
    beq.s g5b3a_context_out
    cmpi.l #1,M21A36D_SELECT(a4)
    bne.s g5b3a_context_no
    tst.l G5B2_POISON(a4)
    bne.s g5b3a_context_no
    cmpi.l #1,M21DB_STAGEIDX(a4)
    bhi.s g5b3a_context_no
    bra.s g5b3a_context_out
g5b3a_context_no:
    moveq #0,d0
g5b3a_context_out:
    movem.l (sp)+,d4-d7
    rts

; Screen-clipped rectangle D0,D1,D4,D5. Intersect global and ID-specific
; limits; save absolute clipping for painter. A1 entry and A3 frame intact.
g5b3a_clip:
    lea G5B3A_LIMITS(a4),a0
    bsr.s g5b3a_intersect
    move.l G5B2_IDX(a3),d2
    addq.l #1,d2
    lsl.l #4,d2
    lea G5B3A_LIMITS(a4,d2.l),a0
    bsr.s g5b3a_intersect
    move.l d0,44(a1)
    move.l d1,48(a1)
    move.l d4,52(a1)
    move.l d5,56(a1)
    rts
g5b3a_intersect:
    move.l (a0),d2
    cmp.l 8(a0),d2
    beq.s g5b3a_intersect_out
    cmp.l d0,d2
    ble.s g5b3a_clip_top
    move.l d2,d0
g5b3a_clip_top:
    move.l 4(a0),d2
    cmp.l d1,d2
    ble.s g5b3a_clip_right
    move.l d2,d1
g5b3a_clip_right:
    move.l 8(a0),d2
    cmp.l d4,d2
    bge.s g5b3a_clip_bottom
    move.l d2,d4
g5b3a_clip_bottom:
    move.l 12(a0),d2
    cmp.l d5,d2
    bge.s g5b3a_intersect_out
    move.l d2,d5
g5b3a_intersect_out:
    rts

; Build sorted packed keys (signed Y+32768)<<7 | zero-based ID.
; Mode 0/2 bypass Y sort. Reverse traversal exactly matches legacy ties.
g5b3a_order:
    lea G5B3A_ORDER(a3),a0
    lea G5B1_SLOTS(a4),a2
    moveq #0,d7
g5b3a_order_next:
    move.l d7,d0
    btst #0,G5B3A_PRIORITY+3(a4)
    beq.s g5b3a_order_insert
    moveq #0,d1
    move.w 6(a2),d1
    eori.w #$8000,d1
    lsl.l #7,d1
    or.l d1,d0
g5b3a_order_insert:
    movea.l a0,a1
    lea G5B3A_ORDER(a3),a6
g5b3a_order_scan:
    cmpa.l a6,a1
    beq.s g5b3a_order_store
    move.l -4(a1),d1
    cmp.l d0,d1
    bls.s g5b3a_order_store
    move.l d1,(a1)
    subq.l #4,a1
    bra.s g5b3a_order_scan
g5b3a_order_store:
    move.l d0,(a1)
    addq.l #4,a0
    lea G5B1_SLOT_BYTES(a2),a2
    addq.l #1,d7
    cmpi.l #64,d7
    blo.s g5b3a_order_next
    clr.l G5B3A_POS(a3)
    rts

g5b3a_next:
    move.l G5B3A_POS(a3),d0
    btst #1,G5B3A_PRIORITY+3(a4)
    beq.s g5b3a_next_forward
    moveq #63,d1
    sub.l d0,d1
    move.l d1,d0
g5b3a_next_forward:
    move.l G5B3A_ORDER(a3,d0.l*4),d0
    andi.l #63,d0
    move.l d0,G5B2_IDX(a3)
    rts

; Private painter source-derived from pinned G5 geometry and Mixed Depth.
; A3 points to the trusted six-long descriptor assembled by frame caller.
g5b3a_clipped_painter:
    incbin "m21_g5b3a_clipped_painter.bin"
