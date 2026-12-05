; AGA_NATIVE_MIN_CPU: MC68020
; Public entry tail, assembled at the exact source-witnessed CORE end.
; All S3XP_OLD_* equates are relative to the new tail origin.
; No retained code address, no new global, no extra cursor allocation.
; D3 argument/result, D2 integer, A3 unchanged except actual Open.
s3xp_select:
    move.l d3,-(sp)
    bsr.w S3XP_OLD_SELECT
    tst.l d3
    bne.s s3xp_select_return
    move.l (sp),d3
    bsr.w S3XP_OLD_CURSOR
s3xp_select_return:
    addq.l #4,sp
    rts

; The actual legacy public Open consumes the arguments. A successful
; one-shot exclusive Open leaves a linked root; classic Open does not.
; The existing private mode entry authenticates the borrow and screen
; before touching the cursor. An unsuccessful hide leaves the actual
; opened screen available to Close/End; never claim ordinary success.
s3xp_open:
    bsr.l S3XP_OLD_OPEN
    cmpi.l #1,d3
    bne.s s3xp_open_return
    tst.l S3XP_OLD_CELL(pc)
    beq.s s3xp_open_return
    bsr.w S3XP_OLD_CURSOR
    cmpi.l #1,d3
    beq.s s3xp_open_return
    move.l #-211,d3
s3xp_open_return:
    rts
