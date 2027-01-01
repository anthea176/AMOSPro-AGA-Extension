; AGA_NATIVE_MIN_CPU: MC68020
; DPF PF1 DB only. Source-verified historical pure validator/repacker.
; Frame first 36 bytes = P1e repack descriptor, all longs.
    include "m21_g5b4_symbols.inc"
G5B4_SRC equ 0
G5B4_SIZE equ 4
G5B4_DST equ 8
G5B4_CAP equ 12
G5B4_FIRST equ 16
G5B4_LAST equ 20
G5B4_W equ 24
G5B4_H equ 28
G5B4_DEPTH equ 32
G5B4_BANK equ 36
G5B4_OWNER equ 40
G5B4_BASE equ 44
G5B4_HEAD equ 48
G5B4_OLD equ 52
G5B4_NEW equ 56
G5B4_DETACHED equ 60
G5B4_GEN equ 64
G5B4_LINK equ 68
G5B4_EPOCH equ 72
G5B4_EPOCH_BAD equ 76
G5B4_ARMED equ 80
G5B4_SHADOW equ 84
G5B4_FRAME equ 88

m21_g5b4_del:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -G5B4_FRAME(sp),sp
    move.l d3,G5B4_LAST(sp)
    move.l (a3)+,G5B4_FIRST(sp)
    move.l (a3)+,G5B4_BANK(sp)
    clr.l G5B4_W(sp)
    clr.l G5B4_H(sp)
    clr.l G5B4_DEPTH(sp)
    tst.l d3
    beq.w g5b4_refuse_early
    bra.w g5b4_begin
m21_g5b4_ins:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -G5B4_FRAME(sp),sp
    move.l d3,G5B4_DEPTH(sp)
    move.l (a3)+,G5B4_H(sp)
    move.l (a3)+,G5B4_W(sp)
    move.l (a3)+,G5B4_FIRST(sp)
    move.l (a3)+,G5B4_BANK(sp)
    clr.l G5B4_LAST(sp)
    cmpi.l #4096,G5B4_W(sp)
    bhi.w g5b4_refuse_early
    cmpi.l #4096,G5B4_H(sp)
    bhi.w g5b4_refuse_early
g5b4_begin:
    clr.l G5B4_NEW(sp)
    clr.l G5B4_DETACHED(sp)
    clr.l G5B4_DST(sp)
    clr.l G5B4_CAP(sp)
    clr.l G5B4_SHADOW(sp)
    bsr.w g5b4_guard
    tst.l d0
    beq.w g5b4_refuse_early
    movea.l sp,a2
    move.l a4,G5B4_OWNER(a2)
    move.l M21_BOB_BASE(a4),G5B4_BASE(a2)
    move.l M21_BOB_USED(a4),G5B4_ARMED(a2)
    tst.l G5B4_ARMED(a2)
    beq.w g5b4_unarmed
    lea G5B4_EPOCH(a2),a1
    movea.l G5B4_BASE(a2),a6
    jsr DPF_BOB_READ_ENTRY(a6)
    tst.l d3
    beq.w g5b4_fail
    tst.l G5B4_EPOCH_BAD(a2)
    bne.w g5b4_fail
g5b4_unarmed:
    move.l G5B4_BANK(a2),d0
    cmpi.l #5,d0
    blo.w g5b4_fail
    cmpi.l #65535,d0
    bhi.w g5b4_fail
    move.l $5ea(a5),G5B4_HEAD(a2)
    move.l G5B4_HEAD(a2),d0
    bsr.w g5b4_map
    tst.l d0
    beq.w g5b4_fail
    move.l G5B4_BANK(a2),d0
    dc.w $fe11,$f700,$031d ; Bnk.GetAdr
    move.l a0,G5B4_SRC(a2)
    move.l a0,d0
    cmpi.l #24,d0
    blo.w g5b4_fail
    sub.l #24,d0
    move.l d0,G5B4_OLD(a2)
    bsr.w g5b4_map
    tst.l d0
    beq.w g5b4_fail
    move.l G5B4_OLD(a2),d0
    addi.l #23,d0
    bcs.w g5b4_fail
    ; map end byte via TypeOfMem (may be odd).
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -534(a6)
    tst.l d0
    beq.w g5b4_fail
    move.l G5B4_BANK(a2),d3
    movea.l G5B4_SRC(a2),a0
    movea.l G5B4_BASE(a2),a6
    jsr G5B4_VALIDATE(a6)
    tst.l d3
    beq.w g5b4_fail
    movea.l G5B4_SRC(a2),a0
    move.l 20(a0),G5B4_SIZE(a2)
    move.l 24(a0),G5B4_GEN(a2)
    movea.l a2,a0
    jsr G5B4_REPACK(a6)
    tst.l d3
    beq.w g5b4_fail
    move.l d3,G5B4_CAP(a2)
    lea G5B4_DETACHED(a2),a0
    move.l d3,d0
    addi.l #16,d0
    move.l #$10001,d1
    movea.l G5B4_OLD(a2),a1
    btst #1,13(a1)
    beq.w g5b4_allocate
    addq.l #2,d1
g5b4_allocate:
    dc.w $fe11,$f700,$005b ; Lst.Cree
    tst.l d0
    beq.w g5b4_fail
    move.l a1,d0
    beq.w g5b4_fail
    move.l a1,G5B4_NEW(a2)
    bsr.w g5b4_recheck
    tst.l d0
    beq.w g5b4_fail
    ; Revalidate the source fully after allocation before reading it.
    move.l G5B4_BANK(a2),d3
    movea.l G5B4_SRC(a2),a0
    movea.l G5B4_BASE(a2),a6
    jsr G5B4_VALIDATE(a6)
    tst.l d3
    beq.w g5b4_fail
    movea.l G5B4_NEW(a2),a1
    move.l G5B4_BANK(a2),8(a1)
    movea.l G5B4_OLD(a2),a0
    move.l 12(a0),12(a1)
    move.l 16(a0),16(a1)
    move.l 20(a0),20(a1)
    lea 24(a1),a0
    move.l a0,G5B4_DST(a2)
    movea.l a2,a0
    jsr G5B4_REPACK(a6)
    cmp.l G5B4_CAP(a2),d3
    bne.w g5b4_fail
    ; Validate the entire detached candidate, including empty AGBO.
    movea.l G5B4_DST(a2),a0
    move.l G5B4_BANK(a2),d3
    jsr G5B4_VALIDATE(a6)
    tst.l d3
    beq.w g5b4_fail
    ; Resolve the exact predecessor link (bounded, mapped, aligned).
    move.l G5B4_HEAD(a2),G5B4_LINK(a2)
    move.l #65536,d7
g5b4_find:
    move.l G5B4_LINK(a2),d0
    bsr.w g5b4_map
    tst.l d0
    beq.w g5b4_fail
    movea.l G5B4_LINK(a2),a0
    move.l (a0),d0
    cmp.l G5B4_OLD(a2),d0
    beq.w g5b4_found
    move.l d0,G5B4_LINK(a2)
    subq.l #1,d7
    bne.w g5b4_find
    bra.w g5b4_fail
g5b4_found:
    movea.l G5B4_BASE(a2),a6
    move.l DPF_BOB_P2B_OWNER(a6),d0
    beq.w g5b4_orientation_ok
    cmp.l a5,d0
    bne.w g5b4_fail
g5b4_orientation_ok:
    lea DPF_BOB_BANK_ACTIVE_STATE(a6),a0
    move.l G5B4_BANK(a2),d0
    cmp.l (a0),d0
    bne.w g5b4_release
    move.l G5B4_SRC(a2),d0
    cmp.l 4(a0),d0
    bne.w g5b4_fail
    move.l G5B4_HEAD(a2),d0
    cmp.l 8(a0),d0
    bne.w g5b4_fail
    move.l a0,G5B4_SHADOW(a2)
g5b4_release:
    ; LAST fallible operation. Exact owned registry/variant release, never
    ; erase DATA. No allocation or return-to-AMOS between release and splice.
    movea.l G5B4_OWNER(a2),a4
    movea.l M21_GFX(a4),a4
    move.l G5B4_BANK(a2),d3
    jsr DPF_BOB_P2B_BANK_FREE(a6)
    tst.l d3
    beq.w g5b4_fail
    movea.l G5B4_OLD(a2),a0
    movea.l G5B4_NEW(a2),a1
    move.l (a0),(a1)
    movea.l G5B4_LINK(a2),a4
    move.l a1,(a4)
    clr.l (a0)
    move.l a0,G5B4_DETACHED(a2)
    move.l G5B4_SHADOW(a2),d0
    beq.w g5b4_notify
    movea.l d0,a0
    move.l G5B4_DST(a2),4(a0)
g5b4_notify:
    dc.w $fe11,$f700,$0333 ; Bnk.Change while old detached node still alive
    lea G5B4_DETACHED(a2),a0
    movea.l G5B4_OLD(a2),a1
    dc.w $fe11,$f700,$005d ; Lst.Del (detached old only)
    ; Resolve current owner afresh after notification, no saved source deref.
    bsr.l m21_public_ctx
    move.l a0,d0
    cmp.l G5B4_OWNER(a2),d0
    bne.w g5b4_success
    cmpi.l #3,(a0)
    bne.w g5b4_success
    movea.l a0,a4
    bsr.l g5b3b2_sweep
g5b4_success:
    moveq #1,d3
    bra.w g5b4_out
g5b4_fail:
    move.l G5B4_NEW(a2),d0
    beq.w g5b4_refuse_early
    lea G5B4_DETACHED(a2),a0
    movea.l d0,a1
    dc.w $fe11,$f700,$005d ; Lst.Del (detached candidate only)
g5b4_refuse_early:
    moveq #0,d3
g5b4_out:
    lea G5B4_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Guard both pages CLEAN and all registrations explicitly Off. No writes.
g5b4_guard:
    bsr.l g5b3a_context
    tst.l d0
    beq.w g5b4_guard_out
    tst.l G5B2_SNAP(a4)
    bne.w g5b4_guard_no
    tst.l G5B2_SNAP+G5B2_REC(a4)
    bne.w g5b4_guard_no
    lea G5B1_SLOTS(a4),a0
    moveq #63,d1
g5b4_slots:
    tst.w (a0)
    bne.w g5b4_guard_no
    lea G5B1_SLOT_BYTES(a0),a0
    dbf d1,g5b4_slots
    moveq #1,d0
g5b4_guard_out:
    rts
g5b4_guard_no:
    moveq #0,d0
    rts

; D0 even non-null pointer. TypeOfMem, as P1e historical transaction.
g5b4_map:
    tst.l d0
    beq.w g5b4_map_no
    btst #0,d0
    bne.w g5b4_map_no
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -534(a6)
    rts
g5b4_map_no:
    moveq #0,d0
    rts

; Recheck live owner/epoch/selection and source identity after allocation.
g5b4_recheck:
    move.l a2,-(sp)
    bsr.w g5b4_guard
    movea.l (sp)+,a2
    tst.l d0
    beq.w g5b4_recheck_no
    cmpa.l G5B4_OWNER(a2),a4
    bne.w g5b4_recheck_no
    move.l M21_BOB_BASE(a4),d0
    cmp.l G5B4_BASE(a2),d0
    bne.w g5b4_recheck_no
    move.l M21_BOB_USED(a4),d0
    cmp.l G5B4_ARMED(a2),d0
    bne.w g5b4_recheck_no
    tst.l d0
    beq.w g5b4_recheck_bank
    subq.l #8,sp
    movea.l sp,a1
    movea.l G5B4_BASE(a2),a6
    jsr DPF_BOB_READ_ENTRY(a6)
    move.l (sp)+,d0
    move.l (sp)+,d1
    tst.l d3
    beq.w g5b4_recheck_no
    tst.l d1
    bne.w g5b4_recheck_no
    cmp.l G5B4_EPOCH(a2),d0
    bne.w g5b4_recheck_no
g5b4_recheck_bank:
    move.l G5B4_HEAD(a2),d0
    cmp.l $5ea(a5),d0
    bne.w g5b4_recheck_no
    move.l G5B4_BANK(a2),d0
    dc.w $fe11,$f700,$031d ; Bnk.GetAdr
    move.l a0,d0
    cmp.l G5B4_SRC(a2),d0
    bne.w g5b4_recheck_no
    move.l 20(a0),d0
    cmp.l G5B4_SIZE(a2),d0
    bne.w g5b4_recheck_no
    move.l 24(a0),d0
    cmp.l G5B4_GEN(a2),d0
    bne.w g5b4_recheck_no
    moveq #1,d0
    rts
g5b4_recheck_no:
    moveq #0,d0
    rts
