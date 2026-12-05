; AGA_NATIVE_MIN_CPU: MC68020
; Real public Swap/Double Buffer through the existing CORE -> LIFE
; relay. 12/13 private discriminants, no token or registry change.
; Classic/armed but unallocated paths execute the exact original
; source bodies. With a live pair, enable is idempotent only; a new
; DBState must be created before the first pair acquisition.
; Live Swap: one named borrow, full typed audit + old strict witness,
; exactly one legacy ChangeScreenBuffer, actual Safe/Disp drain by
; legacy GetMsg helper, explicit witness action2 and complete scan.
; No implicit focus rebind, no IRQ/DMA/stream write, no new allocation.
; After an uncertain successful presentation keep resources pinned.
; Pair10 with DB is not admitted by this live-pair bridge.

DB_ACT equ 0
DB_STATE equ 4
DB_CELL equ 8
DB_ROOT equ 12
DB_PTR equ 16
DB_SB0 equ 20
DB_SB1 equ 24
DB_SAFE equ 28
DB_DISP equ 32
DB_INDEX equ 36
DB_TRIES equ 40
DB_RESULT equ 44
    ifd I3C_RETIRED_DB
DB_KIND equ 48
DB_FIRST equ 52
DB_SECOND equ 124
DB_SIZE equ 196
    else
DB_SIZE equ 48
    endc

s3x_db_entry:
    ifd I3C_FOCUS
    cmpi.l #14,d0
    beq.l s3x_focus_refresh
    endc
    cmpi.l #12,d0
    beq.s s3x_db_public
    cmpi.l #13,d0
    beq.s s3x_db_public
    bra.l DB_OLD_LOW
s3x_db_public:
    movem.l d0-d2/d4-d7/a0-a6,-(sp)
    lea -DB_SIZE(sp),sp
    movea.l sp,a2
    move.l d0,DB_ACT(a2)
    clr.l DB_ROOT(a2)
    clr.l DB_RESULT(a2)
    move.l a5,d0
    move.l #460,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_finish
    move.l 456(a5),DB_STATE(a2)
    move.l DB_STATE(a2),d0
    moveq #40,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_finish
    move.l DB_STATE(a2),d0
    addi.l #DB_STAMP_DELTA,d0
    bcs.w s3x_db_finish
    movea.l d0,a0
    moveq #4,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_finish
    cmpi.l #$53335131,(a0)
    bne.w s3x_db_finish
    move.l DB_STATE(a2),d0
    addi.l #DB_CELL_DELTA,d0
    bcs.w s3x_db_finish
    movea.l d0,a0
    moveq #16,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_finish
    cmpi.l #$41475349,4(a0)
    bne.w s3x_db_finish
    cmpi.l #$00010010,8(a0)
    bne.w s3x_db_finish
    move.l a0,DB_CELL(a2)
    movea.l DB_STATE(a2),a6
    adda.l #DB_ENTER_DELTA,a6
    move.l a6,d0
    moveq #2,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_finish
    moveq #0,d0
    jsr (a6)
    move.l d0,DB_ROOT(a2)
    movea.l DB_CELL(a2),a0
    tst.l d0
    bne.s s3x_db_borrowed
    cmpi.l #1,d1
    bne.w s3x_db_finish
    tst.l (a0)
    bne.w s3x_db_finish
    bra.w s3x_db_classic
s3x_db_borrowed:
    cmp.l (a0),d0
    bne.w s3x_db_finish
    movea.l d0,a4
    cmpa.l 4(a4),a5
    bne.w s3x_db_finish
    movea.l DB_STATE(a2),a0
    cmpa.l 8(a4),a0
    bne.w s3x_db_finish
    move.l (a0),d0
    cmp.l 12(a4),d0
    bne.w s3x_db_finish
    tst.l 1844(a4)
    bmi.w s3x_db_pending
    bne.s s3x_db_live
    tst.l 1676(a4)
    bne.w s3x_db_finish
    tst.l 1656(a4)
    beq.w s3x_db_classic
    cmpi.l #2,1656(a4)
    beq.w s3x_db_classic
    bra.w s3x_db_finish
s3x_db_live:
    cmpi.l #2,1656(a4)
    bne.w s3x_db_finish
    ifd I3C_RETIRED_DB
    move.l 1676(a4),d0
    move.l d0,DB_KIND(a2)
    cmpi.l #4,d0
    beq.s s3x_db_kind_ok
    cmpi.l #10,d0
    bne.w s3x_db_finish
s3x_db_kind_ok:
    clr.l DB_FIRST(a2)
    clr.l DB_SECOND(a2)
    else
    cmpi.l #4,1676(a4)
    bne.w s3x_db_finish
    endc
    move.l 1844(a4),d7
    move.l 1704(a4),d5
    move.l DB_STATE(a2),d0
    addi.l #DB_CACHE_DELTA,d0
    bcs.w s3x_db_finish
    movea.l d0,a3
    moveq #8,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_finish
    bsr.w s3x_db_audit
    cmpi.l #1,d0
    bne.w s3x_db_checked
    ifd I3C_FOCUS
    cmpi.l #4,DB_KIND(a2)
    bne.s s3x_db_focus_done
    movea.l a4,a0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l s3x_focus_refresh
    cmpi.l #1,d0
    bne.w s3x_db_checked
s3x_db_focus_done:
    endc
    bsr.w s3x_db_strict
    cmpi.l #1,d0
    bne.w s3x_db_checked
    ifd I3C_RETIRED_DB
    cmpi.l #10,DB_KIND(a2)
    beq.w s3x_db_snapshot
    endc
    ; A valid lease is either unconsumed or exactly one published bank
    ; ahead of the safe generation. Swap cannot grant another lease.
    move.l 1796(a4),d0
    cmpi.l #1,d0
    beq.s s3x_db_ready
    cmpi.l #2,d0
    bne.w s3x_db_finish
s3x_db_ready:
    cmp.l 1836(a4),d0
    bne.w s3x_db_finish
    subq.l #1,d0
    add.l 1832(a4),d0
    bcs.w s3x_db_finish
    cmp.l 1824(a4),d0
    bne.w s3x_db_finish
    ifd I3C_RETIRED_DB
s3x_db_snapshot:
    endc
    movea.l DB_STATE(a2),a0
    move.l 32(a0),DB_PTR(a2)
    move.l DB_PTR(a2),d0
    moveq #48,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_finish
    movea.l DB_PTR(a2),a0
    tst.l 20(a0)
    bne.w s3x_db_finish
    move.l (a0),DB_SB0(a2)
    move.l 4(a0),DB_SB1(a2)
    move.l 12(a0),DB_SAFE(a2)
    move.l 16(a0),DB_DISP(a2)
    move.l 8(a0),DB_INDEX(a2)
    cmpi.l #1,DB_INDEX(a2)
    bhi.w s3x_db_finish
    bsr.w s3x_db_same
    tst.l d0
    beq.w s3x_db_finish
    bsr.w s3x_db_legacy
    cmpi.l #1,DB_RESULT(a2)
    bne.w s3x_db_unchanged
    cmpi.l #13,DB_ACT(a2)
    beq.w s3x_db_unchanged
    eori.l #1,DB_INDEX(a2)
    moveq #8,d0
    move.l d0,DB_TRIES(a2)
s3x_db_drain:
    bsr.w s3x_db_same
    tst.l d0
    beq.w s3x_db_pending
    move.l a4,-(sp)
    movea.l DB_PTR(a2),a4
    bsr.l L_UNIT142_00C3C
    movea.l (sp)+,a4
    tst.l d0
    bne.s s3x_db_wait
    movea.l 1840(a4),a6
    tst.l 476(a6)
    beq.s s3x_db_rebind
s3x_db_wait:
    subq.l #1,DB_TRIES(a2)
    beq.w s3x_db_pending
    movea.l 1840(a4),a6
    jsr -270(a6)
    bra.s s3x_db_drain
s3x_db_rebind:
    ifd I3C_RETIRED_DB
    cmpi.l #10,DB_KIND(a2)
    beq.l s3x_db_retired_rebind
    endc
    bsr.l i3c16_s3f_lock
    move.l a2,-(sp)
    moveq #2,d0
    moveq #1,d6
    bsr.l s3x_ow_context_call
    movea.l (sp)+,a2
    cmpi.l #1,d0
    bne.s s3x_db_unlock_pending
    moveq #0,d4
    bsr.l s3x_le_guard
    cmpi.l #1,d0
    bne.s s3x_db_unlock_pending
    move.l d1,1828(a4)
    bsr.l i3c16_s3f_unlock
    bsr.w s3x_db_audit
    cmpi.l #1,d0
    bne.s s3x_db_pending
    bra.w s3x_db_finish
s3x_db_unlock_pending:
    bsr.l i3c16_s3f_unlock
    bra.s s3x_db_pending
s3x_db_unchanged:
    bsr.w s3x_db_same
    tst.l d0
    beq.s s3x_db_pending
    movea.l DB_PTR(a2),a0
    tst.l 20(a0)
    bne.s s3x_db_pending
    bsr.w s3x_db_strict
    cmpi.l #1,d0
    bne.s s3x_db_pending
    bsr.w s3x_db_audit
    cmpi.l #1,d0
    bne.s s3x_db_pending
    bra.s s3x_db_finish
s3x_db_checked:
    move.l d0,DB_RESULT(a2)
    bra.s s3x_db_finish
s3x_db_pending:
    bset #7,1844(a4)
    move.l #-211,DB_RESULT(a2)
    bra.s s3x_db_finish
s3x_db_classic:
    bsr.w s3x_db_legacy
s3x_db_finish:
    move.l DB_ROOT(a2),d0
    beq.s s3x_db_return
    movea.l DB_STATE(a2),a6
    adda.l #DB_LEAVE_DELTA,a6
    move.l a6,d0
    moveq #2,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.s s3x_db_leave_bad
    movea.l DB_ROOT(a2),a0
    jsr (a6)
    tst.l d0
    bne.s s3x_db_return
s3x_db_leave_bad:
    move.l #-211,DB_RESULT(a2)
s3x_db_return:
    ; Public Swap and Double Buffer have a 1/0 contract. In particular
    ; the historical BOBS barrier treats any nonzero D3 as committed.
    ; Keep the sticky -211 diagnosis in the private receipt, not D3.
    move.l DB_RESULT(a2),d3
    bpl.s s3x_db_public_status
    moveq #0,d3
s3x_db_public_status:
    lea DB_SIZE(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a6
    rts

s3x_db_legacy:
    cmpi.l #13,DB_ACT(a2)
    beq.s s3x_db_legacy_enable
    bsr.l ENTRY_UNIT142_00BA2
    bra.s s3x_db_legacy_save
s3x_db_legacy_enable:
    bsr.l ENTRY_UNIT142_00A80
s3x_db_legacy_save:
    move.l d3,DB_RESULT(a2)
    rts
s3x_db_audit:
    movea.l a4,a0
    moveq #0,d0
    ifd I3C_RETIRED_DB
    cmpi.l #10,DB_KIND(a2)
    bne.s s3x_db_audit_kind
    moveq #10,d0
s3x_db_audit_kind:
    endc
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bra.l s3x_up_audit
s3x_db_strict:
    ifd I3C_RETIRED_DB
    cmpi.l #10,DB_KIND(a2)
    bne.s s3x_db_strict_live
    lea DB_FIRST(a2),a1
    bra.l s3x_db_retired
s3x_db_strict_live:
    endc
    bsr.l i3c16_s3f_lock
    moveq #2,d4
    bsr.l s3x_le_guard
    bsr.l i3c16_s3f_unlock
    rts
; Validate every pointer before reading it; during the bounded drain
; the same DBState and two exact ports/buffers must remain owned.
s3x_db_same:
    move.l DB_STATE(a2),d0
    cmp.l 456(a5),d0
    bne.w s3x_db_same_no
    movea.l d0,a0
    moveq #40,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_same_no
    move.l (a0),d0
    cmp.l 1660(a4),d0
    bne.w s3x_db_same_no
    move.l 4(a0),d0
    cmp.l 1668(a4),d0
    bne.w s3x_db_same_no
    move.l 8(a0),d0
    cmp.l 1840(a4),d0
    bne.w s3x_db_same_no
    move.l 36(a0),d0
    cmp.l 1664(a4),d0
    bne.w s3x_db_same_no
    move.l 32(a0),d0
    cmp.l DB_PTR(a2),d0
    bne.w s3x_db_same_no
    movea.l d0,a0
    moveq #48,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_db_same_no
    move.l DB_SB0(a2),d0
    cmp.l (a0),d0
    bne.w s3x_db_same_no
    move.l DB_SB1(a2),d0
    cmp.l 4(a0),d0
    bne.w s3x_db_same_no
    move.l DB_SAFE(a2),d0
    cmp.l 12(a0),d0
    bne.w s3x_db_same_no
    move.l DB_DISP(a2),d0
    cmp.l 16(a0),d0
    bne.w s3x_db_same_no
    move.l DB_INDEX(a2),d0
    cmp.l 8(a0),d0
    bne.w s3x_db_same_no
    cmpi.l #3,20(a0)
    bhi.w s3x_db_same_no
    cmp.l 1844(a4),d7
    bne.w s3x_db_same_no
    ifd I3C_RETIRED_DB
    move.l DB_KIND(a2),d0
    cmp.l 1676(a4),d0
    bne.w s3x_db_same_no
    else
    cmpi.l #4,1676(a4)
    bne.w s3x_db_same_no
    endc
    moveq #1,d0
    rts
s3x_db_same_no:
    moveq #0,d0
    rts

    ifd I3C_RETIRED_DB
; Fresh read-only retired producer and exact page snapshot. The
; complete typed audit and raw off scan run on both sides of Swap.
s3x_db_retired:
    movea.l a4,a0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    moveq #1,d4
    bra.l s3x_ru_entry
s3x_db_retired_rebind:
    lea DB_SECOND(a2),a1
    bsr.w s3x_db_retired
    cmpi.l #1,d0
    bne.w s3x_db_pending
    ; Only the selected CPR/LOF/count and generation may change.
    ; The View, CopInit and sprite table remain the same producers.
    move.l DB_FIRST+8(a2),d0
    cmp.l DB_SECOND+8(a2),d0
    bne.w s3x_db_pending
    move.l DB_FIRST+12(a2),d0
    cmp.l DB_SECOND+12(a2),d0
    bne.w s3x_db_pending
    move.l DB_FIRST+20(a2),d0
    cmp.l DB_SECOND+20(a2),d0
    bne.w s3x_db_pending
    lea DB_FIRST+32(a2),a0
    lea DB_SECOND+32(a2),a1
    moveq #4,d0
s3x_db_retired_identity:
    cmpm.l (a0)+,(a1)+
    bne.w s3x_db_pending
    dbra d0,s3x_db_retired_identity
    move.l (a0)+,d0
    eori.l #1,d0
    cmp.l (a1)+,d0
    bne.w s3x_db_pending
    moveq #3,d0
s3x_db_retired_bitmaps:
    cmpm.l (a0)+,(a1)+
    bne.w s3x_db_pending
    dbra d0,s3x_db_retired_bitmaps
    bsr.w s3x_db_audit
    cmpi.l #1,d0
    bne.w s3x_db_pending
    bra.w s3x_db_finish
    endc
    even
