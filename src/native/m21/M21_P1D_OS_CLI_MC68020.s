; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1d - AmigaOS CLI HUNK executable. Build two variants:
;   M21SCAN:  -Fhunkexe -m68020 -no-opt -nosym  (READ ONLY)
;   M21VIEW:  same flags plus -DM21_VISUAL=1 (EXPLICIT OPT-IN ONLY)
; This is NOT a Lib, not an AP20 unit, never installed into AMOS.
; Requires AmigaOS V39+ and 68020/68EC020 minimum. CLI execution only.
; Libraries are opened through Exec, and output via DOS.Write.
; Important: M21VIEW requires DB mode $00000400 (legacy LORES DPF)
; actually returned by P1a; it is NEVER invented from a PAL AGA mode.
; M21VIEW is a visual EXPERIMENT: real AmigaOS and 4+4 AGA unqualified.
; The HUNK intentionally loops (does NOT return/unload any allocation)
; if screen/bitplane ownership is uncertain. REBOOT THE EMULATOR IN THAT CASE.
; Clean return only after P1c DETACH and P1b CLOSE. No OS takeover.

    section M21D_CODE,code
M21D_START:
    movem.l d2-d7/a2-a6,-(sp)
    moveq #20,d7                   ; CLI RETURN_FAIL
    movea.l $0004.w,a6
    lea m21d_dosname(pc),a1
    moveq #39,d0
    jsr -552(a6)                   ; Exec.OpenLibrary
    move.l d0,m21d_dosbase
    beq.w m21d_finish
    movea.l d0,a6
    jsr -60(a6)                    ; dos.Output -> BPTR
    move.l d0,m21d_stdout
    beq.w m21d_finish
    lea m21d_banner(pc),a0
    move.l #m21d_banner_end-m21d_banner,d0
    bsr.w m21d_write

    movea.l $0004.w,a6
    lea m21d_gfxname(pc),a1
    moveq #39,d0
    jsr -552(a6)
    move.l d0,m21d_gfxbase
    beq.w m21d_no_gfx

    movea.l d0,a6
    lea m21d_rows,a0
    moveq #64,d0
    bsr.w M21_P1A_SCAN_MODES
    move.l d0,m21d_count
    move.l d1,m21d_visited
    move.l d2,m21d_scan_rc
    bsr.w m21d_print_summary

    move.l m21d_count,d6
    lea m21d_rows,a2
m21d_each:
    tst.l d6
    beq.w m21d_done_scan
    move.l (a2)+,d0               ; modeID 32 bits
    lea m21d_mode_hex,a1
    bsr.w m21d_hex8
    move.l (a2)+,d0               ; PropertyFlags
    lea m21d_flags_hex,a1
    bsr.w m21d_hex8
    moveq #0,d0
    move.w (a2)+,d0               ; MaxDepth
    lea m21d_depth_hex,a1
    bsr.w m21d_hex8
    addq.l #2,a2                  ; reserved UWORD
    lea m21d_mode_line,a0
    move.l #m21d_mode_line_end-m21d_mode_line,d0
    bsr.w m21d_write
    subq.l #1,d6
    bra.w m21d_each

m21d_done_scan:
    moveq #0,d7                   ; read-only scan completed
    ifd M21_VISUAL
    ifd M21_P1G_QUALIFY
    move.l #1,m21g_cycle
m21g_repeat:
    bsr.w m21d_visual
    tst.l d7
    bne.s m21g_finished
    addq.l #1,m21g_cycle
    ifd M21_P4B_R3
    cmpi.l #4,m21g_cycle
    bcc.s m21g_finished
    ; Visible gap separates the independent lifetime cycles.
    movea.l m21d_dosbase,a6
    moveq #100,d1
    jsr -198(a6)
    bra.s m21g_repeat
    else
    cmpi.l #3,m21g_cycle
    bcs.s m21g_repeat
    endc
m21g_finished:
    else
    bsr.w m21d_visual
    endc
    endc
    bra.w m21d_finish

m21d_no_gfx:
    lea m21d_err_gfx(pc),a0
    moveq #m21d_err_gfx_end-m21d_err_gfx,d0
    bsr.w m21d_write
m21d_finish:
    ; Invariant: visual path can reach this only when ctx.State==0.
    ifd M21_VISUAL
    tst.l m21d_context
    bne.w m21d_uncertain          ; fail closed: no unload while OS may DMA
    endc
    move.l m21d_intbase,d0
    beq.s m21d_finish_gfx
    movea.l d0,a1
    movea.l $0004.w,a6
    jsr -414(a6)                   ; Exec.CloseLibrary
m21d_finish_gfx:
    move.l m21d_gfxbase,d0
    beq.s m21d_finish_dos
    movea.l d0,a1
    movea.l $0004.w,a6
    jsr -414(a6)
m21d_finish_dos:
    move.l m21d_dosbase,d0
    beq.s m21d_finish_return
    movea.l d0,a1
    movea.l $0004.w,a6
    jsr -414(a6)
m21d_finish_return:
    move.l d7,d0
    movem.l (sp)+,d2-d7/a2-a6
    rts

; A0=buffer, D0=length; DOS Write(D1=BPTR,D2=buffer,D3=len).
; Only D0,D1,A0,A1 volatile per OS ABI; keep caller loop registers.
m21d_write:
    movem.l d2-d3/a6,-(sp)
    move.l m21d_stdout,d1
    beq.s m21d_write_end
    move.l a0,d2
    move.l d0,d3
    movea.l m21d_dosbase,a6
    jsr -48(a6)
m21d_write_end:
    movem.l (sp)+,d2-d3/a6
    rts

; D0 ULONG, A1 -> 8 writable ASCII hex digits.
m21d_hex8:
    movem.l d1-d3,-(sp)
    moveq #7,d3
m21d_hex_loop:
    rol.l #4,d0
    move.l d0,d1
    andi.l #15,d1
    cmpi.l #9,d1
    bls.s m21d_hex_digit
    addi.l #55,d1
    bra.s m21d_hex_store
m21d_hex_digit:
    addi.l #48,d1
m21d_hex_store:
    move.b d1,(a1)+
    dbf d3,m21d_hex_loop
    movem.l (sp)+,d1-d3
    rts

m21d_print_summary:
    move.l m21d_count,d0
    lea m21d_summary_count,a1
    bsr.w m21d_hex8
    move.l m21d_visited,d0
    lea m21d_summary_seen,a1
    bsr.w m21d_hex8
    move.l m21d_scan_rc,d0
    lea m21d_summary_rc,a1
    bsr.w m21d_hex8
    lea m21d_summary,a0
    move.l #m21d_summary_end-m21d_summary,d0
    bsr.w m21d_write
    rts

    ifd M21_VISUAL
; M21VIEW: only an actual $00000400 ModeID enumerated by P1a.
; No implicit visual attempt on arbitrary ModeID / extended AGA identifier.
m21d_visual:
    ifd M21_E_DEPTH
    lea m21e_msg_variant,a0         ; HUNK code->data needs 32-bit relocation
    move.l #m21e_msg_variant_end-m21e_msg_variant,d0
    bsr.w m21d_write
    endc
    move.l m21d_count,d6
    lea m21d_rows,a2
m21d_find:
    tst.l d6
    beq.w m21d_no_legacy
    ifd M21_P1F_SCROLL
    cmpi.l #$00000440,(a2)        ; LORESDPF2_KEY, PF2 in front
    bne.s m21d_find_next
    btst #2,7(a2)                 ; low byte of PropertyFlags: DIPF_IS_PF2PRI
    beq.s m21d_find_next
    else
    cmpi.l #$00000400,(a2)
    bne.s m21d_find_next
    endc
    ifd M21_E_DEPTH
    cmpi.w #M21_E_DEPTH*2,8(a2)
    else
    cmpi.w #2,8(a2)
    endc
    bcs.s m21d_find_next
    bra.s m21d_found_legacy
m21d_find_next:
    lea 12(a2),a2
    subq.l #1,d6
    bra.w m21d_find

m21d_no_legacy:
    lea m21d_no_mode(pc),a0
    move.l #m21d_no_mode_end-m21d_no_mode,d0
    bsr.w m21d_write
    moveq #5,d7                   ; WARN; no screen created
    rts

m21d_found_legacy:
    ifd M21_P1G_QUALIFY
    tst.l m21d_intbase
    bne.s m21d_int_opened
    endc
    movea.l $0004.w,a6
    lea m21d_intname(pc),a1
    moveq #39,d0
    jsr -552(a6)
    move.l d0,m21d_intbase
    bne.s m21d_int_opened
    lea m21d_no_int(pc),a0
    move.l #m21d_no_int_end-m21d_no_int,d0
    bsr.w m21d_write
    moveq #20,d7
    rts

m21d_int_opened:
    ifd M21_P1G_QUALIFY
    bsr.w m21g_reset_palette
    bsr.w m21g_memory
    endc
    ; P1b context only; 96 bytes, separate ownership per PF.
    ; LORES legacy base 0 is checked by P1b.GetVPModeID, not assumed.
    move.l #$00000000,m21d_context+32
    move.l #320,m21d_context+36
    move.l #200,m21d_context+40
    ifd M21_E_DEPTH
    move.l #M21_E_DEPTH,m21d_context+44
    else
    move.l #1,m21d_context+44
    endc
    move.l #352,m21d_context+48    ; PF2 allocated wider than visible clip
    move.l #224,m21d_context+52    ; PF2 allocated taller than visible clip
    ifd M21_E_DEPTH
    move.l #M21_E_DEPTH,m21d_context+56
    else
    move.l #1,m21d_context+56
    endc
    ifd M21_P1F_SCROLL
    move.l (a2),m21d_context+60   ; preserve enumerated ID for P1c recheck
    else
    move.l #$00000400,m21d_context+60  ; observed scanner ID, not invented
    endc

    lea m21d_msg_prepare(pc),a0
    move.l #m21d_msg_prepare_end-m21d_msg_prepare,d0
    bsr.w m21d_write
    lea m21d_context,a0
    movea.l m21d_intbase,a5
    movea.l m21d_gfxbase,a6
    bsr.w M21B_PREPARE
    bsr.w m21d_log_status
    cmpi.l #1,m21d_call_rc
    beq.w m21d_prepared
    tst.l m21d_context
    bne.w m21d_uncertain
    moveq #10,d7                   ; WARN; opening refused cleanly
    rts

m21d_prepared:
    ifd M21_E_DEPTH
    ifd M21_P2B_QUALIFY
    bsr.w m21p2b_prepare_scene
    tst.l d0
    beq.w m21d_draw_refused
    ifd M21_P4B
    bsr.w m21p4b_prepare
    tst.l d0
    bmi.w m21d_uncertain
    beq.w m21d_draw_refused
    endc
    else
    ; P1e verifies ALL effective independent bitplanes before writes.
    movea.l m21d_context+16,a0
    movea.l 4(a0),a0
    moveq #0,d0
    bsr.w m21e_fill_all
    tst.l d0
    beq.w m21d_draw_refused
    movea.l m21d_context+8,a0
    moveq #1,d0
    bsr.w m21e_fill_all
    tst.l d0
    beq.w m21d_draw_refused
    endc
    bsr.w m21e_setup_palette
    move.l d0,m21e_setup_result
    bsr.w m21e_print_config
    tst.l m21e_setup_result
    beq.w m21d_palette_refused
    ifd M21E44
    ; Read-only NDK V39 GfxBase.ChipRevBits0 ($EC):
    ; Alice bit $04 + Lisa bit $08 must BOTH be present for 4+4.
    ; Log independent of DisplayInfo.DIPF_IS_AA, which may be unset.
    movea.l m21d_gfxbase,a6
    moveq #0,d0
    move.b 236(a6),d0
    lea m21e_chiprev_hex,a1
    bsr.w m21d_hex8
    lea m21e_chiprev_message,a0
    move.l #m21e_chiprev_end-m21e_chiprev_message,d0
    bsr.w m21d_write
    endc
    else
    ; Do not attach/animate unless both BitMaps are CPU-writable,
    ; standard planar Chip RAM, depth >=1, at least 320x200.
    movea.l m21d_context+16,a0     ; RasInfo1
    movea.l 4(a0),a0               ; PF1 BitMap OS-owned
    moveq #$55,d0
    bsr.w m21d_fill
    tst.l d0
    beq.w m21d_draw_refused
    movea.l m21d_context+8,a0      ; PF2 BitMap M21-owned
    moveq #-16,d0                   ; low byte=$F0, signed MOVEQ (no VASM warning)
    bsr.w m21d_fill
    tst.l d0
    beq.w m21d_draw_refused

    ; Diagnostic default 2x1 legacy DPF palette: PF1 pen1 MAGENTA,
    ; PF2 pen9 CYAN, pen0 and pen8 BLACK. PFBA effective still
    ; needs independent visual check; no assumption for 4+4 AGA.
    ; Do not write palette pens 8/9 beyond an Intuition-owned ColorMap.
    ; With only one PF1 plane, an OS may allocate fewer than 10 pens.
    ; We never replace/expand an OS-owned ColorMap in this probe.
    movea.l m21d_context+12,a2
    movea.l 4(a2),a2                ; ViewPort.ColorMap
    move.l a2,d0
    beq.w m21d_palette_skip
    cmpi.w #10,2(a2)               ; ColorMap.Count, NDK graphics/view.h
    bcs.w m21d_palette_skip
    movea.l m21d_context+12,a0
    lea m21d_palette(pc),a1
    movea.l m21d_gfxbase,a6
    jsr -882(a6)                   ; graphics.LoadRGB32
    bra.s m21d_palette_done
m21d_palette_skip:
    lea m21d_msg_palette_skip(pc),a0
    move.l #m21d_msg_palette_skip_end-m21d_msg_palette_skip,d0
    bsr.w m21d_write
m21d_palette_done:
    endc

    ifd M21_P2B_QUALIFY
    lea m21p2b_target,a1
    bsr.w m21p2b_seal
    movea.l m21d_gfxbase,a6
    jsr -228(a6)
    endc
    lea m21d_msg_attach(pc),a0
    move.l #m21d_msg_attach_end-m21d_msg_attach,d0
    bsr.w m21d_write
    lea m21d_context,a0
    movea.l m21d_intbase,a5
    movea.l m21d_gfxbase,a6
    bsr.w M21C_ATTACH
    bsr.w m21d_log_status
    cmpi.l #1,m21d_call_rc
    bne.w m21d_attach_refused

    ifd M21_E_DEPTH
    ; VideoControl PF bases were changed before MakeScreen: load RGB
    ; ONLY after P1c successfully rebuilt the combined viewport.
    ifd M21_P1G_QUALIFY
    bsr.w m21g_verify_palette
    tst.l d0
    beq.w m21g_live_refused
    endc
    bsr.w m21e_load_palette
    endc
    ifd M21_E_DEPTH
    lea m21e_msg_live,a0              ; HUNK code-to-data relocation
    move.l #m21e_msg_live_end-m21e_msg_live,d0
    else
    lea m21d_msg_live(pc),a0
    move.l #m21d_msg_live_end-m21d_msg_live,d0
    endc
    bsr.w m21d_write
    ifd M21_P2B_QUALIFY
    bsr.w m21p2b_check_sealed
    tst.l d0
    beq.w m21g_live_refused
    ifd M21_P4A_QUALIFY
    bsr.w m21p4_run
    tst.l d0
    bmi.w m21d_uncertain
    beq.w m21g_live_refused
    else
    movea.l m21d_dosbase,a6
    move.l #250,d1
    jsr -198(a6)
    endc
    bra.s m21g_detach
m21g_live_refused:
    moveq #10,d7
m21g_detach:
    else
    ifd M21_P1F_SCROLL
    ; P1f: exercise both currently displayed Chip bitplane surfaces.
    ; Direct visible writes are intentional, NOT a DB/tearing test.
    ifd M21_P1G_QUALIFY
    ; Display static frame zero for 2 seconds before animation.
    clr.l m21f_frame
    bsr.w m21f_draw_pf1
    bsr.w m21f_draw_pf2
    movea.l m21d_dosbase,a6
    moveq #100,d1
    jsr -198(a6)
    endc
    bsr.w m21f_run
    move.l d0,m21f_result
    move.l m21f_frame,d0
    lea m21f_counter,a1
    bsr.w m21d_hex8
    lea m21f_msg_done,a0
    move.l #m21f_msg_done_end-m21f_msg_done,d0
    bsr.w m21d_write
    tst.l m21f_result
    bne.s m21d_anim_done
    moveq #10,d7                   ; still detach and close cleanly
m21d_anim_done:
    ifd M21_P1G_QUALIFY
    bra.s m21g_detach
m21g_live_refused:
    moveq #10,d7
m21g_detach:
    endc
    else
    movea.l m21d_dosbase,a6
    move.l #500,d1                 ; 10s; DOS 50 ticks/s
    jsr -198(a6)                   ; dos.Delay
    endc
    endc
    lea m21d_msg_detach(pc),a0
    move.l #m21d_msg_detach_end-m21d_msg_detach,d0
    bsr.w m21d_write
    ifd M21_E_DEPTH
    ; Restore PF color bases and FULLPALETTE state BEFORE the
    ; DETACH reconstruction, never unload a possibly attached CM.
    bsr.w m21e_restore_palette
    tst.l d0
    beq.w m21d_uncertain
    endc
    lea m21d_context,a0
    movea.l m21d_intbase,a5
    movea.l m21d_gfxbase,a6
    bsr.w M21C_DETACH
    bsr.w m21d_log_status
    cmpi.l #1,m21d_call_rc
    bne.w m21d_uncertain
    bra.w m21d_close

    ifd M21_E_DEPTH
m21d_palette_refused:
    ifd M21_P2B_QUALIFY
    lea m21p2b_target,a1
    bsr.w m21p2b_seal
    endc
    ifd M21_P1E_AGA44
    ; A rejected SET may have applied some tags. Undo before CLOSE.
    bsr.w m21e_restore_palette
    tst.l d0
    beq.w m21d_uncertain
    endc
    lea m21e_msg_palette_refused,a0  ; no PC16 reloc across HUNK sections
    move.l #m21e_msg_palette_refused_end-m21e_msg_palette_refused,d0
    bsr.w m21d_write
    moveq #10,d7
    bra.w m21d_close
    endc

m21d_draw_refused:
    ifd M21_P1E_AGA44
    moveq #10,d7
    endc
    lea m21d_msg_draw_no(pc),a0
    move.l #m21d_msg_draw_no_end-m21d_msg_draw_no,d0
    bsr.w m21d_write
    bra.w m21d_close

m21d_attach_refused:
    ; The P1c code either rolled back to state1, or retains state4.
    cmpi.l #1,m21d_context
    bne.w m21d_uncertain
    ifd M21_E_DEPTH
    bsr.w m21e_restore_palette
    tst.l d0
    beq.w m21d_uncertain
    endc
    moveq #10,d7
    bra.w m21d_close

m21d_close:
    ifd M21_P2B_QUALIFY
    lea m21p2b_target,a1
    bsr.w m21p2b_seal
    endc
    lea m21d_msg_close(pc),a0
    move.l #m21d_msg_close_end-m21d_msg_close,d0
    bsr.w m21d_write
    lea m21d_context,a0
    movea.l m21d_intbase,a5
    movea.l m21d_gfxbase,a6
    bsr.w M21B_CLOSE
    bsr.w m21d_log_status
    cmpi.l #1,m21d_call_rc
    bne.w m21d_uncertain
    tst.l m21d_context
    bne.w m21d_uncertain
    ifd M21_P4B
    bsr.w m21p4b_release
    endc
    ifd M21_P2B_QUALIFY
    lea m21p2b_target,a1
    bsr.w m21p2b_retire
    endc
    lea m21d_msg_clean(pc),a0
    move.l #m21d_msg_clean_end-m21d_msg_clean,d0
    bsr.w m21d_write
    ifd M21_P1G_QUALIFY
    bsr.w m21g_memory
    endc
    rts

; A0=BitMap from OS, D0=byte pattern. Only plane[0] is altered.
; Uses graphics.GetBitMapAttr for effective dimensions/flags;
; checks TypesOfMem at both endpoints. Direct write is BEFORE attach
; for PF2; no double-buffer or DMA-safety claim for a concurrent user.
m21d_fill:
    movem.l d2-d7/a2-a3/a6,-(sp)
    movea.l a0,a2
    move.b d0,d7
    movea.l m21d_gfxbase,a6
    moveq #12,d1                   ; BMA_FLAGS
    jsr -960(a6)
    andi.l #10,d0                  ; DISPLAYABLE+STANDARD
    cmpi.l #10,d0
    bne.w m21d_fill_fail
    movea.l a2,a0
    moveq #8,d1                    ; BMA_WIDTH
    jsr -960(a6)
    cmpi.l #320,d0
    bcs.w m21d_fill_fail
    movea.l a2,a0
    moveq #0,d1                    ; BMA_HEIGHT
    jsr -960(a6)
    cmpi.l #200,d0
    bcs.w m21d_fill_fail
    movea.l a2,a0
    moveq #4,d1                    ; BMA_DEPTH
    jsr -960(a6)
    tst.l d0
    beq.w m21d_fill_fail
    moveq #0,d4
    move.w (a2),d4                 ; actual STANDARD BytesPerRow
    cmpi.l #40,d4
    bcs.w m21d_fill_fail
    cmpi.l #2048,d4
    bhi.w m21d_fill_fail
    movea.l 8(a2),a3               ; BitMap.Planes[0]
    move.l a3,d0
    beq.w m21d_fill_fail
    movea.l $0004.w,a6
    movea.l a3,a1
    jsr -534(a6)                   ; Exec.TypeOfMem
    btst #1,d0                     ; MEMF_CHIP
    beq.w m21d_fill_fail
    move.l d4,d0
    mulu.w #200,d0
    add.l a3,d0
    subq.l #1,d0
    movea.l d0,a1
    jsr -534(a6)
    btst #1,d0
    beq.w m21d_fill_fail

    move.w #199,d5
m21d_fill_row:
    move.w d4,d6
    subq.w #1,d6
m21d_fill_byte:
    move.b d7,(a3)+
    dbf d6,m21d_fill_byte
    dbf d5,m21d_fill_row
    moveq #1,d0
    bra.s m21d_fill_exit
m21d_fill_fail:
    moveq #0,d0
m21d_fill_exit:
    movem.l (sp)+,d2-d7/a2-a3/a6
    rts

    ifd M21_E_DEPTH
    include "src/native/m21/M21_P1E_PLANES_PALETTE_MC68020.s"
    endc
    ifd M21_P1F_SCROLL
    include "src/native/m21/M21_P1F_SCROLL_MC68020.s"
    endc
    ifd M21_P1G_QUALIFY
    include "src/native/m21/M21_P1G_DIAGNOSTICS_MC68020.s"
    endc

    ifd M21_P2B_QUALIFY
    include "src/native/m21/M21_P2B_OWNER_MC68020.s"
    endc
    ifd M21_P4A_QUALIFY
    include "src/native/m21/M21_P4A_DB_MC68020.s"
    ifd M21_P4B
    include "src/native/m21/M21_P4B_PF2_MC68020.s"
    endc
    endc

m21d_log_status:
    ; Called immediately after P1b or P1c, before any DOS printing.
    move.l d0,m21d_call_rc
    move.l d1,m21d_call_reason
    move.l m21d_call_rc,d0
    lea m21d_rc_hex,a1
    bsr.w m21d_hex8
    move.l m21d_call_reason,d0
    lea m21d_reason_hex,a1
    bsr.w m21d_hex8
    lea m21d_msg_status,a0
    move.l #m21d_msg_status_end-m21d_msg_status,d0
    bsr.w m21d_write
    rts

m21d_uncertain:
    ifd M21_P2B_QUALIFY
    lea m21p2b_target,a1
    bsr.w m21p2b_seal
    endc
    ; Do NOT exit: the HUNK contains RasInfo2 in writable data. Returning
    ; would unload its address while the Copper or OS may still reference it.
    ; The only recovery is emulator reset from an expendable snapshot.
    lea m21d_msg_uncertain(pc),a0
    move.l #m21d_msg_uncertain_end-m21d_msg_uncertain,d0
    bsr.w m21d_write
m21d_hold:
    movea.l m21d_dosbase,a6
    move.l #50,d1
    jsr -198(a6)
    bra.s m21d_hold

m21d_palette:
    dc.l $00020000                 ; pens 0,1
    dc.l 0,0,0
    dc.l $ffffffff,0,$ffffffff     ; pen 1 magenta
    dc.l $00020008                 ; pens 8,9
    dc.l 0,0,0
    dc.l 0,$ffffffff,$ffffffff     ; pen 9 cyan
    dc.l 0

m21d_msg_prepare: dc.b "PREPARE",10
m21d_msg_prepare_end:
m21d_msg_attach:  dc.b "ATTACH",10
m21d_msg_attach_end:
m21d_msg_detach:  dc.b "DETACH",10
m21d_msg_detach_end:
m21d_msg_close:   dc.b "CLOSE",10
m21d_msg_close_end:
m21d_msg_live:    dc.b "VISUAL 320x200x1+1 for 10s; inspect stripes and mouse",10
m21d_msg_live_end:
m21d_msg_clean:   dc.b "CLEAN: screen detached/closed (verify Chip memory manually)",10
m21d_msg_clean_end:
m21d_msg_draw_no: dc.b "DRAW REFUSED: non-standard or non-Chip bitmap",10
m21d_msg_draw_no_end:
m21d_msg_palette_skip:
    dc.b "PALETTE SKIP: Intuition ColorMap has fewer than 10 pens",10
m21d_msg_palette_skip_end:
m21d_no_mode:
    ifd M21_P1F_SCROLL
    dc.b "NO LEGACY $00000440 PF2PRI MODE: visual test SKIPPED",10
    else
    dc.b "NO LEGACY $00000400 MODE: visual test SKIPPED",10
    endc
m21d_no_mode_end:
m21d_no_int:      dc.b "ERROR: intuition.library V39 unavailable",10
m21d_no_int_end:
m21d_msg_uncertain:
    dc.b "UNSAFE RETIRE: keep CLI alive; reset WinUAE from snapshot.",10
m21d_msg_uncertain_end:
    endc

m21d_banner:
    dc.b "M21-P1d AmigaOS CLI native 68020; P1a ModeID inventory",10
m21d_banner_end:
m21d_err_gfx:
    dc.b "ERROR: graphics.library V39 unavailable",10
m21d_err_gfx_end:
m21d_dosname: dc.b "dos.library",0
m21d_gfxname: dc.b "graphics.library",0
    ifd M21_VISUAL
m21d_intname: dc.b "intuition.library",0
    endc
    even

; P1a source shared EXACTLY, not reimplemented / converted to Lib.
    include "src/native/m21/M21_P1A_DPF_MODE_SCAN_MC68020.s"
    ifd M21_VISUAL
    include "src/native/m21/M21_P1B_DPF_PREPARE_MC68020.s"
    include "src/native/m21/M21_P1C_DPF_ATTACH_MC68020.s"
    endc

    section M21D_DATA,data
m21d_dosbase: dc.l 0
m21d_gfxbase: dc.l 0
m21d_intbase: dc.l 0
m21d_stdout:  dc.l 0
m21d_count:   dc.l 0
m21d_visited: dc.l 0
m21d_scan_rc: dc.l 0
m21d_summary:
    dc.b "SCAN COUNT=$"
m21d_summary_count: dc.b "00000000"
    dc.b " VISITED=$"
m21d_summary_seen:  dc.b "00000000"
    dc.b " STATUS=$"
m21d_summary_rc:    dc.b "00000000",10
m21d_summary_end:
m21d_mode_line:
    dc.b "MODE=$"
m21d_mode_hex:  dc.b "00000000"
    dc.b " FLAGS=$"
m21d_flags_hex: dc.b "00000000"
    dc.b " MAXDEPTH=$"
m21d_depth_hex: dc.b "00000000",10
m21d_mode_line_end:
    even
    ifd M21_VISUAL
m21d_call_rc:     dc.l 0
m21d_call_reason: dc.l 0
m21d_msg_status:
    dc.b " RESULT=$"
m21d_rc_hex: dc.b "00000000"
    dc.b " REASON=$"
m21d_reason_hex: dc.b "00000000",10
m21d_msg_status_end:
    even
m21d_context: dcb.b 96,0
    endc
    ifd M21_E_DEPTH
    even
m21e_cm: dc.l 0
m21e_cm_count: dc.l 0
m21e_old_pf1: dc.l 0
m21e_old_pf2: dc.l 0
m21e_old_fulltag: dc.l 0
m21e_bases_changed: dc.l 0
m21e_setup_result: dc.l 0
m21e_get_tags:
    dc.l $80000026,0,$80000027,0,$80000039,0,0,0
m21e_set_tags:
    dc.l $8000002A,0,$8000002B,M21_E_PF2BASE,$80000038,0,0,0
m21e_restore_tags:
    dc.l $8000002A,0,$8000002B,0,$8000003A,0,0,0
m21e_palette1: dcb.l 50,0
m21e_palette2: dcb.l 50,0
m21e_msg_variant:
    ifd M21_P2B_QUALIFY
    ifd M21_P4A_QUALIFY
    ifd M21_P4A_R2
    ifd M21_P4B
    ifd M21_P4B_R2
    ifd M21_P4B_R3
    ifd M21_P4B_R4
    ifd M21_P4B_R5
    dc.b "M21P4BR5 4+4 PF2 REBUILD ON ORIGINAL PF1 / A B C",10
    else
    dc.b "M21P4BR4 4+4 CONDITIONAL PF1 REFRESH / A B C",10
    endc
    else
    dc.b "M21P4BR3 4+4 A PF1 ONLY / B PF2 ONLY / C COMBINED",10
    endc
    else
    dc.b "M21P4BR2 4+4 PF1 DB PF2 INDEPENDENT REBUILD STRESS",10
    endc
    else
    dc.b "M21P4B 4+4 PF1 DB PF2 INDEPENDENT IMMUTABLE PAGES",10
    endc
    else
    dc.b "M21P4R2 4+4 DB PF1 FIXED PF2 SCROLLVPORT",10
    endc
    else
    dc.b "M21P4A 4+4 DB PF1 FIXED PF2",10
    endc
    else
    dc.b "M21P2B 4+4 DETACHED PF2 DRAW CM256",10
    endc
    else
    ifd M21_P1F_SCROLL
    ifd M21_P1G_QUALIFY
    dc.b "M21G44 4+4 qualification CM256 MODE=$00000440",10
    else
    dc.b "M21F44 4+4 scrolling PF1 X / PF2 Y R2 CM256 MODE=$00000440",10
    endc
    else
    ifd M21E22
    dc.b "M21E22 legacy DPF 2+2 PF2BASE=8 (4+4 NOT PROVEN)",10
    endc
    ifd M21E33
    dc.b "M21E33 legacy DPF 3+3 PF2BASE=8 (4+4 NOT PROVEN)",10
    endc
    ifd M21E44
    dc.b "M21E44 legacy DPF 4+4 PF2BASE=16 R2 CM256",10
    endc
    endc
    endc
m21e_msg_variant_end:
    ifd M21E44
m21e_chiprev_message:
    dc.b "AGA CHIPREV=$"
m21e_chiprev_hex: dc.b "00000000"
    dc.b " NEED ALICE+LISA=$0000000C",10
m21e_chiprev_end:
    even
    endc
m21e_msg_live:
    ifd M21_P2B_QUALIFY
    ifd M21_P4A_QUALIFY
    ifd M21_P4B
    ifd M21_P4B_R3
    dc.b "VISUAL two setup swaps, then phase A/B/C; see PHASE marker",10
    else
    dc.b "VISUAL blue PF1 moving behind alternating orange PF2 pages",10
    endc
    else
    dc.b "VISUAL blue PF1 moving rectangle behind fixed orange PF2",10
    endc
    else
    dc.b "VISUAL PF2 bands/quad/hole/line over OS PF1; static 5s",10
    endc
    else
    ifd M21_P1F_SCROLL
    ifd M21_P1G_QUALIFY
    dc.b "VISUAL PF1 blue columns / PF2 warm bands; pen0 holes; 128 frames",10
    else
    dc.b "VISUAL PF1 X / PF2 Y, PF2 pen0 transparent; 192 direct frames",10
    endc
    else
    ifd M21E22
    dc.b "VISUAL 320x200 2+2, PF2 alloc 352x224, 10s",10
    endc
    ifd M21E33
    dc.b "VISUAL 320x200 3+3, PF2 alloc 352x224, 10s",10
    endc
    ifd M21E44
    dc.b "VISUAL 320x200 4+4, PF2 alloc 352x224, 10s",10
    endc
    endc
    endc
m21e_msg_live_end:
m21e_msg_palette_refused:
    dc.b "PALETTE REFUSED: insufficient ColorMap or VideoControl error",10
m21e_msg_palette_refused_end:
m21e_msg_config:
    dc.b "CM COUNT=$"
m21e_msg_cm_count: dc.b "00000000"
    dc.b " OLD PF1=$"
m21e_msg_old_pf1: dc.b "00000000"
    dc.b " OLD PF2=$"
m21e_msg_old_pf2: dc.b "00000000"
    dc.b " VCSET=$"
m21e_msg_setup: dc.b "00000000",10
m21e_msg_config_end:
    even
    endc
    ifd M21_P1F_SCROLL
    even
m21f_frame:   dc.l 0
m21f_result:  dc.l 0
m21f_linebuf: dcb.b 40,0
m21f_msg_done:
    ifd M21_P1G_QUALIFY
    dc.b "M21G FRAMES=$"
    else
    dc.b "M21F FRAMES=$"
    endc
m21f_counter: dc.b "00000000"
    dc.b " PF1 X PF2 Y PF2 PEN0 HOLES",10
m21f_msg_done_end:
    even
    endc
    ifd M21_P1G_QUALIFY
    even
m21g_cycle: dc.l 0
m21g_get_tags: dc.l $80000026,0,$80000027,0,$80000039,0,0,0
m21g_read_msg: dc.b "PALETTE READBACK=$"
m21g_read_hex: dc.b "00000000",10
m21g_read_end:
m21g_mem_msg: dc.b "MEM CYCLE=$"
m21g_mem_cycle: dc.b "00000000"
    dc.b " CHIP=$"
m21g_mem_chip: dc.b "00000000"
    dc.b " FAST=$"
m21g_mem_fast: dc.b "00000000",10
m21g_mem_end:
    even
    endc
m21d_rows: dcb.b 768,0

    ifd M21_P2B_QUALIFY
    even
m21p2b_target: dcb.b 84,0
m21p2b_band: dc.l 0,0,20,40
    endc

    ifd M21_P4A_QUALIFY
    even
m21p4_sb: dc.l 0,0
m21p4_ports: dc.l 0,0
m21p4_original: dc.l 0
m21p4_front: dc.l 0
m21p4_next: dc.l 0
m21p4_expected: dc.l 0,0
m21p4_desc: dcb.b 36,0
m21p4_rect: dc.l 0,0,96,200
    endc

    ifd M21_P4A_R2
    even
m21p4r2_values: dcb.l 8,0
m21p4r2_mods: dcb.w 2,0
m21p4r2_offsets: dcb.l 8,0
m21p4r2_savedmods: dcb.w 2,0
m21p4r2_stage: dc.l 0
m21p4r2_bad: dc.b "P4R2 COPPER MISMATCH OR UNOBSERVABLE STAGE=$"
m21p4r2_stage_hex: dc.b "00000000",10
m21p4r2_bad_end:
    even
    endc

    ifd M21_P4B
    even
m21p4b_alt: dc.l 0
m21p4b_front: dc.l 0
m21p4b_count: dc.l 0
m21p4b_desc: dcb.b 36,0
    endc

    ifd M21_P4B_R4
    even
m21p4r4_where: dc.l 0
m21p4r4_guard: dc.l 0
m21p4r4_actual: dc.l 0
m21p4r4_expected: dc.l 0
m21p4r4_osrc: dc.l 0
m21p4r4_skip: dc.l 0
m21p4r4_refresh: dc.l 0
m21p4r4_countmsg:
    ifd M21_P4B_R5
    dc.b "P4BR5 CSB MATCH=$"
    else
    dc.b "P4BR4 CSB MATCH=$"
    endc
m21p4r4_skiphex: dc.b "00000000"
    dc.b " REFRESH=$"
m21p4r4_refreshhex: dc.b "00000000",10
m21p4r4_countend:
m21p4r4_failmsg:
    ifd M21_P4B_R5
    dc.b "P4BR5 FAIL PHASE=$"
    else
    dc.b "P4BR4 FAIL PHASE=$"
    endc
m21p4r4_phasehex: dc.b "00000000"
    dc.b " ITER=$"
m21p4r4_iterhex: dc.b "00000000"
    dc.b " WHERE=$"
m21p4r4_wherehex: dc.b "00000000"
    dc.b " GUARD=$"
m21p4r4_guardhex: dc.b "00000000"
    dc.b " OSRC=$"
m21p4r4_osrchex: dc.b "00000000",10
m21p4r4_failend:
m21p4r4_ptrmsg:
    ifd M21_P4B_R5
    dc.b "P4BR5 PF1 EXPECTED=$"
    else
    dc.b "P4BR4 PF1 EXPECTED=$"
    endc
m21p4r4_exphex: dc.b "00000000"
    dc.b " ACTUAL=$"
m21p4r4_acthex: dc.b "00000000"
    dc.b " COPPER_STAGE=$"
m21p4r4_copperhex: dc.b "00000000",10
m21p4r4_ptrend:
    even
    endc
