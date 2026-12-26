; AGA_NATIVE_MIN_CPU: MC68020
; Private PF2 alternate, built detached. Both PF2 pages immutable until
; successful full screen close. PF1's DBI never grants PF2 write permission.
; D0=1 success, 0 clean refusal, -211 uncertain (retain all).
m21p4b_prepare:
    movem.l d2-d7/a2-a6,-(sp)
    move.l m21d_context+8,m21p4b_front
    movea.l m21d_gfxbase,a6
    lea m21d_context,a4
    move.l 48(a4),d0
    move.l 52(a4),d1
    move.l 56(a4),d2
    moveq #3,d3
    suba.l a0,a0
    jsr -918(a6)
    move.l d0,m21p4b_alt
    beq.w m21p4b_prepare_no
    cmp.l m21d_context+8,d0
    beq.w m21p4b_prepare_hold
    cmp.l m21p2b_target+12,d0
    beq.w m21p4b_prepare_hold
    movea.l d0,a3
    lea m21p4b_desc,a2
    move.l 56(a4),d6
    move.l m21p2b_target+4,d7
    bsr.w m21p2b_descriptor
    tst.l d0
    beq.w m21p4b_prepare_no
    move.l 16(a2),d0
    cmp.l m21p2b_target+64,d0
    bne.w m21p4b_prepare_no
    move.l 20(a2),d0
    cmp.l m21p2b_target+68,d0
    bne.w m21p4b_prepare_no
    lea m21p2b_target+12,a5
    bsr.w m21p4_disjoint
    tst.l d0
    beq.w m21p4b_prepare_hold
    lea m21p2b_target+48,a5
    bsr.w m21p4_disjoint
    tst.l d0
    beq.w m21p4b_prepare_hold
    ; Alternate layout exactly matches PF2. Temporary detached grant only.
    move.l m21p4b_alt,m21p2b_target+48
    lea m21p2b_target,a0
    lea m21p4b_banner(pc),a1
    moveq #14,d0
    bsr.w m21t_fill
    tst.l d0
    beq.s m21p4b_restore_desc
    lea m21p2b_target,a0
    lea m21p4b_panel(pc),a1
    moveq #9,d0
    bsr.w m21t_fill
    tst.l d0
    beq.s m21p4b_restore_desc
    lea m21p2b_target,a0
    lea m21p4b_hole(pc),a1
    bsr.w m21t_clear
m21p4b_restore_desc:
    move.l m21d_context+8,m21p2b_target+48
    bra.s m21p4b_prepare_out
m21p4b_prepare_no:
    moveq #0,d0
    bra.s m21p4b_prepare_out
m21p4b_prepare_hold:
    move.l #-211,d0
m21p4b_prepare_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; PF2-only publication, no ScreenBuffer exchange or PF2 write.
; Called at serialized PF1 boundaries, with both acknowledgement ports empty.
; The two frames here are visual settling, NOT a PF2 Safe notification.
m21p4b_toggle:
    movem.l d2-d7/a2-a6,-(sp)
    ifd M21_P4B_R5
    ; Never rebuild the OS lists with alternate PF1 front.
    ; The following existing chain check proves the actual RasInfo agrees.
    move.l #$29,m21p4r4_where
    tst.l m21p4_front
    bne.w m21p4b_toggle_bad
    endc
    ifd M21_P4B_R4
    move.l #$20,m21p4r4_where
    endc
    bsr.w m21p4_check_live
    tst.l d0
    beq.w m21p4b_toggle_bad
    ifd M21_P4B_R4
    move.l #$21,m21p4r4_where
    endc
    bsr.w m21p4_empty
    tst.l d0
    beq.w m21p4b_toggle_bad
    ifd M21_P4B_R4
    move.l #$22,m21p4r4_where
    endc
    moveq #1,d0
    bsr.w m21p4r2_verify
    tst.l d0
    beq.w m21p4b_toggle_bad
    movea.l m21d_gfxbase,a6
    jsr -228(a6)
    movea.l m21d_context+12,a0
    jsr -402(a6)
    ifd M21_P4B_R4
    move.l #$23,m21p4r4_where
    endc
    moveq #1,d0
    bsr.w m21p4r2_verify
    tst.l d0
    beq.w m21p4b_toggle_bad
    move.l m21p4b_alt,d2
    cmp.l m21p4b_front,d2
    bne.s m21p4b_publish
    move.l m21d_context+8,d2
m21p4b_publish:
    movea.l 4.w,a6
    jsr -132(a6)
    ; Keep ownership field +8 unchanged throughout. Only owner RasInfo2
    ; and diagnostic descriptor follow the selected immutable PF2 page.
    move.l d2,m21d_context+68
    move.l d2,m21p4b_front
    move.l d2,m21p2b_target+48
    jsr -138(a6)
    ifd M21_P4B_R2
    ; No outstanding DBI replies; rebuild and merge the complete OS lists.
    ; Existing P1c helper: A4 context, A5 Intuition, returns 0 on success.
    ifd M21_P4B_R4
    move.l #$24,m21p4r4_where
    movea.l m21d_intbase,a6
    movea.l m21d_context+4,a0
    jsr -378(a6)
    move.l d0,m21p4r4_osrc
    tst.l d0
    bne.w m21p4b_toggle_bad
    move.l #$25,m21p4r4_where
    jsr -390(a6)
    move.l d0,m21p4r4_osrc
    tst.l d0
    bne.w m21p4b_toggle_bad
    else
    lea m21d_context,a4
    movea.l m21d_intbase,a5
    bsr.w m21c_make_rethink
    tst.l d0
    bne.w m21p4b_toggle_bad
    endc
    movea.l m21d_gfxbase,a6
    else
    movea.l m21d_context+12,a0
    movea.l m21d_gfxbase,a6
    jsr -588(a6)
    endc
    jsr -270(a6)
    jsr -270(a6)
    ifd M21_P4B_R4
    move.l #$26,m21p4r4_where
    endc
    bsr.w m21p4_check_live
    tst.l d0
    ifd M21_P4B_R4
    beq.w m21p4b_toggle_bad
    else
    beq.s m21p4b_toggle_bad
    endc
    ifd M21_P4B_R4
    move.l #$27,m21p4r4_where
    endc
    moveq #1,d0
    bsr.w m21p4r2_verify
    tst.l d0
    ifd M21_P4B_R4
    beq.w m21p4b_toggle_bad
    else
    beq.s m21p4b_toggle_bad
    endc
    ifd M21_P4B_R2
    ; The full rebuild must not create unexpected PF1 acknowledgements.
    ifd M21_P4B_R4
    move.l #$28,m21p4r4_where
    endc
    bsr.w m21p4_empty
    tst.l d0
    ifd M21_P4B_R4
    beq.w m21p4b_toggle_bad
    else
    beq.s m21p4b_toggle_bad
    endc
    endc
    addq.l #1,m21p4b_count
    moveq #1,d0
    bra.s m21p4b_toggle_out
m21p4b_toggle_bad:
    move.l #-211,d0
m21p4b_toggle_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; Only after confirmed M21B_CLOSE/state0, never after uncertainty.
m21p4b_release:
    tst.l m21p4b_alt
    beq.s m21p4b_release_out
    movea.l m21d_gfxbase,a6
    jsr -228(a6)
    movea.l m21p4b_alt,a0
    jsr -924(a6)
    clr.l m21p4b_alt
m21p4b_release_out:
    clr.l m21p4b_front
    clr.l m21p4b_count
    rts
m21p4b_banner: dc.l 0,0,320,40
m21p4b_panel: dc.l 40,65,240,112
m21p4b_hole: dc.l 104,92,112,58
