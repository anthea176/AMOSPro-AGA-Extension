; AGA_NATIVE_MIN_CPU: MC68020
; Owner-local orientation metadata and exact Chip variants. No hotspot shift:
; DPF X/Y remain top-left in all four modes. No mono-PF state.
G5B3B2_MODES equ 4164
G5B3B2_CACHE equ 4228
G5B3B2_REC equ 64
; record: block,size,bank/image,mode,stamp[4],epoch,source,mask,
; width,height,stride,depth,plane bytes. Block zero = no ownership.
m21_g5b3b2_flip:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    move.l (a3)+,d6
    cmpi.l #3,d7
    bhi.s g5b3b2_flip_no
    cmpi.l #1,d6
    blo.s g5b3b2_flip_no
    cmpi.l #64,d6
    bhi.s g5b3b2_flip_no
    bsr.l g5b3a_context
    tst.l d0
    beq.s g5b3b2_flip_no
    move.l d6,d3
    bsr.l m21_g5b1_i
    tst.l d3
    ble.s g5b3b2_flip_no
    subq.l #1,d6
    move.b d7,G5B3B2_MODES(a4,d6.l)
    moveq #1,d3
    bra.s g5b3b2_flip_out
g5b3b2_flip_no:
    moveq #0,d3
g5b3b2_flip_out:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; A2 cache record, A4 owner. Free only owned exact block, after WaitBlit.
g5b3b2_free_record:
    tst.l (a2)
    beq.s g5b3b2_free_record_out
    movem.l d0-d1/a0-a1/a6,-(sp)
    movea.l M21_GFX(a4),a6
    cmpa.w #0,a6
    beq.s g5b3b2_free_record_exec
    jsr -228(a6)
g5b3b2_free_record_exec:
    movea.l (a2),a1
    move.l 4(a2),d0
    clr.l (a2)
    clr.l 4(a2)
    movea.l 4.w,a6
    jsr -210(a6)
    movem.l (sp)+,d0-d1/a0-a1/a6
g5b3b2_free_record_out:
    rts

; Scope retirement: same source hook as G5B2, preserve incoming A0.
g5b3b2_free_prepare:
    movem.l d0-d7/a0-a6,-(sp)
    movea.l a0,a4
    lea G5B3B2_CACHE(a4),a2
    moveq #63,d7
g5b3b2_retire_loop:
    bsr.w g5b3b2_free_record
    lea G5B3B2_REC(a2),a2
    dbf d7,g5b3b2_retire_loop
    movem.l (sp)+,d0-d7/a0-a6
    bra.l g5b2_free_prepare

; Purge obsolete private variants outside callbacks. No saved bank pointer
; is dereferenced. Fresh descriptor identity is checked again on cache hit.
g5b3b2_sweep:
    movem.l d0-d7/a0-a6,-(sp)
    subq.l #8,sp
    moveq #0,d5
    movea.l M21_BOB_BASE(a4),a6
    cmpa.w #0,a6
    beq.s g5b3b2_sweep_start
    movea.l sp,a1
    jsr DPF_BOB_READ_ENTRY(a6)
    moveq #0,d5
    tst.l d3
    beq.s g5b3b2_sweep_start
    tst.l 4(sp)
    bne.s g5b3b2_sweep_start
    move.l (sp),d6
    moveq #1,d5
g5b3b2_sweep_start:
    lea G5B3B2_CACHE(a4),a2
    lea G5B1_SLOTS(a4),a3
    moveq #0,d7
g5b3b2_sweep_loop:
    tst.l (a2)
    beq.s g5b3b2_sweep_next
    tst.l d5
    beq.s g5b3b2_sweep_drop
    tst.w (a3)
    beq.s g5b3b2_sweep_drop
    moveq #0,d0
    move.b G5B3B2_MODES(a4,d7.l),d0
    cmp.l 12(a2),d0
    bne.s g5b3b2_sweep_drop
    cmp.l 32(a2),d6
    bne.s g5b3b2_sweep_drop
    move.l (a3),d0
    cmp.l 8(a2),d0
    bne.s g5b3b2_sweep_drop
    lea 8(a3),a0
    lea 16(a2),a1
    moveq #4,d1
g5b3b2_sweep_stamp:
    move.l (a0)+,d0
    cmp.l (a1)+,d0
    bne.s g5b3b2_sweep_drop
    dbf d1,g5b3b2_sweep_stamp
    bra.s g5b3b2_sweep_next
g5b3b2_sweep_drop:
    bsr.w g5b3b2_free_record
g5b3b2_sweep_next:
    lea G5B3B2_REC(a2),a2
    lea G5B1_SLOT_BYTES(a3),a3
    addq.l #1,d7
    cmpi.l #64,d7
    blo.s g5b3b2_sweep_loop
    addq.l #8,sp
    movem.l (sp)+,d0-d7/a0-a6
    rts

; Preserve instruction ABI. Original G5B1 Free owns bank validation and
; slot invalidation; afterwards retire variants whose registration is gone.
m21_g5b3b2_bank_free:
    movem.l d0-d7/a0-a6,-(sp)
    bsr.l m21_g5b1_free
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.s g5b3b2_bank_free_out
    cmpi.l #3,(a0)
    bne.s g5b3b2_bank_free_out
    movea.l a0,a4
    bsr.w g5b3b2_sweep
g5b3b2_bank_free_out:
    movem.l (sp)+,d0-d7/a0-a6
    rts

; Prepare all visible nonzero-mask entries AFTER source staging/resolution;
; no bank staging or page mutation here. Reuse descriptors, unchanged XY.
g5b3b2_prepare_all:
    clr.l G5B2_IDX(a3)
g5b3b2_prepare_loop:
    bsr.w g5b2_entry
    tst.l (a1)
    beq.s g5b3b2_prepare_next
    tst.l 60(a1)
    beq.s g5b3b2_prepare_next
    bsr.w g5b3b2_variant
    tst.l d0
    beq.s g5b3b2_prepare_out
g5b3b2_prepare_next:
    addq.l #1,G5B2_IDX(a3)
    cmpi.l #64,G5B2_IDX(a3)
    blo.s g5b3b2_prepare_loop
    moveq #1,d0
g5b3b2_prepare_out:
    rts

; A1 validated entry, A3 frame, A4 owner. Only D0 result; replace pointers
; in the private entry, never in the AGBO bank. Cache identity includes
; complete stamp and epoch, bank/image, geometry, original pointers, mode.
g5b3b2_variant:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a1,a5
    move.l G5B2_IDX(a3),d0
    moveq #0,d5
    move.b G5B3B2_MODES(a4,d0.l),d5
    beq.w g5b3b2_variant_yes
    lsl.l #5,d0
    lea G5B1_SLOTS(a4,d0.l),a6
    add.l d0,d0
    lea G5B3B2_CACHE(a4,d0.l),a2
    tst.l (a2)
    beq.w g5b3b2_variant_miss
    cmp.l 12(a2),d5
    bne.w g5b3b2_variant_miss
    move.l (a6),d0
    cmp.l 8(a2),d0
    bne.w g5b3b2_variant_miss
    lea 8(a6),a0
    lea 16(a2),a1
    moveq #4,d1
g5b3b2_variant_stamp:
    move.l (a0)+,d0
    cmp.l (a1)+,d0
    bne.s g5b3b2_variant_miss
    dbf d1,g5b3b2_variant_stamp
    movea.l a5,a0
    lea 36(a2),a1
    moveq #6,d1
g5b3b2_variant_geometry:
    move.l (a0)+,d0
    cmp.l (a1)+,d0
    bne.s g5b3b2_variant_miss
    dbf d1,g5b3b2_variant_geometry
    bra.w g5b3b2_variant_publish
g5b3b2_variant_miss:
    bsr.w g5b3b2_free_record
    move.l 20(a5),d4
    move.l 24(a5),d6
    mulu.l d4,d6
    tst.l 4(a5)
    beq.s g5b3b2_variant_alloc
    move.l (a5),d0
    add.l d6,d0
    bcs.w g5b3b2_variant_no
    cmp.l 4(a5),d0
    bne.w g5b3b2_variant_no
    add.l 24(a5),d6
    bcs.w g5b3b2_variant_no
    addq.l #1,d4
g5b3b2_variant_alloc:
    movea.l (a5),a0
    move.l 8(a5),d0
    move.l 12(a5),d1
    movea.l 4.w,a6
    bsr.l g5b3b2_orientation+G5B3B2_CHIP_ENTRY
    tst.l d3
    beq.w g5b3b2_variant_no
    move.l a1,(a2)
    move.l d7,4(a2)
    move.l d5,12(a2)
    move.l G5B2_IDX(a3),d0
    lsl.l #5,d0
    lea G5B1_SLOTS(a4,d0.l),a6
    move.l (a6),8(a2)
    lea 8(a6),a0
    lea 16(a2),a1
    moveq #4,d1
g5b3b2_variant_save_stamp:
    move.l (a0)+,(a1)+
    dbf d1,g5b3b2_variant_save_stamp
    movea.l a5,a0
    lea 36(a2),a1
    moveq #6,d1
g5b3b2_variant_save_geometry:
    move.l (a0)+,(a1)+
    dbf d1,g5b3b2_variant_save_geometry
    move.l G5B2_IDX(a3),d0
    lea G5B3B2_NEW(a3),a0
    cmpi.l #32,d0
    blo.s g5b3b2_variant_mark
    addq.l #4,a0
g5b3b2_variant_mark:
    move.l (a0),d1
    bset d0,d1
    move.l d1,(a0)
g5b3b2_variant_publish:
    move.l (a2),d0
    move.l d0,(a5)
    tst.l 4(a5)
    beq.s g5b3b2_variant_yes
    move.l 20(a5),d1
    mulu.l 24(a5),d1
    add.l d1,d0
    move.l d0,4(a5)
g5b3b2_variant_yes:
    moveq #1,d0
    bra.s g5b3b2_variant_out
g5b3b2_variant_no:
    moveq #0,d0
g5b3b2_variant_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Roll back ONLY cache allocations made by this failed attempt, regardless
; of where the failure occurred. Older valid variants remain reusable.
g5b3b2_rollback:
    tst.l G5B2_RESULT(a3)
    bne.s g5b3b2_rollback_out
    movem.l d0-d7/a0-a2,-(sp)
    lea G5B3B2_CACHE(a4),a2
    moveq #0,d7
g5b3b2_rollback_loop:
    move.l G5B3B2_NEW(a3),d1
    cmpi.l #32,d7
    blo.s g5b3b2_rollback_bit
    move.l G5B3B2_NEW+4(a3),d1
g5b3b2_rollback_bit:
    btst d7,d1
    beq.s g5b3b2_rollback_next
    bsr.w g5b3b2_free_record
g5b3b2_rollback_next:
    lea G5B3B2_REC(a2),a2
    addq.l #1,d7
    cmpi.l #64,d7
    blo.s g5b3b2_rollback_loop
    movem.l (sp)+,d0-d7/a0-a2
g5b3b2_rollback_out:
    rts
    include "m21_g5b3b2_orientation.inc"
g5b3b2_orientation:
    incbin "m21_g5b3b2_orientation.bin"
