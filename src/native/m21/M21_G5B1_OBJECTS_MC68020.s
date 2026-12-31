; AGA_NATIVE_MIN_CPU: MC68020
; Per-owner CPU-only persistent PF1 metadata, no drawing.
; 32-byte slot: UWORD bank (0 inactive), image, SWORD x,y,
; four LONGs stamp (pointer identity only, generation, list head, size),
; LONG notification epoch, reserved LONG. Never dereference saved pointer.
    include "m21_g5b1_stamp.inc"
G5B1_SLOTS equ 860
G5B1_SLOT_BYTES equ 32
G5B1_STAMP equ 8
G5B1_EPOCH equ 24

; D0 ID -> A2 slot, A4 owner or A2=0. Only current live DPF context.
g5b1_slot:
    suba.l a2,a2
    cmpi.l #1,d0
    blo.s g5b1_slot_out
    cmpi.l #64,d0
    bhi.s g5b1_slot_out
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.s g5b1_slot_out
    cmpi.l #3,(a0)
    bne.s g5b1_slot_out
    movea.l a0,a4
    subq.l #1,d0
    lsl.l #5,d0
    lea G5B1_SLOTS(a4,d0.l),a2
g5b1_slot_out:
    rts

; D3=image; A3=Y,X,N. Instructions preserve all D registers like prior
; DPF refusal; consume exactly 12 bytes even on invalid input.
m21_g5b1_set:
    movem.l d0-d7/a0-a2/a4-a6,-(sp)
    lea -48(sp),sp
    move.l d3,32(sp)
    move.l (a3)+,36(sp)
    move.l (a3)+,40(sp)
    move.l (a3)+,44(sp)
    cmpi.l #1,d3
    blo.w g5b1_set_out
    cmpi.l #4096,d3
    bhi.w g5b1_set_out
    move.l 36(sp),d0
    ext.l d0
    cmp.l 36(sp),d0
    bne.w g5b1_set_out
    move.l 40(sp),d0
    ext.l d0
    cmp.l 40(sp),d0
    bne.w g5b1_set_out
    bsr.l m21_bob_check
    tst.l d0
    beq.w g5b1_set_out
    cmpi.l #1,M21A36D_SELECT(a4)
    bne.w g5b1_set_out
    move.l d0,d7
    move.l 44(sp),d0
    bsr.l g5b1_slot
    cmpa.w #0,a2
    beq.w g5b1_set_out
    movea.l M21_BOB_BASE(a4),a6
    lea DPF_BOB_BANK_ACTIVE_STATE(a6),a1
    move.l (a1),d6
    cmpi.l #5,d6
    blo.w g5b1_set_out
    cmpi.l #65535,d6
    bhi.w g5b1_set_out
    move.l 8(a1),d0
    cmp.l $5ea(a5),d0
    bne.w g5b1_set_out
    move.l d6,d0
    lea 0(sp),a1
    bsr.l g5b1_stamp_body+G5B1_STAMP_CAPTURE
    tst.l d3
    beq.w g5b1_set_out
    ; Ensure selected shadow still denotes the actual current bank.
    move.l (sp),d0
    cmp.l DPF_BOB_BANK_ACTIVE_STATE+4(a6),d0
    bne.w g5b1_set_out
    ; Validated directory bounds from stamp; only inspect image ID/depth.
    ; Rendering geometry remains checked by G5B2 before any future DMA.
    movea.l (sp),a0
    cmpi.w #40,10(a0)
    bne.w g5b1_set_out
    cmpi.l #32,12(a0)
    bne.w g5b1_set_out
    moveq #0,d1
    move.w 8(a0),d1
    subq.w #1,d1
    lea 32(a0),a0
    move.l 32(sp),d0
g5b1_set_scan:
    cmp.w (a0),d0
    beq.s g5b1_set_found
    lea 40(a0),a0
    dbf d1,g5b1_set_scan
    bra.w g5b1_set_out
g5b1_set_found:
    moveq #0,d0
    move.w 6(a0),d0
    beq.w g5b1_set_out
    cmp.l d7,d0
    bhi.w g5b1_set_out
    ; Reuse existing notification owner and Close/End lifecycle. Arming
    ; never allocates Chip; record only after the stable epoch is read.
    jsr DPF_BOB_ARM_ENTRY(a6)
    tst.l d3
    beq.s g5b1_set_out
    move.l #1,M21_BOB_USED(a4)
    lea 16(sp),a1
    jsr DPF_BOB_READ_ENTRY(a6)
    tst.l d3
    beq.s g5b1_set_out
    tst.l 20(sp)
    bne.s g5b1_set_out
    ; Publish bank LAST (no partial update on refusal).
    move.w 34(sp),2(a2)
    move.w 42(sp),4(a2)
    move.w 38(sp),6(a2)
    move.l (sp),8(a2)
    move.l 4(sp),12(a2)
    move.l 8(sp),16(a2)
    move.l 12(sp),20(a2)
    move.l 16(sp),24(a2)
    clr.l 28(a2)
    move.w d6,(a2)
g5b1_set_out:
    lea 48(sp),sp
    movem.l (sp)+,d0-d7/a0-a2/a4-a6
    rts

m21_g5b1_off:
    movem.l d0-d3/a0-a2/a4,-(sp)
    move.l d3,d0
    bsr.l g5b1_slot
    cmpa.w #0,a2
    beq.s g5b1_off_out
    clr.w (a2)
g5b1_off_out:
    movem.l (sp)+,d0-d3/a0-a2/a4
    rts

m21_g5b1_x:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #4,d7
    bra.s g5b1_read
m21_g5b1_y:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #6,d7
    bra.s g5b1_read
m21_g5b1_i:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #2,d7
g5b1_read:
    lea -8(sp),sp
    move.l d3,d0
    bsr.l g5b1_slot
    cmpa.w #0,a2
    beq.s g5b1_read_bad
    tst.w (a2)
    beq.s g5b1_read_bad
    tst.l M21_BOB_USED(a4)
    beq.s g5b1_read_bad
    movea.l M21_BOB_BASE(a4),a6
    cmpa.w #0,a6
    beq.s g5b1_read_bad
    lea (sp),a1
    jsr DPF_BOB_READ_ENTRY(a6)
    tst.l d3
    beq.s g5b1_read_bad
    tst.l 4(sp)
    bne.s g5b1_read_bad
    move.l (sp),d0
    cmp.l G5B1_EPOCH(a2),d0
    bne.s g5b1_read_bad
    moveq #0,d0
    move.w (a2),d0
    lea G5B1_STAMP(a2),a1
    bsr.l g5b1_stamp_body+G5B1_STAMP_VERIFY
    tst.l d3
    beq.s g5b1_read_bad
    move.w (a2,d7.l),d3
    ext.l d3
    bra.s g5b1_read_out
g5b1_read_bad:
    move.l #-32769,d3
g5b1_read_out:
    lea 8(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; G5A2 exact checked release contract, extended only after success.
m21_g5b1_free:
    movem.l d0-d3/a0-a2/a4,-(sp)
    cmpi.l #5,d3
    blo.w g5b1_free_out
    cmpi.l #65535,d3
    bhi.w g5b1_free_out
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.w g5b1_free_out
    cmpi.l #3,(a0)
    bne.w g5b1_free_out
    movea.l M21_GFX(a0),a4
    cmpa.w #0,a4
    beq.s g5b1_free_out
    movea.l M21_BOB_BASE(a0),a1
    cmpa.w #0,a1
    beq.s g5b1_free_out
    move.l DPF_BOB_P2B_OWNER(a1),d0
    beq.s g5b1_free_owner
    cmp.l a5,d0
    bne.s g5b1_free_out
g5b1_free_owner:
    lea DPF_BOB_BANK_ACTIVE_STATE(a1),a2
    cmp.l (a2),d3
    bne.s g5b1_free_release
    move.l 8(a2),d0
    beq.s g5b1_free_out
    cmp.l $5ea(a5),d0
    bne.s g5b1_free_out
g5b1_free_release:
    move.l a0,-(sp)
    move.l d3,-(sp)
    jsr DPF_BOB_P2B_BANK_FREE(a1)
    move.l (sp)+,d0
    movea.l (sp)+,a0
    tst.l d3
    beq.s g5b1_free_out
    cmp.l (a2),d0
    bne.s g5b1_free_scan_prepare
    clr.l (a2)
    clr.l 4(a2)
    clr.l 8(a2)
g5b1_free_scan_prepare:
    lea G5B1_SLOTS(a0),a0
    moveq #63,d1
g5b1_free_scan:
    cmp.w (a0),d0
    bne.s g5b1_free_next
    clr.w (a0)
g5b1_free_next:
    lea G5B1_SLOT_BYTES(a0),a0
    dbf d1,g5b1_free_scan
g5b1_free_out:
    movem.l (sp)+,d0-d3/a0-a2/a4
    rts

g5b1_stamp_body:
    incbin "m21_g5b1_stamp.bin"
