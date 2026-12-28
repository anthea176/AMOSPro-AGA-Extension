; AGA_NATIVE_MIN_CPU: MC68020
; DPF2F: preserve E's exact dirty rows, add conservative horizontal
; union per 16 logical rows and detached page. This is a granularity,
; NOT a screen size limit. Bounds are LONGs, [left,right) word-aligned
; except logical right edge. Empty interval = [logical width,0).
; If optional X metadata fails, fall back to E; if E fails, R3 full copy.
; DMA only reads validated BitMaps, never CPU metadata.
M21F_XROWS equ 672
M21F_NGROUPS equ 676
M21F_BANDS equ 680             ; 4 x (x,y,w,h), 64 bytes

m21f_init:
    movem.l d0-d3/a0-a1/a6,-(sp)
    tst.l M21E_ROWS(a4)
    beq.s m21f_init_out
    move.l 40(a4),d0
    addi.l #15,d0
    lsr.l #4,d0
    move.l d0,M21F_NGROUPS(a4)
    move.l d0,d2
    lsl.l #4,d0
    moveq #1,d1
    movea.l 4.w,a6
    jsr -198(a6)
    move.l d0,M21F_XROWS(a4)
    beq.s m21f_init_out
    movea.l d0,a0
    move.l 36(a4),d3
    subq.l #1,d2
m21f_init_loop:
    clr.l (a0)+
    move.l d3,(a0)+             ; page0 initially differs from original
    move.l d3,(a0)+
    clr.l (a0)+                ; page1 equals original
    dbf d2,m21f_init_loop
m21f_init_out:
    movem.l (sp)+,d0-d3/a0-a1/a6
    rts

m21f_free:
    movem.l d0-d1/a0-a1/a6,-(sp)
    move.l M21F_XROWS(a4),d0
    beq.s m21f_free_out
    movea.l d0,a1
    move.l M21F_NGROUPS(a4),d0
    lsl.l #4,d0
    movea.l 4.w,a6
    jsr -210(a6)
    clr.l M21F_XROWS(a4)
m21f_free_out:
    movem.l (sp)+,d0-d1/a0-a1/a6
    rts

; A4 owner, A1 packed args, D6 kind (0 line/1 quad/2 rectangle).
; Preserve all caller regs. Same signed bounding convention as E.
m21f_primitive_mark:
    movem.l d0-d7/a0-a2,-(sp)
    move.l (a1),d0
    move.l 4(a1),d1
    cmpi.l #2,d6
    beq.s m21f_primitive_rect
    move.l d0,d2
    move.l d1,d3
    moveq #0,d7
    tst.l d6
    beq.s m21f_primitive_start
    moveq #2,d7
m21f_primitive_start:
    lea 8(a1),a0
m21f_primitive_loop:
    move.l (a0)+,d4
    move.l (a0)+,d5
    cmp.l d0,d4
    bge.s m21f_primitive_maxx
    move.l d4,d0
m21f_primitive_maxx:
    cmp.l d2,d4
    ble.s m21f_primitive_miny
    move.l d4,d2
m21f_primitive_miny:
    cmp.l d1,d5
    bge.s m21f_primitive_maxy
    move.l d5,d1
m21f_primitive_maxy:
    cmp.l d3,d5
    ble.s m21f_primitive_next
    move.l d5,d3
m21f_primitive_next:
    dbf d7,m21f_primitive_loop
    cmp.l 36(a4),d2
    bge.s m21f_primitive_y
    addq.l #1,d2
m21f_primitive_y:
    cmp.l 40(a4),d3
    bge.s m21f_primitive_bounds
    addq.l #1,d3
m21f_primitive_bounds:
    bsr.w m21f_mark
    bra.s m21f_primitive_out
m21f_primitive_rect:
    move.l 8(a1),d2
    move.l 12(a1),d3
    bsr.s m21f_mark_size
m21f_primitive_out:
    movem.l (sp)+,d0-d7/a0-a2
    rts

; D0=x,D1=y,D2=w,D3=h. On overflow, mark whole PF1 conservatively.
m21f_mark_size:
    movem.l d0-d3,-(sp)
    tst.l d2
    ble.s m21f_size_out
    tst.l d3
    ble.s m21f_size_out
    add.l d0,d2
    bvs.s m21f_size_full
    add.l d1,d3
    bvs.s m21f_size_full
    bsr.s m21f_mark
    bra.s m21f_size_out
m21f_size_full:
    bsr.s m21f_mark_full
m21f_size_out:
    movem.l (sp)+,d0-d3
    rts
m21f_mark_full:
    movem.l d0-d3,-(sp)
    moveq #0,d0
    moveq #0,d1
    move.l 36(a4),d2
    move.l 40(a4),d3
    bsr.s m21f_mark
    movem.l (sp)+,d0-d3
    rts

; D0=x0,D1=y0,D2=x1 exclusive,D3=y1 exclusive. Clamp both axes
; before touching metadata; subtraction only after signed comparisons.
; Always maintain E row state, even if X metadata allocation failed.
m21f_mark:
    movem.l d0-d7/a0-a2,-(sp)
    cmpi.l #1,M21A36D_SELECT(a4)
    bne.w m21f_mark_out
    tst.l M21E_ROWS(a4)
    beq.w m21f_mark_out
    tst.l d0
    bpl.s m21f_mark_xhi
    moveq #0,d0
m21f_mark_xhi:
    cmp.l 36(a4),d2
    ble.s m21f_mark_ylo
    move.l 36(a4),d2
m21f_mark_ylo:
    tst.l d1
    bpl.s m21f_mark_yhi
    moveq #0,d1
m21f_mark_yhi:
    cmp.l 40(a4),d3
    ble.s m21f_mark_check
    move.l 40(a4),d3
m21f_mark_check:
    cmp.l d0,d2
    ble.w m21f_mark_out
    cmp.l d1,d3
    ble.w m21f_mark_out
    move.l d0,d4
    move.l d2,d5
    move.l d1,d6
    move.l d3,d7
    move.l d1,d0
    move.l d3,d1
    moveq #0,d2
    bsr.w m21e_mark
    move.l M21F_XROWS(a4),d0
    beq.s m21f_mark_out
    movea.l d0,a0
    andi.l #$fffffff0,d4
    addi.l #15,d5
    andi.l #$fffffff0,d5
    cmp.l 36(a4),d5
    bls.s m21f_mark_groups
    move.l 36(a4),d5
m21f_mark_groups:
    lsr.l #4,d6
    subq.l #1,d7
    lsr.l #4,d7
    sub.l d6,d7
    lsl.l #4,d6
    adda.l d6,a0
    tst.l M21DB_STAGEIDX(a4)
    beq.s m21f_mark_loop
    addq.l #8,a0
m21f_mark_loop:
    cmp.l (a0),d4
    bhs.s m21f_mark_max
    move.l d4,(a0)
m21f_mark_max:
    cmp.l 4(a0),d5
    bls.s m21f_mark_next
    move.l d5,4(a0)
m21f_mark_next:
    lea 16(a0),a0
    dbf d7,m21f_mark_loop
m21f_mark_out:
    movem.l (sp)+,d0-d7/a0-a2
    rts

; E chooses exact disjoint Y runs. Then union horizontal groups covered
; by each run; gap rows are never copied. Invalid/empty X union falls
; back to full width for that run (conservative also on unknown state).
m21f_prepare:
    ifd HWARF_DPF_SCROLL
    bsr.w sc_protect_rows
    endc
    bsr.w m21e_prepare
    tst.l M21F_XROWS(a4)
    beq.w m21f_prepare_out
    tst.l M21E_COUNT(a4)
    ble.w m21f_prepare_out
    movem.l d0-d7/a0-a3,-(sp)
    lea M21E_BANDS(a4),a2
    lea M21F_BANDS(a4),a3
    move.l M21F_XROWS(a4),a1
    tst.l M21DB_STAGEIDX(a4)
    beq.s m21f_prepare_base
    addq.l #8,a1
m21f_prepare_base:
    move.l M21E_COUNT(a4),d7
m21f_prepare_run:
    move.l (a2)+,d0            ; y
    move.l (a2)+,d1            ; h
    move.l d0,d2
    lsr.l #4,d2
    move.l d0,d3
    add.l d1,d3
    subq.l #1,d3
    lsr.l #4,d3
    sub.l d2,d3
    lsl.l #4,d2
    lea (a1,d2.l),a0
    move.l 36(a4),d4           ; min X
    moveq #0,d5                ; max X
m21f_prepare_group:
    move.l (a0),d2
    move.l 4(a0),d6
    ; A group's bounds can be empty only if none of its rows is dirty.
    ; Each group overlaps a consecutive dirty band => invalid is unknown.
    cmp.l d2,d6
    bls.s m21f_prepare_unknown
    cmp.l 36(a4),d6
    bhi.s m21f_prepare_unknown
    cmp.l d4,d2
    bhs.s m21f_prepare_max
    move.l d2,d4
m21f_prepare_max:
    cmp.l d5,d6
    bls.s m21f_prepare_next
    move.l d6,d5
m21f_prepare_next:
    lea 16(a0),a0
    dbf d3,m21f_prepare_group
    bra.s m21f_prepare_store
m21f_prepare_unknown:
    ; Permanently widen current run's source intervals (all groups) so
    ; post-witness propagation remains conservative. Preserve row state.
    move.l d0,d2
    lsr.l #4,d2
    move.l d0,d3
    add.l d1,d3
    subq.l #1,d3
    lsr.l #4,d3
    sub.l d2,d3
    lsl.l #4,d2
    lea (a1,d2.l),a0
    moveq #0,d4
    move.l 36(a4),d5
m21f_prepare_widen:
    move.l d4,(a0)
    move.l d5,4(a0)
    lea 16(a0),a0
    dbf d3,m21f_prepare_widen
m21f_prepare_store:
    move.l d4,(a3)+
    move.l d0,(a3)+
    sub.l d4,d5
    move.l d5,(a3)+
    move.l d1,(a3)+
    subq.l #1,d7
    bne.w m21f_prepare_run
    movem.l (sp)+,d0-d7/a0-a3
m21f_prepare_out:
    ifd HWARF_DPF_SCROLL
    bsr.w sc_split_full
    endc
    rts

; A0 selected stage, A1 fixed front, A6 graphics. Same synchronous
; acceptance/wait as E for each run. X source and destination identical.
m21f_copy:
    tst.l M21F_XROWS(a4)
    beq.w m21e_copy
    tst.l M21E_COUNT(a4)
    bmi.w m21db_r3_copy
    movem.l d2-d7/a2-a3/a5,-(sp)
    movea.l a0,a3
    movea.l a1,a5
    lea M21F_BANDS(a4),a2
    move.l M21E_COUNT(a4),d2
    beq.s m21f_copy_ok
m21f_copy_run:
    move.l (a2)+,d0
    move.l (a2)+,d1
    move.l (a2)+,d4
    move.l (a2)+,d5
    move.l d2,-(sp)
    move.l d0,d2
    move.l d1,d3
    move.l #$c0,d6
    moveq #1,d7
    move.l d0,-(sp)
    move.l 44(a4),d0
    lsl.l d0,d7
    subq.l #1,d7
    move.l (sp)+,d0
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
    bne.s m21f_copy_no
    subq.l #1,d2
    bne.s m21f_copy_run
m21f_copy_ok:
    moveq #1,d0
    bra.s m21f_copy_out
m21f_copy_no:
    moveq #0,d0
m21f_copy_out:
    movem.l (sp)+,d2-d7/a2-a3/a5
    rts

; After final witness only: apply exact E LUT while collecting the
; old and new dirty flags for each group. Union source bounds into other
; if source may have changed and other still dirty. Empty any clean
; interval so stale initial full-width states can converge.
m21f_commit:
    tst.l M21F_XROWS(a4)
    beq.w m21e_commit
    movem.l d0-d7/a0-a3,-(sp)
    movea.l M21E_ROWS(a4),a0
    movea.l M21F_XROWS(a4),a2
    lea m21e_commit_table(pc),a1
    move.l M21DB_STAGEIDX(a4),d6 ; own dirty bit index
    moveq #1,d7
    eor.l d6,d7                 ; other dirty bit index
    tst.l d6
    beq.s m21f_commit_page0
    lea 32(a1),a1
    addq.l #8,a2
m21f_commit_page0:
    move.l 40(a4),d3           ; remaining rows
m21f_commit_group:
    moveq #16,d1
    cmp.l d1,d3
    bhs.s m21f_commit_count
    move.l d3,d1
m21f_commit_count:
    sub.l d1,d3
    subq.l #1,d1
    moveq #0,d4                ; OR of original row flags
    moveq #0,d5                ; OR of resulting row flags
    moveq #0,d2
m21f_commit_row:
    move.b (a0),d2
    or.b d2,d4
    move.b (a1,d2.w),d2
    move.b d2,(a0)+
    or.b d2,d5
    dbf d1,m21f_commit_row
    lea 8(a2),a3
    tst.l d6
    beq.s m21f_commit_other
    lea -8(a2),a3
m21f_commit_other:
    btst d7,d5
    beq.s m21f_commit_clear_other
    btst d6,d4
    beq.s m21f_commit_clear_own
    ; Source dirty: union source with other (even if other was empty).
    ; If source bounds absent, widen conservatively to full logical width.
    move.l (a2),d0
    move.l 4(a2),d1
    cmp.l d0,d1
    bls.s m21f_commit_full
    cmp.l 36(a4),d1
    bhi.s m21f_commit_full
    cmp.l (a3),d0
    bhs.s m21f_commit_max
    move.l d0,(a3)
m21f_commit_max:
    cmp.l 4(a3),d1
    bls.s m21f_commit_clear_own
    move.l d1,4(a3)
    bra.s m21f_commit_clear_own
m21f_commit_full:
    clr.l (a3)
    move.l 36(a4),4(a3)
    bra.s m21f_commit_clear_own
m21f_commit_clear_other:
    move.l 36(a4),(a3)
    clr.l 4(a3)
m21f_commit_clear_own:
    move.l 36(a4),(a2)
    clr.l 4(a2)
    lea 16(a2),a2
    tst.l d3
    bne.w m21f_commit_group
    movem.l (sp)+,d0-d7/a0-a3
    rts
