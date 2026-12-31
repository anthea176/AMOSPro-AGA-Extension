; AGA_NATIVE_MIN_CPU: MC68020
; Detached PF1 composition. Snapshots belong to STAGEIDX, never source bank.
; Each 72-byte record: bitmap, x,y,w,h, target, generation, reserved,
; 36-byte validated bitmap descriptor, reserved. 0 bitmap = CLEAN.
G5B2_SNAP equ 2908
G5B2_REC equ 72
G5B2_POISON equ 3052
G5B2_CTX equ 3056
; Scratch frame offsets (A3 = frame between private helper calls).
G5B2_TMP equ 0
G5B2_OLD equ 72
G5B2_DST equ 76
G5B2_MODE equ 80
G5B2_LIST equ 84
G5B2_COUNT equ 88
G5B2_EVER equ 92
G5B2_EPOCH equ 96
G5B2_SLOT equ 104
G5B2_IDX equ 108
G5B2_RESULT equ 112
    ifd M21_G5B3A
G5B3A_ORDER equ 116
G5B3A_POS equ 372
G5B3A_RECT equ 376
    ifd M21_G5B3B1
    ifd M21_G5B3B2
G5B3B2_NEW equ 404
G5B2_FRAME equ 412
    else
G5B2_FRAME equ 404
    endc
G5B2_ENTRY equ 64
G5B2_LISTSIZE equ 4096
    else
G5B2_FRAME equ 400
G5B2_ENTRY equ 60
G5B2_LISTSIZE equ 3840
    endc
    else
G5B2_FRAME equ 116
G5B2_ENTRY equ 44
G5B2_LISTSIZE equ 2816
    endc

; A4 owner -> A0 page snapshot. Requires index 0/1.
g5b2_page:
    lea G5B2_SNAP(a4),a0
    tst.l M21DB_STAGEIDX(a4)
    beq.s g5b2_page_out
    lea G5B2_REC(a0),a0
g5b2_page_out:
    rts

; Guard used by generated route wrappers. Preserve original call ABI and
; return condition in flags only. Pure PF2 routes use their existing guard.
g5b2_write_allowed:
    movem.l d0-d3/a0-a4,-(sp)
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.s g5b2_guard_no
    movea.l a0,a4
    tst.l G5B2_POISON(a4)
    bne.s g5b2_guard_no
    cmpi.l #1,M21A36D_SELECT(a4)
    bne.s g5b2_guard_yes
    cmpi.l #1,M21DB_STAGEIDX(a4)
    bhi.s g5b2_guard_no
    bsr.s g5b2_page
    tst.l (a0)
    bne.s g5b2_guard_no
g5b2_guard_yes:
    moveq #1,d0
    bra.s g5b2_guard_out
g5b2_guard_no:
    moveq #0,d0
g5b2_guard_out:
    tst.l d0
    movem.l (sp)+,d0-d3/a0-a4
    rts
m21_g5b2_swap:
    movem.l d0/a0,-(sp)
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.s g5b2_swap_no
    tst.l G5B2_POISON(a0)
    bne.s g5b2_swap_no
    movem.l (sp)+,d0/a0
    bra.l m21_public_swap
g5b2_swap_no:
    movem.l (sp)+,d0/a0
    moveq #0,d2
    moveq #0,d3
    rts

; Retire after owner closure, or initial open failure (zero records).
g5b2_free_prepare:
    movea.l a0,a2
    move.l G5B2_SNAP(a2),d0
    or.l G5B2_SNAP+G5B2_REC(a2),d0
    beq.s g5b2_free_font
    movea.l M21_GFX(a2),a6
    cmpa.w #0,a6
    beq.s g5b2_free_font
    jsr -228(a6)
    lea G5B2_SNAP(a2),a0
    bsr.w g5b2_free_snap
    lea G5B2_SNAP+G5B2_REC(a2),a0
    bsr.w g5b2_free_snap
g5b2_free_font:
    movea.l a2,a0
    bra.l g4b2_free_prepare

; A0 record; Gfx A6. Only locally allocated bitmap, no display ownership.
g5b2_free_snap:
    move.l (a0),d0
    beq.s g5b2_free_out
    clr.l (a0)
    movea.l d0,a0
    jsr -924(a6)                ; FreeBitMap
g5b2_free_out:
    rts

m21_g5b2_draw:
    movem.l d0-d1/d4-d7/a0-a6,-(sp)
    moveq #0,d7
    bra.s g5b2_enter
m21_g5b2_clear:
    movem.l d0-d1/d4-d7/a0-a6,-(sp)
    moveq #1,d7
    bra.s g5b2_enter
m21_g5b2_update:
    movem.l d0-d1/d4-d7/a0-a6,-(sp)
    moveq #2,d7
g5b2_enter:
    lea -G5B2_FRAME(sp),sp
    movea.l sp,a3
    moveq #G5B2_FRAME/4-1,d0
    movea.l a3,a0
g5b2_zero:
    clr.l (a0)+
    dbf d0,g5b2_zero
    move.l d7,G5B2_MODE(a3)
    bsr.l m21_bob_check
    tst.l d0
    beq.w g5b2_exit
    cmpi.l #1,M21A36D_SELECT(a4)
    bne.w g5b2_exit
    tst.l G5B2_POISON(a4)
    bne.w g5b2_exit
    cmpi.l #1,M21DB_STAGEIDX(a4)
    bhi.w g5b2_exit
    move.l a2,G5B2_DST(a3)
    movea.l M21_GFX(a4),a6
    bsr.w g5b2_page
    move.l a0,G5B2_OLD(a3)
    tst.l (a0)
    beq.s g5b2_no_old
    tst.l G5B2_MODE(a3)
    beq.w g5b2_exit
    bsr.w g5b2_validate_old
    tst.l d0
    beq.w g5b2_poison
    cmpi.l #1,G5B2_MODE(a3)
    beq.w g5b2_restore_only
    bra.s g5b2_preflight
g5b2_no_old:
    cmpi.l #1,G5B2_MODE(a3)
    beq.w g5b2_exit

g5b2_preflight:
    ifd M21_G5B3B2
    bsr.l g5b3b2_sweep
    endc
    ; Skip allocation if there were no registrations or all are Off.
    lea G5B1_SLOTS(a4),a2
    moveq #63,d7
g5b2_count:
    tst.w 2(a2)
    beq.s g5b2_count_active
    move.l #1,G5B2_EVER(a3)
g5b2_count_active:
    tst.w (a2)
    beq.s g5b2_count_next
    addq.l #1,G5B2_COUNT(a3)
g5b2_count_next:
    lea G5B1_SLOT_BYTES(a2),a2
    dbf d7,g5b2_count
    tst.l G5B2_EVER(a3)
    beq.w g5b2_exit
    tst.l G5B2_COUNT(a3)
    beq.w g5b2_empty
    move.l #G5B2_LISTSIZE,d0
    move.l #$10001,d1            ; public cleared CPU scratch
    movea.l 4.w,a6
    jsr -198(a6)
    move.l d0,G5B2_LIST(a3)
    beq.w g5b2_exit
    ; Stage all live banks, verify identity before each stage. Second
    ; pass resolves immutable descriptors AFTER all stages are complete.
    clr.l G5B2_IDX(a3)
g5b2_stage_loop:
    bsr.w g5b2_current_slot
    tst.w (a2)
    beq.s g5b2_stage_next
    bsr.w g5b2_slot_live
    tst.l d3
    beq.w g5b2_exit
    moveq #0,d3
    move.w (a2),d3
    movea.l M21_BOB_BASE(a4),a0
    move.l a4,-(sp)
    movea.l M21_GFX(a4),a4
    movea.l G5B2_LIST(a3),a1       ; scratch 28-byte stage output
    jsr DPF_BOB_P2B_RESOLVE_ENTRY(a0)
    movea.l (sp)+,a4
    tst.l d3
    beq.w g5b2_exit
g5b2_stage_next:
    addq.l #1,G5B2_IDX(a3)
    cmpi.l #64,G5B2_IDX(a3)
    blo.s g5b2_stage_loop
    clr.l G5B2_IDX(a3)
    move.l 36(a4),4(a3)          ; union left/top initially maximum
    move.l 40(a4),8(a3)
    clr.l 12(a3)                ; right/bottom initially zero
    clr.l 16(a3)
g5b2_resolve_loop:
    bsr.w g5b2_current_slot
    bsr.w g5b2_entry
    clr.l (a1)
    tst.w (a2)
    beq.w g5b2_resolve_next
    bsr.w g5b2_slot_live
    tst.l d3
    beq.w g5b2_exit
    bsr.w g5b2_entry
    moveq #0,d3
    move.w (a2),d3
    moveq #0,d0
    move.w 2(a2),d0
    movea.l M21_BOB_BASE(a4),a0
    jsr DPF_BOB_EXPLICIT_IMAGE_RESOLVE_ENTRY(a0)
    tst.l d3
    beq.w g5b2_exit
    ifd M21_G5B3B1
    move.l G5B2_IDX(a3),d0
    moveq #0,d1
    move.b G5B3B1_MASKS(a4,d0.l),d1
    eori.b #255,d1
    move.l d1,60(a1)
    endc
    move.l 20(a1),d0
    cmp.l M21_LOG1(a4),d0
    bhi.w g5b2_exit
    move.w 4(a2),d0
    ext.l d0
    move.l d0,36(a1)
    move.w 6(a2),d1
    ext.l d1
    move.l d1,40(a1)
    move.l d0,d4
    add.l 8(a1),d4             ; right
    move.l d1,d5
    add.l 12(a1),d5            ; bottom
    tst.l d0
    bpl.s g5b2_clip_x
    moveq #0,d0
g5b2_clip_x:
    tst.l d1
    bpl.s g5b2_clip_y
    moveq #0,d1
g5b2_clip_y:
    cmp.l 36(a4),d4
    ble.s g5b2_clip_r
    move.l 36(a4),d4
g5b2_clip_r:
    cmp.l 40(a4),d5
    ble.s g5b2_clip_b
    move.l 40(a4),d5
g5b2_clip_b:
    ifd M21_G5B3A
    bsr.l g5b3a_clip
    endc
    cmp.l d0,d4
    ble.s g5b2_invisible
    cmp.l d1,d5
    ble.s g5b2_invisible
    cmp.l 4(a3),d0
    bge.s g5b2_union_y
    move.l d0,4(a3)
g5b2_union_y:
    cmp.l 8(a3),d1
    bge.s g5b2_union_r
    move.l d1,8(a3)
g5b2_union_r:
    cmp.l 12(a3),d4
    ble.s g5b2_union_b
    move.l d4,12(a3)
g5b2_union_b:
    cmp.l 16(a3),d5
    ble.s g5b2_resolve_next
    move.l d5,16(a3)
    bra.s g5b2_resolve_next
g5b2_invisible:
    clr.l (a1)
g5b2_resolve_next:
    addq.l #1,G5B2_IDX(a3)
    cmpi.l #64,G5B2_IDX(a3)
    blo.w g5b2_resolve_loop
    move.l 12(a3),d0
    cmp.l 4(a3),d0
    ble.w g5b2_empty
    ifd M21_G5B3B2
    bsr.l g5b3b2_prepare_all
    tst.l d0
    beq.w g5b2_exit
    move.l 12(a3),d0
    endc
    ; word-aligned rectangle, exact logical right edge.
    andi.l #$fffffff0,4(a3)
    addi.l #15,d0
    andi.l #$fffffff0,d0
    cmp.l 36(a4),d0
    bls.s g5b2_right_ok
    move.l 36(a4),d0
g5b2_right_ok:
    sub.l 4(a3),d0
    move.l d0,12(a3)
    move.l 16(a3),d1
    sub.l 8(a3),d1
    move.l d1,16(a3)
    move.l 44(a4),d2
    moveq #3,d3                 ; CLEAR|DISPLAYABLE => Chip
    suba.l a0,a0
    movea.l M21_GFX(a4),a6
    jsr -918(a6)                ; allocate new before restoring old
    move.l d0,(a3)
    beq.w g5b2_exit
    ; build/validate descriptor for compact snapshot, not owner dimensions.
    cmp.l M21DB_DESC1(a4),d0
    beq.w g5b2_alias_alloc
    cmp.l M21DB_DESC1ALT(a4),d0
    beq.w g5b2_alias_alloc
    cmp.l M21DB_DESC2(a4),d0
    beq.w g5b2_alias_alloc
    cmp.l M21DB_DESC2ALT(a4),d0
    beq.w g5b2_alias_alloc
    cmp.l M21DB_STAGE2(a4),d0
    beq.w g5b2_alias_alloc
    cmp.l G5B2_SNAP(a4),d0
    beq.w g5b2_alias_alloc
    cmp.l G5B2_SNAP+G5B2_REC(a4),d0
    beq.w g5b2_alias_alloc
    movea.l d0,a0
    move.l d0,32(a3)
    move.l 12(a3),36(a3)
    move.l 16(a3),40(a3)
    move.l 44(a4),44(a3)
    moveq #0,d0
    move.w (a0),d0
    move.l d0,48(a3)
    moveq #0,d1
    move.w 2(a0),d1
    move.l d1,52(a3)
    mulu.w d1,d0
    move.l d0,56(a3)
    movea.l G5B2_DST(a3),a2
    move.l (a2),20(a3)
    move.l 28(a2),24(a3)
    move.l 28(a2),60(a3)
    lea 32(a3),a2
    bsr.w g5b2_validate_new
    tst.l d0
    beq.w g5b2_exit
    ; Confirm epoch/stamps once more after allocator calls before DMA.
    clr.l G5B2_IDX(a3)
g5b2_recheck:
    bsr.w g5b2_current_slot
    tst.w (a2)
    beq.s g5b2_recheck_next
    bsr.w g5b2_slot_live
    tst.l d3
    beq.w g5b2_exit
g5b2_recheck_next:
    addq.l #1,G5B2_IDX(a3)
    cmpi.l #64,G5B2_IDX(a3)
    blo.s g5b2_recheck
    bsr.w g5b2_restore_if_old
    tst.l d0
    beq.w g5b2_poison
    ; capture detached page -> compact bitmap (not a display page)
    movea.l a3,a2
    moveq #0,d7
    bsr.w g5b2_copy
    tst.l d0
    beq.w g5b2_poison
    ; transfer new snapshot to current page before painting
    movea.l G5B2_OLD(a3),a0
    movea.l a3,a1
    moveq #G5B2_REC/4-1,d0
g5b2_commit_snap:
    move.l (a1)+,(a0)+
    dbf d0,g5b2_commit_snap
    clr.l (a3)
    movea.l G5B2_OLD(a3),a2
    bsr.w g5b2_mark
    ifd M21_G5B3A
    bsr.l g5b3a_order
    else
    clr.l G5B2_IDX(a3)
    endc
g5b2_paint_loop:
    ifd M21_G5B3A
    bsr.l g5b3a_next
    endc
    bsr.w g5b2_entry
    tst.l (a1)
    ifd M21_G5B3A
    beq.w g5b2_paint_next
    else
    beq.s g5b2_paint_next
    endc
    ifd M21_G5B3B1
    tst.l 60(a1)
    beq.w g5b2_paint_next
    endc
    move.l a3,-(sp)
    movea.l G5B2_DST(a3),a2
    ifd M21_G5B3A
    move.l 4(a2),G5B3A_RECT(a3)
    move.l 8(a2),G5B3A_RECT+4(a3)
    move.l 44(a1),G5B3A_RECT+8(a3)
    move.l 48(a1),G5B3A_RECT+12(a3)
    move.l 52(a1),G5B3A_RECT+16(a3)
    move.l 56(a1),G5B3A_RECT+20(a3)
    ifd M21_G5B3B1
    move.l 60(a1),G5B3A_RECT+24(a3)
    endc
    lea G5B3A_RECT(a3),a3
    else
    lea 4(a2),a3
    endc
    movea.l (a2),a2
    movea.l M21_GFX(a4),a6
    movea.l M21_BOB_BASE(a4),a4
    movea.l (a1),a0
    move.l 36(a1),d0
    move.l 40(a1),d1
    move.l 16(a1),d3
    move.l 8(a1),d4
    move.l 12(a1),d5
    move.l 20(a1),d6
    move.l 24(a1),d7
    movea.l 4(a1),a1
    ifd M21_G5B3A
    bsr.l g5b3a_clipped_painter
    else
    jsr DPF_BOB_PRIVATE_BOB_BLIT_ENTRY(a4)
    endc
    movea.l (sp)+,a3
    ; recover DPF owner from live AMOS (private painter preserves A5)
    bsr.l m21_public_ctx
    movea.l a0,a4
    tst.l d3
    beq.w g5b2_poison
g5b2_paint_next:
    ifd M21_G5B3A
    addq.l #1,G5B3A_POS(a3)
    cmpi.l #64,G5B3A_POS(a3)
    else
    addq.l #1,G5B2_IDX(a3)
    cmpi.l #64,G5B2_IDX(a3)
    endc
    ifd M21_G5B3A
    blo.w g5b2_paint_loop
    else
    blo.s g5b2_paint_loop
    endc
    bra.s g5b2_success

g5b2_empty:
g5b2_restore_only:
    bsr.w g5b2_restore_if_old
    tst.l d0
    beq.s g5b2_poison
g5b2_success:
    move.l #1,G5B2_RESULT(a3)
    bra.s g5b2_exit
g5b2_alias_alloc:
    ; Broken allocator returned a currently owned bitmap. Never free it.
    clr.l (a3)
    bra.s g5b2_exit
g5b2_poison:
    move.l #1,G5B2_POISON(a4)
g5b2_exit:
    ifd M21_G5B3B2
    move.l G5B3B2_NEW(a3),d0
    or.l G5B3B2_NEW+4(a3),d0
    beq.s g5b2_no_variant_rollback
    bsr.l g5b3b2_rollback
g5b2_no_variant_rollback:
    endc
    ; Free only uncommitted local snapshot, after all copies waited.
    tst.l (a3)
    beq.s g5b2_exit_list
    movea.l M21_GFX(a4),a6
    movea.l a3,a0
    bsr.w g5b2_free_snap
g5b2_exit_list:
    move.l G5B2_LIST(a3),d0
    beq.s g5b2_exit_regs
    movea.l d0,a1
    move.l #G5B2_LISTSIZE,d0
    movea.l 4.w,a6
    jsr -210(a6)
g5b2_exit_regs:
    move.l G5B2_RESULT(a3),d3
    lea G5B2_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a6
    moveq #0,d2
    rts

g5b2_current_slot:
    move.l G5B2_IDX(a3),d0
    lsl.l #5,d0
    lea G5B1_SLOTS(a4,d0.l),a2
    rts
g5b2_entry:
    move.l G5B2_IDX(a3),d0
    mulu.w #G5B2_ENTRY,d0
    movea.l G5B2_LIST(a3),a1
    adda.l d0,a1
    rts
g5b2_slot_live:
    movea.l M21_BOB_BASE(a4),a6
    lea G5B2_EPOCH(a3),a1
    jsr DPF_BOB_READ_ENTRY(a6)
    tst.l d3
    beq.s g5b2_slot_no
    tst.l G5B2_EPOCH+4(a3)
    bne.s g5b2_slot_no
    move.l G5B2_EPOCH(a3),d0
    cmp.l G5B1_EPOCH(a2),d0
    bne.s g5b2_slot_no
    moveq #0,d0
    move.w (a2),d0
    lea G5B1_STAMP(a2),a1
    bsr.l g5b1_stamp_body+G5B1_STAMP_VERIFY
    rts
g5b2_slot_no:
    moveq #0,d3
    rts

; Old record validated against current detached bitmap/generation.
g5b2_validate_old:
    move.l (a0),d0
    cmp.l 32(a0),d0
    bne.w g5b2_validate_no
    move.l 12(a0),d0
    cmp.l 36(a0),d0
    bne.w g5b2_validate_no
    tst.l d0
    ble.w g5b2_validate_no
    move.l 4(a0),d1
    bmi.w g5b2_validate_no
    move.l d1,d2
    andi.l #15,d2
    bne.w g5b2_validate_no
    add.l d1,d0
    bvs.w g5b2_validate_no
    cmp.l 36(a4),d0
    bhi.w g5b2_validate_no
    move.l 16(a0),d0
    cmp.l 40(a0),d0
    bne.w g5b2_validate_no
    tst.l d0
    ble.w g5b2_validate_no
    move.l 8(a0),d1
    bmi.w g5b2_validate_no
    add.l d1,d0
    bvs.w g5b2_validate_no
    cmp.l 40(a4),d0
    bhi.w g5b2_validate_no
    move.l 44(a0),d0
    cmp.l 44(a4),d0
    bne.w g5b2_validate_no
    movea.l G5B2_DST(a3),a2
    move.l (a2),d0
    cmp.l 20(a0),d0
    bne.s g5b2_validate_no
    move.l 28(a2),d0
    cmp.l 24(a0),d0
    bne.s g5b2_validate_no
    lea 32(a0),a2
    bra.s g5b2_validate_new
g5b2_validate_no:
    moveq #0,d0
    rts
; A2 compact descriptor. Validate plane geometry and all disjoint surfaces.
g5b2_validate_new:
    movem.l d2-d7/a0-a3/a6,-(sp)
    bsr.l m21t_meta
    tst.l d0
    beq.w g5b2_validate_end
    movea.l (a2),a0
    lea 8(a0),a0
    move.l 12(a2),d7
    subq.l #1,d7
    movea.l 4.w,a6
    cmpi.w #534,16(a6)
    bhs.s g5b2_check_chip
    moveq #0,d0
    bra.w g5b2_validate_end
g5b2_check_chip:
    movea.l (a0)+,a1
    move.l a0,-(sp)
    move.l a1,d4
    jsr -534(a6)
    btst #1,d0
    beq.w g5b2_check_chip_bad
    add.l 24(a2),d4
    subq.l #1,d4
    movea.l d4,a1
    jsr -534(a6)
    btst #1,d0
    beq.w g5b2_check_chip_bad
    movea.l (sp)+,a0
    dbf d7,g5b2_check_chip
    movea.l (a2),a0
    lea 8(a0),a1
    move.l 12(a2),d6
    subq.l #1,d6
g5b2_self_outer:
    tst.l d6
    beq.s g5b2_self_ok
    move.l (a1)+,d0
    move.l d0,d1
    add.l 24(a2),d1
    movea.l a1,a0
    move.l d6,d3
    subq.l #1,d3
g5b2_self_inner:
    move.l (a0)+,d2
    cmp.l d1,d2
    bhs.s g5b2_self_next
    add.l 24(a2),d2
    cmp.l d2,d0
    blo.w g5b2_validate_bad
g5b2_self_next:
    dbf d3,g5b2_self_inner
    subq.l #1,d6
    bra.s g5b2_self_outer
g5b2_self_ok:
    lea M21DB_DESC1(a4),a3
    bsr.l m21db_disjoint
    tst.l d0
    beq.w g5b2_validate_end
    lea M21DB_DESC1ALT(a4),a3
    bsr.l m21db_disjoint
    tst.l d0
    beq.w g5b2_validate_end
    lea M21DB_STAGE2(a4),a3
    bsr.l m21db_disjoint
    tst.l d0
    beq.w g5b2_validate_end
    lea M21DB_DESC2(a4),a3
    bsr.l m21db_disjoint
    tst.l d0
    beq.w g5b2_validate_end
    lea M21DB_DESC2ALT(a4),a3
    bsr.l m21db_disjoint
    tst.l d0
    beq.w g5b2_validate_end
    lea G5B2_SNAP(a4),a3
    moveq #1,d7
g5b2_other_snap:
    tst.l (a3)
    beq.s g5b2_other_next
    lea 32(a3),a0
    cmpa.l a0,a2
    beq.s g5b2_other_next
    move.l a3,-(sp)
    movea.l a0,a3
    bsr.l m21db_disjoint
    movea.l (sp)+,a3
    tst.l d0
    beq.w g5b2_validate_end
g5b2_other_next:
    lea G5B2_REC(a3),a3
    dbf d7,g5b2_other_snap
    moveq #1,d0
    bra.s g5b2_validate_end
g5b2_check_chip_bad:
    addq.l #4,sp
g5b2_validate_bad:
    moveq #0,d0
g5b2_validate_end:
    movem.l (sp)+,d2-d7/a0-a3/a6
    rts

g5b2_restore_if_old:
    movea.l G5B2_OLD(a3),a2
    tst.l (a2)
    beq.s g5b2_restore_ok
    moveq #1,d7
    bsr.w g5b2_copy
    tst.l d0
    beq.s g5b2_restore_out
    bsr.w g5b2_mark
    movea.l a2,a0
    bsr.w g5b2_free_snap
g5b2_restore_ok:
    moveq #1,d0
g5b2_restore_out:
    rts

; A2 snapshot record, D7 0 capture/1 restore. Preserve A2/A3/A4.
g5b2_copy:
    movem.l d2-d7/a0-a3,-(sp)
    movea.l M21_GFX(a4),a6
    jsr -228(a6)
    movea.l G5B2_DST(a3),a0
    movea.l (a0),a0
    movea.l (a2),a1
    move.l 4(a2),d0
    move.l 8(a2),d1
    moveq #0,d2
    moveq #0,d3
    tst.l d7
    beq.s g5b2_copy_args
    exg a0,a1
    exg d0,d2
    exg d1,d3
g5b2_copy_args:
    move.l 12(a2),d4
    move.l 16(a2),d5
    move.l #$c0,d6
    move.l d0,-(sp)
    move.l 44(a4),d0
    moveq #1,d7
    lsl.l d0,d7
    subq.l #1,d7
    move.l (sp)+,d0
    suba.l a2,a2
    jsr -30(a6)
    move.l d0,d7
    jsr -228(a6)
    moveq #0,d0
    cmp.l 44(a4),d7
    bne.s g5b2_copy_out
    moveq #1,d0
g5b2_copy_out:
    movem.l (sp)+,d2-d7/a0-a3
    rts
g5b2_mark:
    move.l 4(a2),d0
    move.l 8(a2),d1
    move.l 12(a2),d2
    move.l 16(a2),d3
    bsr.l m21f_mark_size
    rts
