; AGA_NATIVE_MIN_CPU: MC68020
; Experimental DPF2G asynchronous scroll owner. Exec VERTB only.
; Source AGBO pages copied to an owned CPU-only snapshot before registration.
; M21 context is cleared by public Open. Task serialized with Close/End.
M21SC equ 744
M21SC_NODE equ 804
M21SC_Y equ 828
M21SC_BYTES equ 832
M21SC_DEADLINE equ 836  ; exclusive raster line, derived from band workload
M21SC_BANK equ 840
M21SC_BANKPTR equ 844

m21_scroll_start:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    move.l (a3)+,d6
    move.l (a3)+,d5
    move.l a3,-(sp)
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.w sc_start_no
    movea.l a0,a4
    tst.l M21SC+SC_SOURCE(a4)
    bne.w sc_start_no
    cmpi.l #3,(a4)
    bne.w sc_start_no
    cmpi.l #1,M21DB_STATE(a4)
    bne.w sc_start_no
    tst.l M21DB_PF2FRONT(a4)
    beq.w sc_start_no
    tst.l M21DB_LACE(a4)
    bne.w sc_start_no
    tst.l M21E_ROWS(a4)
    beq.w sc_start_no
    tst.l M21F_XROWS(a4)
    beq.w sc_start_no
    cmpi.l #5,d5
    blo.w sc_start_no
    cmpi.l #65535,d5
    bhi.w sc_start_no
    tst.l d7
    ble.w sc_start_no
    cmpi.l #$1000000,d7
    bhi.w sc_start_no
    tst.l d6
    bmi.w sc_start_no
    cmp.l 40(a4),d6
    bhs.w sc_start_no
    move.l 36(a4),d0
    andi.l #15,d0
    bne.w sc_start_no          ; word-aligned private fast path
    move.l d5,M21SC_BANK(a4)
    move.l d6,M21SC_Y(a4)
    move.l d7,M21SC+SC_PERIOD(a4)
    move.l a5,-(sp)
    movea.l M21_INTUI(a4),a5
    movea.l M21_GFX(a4),a6
    bsr.w m21db_live
    tst.l d0
    beq.s sc_start_witness_no
    moveq #1,d0
    bsr.w m21db_witness
sc_start_witness_no:
    movea.l (sp)+,a5
    cmpi.l #1,d0
    bne.w sc_start_no
    move.l M21SC_BANK(a4),d0
    ; exact source-derived AMOS Bnk.GetAdr relocatable Rjsr marker
    dc.w $fe11,$f700,$031d
    move.l a0,d0
    cmpi.l #24,d0
    blo.w sc_start_no
    btst #0,d0
    bne.w sc_start_no
    movea.l a0,a2
    move.l a2,M21SC_BANKPTR(a4)
    movea.l 4.w,a6
    lea -24(a2),a1
    jsr -534(a6)                ; TypeOfMem, header address
    tst.l d0
    beq.w sc_start_no
    move.l -20(a2),d7
    cmpi.l #48,d7
    blo.w sc_start_no
    cmpi.l #$1000010,d7
    bhi.w sc_start_no
    subi.l #16,d7
    move.l a2,d0
    add.l d7,d0
    bcs.w sc_start_no
    subq.l #1,d0
    movea.l d0,a1
    jsr -534(a6)
    tst.l d0
    beq.w sc_start_no
    move.l M21SC_BANK(a4),d0
    cmp.l -16(a2),d0
    bne.w sc_start_no
    move.w -12(a2),d0
    beq.s sc_flags_ok
    andi.w #$fffd,d0
    cmpi.w #1,d0
    bne.w sc_start_no
sc_flags_ok:
    cmpi.l #$41474142,-8(a2)
    bne.w sc_start_no
    cmpi.l #$4f425320,-4(a2)
    bne.w sc_start_no
    cmpi.l #$4147424f,(a2)
    bne.w sc_start_no
    cmpi.l #$00010000,4(a2)
    bne.w sc_start_no
    moveq #0,d6
    move.w 8(a2),d6
    beq.w sc_start_no
    cmpi.l #4096,d6
    bhi.w sc_start_no
    cmpi.w #40,10(a2)
    bne.w sc_start_no
    cmpi.l #32,12(a2)
    bne.w sc_start_no
    cmp.l 20(a2),d7
    bne.w sc_start_no
    tst.l 24(a2)
    beq.w sc_start_no
    tst.l 28(a2)
    bne.w sc_start_no
    move.l d6,d0
    mulu.w #40,d0
    addi.l #32,d0
    cmp.l 16(a2),d0
    bne.w sc_start_no
    cmp.l d7,d0
    bhi.w sc_start_no
    move.l d6,d1
    mulu.l 36(a4),d1
    cmp.l M21SC+SC_PERIOD(a4),d1
    blo.w sc_start_no
    moveq #0,d5
    move.w 36(a2),d5            ; first entry height
    beq.w sc_start_no
    move.l d5,M21SC+SC_HEIGHT(a4)
    add.l M21SC_Y(a4),d5
    cmp.l 40(a4),d5
    bhi.w sc_start_no
    move.l 36(a4),d5
    lsr.l #3,d5
    move.l d5,M21SC+SC_ROWBYTES(a4)
    move.l M21_LOG1(a4),d4
    move.l 44(a4),d3
    move.l d3,M21SC+SC_DEPTH(a4)
    move.l d5,d1
    mulu.l M21SC+SC_HEIGHT(a4),d1
    mulu.l d4,d1              ; source bytes / page
    move.l d5,d2
    mulu.l M21SC+SC_HEIGHT(a4),d2
    mulu.l d3,d2              ; actual IRQ bytes / tick
    ; Conservative initial raster envelope; not an audited cycle proof.
    ; Lower band and bounded workload, independent of screen width.
    lsr.l #4,d2
    addi.l #96,d2
    cmp.l M21SC_Y(a4),d2
    bhi.w sc_start_no
    ; Y - (64 + bytes/16), at least 32. Keep a conservative guard
    ; instead of rejecting every server delayed beyond line 31.
    subi.l #32,d2
    move.l M21SC_Y(a4),d3
    sub.l d2,d3
    lsl.l #8,d3
    move.l d3,M21SC_DEADLINE(a4)
    lea 32(a2),a0
    moveq #1,d2
sc_validate:
    cmp.w (a0),d2
    bne.w sc_start_no
    move.l 36(a4),d3
    cmp.w 2(a0),d3
    bne.w sc_start_no
    move.l M21SC+SC_HEIGHT(a4),d3
    cmp.w 4(a0),d3
    bne.w sc_start_no
    cmp.w 6(a0),d4
    bne.w sc_start_no
    cmp.w 8(a0),d5
    bne.w sc_start_no
    tst.w 10(a0)
    bne.w sc_start_no
    cmp.l 12(a0),d0
    bne.w sc_start_no
    cmp.l 16(a0),d1
    bne.w sc_start_no
    tst.l 20(a0)
    bne.w sc_start_no
    tst.l 24(a0)
    bne.w sc_start_no
    tst.l 28(a0)
    bne.w sc_start_no
    tst.l 32(a0)
    bne.w sc_start_no
    tst.l 36(a0)
    bne.w sc_start_no
    add.l d1,d0
    bcs.w sc_start_no
    cmp.l d7,d0
    bhi.w sc_start_no
    lea 40(a0),a0
    addq.l #1,d2
    subq.l #1,d6
    bne.w sc_validate
    cmp.l d7,d0
    bne.w sc_start_no
    ; Snapshot geometry, phase stride includes a guard word.
    move.l M21SC+SC_PERIOD(a4),d0
    add.l 36(a4),d0
    addi.l #31,d0
    lsr.l #4,d0
    add.l d0,d0
    move.l d0,M21SC+SC_SRCSTRIDE(a4)
    mulu.l M21SC+SC_HEIGHT(a4),d0
    bvs.w sc_start_no
    mulu.l M21SC+SC_DEPTH(a4),d0
    bvs.w sc_start_no
    cmpi.l #$100000,d0          ; <=16 MiB private phase allocation
    bhi.w sc_start_no
    move.l d0,M21SC+SC_PHASESIZE(a4)
    lsl.l #4,d0
    move.l d0,M21SC_BYTES(a4)
    move.l #$10001,d1
    jsr -198(a6)
    tst.l d0
    beq.w sc_start_no
    move.l d0,M21SC+SC_SOURCE(a4)
    bsr.w sc_pack
    ; Snapshot preparation may take time. Revalidate screen ownership.
    move.l a5,-(sp)
    movea.l M21_INTUI(a4),a5
    movea.l M21_GFX(a4),a6
    bsr.w m21db_live
    tst.l d0
    beq.s sc_pack_witness_no
    moveq #1,d0
    bsr.w m21db_witness
sc_pack_witness_no:
    movea.l (sp)+,a5
    cmpi.l #1,d0
    bne.w sc_start_rollback
    ; Bitmap already validated/disjoint by DB owner; recheck live stride.
    movea.l M21DB_ORIGINAL(a4),a0
    moveq #0,d0
    move.w (a0),d0
    cmp.l M21SC+SC_ROWBYTES(a4),d0
    blo.w sc_start_rollback
    move.l d0,M21SC+SC_DSTSTRIDE(a4)
    mulu.l M21SC_Y(a4),d0
    lea M21SC+SC_PLANES(a4),a1
    lea 8(a0),a0
    move.l M21SC+SC_DEPTH(a4),d1
    subq.l #1,d1
sc_planes:
    move.l (a0)+,d2
    add.l d0,d2
    move.l d2,(a1)+
    dbf d1,sc_planes
    clr.l M21SC+SC_OFFSET(a4)
    clr.l M21SC+SC_TICKS(a4)
    clr.l M21SC_BANKPTR(a4)
    lea M21SC_NODE(a4),a1
    clr.l (a1)
    clr.l 4(a1)
    move.w #$026e,8(a1)        ; NT_INTERRUPT, priority 110 (AMOS VBL is 100)
    lea sc_irq_name(pc),a0
    move.l a0,10(a1)
    lea M21SC(a4),a0
    move.l a0,14(a1)
    lea sc_irq(pc),a0
    move.l a0,18(a1)
    moveq #5,d0                ; INTB_VERTB
    movea.l 4.w,a6
    jsr -168(a6)               ; AddIntServer, void
    moveq #1,d3
    move.l d3,M21SC+SC_ENABLED(a4)
    bra.s sc_start_out
sc_start_rollback:
    bsr.w sc_stop_owner
sc_start_no:
    moveq #0,d3
sc_start_out:
    movea.l (sp)+,a3
    bra.w m21_public_return

; Build phase zero from sequential source page rows, then overwrite the
; suffix with exact periodic repetition (including non-word periods).
; Remaining phases generated from adjacent canonical words, no IRQ work.
sc_pack:
    movem.l d0-d7/a0-a3/a5-a6,-(sp)
    movea.l M21SC_BANKPTR(a4),a6
    movea.l M21SC+SC_SOURCE(a4),a5
    moveq #0,d7               ; plane
sc_pack_plane:
    cmp.l M21_LOG1(a4),d7
    bhs.w sc_pack_shift       ; padding planes remain clear
    moveq #0,d6               ; row
sc_pack_row:
    movea.l a5,a3
    move.l M21SC+SC_PERIOD(a4),d5
    lea 32(a6),a2
sc_pack_page:
    move.l 12(a2),d0
    move.l d7,d1
    mulu.l M21SC+SC_HEIGHT(a4),d1
    add.l d6,d1
    mulu.l M21SC+SC_ROWBYTES(a4),d1
    add.l d1,d0
    lea (a6,d0.l),a0
    move.l M21SC+SC_ROWBYTES(a4),d1
    lsr.l #1,d1
    subq.l #1,d1
sc_pack_words:
    move.w (a0)+,(a3)+
    dbf d1,sc_pack_words
    sub.l 36(a4),d5
    ble.s sc_pack_extend
    lea 40(a2),a2
    bra.s sc_pack_page
sc_pack_extend:
    move.l M21SC+SC_PERIOD(a4),d5
    move.l M21SC+SC_SRCSTRIDE(a4),d4
    lsl.l #3,d4
    moveq #0,d3               ; cyclic source bit
sc_pack_bits:
    cmp.l d4,d5
    bhs.s sc_pack_row_done
    move.l d3,d0
    lsr.l #3,d0
    lea (a5,d0.l),a0
    move.l d3,d1
    not.l d1
    btst d1,(a0)
    sne d2
    move.l d5,d0
    lsr.l #3,d0
    lea (a5,d0.l),a0
    move.l d5,d1
    not.l d1
    tst.b d2
    beq.s sc_pack_zero
    bset d1,(a0)
    bra.s sc_pack_bit_next
sc_pack_zero:
    bclr d1,(a0)
sc_pack_bit_next:
    addq.l #1,d5
    addq.l #1,d3
    cmp.l M21SC+SC_PERIOD(a4),d3
    blo.s sc_pack_bits
    moveq #0,d3
    bra.s sc_pack_bits
sc_pack_row_done:
    adda.l M21SC+SC_SRCSTRIDE(a4),a5
    addq.l #1,d6
    cmp.l M21SC+SC_HEIGHT(a4),d6
    blo.w sc_pack_row
    addq.l #1,d7
    bra.w sc_pack_plane
sc_pack_shift:
    movea.l M21SC+SC_SOURCE(a4),a5
    movea.l a5,a3
    adda.l M21SC+SC_PHASESIZE(a4),a3
    moveq #1,d7
sc_phase:
    movea.l a5,a2
    move.l M21SC+SC_HEIGHT(a4),d6
    mulu.l M21SC+SC_DEPTH(a4),d6
    subq.l #1,d6
sc_phase_row:
    movea.l a2,a0
    movea.l a3,a1
    move.l M21SC+SC_SRCSTRIDE(a4),d5
    lsr.l #1,d5
    subq.l #2,d5
sc_phase_word:
    move.l (a0),d0
    addq.l #2,a0
    lsl.l d7,d0
    swap d0
    move.w d0,(a1)+
    subq.l #1,d5
    bpl.s sc_phase_word
    adda.l M21SC+SC_SRCSTRIDE(a4),a2
    adda.l M21SC+SC_SRCSTRIDE(a4),a3
    subq.l #1,d6
    bpl.s sc_phase_row
    addq.l #1,d7
    cmpi.l #16,d7
    blo.s sc_phase
    movem.l (sp)+,d0-d7/a0-a3/a5-a6
    rts

sc_irq:
    ; A1 is the owned scroll context, as specified by Exec.
    ; Run before AMOS VBL (100), and accept bounded late arrivals.
    move.l $dff004,d0
    andi.l #$0001ff00,d0
    cmp.l M21SC_DEADLINE-M21SC(a1),d0
    blo.w HWARF_SCROLL_VBL
    moveq #0,d0
    rts
sc_irq_name:
    dc.b "AMOS AGA scroll",0
    even

m21_scroll_position:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #-1,d3
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.s sc_pos_out
    tst.l M21SC+SC_ENABLED(a0)
    beq.s sc_pos_out
    moveq #0,d3
    tst.l M21SC+SC_TICKS(a0)
    beq.s sc_pos_out
    move.l M21SC+SC_OFFSET(a0),d3
    bne.s sc_pos_dec
    move.l M21SC+SC_PERIOD(a0),d3
sc_pos_dec:
    subq.l #1,d3
sc_pos_out:
    bra.w m21_public_return

m21_scroll_stop:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #0,d3
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.s sc_stop_out
    movea.l a0,a4
    bsr.w sc_stop_owner
    moveq #1,d3
sc_stop_out:
    bra.w m21_public_return

; A4 owner, preserve all regs. Must run before any screen/owner release.
sc_stop_owner:
    movem.l d0-d7/a0-a3/a6,-(sp)
    tst.l M21SC+SC_ENABLED(a4)
    beq.s sc_stop_free
    clr.l M21SC+SC_ENABLED(a4)
    movea.l 4.w,a6
    lea M21SC_NODE(a4),a1
    moveq #5,d0
    jsr -174(a6)                ; RemIntServer, no handler after task resumes
    ; All staged rows can now be published normally. Re-establish conservative
    ; dirty metadata: IRQ-owned front was not represented by either stage.
    movea.l M21E_ROWS(a4),a0
    move.l 40(a4),d0
    subq.l #1,d0
sc_stop_rows:
    move.b #3,(a0)+
    dbf d0,sc_stop_rows
    movea.l M21F_XROWS(a4),a0
    move.l M21F_NGROUPS(a4),d0
    subq.l #1,d0
    move.l 36(a4),d1
sc_stop_x:
    clr.l (a0)+
    move.l d1,(a0)+
    clr.l (a0)+
    move.l d1,(a0)+
    dbf d0,sc_stop_x
sc_stop_free:
    move.l M21SC+SC_SOURCE(a4),d0
    beq.s sc_stop_done
    movea.l d0,a1
    move.l M21SC_BYTES(a4),d0
    movea.l 4.w,a6
    jsr -210(a6)
    clr.l M21SC+SC_SOURCE(a4)
sc_stop_done:
    movem.l (sp)+,d0-d7/a0-a3/a6
    rts

; Before prepare, strip exclusively IRQ-owned rows from both dirty sets.
sc_protect_rows:
    tst.l M21SC+SC_ENABLED(a4)
    beq.s sc_protect_done
    movem.l d0/a0,-(sp)
    movea.l M21E_ROWS(a4),a0
    adda.l M21SC_Y(a4),a0
    move.l M21SC+SC_HEIGHT(a4),d0
    subq.l #1,d0
sc_protect_loop:
    clr.b (a0)+
    dbf d0,sc_protect_loop
    movem.l (sp)+,d0/a0
sc_protect_done:
    rts

; Full-copy fallback must split around IRQ rows. Override F band list.
sc_split_full:
    tst.l M21SC+SC_ENABLED(a4)
    beq.s sc_split_done
    tst.l M21E_COUNT(a4)
    bpl.s sc_split_done
    movem.l d0-d2/a0,-(sp)
    lea M21F_BANDS(a4),a0
    moveq #0,d0
    move.l M21SC_Y(a4),d1
    beq.s sc_split_bottom
    clr.l (a0)+
    clr.l (a0)+
    move.l 36(a4),(a0)+
    move.l d1,(a0)+
    addq.l #1,d0
sc_split_bottom:
    add.l M21SC+SC_HEIGHT(a4),d1
    move.l 40(a4),d2
    sub.l d1,d2
    ble.s sc_split_store
    clr.l (a0)+
    move.l d1,(a0)+
    move.l 36(a4),(a0)+
    move.l d2,(a0)+
    addq.l #1,d0
sc_split_store:
    move.l d0,M21E_COUNT(a4)
    movem.l (sp)+,d0-d2/a0
sc_split_done:
    rts

    include "HWARF_DPF_SCROLL_VBL_MC68020.s"
