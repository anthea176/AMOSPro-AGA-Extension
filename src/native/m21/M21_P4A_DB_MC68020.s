; AGA_NATIVE_MIN_CPU: MC68020
; Diagnostic only. Serialized private quiet Screen, no foreign writers.
; Intuition V39 AllocScreenBuffer/ChangeScreenBuffer/FreeScreenBuffer.
; Safe/Disp are messages embedded in the NEW ScreenBuffer's DBufInfo:
; +8/+40 messages, +22/+54 mn_ReplyPort (NDK graphics/view.h, exec/ports.h).
; No grant until both exact replies consumed. No relying on VBL for Safe.
; D0=1 success, 0 clean refusal, -211 uncertain: retain ALL, caller holds HUNK.
m21p4_run:
    movem.l d2-d7/a2-a6,-(sp)
    moveq #0,d6
    moveq #0,d5
    clr.l m21p4_front
    ifd M21_P4B_R4
    bsr.w m21p4r4_reset
    endc
    move.l m21p2b_target+12,m21p4_original
    movea.l m21d_intbase,a6
    cmpi.w #780,16(a6)
    blo.w m21p4_clean_no
    movea.l 4.w,a6
    cmpi.w #672,16(a6)
    blo.w m21p4_clean_no
    jsr -666(a6)
    move.l d0,m21p4_ports
    beq.w m21p4_clean_no
    jsr -666(a6)
    move.l d0,m21p4_ports+4
    beq.w m21p4_clean_no
    ; Original borrows Screen bitmap; alternate allocated by Intuition.
    lea m21p4_sb,a2
    moveq #1,d2
m21p4_alloc:
    movea.l m21d_intbase,a6
    movea.l m21d_context+4,a0
    suba.l a1,a1
    move.l d2,d0
    jsr -768(a6)
    move.l d0,(a2)+
    beq.w m21p4_clean_no
    movea.l d0,a3
    tst.l 4(a3)
    beq.w m21p4_hold
    tst.l (a3)
    beq.w m21p4_hold
    movea.l 4(a3),a3
    move.l m21p4_ports,22(a3)
    move.l m21p4_ports+4,54(a3)
    dbf d2,m21p4_alloc
    movea.l m21p4_sb,a0
    move.l (a0),d0
    cmp.l m21p4_original,d0
    bne.w m21p4_hold
    bsr.w m21p4_check_live
    tst.l d0
    beq.w m21p4_hold
    movea.l m21p4_sb+4,a3
    movea.l (a3),a3
    move.l a3,d0
    cmp.l m21p4_original,d0
    beq.w m21p4_hold
    cmp.l m21d_context+8,d0
    beq.w m21p4_hold
    ; Alternate must exactly match original layout. AllocScreenBuffer owns
    ; distinct storage; P2a also checks all actual plane ranges vs fixed PF2.
    lea m21p4_desc,a2
    lea m21d_context,a4
    movea.l m21d_gfxbase,a6
    move.l 44(a4),d6
    move.l m21p2b_target+4,d7
    bsr.w m21p2b_descriptor
    moveq #0,d6
    tst.l d0
    beq.w m21p4_clean_no
    move.l m21p4_desc+16,d0
    cmp.l m21p2b_target+28,d0
    bne.w m21p4_clean_no
    move.l m21p4_desc+20,d0
    cmp.l m21p2b_target+32,d0
    bne.w m21p4_clean_no
    ; Explicitly reject physical aliasing between the two PF1 pages.
    ; The P2a draw path independently verifies selected page vs PF2.
    lea m21p4_desc,a2
    lea m21p2b_target+12,a5
    bsr.w m21p4_disjoint
    tst.l d0
    beq.w m21p4_hold
    lea m21p2b_target+48,a5
    bsr.w m21p4_disjoint
    tst.l d0
    beq.w m21p4_hold
    ifd M21_P4B
    lea m21p4b_desc,a5
    bsr.w m21p4_disjoint
    tst.l d0
    beq.w m21p4_hold
    endc
    ifd M21_P4A_R2
    moveq #0,d0
    bsr.w m21p4r2_verify
    tst.l d0
    beq.w m21p4_clean_no
    endc
    ; Each frame uses only the known-safe nonvisible bitmap.
    moveq #0,d5
m21p4_frame:
    ifd M21_P4B_R3
    ; Two setup swaps initialize both PF1 pages before the 256 observations.
    cmpi.l #2,d5
    bne.s m21p4r3_not_start
    bsr.w m21p4r3_begin
m21p4r3_not_start:
    endc
    ifd M21_P4B
    ifd M21_P4B_R3
    ; A: unchanged PF2. B/C: same cadence, 32 rebuilds, even count
    ; restores original at iteration 256. Nothing during setup.
    cmpi.l #2,d5
    blo.s m21p4b_skip_toggle
    cmpi.l #1,m21g_cycle
    beq.s m21p4b_skip_toggle
    move.l d5,d0
    andi.l #7,d0
    ifd M21_P4B_R5
    ; After an even number of accepted PF1 swaps, the original is front.
    ; 8..256 inclusive: 32 PF2 rebuilds, no added PF1 swap.
    tst.l d0
    else
    cmpi.l #1,d0
    endc
    bne.s m21p4b_skip_toggle
    else
    ; Change PF2 alone at frames 8,16,24; restore independently at finish.
    tst.l d5
    beq.s m21p4b_skip_toggle
    move.l d5,d0
    andi.l #7,d0
    bne.s m21p4b_skip_toggle
    endc
    bsr.w m21p4b_toggle
    tst.l d0
    bmi.w m21p4_hold
m21p4b_skip_toggle:
    endc
    ifd M21_P4B_R3
    ; B: no PF1 grant/draw/exchange after setup, same observation delay.
    cmpi.l #2,m21g_cycle
    bne.s m21p4r3_draw
    cmpi.l #2,d5
    bhs.w m21p4r3_delay
m21p4r3_draw:
    endc
    move.l m21p4_front,d0
    eori.l #1,d0
    lsl.l #2,d0
    lea m21p4_sb,a0
    movea.l (a0,d0.l),a0
    move.l a0,m21p4_next
    move.l (a0),m21p2b_target+12
    move.l #1,m21p2b_target+8
    move.l #1,m21p2b_target+44
    move.l #1,m21p2b_target
    movea.l m21d_gfxbase,a6
    lea m21p2b_target,a0
    lea m21p2b_full(pc),a1
    bsr.w m21t_clear
    tst.l d0
    beq.w m21p4_abort
    ; Moving vertical strip, PF2 transparency shows blue behind logo.
    move.l d5,d0
    andi.l #31,d0
    lsl.l #2,d0
    move.l d0,m21p4_rect
    lea m21p2b_target,a0
    lea m21p4_rect,a1
    moveq #12,d0
    bsr.w m21t_fill
    tst.l d0
    beq.w m21p4_abort
    bsr.w m21p4_swap
    tst.l d0
    bmi.w m21p4_hold
    beq.w m21p4_abort
    ifd M21_P4B_R3
m21p4r3_delay:
    endc
    ; At least one real display acknowledgement per frame, then slower
    ; visual movement for the probe only (not a performance benchmark).
    movea.l m21d_dosbase,a6
    moveq #2,d1
    jsr -198(a6)
    addq.l #1,d5
    ifd M21_P4B_R2
    ifd M21_P4B_R3
    cmpi.l #258,d5
    else
    cmpi.l #128,d5
    endc
    else
    cmpi.l #32,d5
    endc
    blo.w m21p4_frame
    moveq #1,d6
    bra.s m21p4_finish
m21p4_abort:
    moveq #0,d6
m21p4_finish:
    lea m21p2b_target,a1
    bsr.w m21p2b_seal
    ifd M21_P4B
    move.l m21p4b_front,d0
    cmp.l m21d_context+8,d0
    beq.s m21p4b_restored
    bsr.w m21p4b_toggle
    tst.l d0
    bmi.w m21p4_hold
m21p4b_restored:
    endc
    ; Restore original before FreeScreenBuffer and P1c detach. If refused
    ; while alternate is front, retaining is safer than freeing it.
    tst.l m21p4_front
    beq.s m21p4_retire
    move.l m21p4_sb,m21p4_next
    bsr.w m21p4_swap
    cmpi.l #1,d0
    bne.w m21p4_hold
m21p4_retire:
    bsr.w m21p4_check_live
    tst.l d0
    beq.w m21p4_hold
    move.l m21p4_original,m21p2b_target+12
    tst.l d6
    beq.s m21p4_clean_no
    ifd M21_P4B
    ifd M21_P4B_R2
    ifd M21_P4B_R3
    moveq #32,d0
    cmpi.l #1,m21g_cycle
    bne.s m21p4r3_expect_switches
    moveq #0,d0
m21p4r3_expect_switches:
    cmp.l m21p4b_count,d0
    else
    cmpi.l #16,m21p4b_count
    endc
    else
    cmpi.l #4,m21p4b_count
    endc
    bne.w m21p4_hold
    endc
    ifd M21_P4B_R4
    bsr.w m21p4r4_counts
    endc
    lea m21p4_pass(pc),a0
    moveq #m21p4_pass_end-m21p4_pass,d0
    bsr.w m21d_write
m21p4_clean_no:
    tst.l d6
    bne.s m21p4_clean_release
    lea m21p4_no(pc),a0
    moveq #m21p4_no_end-m21p4_no,d0
    bsr.w m21d_write
m21p4_clean_release:
    ; Only reached before first swap, or after both replies of final
    ; original restore. No pending messages and no alternate displayed.
    lea m21p2b_target,a1
    bsr.w m21p2b_seal
    movea.l m21d_gfxbase,a6
    jsr -228(a6)
    lea m21p4_sb+4,a2
    moveq #1,d2
m21p4_free:
    move.l (a2),d0
    beq.s m21p4_free_skip
    movea.l m21d_intbase,a6
    movea.l m21d_context+4,a0
    movea.l d0,a1
    jsr -774(a6)
    clr.l (a2)
m21p4_free_skip:
    subq.l #4,a2
    dbf d2,m21p4_free
    lea m21p4_ports,a2
    moveq #1,d2
m21p4_delete:
    move.l (a2),d0
    beq.s m21p4_delete_skip
    movea.l d0,a0
    movea.l 4.w,a6
    jsr -672(a6)
    clr.l (a2)
m21p4_delete_skip:
    addq.l #4,a2
    dbf d2,m21p4_delete
    move.l d6,d0
    bra.s m21p4_out
m21p4_hold:
    ifd M21_P4B_R4
    bsr.w m21p4r4_failure
    bsr.w m21p4r4_counts
    endc
    lea m21p4_bad(pc),a0
    moveq #m21p4_bad_end-m21p4_bad,d0
    bsr.w m21d_write
    move.l #-211,d0
m21p4_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; A2 and A5 are owner-derived descriptors. Validate extents, then compare
; all physical plane ranges, including padding. No writes or grants.
m21p4_disjoint:
    movem.l d2-d7/a0-a5,-(sp)
    bsr.w m21t_meta
    tst.l d0
    beq.s m21p4_alias
    exg a2,a5
    bsr.w m21t_meta
    exg a2,a5
    tst.l d0
    beq.s m21p4_alias
    movea.l (a2),a3
    lea 8(a3),a3
    move.l 12(a2),d6
    subq.l #1,d6
m21p4_alias_outer:
    move.l (a3)+,d0
    move.l d0,d1
    add.l 24(a2),d1
    movea.l (a5),a4
    lea 8(a4),a4
    move.l 12(a5),d7
    subq.l #1,d7
m21p4_alias_inner:
    move.l (a4)+,d2
    cmp.l d1,d2
    bhs.s m21p4_alias_next
    add.l 24(a5),d2
    cmp.l d2,d0
    blo.s m21p4_alias
m21p4_alias_next:
    dbf d7,m21p4_alias_inner
    dbf d6,m21p4_alias_outer
    moveq #1,d0
    bra.s m21p4_alias_out
m21p4_alias:
    moveq #0,d0
m21p4_alias_out:
    movem.l (sp)+,d2-d7/a0-a5
    rts

; Integrity of the OS-owned chain after every accepted/refused swap.
m21p4_check_live:
    ifd M21_P4B_R4
    bsr.w m21p4r4_chain
    tst.l d0
    beq.w m21p4_live_bad
    move.l #8,m21p4r4_guard
    bsr.w m21g_verify_palette
    tst.l d0
    beq.w m21p4_live_bad
    clr.l m21p4r4_guard
    rts
m21p4r4_chain:
    clr.l m21p4r4_actual
    clr.l m21p4r4_expected
    endc
    ifd M21_P4B_R4
    move.l #1,m21p4r4_guard
    endc
    movea.l m21d_context+12,a0
    move.l 36(a0),d0
    cmp.l m21d_context+16,d0
    ifd M21_P4B_R4
    bne.w m21p4_live_bad
    else
    bne.s m21p4_live_bad
    endc
    ifd M21_P4B_R4
    move.l #2,m21p4r4_guard
    endc
    move.w 32(a0),d0
    andi.w #$440,d0
    cmpi.w #$440,d0
    ifd M21_P4B_R4
    bne.w m21p4_live_bad
    else
    bne.s m21p4_live_bad
    endc
    ifd M21_P4B_R4
    move.l #3,m21p4r4_guard
    endc
    movea.l m21d_context+16,a0
    lea m21d_context+64,a1
    cmpa.l (a0),a1
    ifd M21_P4B_R4
    bne.w m21p4_live_bad
    else
    bne.s m21p4_live_bad
    endc
    ifd M21_P4B_R4
    move.l #4,m21p4r4_guard
    endc
    move.l 4(a1),d0
    ifd M21_P4B
    cmp.l m21p4b_front,d0
    else
    cmp.l m21d_context+8,d0
    endc
    ifd M21_P4B_R4
    bne.w m21p4_live_bad
    else
    bne.s m21p4_live_bad
    endc
    ifd M21_P4B_R4
    move.l #5,m21p4r4_guard
    endc
    tst.l (a1)
    ifd M21_P4B_R4
    bne.w m21p4_live_bad
    else
    bne.s m21p4_live_bad
    endc
    ifd M21_P4B_R4
    move.l #6,m21p4r4_guard
    endc
    tst.l 8(a1)
    ifd M21_P4B_R4
    bne.w m21p4_live_bad
    else
    bne.s m21p4_live_bad
    endc
    ifd M21_P4B_R4
    move.l #7,m21p4r4_guard
    endc
    move.l m21p4_front,d0
    lsl.l #2,d0
    lea m21p4_sb,a1
    movea.l (a1,d0.l),a1
    move.l (a1),d0
    ifd M21_P4B_R4
    move.l d0,m21p4r4_expected
    move.l 4(a0),m21p4r4_actual
    endc
    cmp.l 4(a0),d0
    ifd M21_P4B_R4
    bne.w m21p4_live_bad
    else
    bne.s m21p4_live_bad
    endc
    ifd M21_P4B_R4
    clr.l m21p4r4_guard
    moveq #1,d0
    else
    bsr.w m21g_verify_palette
    endc
    rts
m21p4_live_bad:
    moveq #0,d0
    rts

; Seal before OS call, WaitBlit, exact message identity (new buffer DBI).
; Refusal only clean if unchanged chain and no unexpected reply.
m21p4_swap:
    ifd M21_P4B_R4
    move.l #$10,m21p4r4_where
    endc
    lea m21p2b_target,a1
    bsr.w m21p2b_seal
    movea.l m21d_gfxbase,a6
    jsr -228(a6)
    ifd M21_P4A_R2
    ; Do not begin publication in the displayed part of our viewport.
    ; WaitBOVP is NOT a substitute for Safe/Disp.
    movea.l m21d_context+12,a0
    jsr -402(a6)
    endc
    movea.l m21p4_next,a1
    movea.l 4(a1),a0
    lea 8(a0),a2
    move.l a2,m21p4_expected
    lea 40(a0),a2
    move.l a2,m21p4_expected+4
    movea.l m21d_context+4,a0
    movea.l m21d_intbase,a6
    jsr -780(a6)
    tst.l d0
    ifd M21_P4A_R2
    beq.w m21p4_refused
    else
    beq.s m21p4_refused
    endc
    eori.l #1,m21p4_front
    ifd M21_P4B_R4
    move.l #$11,m21p4r4_where
    bsr.w m21p4r4_probe
    tst.l d0
    bmi.w m21p4_swap_bad
    bne.s m21p4r4_no_refresh
    move.l #$12,m21p4r4_where
    endc
    ifd M21_P4A_R2
    ; Recompute BOTH RasInfo from the accepted bitmap, not just patches
    ; from ChangeScreenBuffer. No direct writes to the OS lists.
    movea.l m21d_context+12,a0
    movea.l m21d_gfxbase,a6
    jsr -588(a6)
    endc
    ifd M21_P4B_R4
m21p4r4_no_refresh:
    move.l #$13,m21p4r4_where
    endc
    ; Acknowledgements may arrive in either order. Separate ports and
    ; bounded polling; timeout never grants write or permits retirement.
    move.w #149,d3
m21p4_poll:
    lea m21p4_expected,a2
    lea m21p4_ports,a3
    moveq #1,d2
m21p4_get:
    movea.l (a3)+,a0
    movea.l 4.w,a6
    jsr -372(a6)
    tst.l d0
    beq.s m21p4_get_skip
    cmp.l (a2),d0
    ifd M21_P4B_R4
    bne.w m21p4_swap_bad
    else
    bne.s m21p4_swap_bad
    endc
    clr.l (a2)
m21p4_get_skip:
    addq.l #4,a2
    dbf d2,m21p4_get
    move.l m21p4_expected,d0
    or.l m21p4_expected+4,d0
    beq.s m21p4_confirm
    movea.l m21d_dosbase,a6
    moveq #1,d1
    jsr -198(a6)
    dbf d3,m21p4_poll
    bra.s m21p4_swap_bad
m21p4_confirm:
    ifd M21_P4B_R4
    move.l #$14,m21p4r4_where
    endc
    bsr.w m21p4_check_live
    tst.l d0
    ifd M21_P4B_R4
    beq.w m21p4_swap_bad
    else
    beq.s m21p4_swap_bad
    endc
    ifd M21_P4A_R2
    ifd M21_P4B_R4
    move.l #$15,m21p4r4_where
    endc
    moveq #1,d0
    bsr.w m21p4r2_verify
    tst.l d0
    beq.w m21p4_swap_bad
    endc
    ; Detect even a second queued message before any grant.
    ifd M21_P4B_R4
    move.l #$16,m21p4r4_where
    endc
    ifd M21_P4B_R4
    bsr.w m21p4_empty
    else
    bsr.s m21p4_empty
    endc
    tst.l d0
    ifd M21_P4B_R4
    beq.w m21p4_swap_bad
    else
    beq.s m21p4_swap_bad
    endc
    moveq #1,d0
    rts
m21p4_refused:
    ifd M21_P4B_R4
    move.l #$17,m21p4r4_where
    endc
    bsr.w m21p4_check_live
    tst.l d0
    ifd M21_P4B_R4
    beq.w m21p4_swap_bad
    else
    beq.s m21p4_swap_bad
    endc
    ifd M21_P4A_R2
    moveq #1,d0
    bsr.w m21p4r2_verify
    tst.l d0
    ifd M21_P4B_R4
    beq.w m21p4_swap_bad
    else
    beq.s m21p4_swap_bad
    endc
    endc
    ifd M21_P4B_R4
    bsr.w m21p4_empty
    else
    bsr.s m21p4_empty
    endc
    tst.l d0
    ifd M21_P4B_R4
    beq.w m21p4_swap_bad
    else
    beq.s m21p4_swap_bad
    endc
    clr.l m21p4_expected
    clr.l m21p4_expected+4
    moveq #0,d0
    rts
m21p4_swap_bad:
    move.l #-211,d0
    rts
m21p4_empty:
    movea.l 4.w,a6
    movea.l m21p4_ports,a0
    jsr -372(a6)
    tst.l d0
    bne.s m21p4_not_empty
    movea.l m21p4_ports+4,a0
    jsr -372(a6)
    tst.l d0
    bne.s m21p4_not_empty
    moveq #1,d0
    rts
m21p4_not_empty:
    moveq #0,d0
    rts
m21p4_pass:
    ifd M21_P4A_R2
    ifd M21_P4B
    ifd M21_P4B_R2
    ifd M21_P4B_R3
    ifd M21_P4B_R4
    ifd M21_P4B_R5
    dc.b "P4BR5 PHASE COMPLETE: 256 ITERATIONS; ORIGINALS RESTORED",10
    else
    dc.b "P4BR4 PHASE COMPLETE: 256 ITERATIONS; ORIGINALS RESTORED",10
    endc
    else
    dc.b "P4BR3 PHASE COMPLETE: 256 ITERATIONS; ORIGINALS RESTORED",10
    endc
    else
    dc.b "P4BR2 128 PF1 SWAPS SAFE+DISP; 16 PF2 REBUILDS; ORIGINALS RESTORED",10
    endc
    else
    dc.b "P4B 32 PF1 SWAPS SAFE+DISP; 4 PF2 SWITCHES; ORIGINALS RESTORED",10
    endc
    else
    dc.b "P4R2 32 SWAPS SAFE+DISP; COPPER 8 PTR + 2 MOD OK",10
    endc
    else
    dc.b "P4A 32 SWAPS SAFE+DISP; PF2 FIXED; ORIGINAL RESTORED",10
    endc
m21p4_pass_end:
m21p4_no: dc.b "P4A REFUSED: RETIRE WITHOUT PENDING REPLIES",10
m21p4_no_end:
m21p4_bad: dc.b "P4A UNCERTAIN: KEEP BOTH PAGES AND PORTS",10
m21p4_bad_end:
    even

    ifd M21_P4B_R3
m21p4r3_begin:
    cmpi.l #1,m21g_cycle
    bne.s m21p4r3_begin_b
    lea m21p4r3_phase_a(pc),a0
    moveq #m21p4r3_phase_a_end-m21p4r3_phase_a,d0
    bra.s m21p4r3_begin_log
m21p4r3_begin_b:
    cmpi.l #2,m21g_cycle
    bne.s m21p4r3_begin_c
    lea m21p4r3_phase_b(pc),a0
    moveq #m21p4r3_phase_b_end-m21p4r3_phase_b,d0
    bra.s m21p4r3_begin_log
m21p4r3_begin_c:
    lea m21p4r3_phase_c(pc),a0
    moveq #m21p4r3_phase_c_end-m21p4r3_phase_c,d0
m21p4r3_begin_log:
    bra.w m21d_write
m21p4r3_phase_a: dc.b "PHASE A: PF1 256 SWAPS; PF2 FIXED",10
m21p4r3_phase_a_end:
m21p4r3_phase_b: dc.b "PHASE B: PF1 FIXED; PF2 32 REBUILDS / 256 ITERATIONS",10
m21p4r3_phase_b_end:
m21p4r3_phase_c: dc.b "PHASE C: PF1 256 SWAPS; PF2 32 REBUILDS",10
m21p4r3_phase_c_end:
    even
    endc

    ifd M21_P4A_R2
    include "src/native/m21/M21_P4A_R2_COPPER_MC68020.s"
    endc

    ifd M21_P4B_R4
    include "src/native/m21/M21_P4B_R4_DIAG_MC68020.s"
    endc
