; AGA_NATIVE_MIN_CPU: MC68020
; Private op11: strictly read-only selected-producer proof for Pair10
; upper transactions. A1 is this public caller's private 32-byte
; frame field, flag + seven longs. D4=1 full typed audit, 0 transient
; proof of the same borrowed context. Capture only after full audit.
; Transient mode must not walk a partly exchanged upper record: caller
; checks the exact target receipts with existing frame/get/retire
; reference validators. Every final success repeats the typed audit.
; No new persistent state, no OS mutation, no new CORE entry.
s3x_ru_entry:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d2
    bne.w s3x_ru_no
    cmpi.l #1,d4
    bhi.w s3x_ru_no
    movea.l a0,a4
    movea.l a1,a2
    move.l a2,d0
    beq.w s3x_ru_no
    btst #0,d0
    bne.w s3x_ru_no
    move.l d1,d7
    cmpi.l #16,d7
    beq.s s3x_ru_width
    cmpi.l #32,d7
    beq.s s3x_ru_width
    cmpi.l #64,d7
    bne.w s3x_ru_no
s3x_ru_width:
    move.l d3,d5
    andi.l #$ffffff03,d3
    bne.w s3x_ru_no
    tst.l d4
    beq.s s3x_ru_lock
    move.l d5,d3
    moveq #10,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_ru_out
s3x_ru_lock:
    bsr.l i3c16_s3f_lock
    cmpi.l #1,(a2)
    beq.w s3x_ru_match
    tst.l (a2)
    bne.w s3x_ru_unlock_no
    cmpi.l #1,d4
    bne.w s3x_ru_unlock_no
    addq.l #4,a2
    bsr.l s3x_ru_raw
    cmpi.l #1,d0
    bne.w s3x_ru_unlock
    movea.l 1840(a4),a6
    move.l 472(a6),(a2)
    move.l 34(a6),4(a2)
    move.l 38(a6),8(a2)
    move.l 50(a6),12(a2)
    move.l 208(a6),16(a2)
    movea.l 34(a6),a0
    move.l 4(a0),20(a2)
    movea.l 4(a0),a0
    moveq #0,d0
    move.w 8(a0),d0
    move.l d0,24(a2)
    move.l #1,-4(a2)
    moveq #1,d0
    bra.s s3x_ru_unlock
s3x_ru_match:
    addq.l #4,a2
    bsr.l s3x_ru_same
    bra.s s3x_ru_unlock
s3x_ru_unlock_no:
    moveq #0,d0
s3x_ru_unlock:
    bsr.l i3c16_s3f_unlock
    bra.s s3x_ru_out
s3x_ru_no:
    moveq #0,d0
s3x_ru_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
