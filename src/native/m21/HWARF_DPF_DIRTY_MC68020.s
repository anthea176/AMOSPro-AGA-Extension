; AGA_NATIVE_MIN_CPU: MC68020
; DPF2E: optional Fast/public row metadata, never read by DMA.
; Each byte: bit0/1 = page0/1 may differ from physical front,
; bit2/3/4 = page0/page1/front known logical zero. Unknown != nonzero.
; Copy full logical width, all physical planes, at most four runs.
; On success only, propagate changed rows to other page, except proven
; common zero. Untracked image geometry dirties entire selected PF1.
M21E_ROWS equ 632
M21E_COUNT equ 636
M21E_BANDS equ 640

; Called only after both allocations and original->page1 copy verified.
; BMF_CLEAR page0; page1 equals front, zero content of front unknown.
m21e_init:
    movem.l d0-d2/a0-a1/a6,-(sp)
    move.l 40(a4),d0
    move.l d0,d2
    moveq #1,d1                 ; MEMF_PUBLIC, CPU-only metadata
    movea.l 4.w,a6
    jsr -198(a6)
    move.l d0,M21E_ROWS(a4)
    beq.s m21e_init_out         ; no metadata => original full publication
    movea.l d0,a0
    subq.l #1,d2
m21e_init_row:
    move.b #5,(a0)+
    dbf d2,m21e_init_row        ; height validated by bitmap UWORD Rows
m21e_init_out:
    movem.l (sp)+,d0-d2/a0-a1/a6
    rts

m21e_free:
    movem.l d0-d1/a0-a1/a6,-(sp)
    move.l M21E_ROWS(a4),d0
    beq.s m21e_free_out
    movea.l d0,a1
    move.l 40(a4),d0
    movea.l 4.w,a6
    jsr -210(a6)
    clr.l M21E_ROWS(a4)
m21e_free_out:
    movem.l (sp)+,d0-d1/a0-a1/a6
    rts

; A4 owner, A1 packed args, D6 kind (0 line/1 quad/2 rectangle).
; Preserve all caller registers. Mark before any write, even on refusal.
m21e_primitive_mark:
    movem.l d0-d3/a0-a2,-(sp)
    move.l 4(a1),d0
    cmpi.l #2,d6
    beq.s m21e_mark_rect
    move.l d0,d1
    move.l 12(a1),d2
    bsr.s m21e_minmax
    tst.l d6
    beq.s m21e_mark_inclusive
    move.l 20(a1),d2
    bsr.s m21e_minmax
    move.l 28(a1),d2
    bsr.s m21e_minmax
m21e_mark_inclusive:
    cmp.l 40(a4),d1
    bge.s m21e_mark_primitive_range
    addq.l #1,d1
    bra.s m21e_mark_primitive_range
m21e_mark_rect:
    move.l 12(a1),d1
    bsr.w m21e_mark_height
    bra.s m21e_mark_primitive_out
m21e_mark_primitive_range:
    moveq #0,d2
    bsr.w m21e_mark
m21e_mark_primitive_out:
    movem.l (sp)+,d0-d3/a0-a2
    rts
m21e_minmax:
    cmp.l d0,d2
    bge.s m21e_max
    move.l d2,d0
m21e_max:
    cmp.l d1,d2
    ble.s m21e_minmax_out
    move.l d2,d1
m21e_minmax_out:
    rts

; A4 owner, D0=y D1=height, preserve all.
m21e_mark_height:
    movem.l d0-d2,-(sp)
    tst.l d1
    ble.s m21e_height_done
    add.l d0,d1
    bvs.s m21e_height_full
    moveq #0,d2
    bsr.w m21e_mark
    bra.s m21e_height_done
m21e_height_full:
    bsr.s m21e_mark_full
m21e_height_done:
    movem.l (sp)+,d0-d2
    rts
m21e_mark_full:
    movem.l d0-d2,-(sp)
    moveq #0,d0
    move.l 40(a4),d1
    moveq #0,d2
    bsr.s m21e_mark
    movem.l (sp)+,d0-d2
    rts

; After a successful full-width zero rectangle, the affected rows are
; known zero. Padding planes are already zero and remain so.
; Packed args still in the caller's 32-byte local stack.
m21e_clear_known:
    tst.l d0
    beq.s m21e_clear_out
    cmpi.l #2,d6
    bne.s m21e_clear_out
    tst.l d5
    bne.s m21e_clear_out
    movem.l d0-d2/a1,-(sp)
    lea 20(sp),a1              ; 16 saved bytes + return address
    tst.l (a1)
    bne.s m21e_clear_restore
    move.l 8(a1),d0
    cmp.l 36(a4),d0
    bne.s m21e_clear_restore
    move.l 4(a1),d0
    move.l 12(a1),d1
    add.l d0,d1                ; accepted rectangle cannot overflow
    moveq #1,d2
    bsr.s m21e_mark
m21e_clear_restore:
    movem.l (sp)+,d0-d2/a1
m21e_clear_out:
    rts

; D0 first row, D1 exclusive end, D2=0 unknown write / 1 known zero.
; PF2 or unavailable metadata: no effect. LUT updates only selected page.
m21e_mark:
    movem.l d0-d3/a0-a1,-(sp)
    cmpi.l #1,M21A36D_SELECT(a4)
    bne.s m21e_mark_out
    move.l M21E_ROWS(a4),d3
    beq.s m21e_mark_out
    movea.l d3,a0
    tst.l d0
    bpl.s m21e_mark_lo
    moveq #0,d0
m21e_mark_lo:
    cmp.l 40(a4),d1
    ble.s m21e_mark_hi
    move.l 40(a4),d1
m21e_mark_hi:
    cmp.l d0,d1
    ble.s m21e_mark_out
    sub.l d0,d1
    adda.l d0,a0
    lea m21e_mark_table(pc),a1
    lsl.l #6,d2
    adda.l d2,a1
    tst.l M21DB_STAGEIDX(a4)
    beq.s m21e_mark_loop_start
    lea 32(a1),a1
m21e_mark_loop_start:
    subq.l #1,d1
    moveq #0,d3
m21e_mark_loop:
    move.b (a0),d3
    move.b (a1,d3.w),(a0)+
    dbf d1,m21e_mark_loop
m21e_mark_out:
    movem.l (sp)+,d0-d3/a0-a1
    rts

; Scan before WaitBOVP. Four disjoint runs maximum; if fragmented or
; missing metadata, use the proven full-copy helper (count=-1).
m21e_prepare:
    movem.l d0-d5/a0-a1,-(sp)
    move.l M21E_ROWS(a4),d0
    beq.s m21e_prepare_full
    movea.l d0,a0
    lea M21E_BANDS(a4),a1
    move.l M21DB_STAGEIDX(a4),d5
    move.l 40(a4),d4
    moveq #0,d0                ; row
    moveq #0,d3                ; run count
m21e_scan:
    cmp.l d4,d0
    bge.s m21e_prepare_done
    btst d5,(a0)+
    bne.s m21e_run
    addq.l #1,d0
    bra.s m21e_scan
m21e_run:
    cmpi.l #4,d3
    beq.s m21e_prepare_full
    move.l d0,(a1)+
    moveq #1,d1
    addq.l #1,d0
m21e_run_next:
    cmp.l d4,d0
    bge.s m21e_run_end
    btst d5,(a0)+
    beq.s m21e_run_gap
    addq.l #1,d1
    addq.l #1,d0
    bra.s m21e_run_next
m21e_run_gap:
    addq.l #1,d0
m21e_run_end:
    move.l d1,(a1)+
    addq.l #1,d3
    bra.s m21e_scan
m21e_prepare_full:
    moveq #-1,d3
m21e_prepare_done:
    move.l d3,M21E_COUNT(a4)
    movem.l (sp)+,d0-d5/a0-a1
    rts

; A0 selected stage, A1 fixed front, A6 graphics. Same synchronous
; acceptance/wait as R3 for each run, including padded physical planes.
m21e_copy:
    tst.l M21E_COUNT(a4)
    bmi.w m21db_r3_copy
    movem.l d2-d7/a2-a3/a5,-(sp)
    movea.l a0,a3
    movea.l a1,a5
    lea M21E_BANDS(a4),a2
    move.l M21E_COUNT(a4),d2
    beq.s m21e_copy_ok
m21e_copy_run:
    moveq #0,d0
    move.l (a2)+,d1
    move.l d1,d3
    move.l (a2)+,d5
    move.l d2,-(sp)
    moveq #0,d2
    move.l 36(a4),d4
    move.l #$c0,d6
    moveq #1,d7
    move.l 44(a4),d0
    lsl.l d0,d7
    subq.l #1,d7
    moveq #0,d0
    movea.l a3,a0
    movea.l a5,a1
    move.l a2,-(sp)
    suba.l a2,a2
    jsr -30(a6)
    move.l d0,d7
    jsr -228(a6)
    movea.l (sp)+,a2
    move.l (sp)+,d2
    cmp.l 44(a4),d7
    bne.s m21e_copy_no
    subq.l #1,d2
    bne.s m21e_copy_run
m21e_copy_ok:
    moveq #1,d0
    bra.s m21e_copy_out
m21e_copy_no:
    moveq #0,d0
m21e_copy_out:
    movem.l (sp)+,d2-d7/a2-a3/a5
    rts

; Commit only after final live/Copper witness. Full fallback still uses
; the same conservative per-row transition. No metadata => nothing.
m21e_commit:
    movem.l d0-d2/a0-a1,-(sp)
    move.l M21E_ROWS(a4),d0
    beq.s m21e_commit_out
    movea.l d0,a0
    lea m21e_commit_table(pc),a1
    tst.l M21DB_STAGEIDX(a4)
    beq.s m21e_commit_start
    lea 32(a1),a1
m21e_commit_start:
    move.l 40(a4),d1
    subq.l #1,d1
    moveq #0,d2
m21e_commit_loop:
    move.b (a0),d2
    move.b (a1,d2.w),(a0)+
    dbf d1,m21e_commit_loop
m21e_commit_out:
    movem.l (sp)+,d0-d2/a0-a1
    rts

; Tables enumerated over the five documented bits, generated by rule:
; unknown write sets own dirty, clears own zero;
; zero write sets own zero, clears own dirty iff front known zero;
; commit clears own dirty, propagates own dirty to other, except if
; both pages known zero; front zero becomes selected page's zero.
m21e_mark_table:
    dc.b 1,1,3,3,1,1,3,3,9,9,11,11,9,9,11,11,17,17,19,19,17,17,19,19,25,25,27,27,25,25,27,27
    dc.b 2,3,2,3,6,7,6,7,2,3,2,3,6,7,6,7,18,19,18,19,22,23,22,23,18,19,18,19,22,23,22,23
    dc.b 5,5,7,7,5,5,7,7,13,13,15,15,13,13,15,15,20,20,22,22,20,20,22,22,28,28,30,30,28,28,30,30
    dc.b 10,11,10,11,14,15,14,15,10,11,10,11,14,15,14,15,24,25,24,25,28,29,28,29,24,25,24,25,28,29,28,29
m21e_commit_table:
    dc.b 0,2,2,2,20,22,22,22,8,10,10,10,28,28,28,28,0,2,2,2,20,22,22,22,8,10,10,10,28,28,28,28
    dc.b 0,1,1,1,4,5,5,5,24,25,25,25,28,28,28,28,0,1,1,1,4,5,5,5,24,25,25,25,28,28,28,28
    even
