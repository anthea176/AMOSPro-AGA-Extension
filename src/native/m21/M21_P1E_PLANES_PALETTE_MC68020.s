; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1e helper for P1d CLI HUNK when M21_E_DEPTH is defined.
; Included inside CODE section, not callable from AMOS/AP20.
; Wrapper defines M21_E_DEPTH, M21_E_COLORS, M21_E_PF2BASE,
; M21_E_NEED and M21_E_PF_LABEL.
; CANDIDATE TEST ONLY: 2+2, 3+3, 4+4, legacy DPF ModeID $400.
; Do not infer this demonstrates extended AGA ModeIDs.
; Exec V39+ TypeOfMem -534; Gfx V39+ GetBitMapAttr -960,
; VideoControl -708, LoadRGB32 -882. All OS calls task context.
; VideoControl updates taglists; never re-use changed GET list.
; ColorMap belongs to this private Intuition Screen; no transfer.
;
; m21e_fill_all:
;   in A0=BitMap, D0=local PF number 0 or 1
;   out D0=1 success or 0 refusal; preserves D2-D7/A2-A6.
;   Checks every bitplane's start/end Chip property BEFORE any write.
;   Writes only visible 320x200 pixels within independent strides.
; m21e_setup_palette:
;   in m21d_context.ViewPort prepared standard, state1.
;   out D0=1 success / 0 refusal; no displayed PF2 yet.
;   Saves original PF bases and FULLPALETTE flag via public GET tags,
;   then SET base PF1=0/PF2=8 or16, FULLPALETTE_SET.
; m21e_restore_palette:
;   out D0=1 success/0 refusal; restore before P1c DETACH.
; m21e_load_palette:
;   call only AFTER P1c ATTACH -> MakeScreen/RethinkDisplay success;
;   writes two RGB32 lists; never before viewport reconstruction.

m21e_fill_all:
    movem.l d2-d7/a2-a6,-(sp)
    movea.l a0,a2
    move.b d0,d7              ; PF0/PF1
    move.l a2,d0
    cmpi.l #4096,d0
    bcs.w m21e_fill_bad
    btst #0,d0
    bne.w m21e_fill_bad
    movea.l m21d_gfxbase,a6
    movea.l a2,a0
    moveq #12,d1              ; BMA_FLAGS
    jsr -960(a6)
    andi.l #10,d0             ; STANDARD and DISPLAYABLE
    cmpi.l #10,d0
    bne.w m21e_fill_bad
    movea.l a2,a0
    moveq #8,d1               ; BMA_WIDTH
    jsr -960(a6)
    tst.b d7
    beq.s m21e_f_width_pf1
    cmpi.l #352,d0           ; PF2 allocation independent width
    bcs.w m21e_fill_bad
    bra.s m21e_f_width_ok
m21e_f_width_pf1:
    cmpi.l #320,d0
    bcs.w m21e_fill_bad
m21e_f_width_ok:
    movea.l a2,a0
    moveq #0,d1               ; BMA_HEIGHT
    jsr -960(a6)
    tst.b d7
    beq.s m21e_f_height_pf1
    cmpi.l #224,d0           ; PF2 allocation independent height
    bcs.w m21e_fill_bad
    bra.s m21e_f_height_ok
m21e_f_height_pf1:
    cmpi.l #200,d0
    bcs.w m21e_fill_bad
m21e_f_height_ok:
    movea.l a2,a0
    moveq #4,d1               ; BMA_DEPTH
    jsr -960(a6)
    cmpi.l #M21_E_DEPTH,d0
    bne.w m21e_fill_bad      ; actual independent depth must match
    moveq #0,d5
    move.w (a2),d5            ; STANDARD effective stride
    cmpi.l #40,d5
    bcs.w m21e_fill_bad
    cmpi.l #2048,d5
    bhi.w m21e_fill_bad

    ; Verify every plane and its last visible row without writing.
    moveq #M21_E_DEPTH-1,d4
    lea 8(a2),a4
m21e_verify_plane:
    movea.l (a4)+,a3
    move.l a3,d0
    beq.w m21e_fill_bad
    movea.l $0004.w,a6
    movea.l a3,a1
    jsr -534(a6)              ; Exec.TypeOfMem(start)
    btst #1,d0                 ; MEMF_CHIP
    beq.w m21e_fill_bad
    move.l d5,d0
    mulu.w #199,d0
    addi.l #39,d0
    add.l a3,d0
    movea.l d0,a1
    jsr -534(a6)              ; Exec.TypeOfMem(last visible byte)
    btst #1,d0
    beq.w m21e_fill_bad
    dbf d4,m21e_verify_plane

    ; Bit 0/1/2 vary along X, bit 3 toggles every row. The 4-bit
    ; pattern spans every pen index 0..15; PF2 includes transparent 0.
    lea 8(a2),a4
    moveq #0,d4
m21e_fill_plane:
    movea.l (a4)+,a3
    lea m21e_pf1patterns(pc),a0
    tst.b d7
    beq.s m21e_select_pattern
    lea m21e_pf2patterns(pc),a0
m21e_select_pattern:
    moveq #0,d3
    move.b 0(a0,d4.w),d3
    move.w #199,d2
m21e_fill_row:
    moveq #39,d6
m21e_fill_byte:
    move.b d3,(a3)+
    dbf d6,m21e_fill_byte
    adda.l d5,a3
    suba.l #40,a3
    cmpi.w #3,d4
    bne.s m21e_no_toggle
    not.b d3
m21e_no_toggle:
    dbf d2,m21e_fill_row
    addq.w #1,d4
    cmpi.w #M21_E_DEPTH,d4
    bcs.w m21e_fill_plane
    moveq #1,d0
    bra.s m21e_fill_out
m21e_fill_bad:
    moveq #0,d0
m21e_fill_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; graphics.VideoControl(ColorMap*, TagItem*), d0 NULL = success.
; Query and set only on our Intuition private screen and pin the cm.
m21e_setup_palette:
    movem.l d2-d7/a2-a6,-(sp)
    moveq #0,d0
    movea.l m21d_context+12,a2
    move.l a2,d2
    beq.w m21e_setup_out
    movea.l 4(a2),a3         ; ViewPort.ColorMap
    move.l a3,d2
    beq.w m21e_setup_out
    ifnd M21_P1E_AGA44
    cmpi.w #M21_E_NEED,2(a3) ; ColorMap.Count: highest PF2 pen +1
    bcs.w m21e_setup_out
    endc
    move.l a3,m21e_cm
    moveq #0,d2
    move.w 2(a3),d2
    move.l d2,m21e_cm_count
    ifd M21_P1E_AGA44
    ; 32 visible pens, but VTAG_FULLPALETTE can emit all 256.
    ; Log actual Count even on refusal. Never trust the request alone.
    cmpi.w #M21_E_NEED,2(a3)
    bcs.w m21e_setup_out
    endc
    movea.l m21d_gfxbase,a6
    movea.l a3,a0
    lea m21e_get_tags,a1
    jsr -708(a6)
    tst.l d0
    ifd M21_P1E_AGA44
    bne.w m21e_setup_failed
    else
    bne.w m21e_setup_out
    endc
    move.l m21e_get_tags+4,m21e_old_pf1
    move.l m21e_get_tags+12,m21e_old_pf2
    move.l m21e_get_tags+16,m21e_old_fulltag
    ; GET->SET/CLR conversion is documented, validate returned tags.
    cmpi.l #$8000002A,m21e_get_tags
    bne.w m21e_setup_out
    cmpi.l #$8000002B,m21e_get_tags+8
    bne.w m21e_setup_out
    move.l m21e_old_fulltag,d2
    cmpi.l #$80000038,d2
    beq.s m21e_fulltag_ok
    cmpi.l #$8000003A,d2
    bne.w m21e_setup_out
m21e_fulltag_ok:
    ifd M21_P1E_AGA44
    ; V40 FULLPALETTE_GET always returns SET, ti_Data 0 (off) or -1.
    ; Also accept explicit CLR. Keep the two original raw bases intact.
    cmpi.l #$8000003A,d2
    beq.s m21e_full_saved
    tst.l m21e_get_tags+20
    bne.s m21e_full_saved
    move.l #$8000003A,m21e_old_fulltag
m21e_full_saved:
    ; Fresh screen defaults identify which public tag controls bank 1.
    ; V40 returns 8/0, other implementations may return 0/8. Refuse
    ; unknown layouts before changing anything in the ColorMap.
    tst.l m21e_old_pf1
    beq.s m21e_normal_bases
    cmpi.l #8,m21e_old_pf1
    bne.w m21e_setup_failed
    tst.l m21e_old_pf2
    bne.w m21e_setup_failed
    move.l #M21_E_PF2BASE,m21e_set_tags+4
    clr.l m21e_set_tags+12
    bra.s m21e_bases_ready
m21e_normal_bases:
    cmpi.l #8,m21e_old_pf2
    bne.w m21e_setup_failed
m21e_bases_ready:
    move.l #1,m21e_bases_changed  ; allow rollback even on partial SET
    else
    ; Preserve original 0..255 bases for later, do not read/write
    ; ColorMap private fields. Reject impossible values.
    cmpi.l #255,m21e_old_pf1
    bhi.w m21e_setup_out
    cmpi.l #255,m21e_old_pf2
    bhi.w m21e_setup_out
    endc

    movea.l a3,a0
    lea m21e_set_tags,a1
    jsr -708(a6)
    tst.l d0
    ifd M21_P1E_AGA44
    bne.s m21e_setup_failed
    moveq #1,d0
    bra.s m21e_setup_out
m21e_setup_failed:
    moveq #0,d0                   ; OS error != boolean success
    else
    bne.w m21e_setup_out     ; frozen E22/E33
    move.l #1,m21e_bases_changed
    moveq #1,d0
    endc
m21e_setup_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; Call before DETACH, so DETACH's MakeScreen rebuilds original PF base.
; Also call after clean failed ATTACH before P1b CLOSE. If restore
; fails, keep CLI/HUNK loaded (the screen may still refer to cm).
m21e_restore_palette:
    movem.l d2-d7/a2-a6,-(sp)
    moveq #1,d0
    tst.l m21e_bases_changed
    beq.s m21e_restore_out
    move.l m21e_old_pf1,m21e_restore_tags+4
    move.l m21e_old_pf2,m21e_restore_tags+12
    move.l m21e_old_fulltag,m21e_restore_tags+16
    movea.l m21e_cm,a0
    movea.l m21d_gfxbase,a6
    lea m21e_restore_tags,a1
    jsr -708(a6)
    tst.l d0
    bne.s m21e_restore_fail
    clr.l m21e_bases_changed
    moveq #1,d0
    bra.s m21e_restore_out
m21e_restore_fail:
    moveq #0,d0
m21e_restore_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; Build two RGB32 tables with precisely 2^depth pens each.
; No out-of-range color index, no writes before MakeScreen.
m21e_load_palette:
    movem.l d2-d7/a2-a6,-(sp)
    move.l #M21_E_COLORS*65536,m21e_palette1
    move.l #M21_E_COLORS*65536+M21_E_PF2BASE,m21e_palette2
    lea m21e_master1(pc),a2
    lea m21e_palette1+4,a3
    moveq #M21_E_COLORS*3-1,d2
m21e_copy1:
    move.l (a2)+,(a3)+
    dbf d2,m21e_copy1
    clr.l (a3)
    lea m21e_master2(pc),a2
    lea m21e_palette2+4,a3
    moveq #M21_E_COLORS*3-1,d2
m21e_copy2:
    move.l (a2)+,(a3)+
    dbf d2,m21e_copy2
    clr.l (a3)
    movea.l m21d_context+12,a0
    lea m21e_palette1,a1
    movea.l m21d_gfxbase,a6
    jsr -882(a6)              ; LoadRGB32 AFTER completed rebuild
    movea.l m21d_context+12,a0
    lea m21e_palette2,a1
    jsr -882(a6)
    movem.l (sp)+,d2-d7/a2-a6
    rts

; Print actual ColorMap.Count, original bases and VCSET result.
; Diagnostic line is meaningful even when the palette setup refuses.
m21e_print_config:
    movem.l d2-d7/a2-a6,-(sp)
    move.l m21e_cm_count,d0
    lea m21e_msg_cm_count,a1
    bsr.w m21d_hex8
    move.l m21e_old_pf1,d0
    lea m21e_msg_old_pf1,a1
    bsr.w m21d_hex8
    move.l m21e_old_pf2,d0
    lea m21e_msg_old_pf2,a1
    bsr.w m21d_hex8
    move.l m21e_setup_result,d0
    lea m21e_msg_setup,a1
    bsr.w m21d_hex8
    lea m21e_msg_config,a0
    move.l #m21e_msg_config_end-m21e_msg_config,d0
    bsr.w m21d_write
    movem.l (sp)+,d2-d7/a2-a6
    rts

; 0..7 tested in 2+2/3+3, plus bit 3 in 4+4 on alternating rows.
m21e_pf1patterns: dc.b $55,$33,$0f,$ff
m21e_pf2patterns: dc.b $f0,$cc,$aa,$ff
    even

; RGB32 master tables are NOT directly given to graphics: count is
; cropped to the actual depth via the live list in the HUNK's DATA.
; The two banks use deliberately distinct color hues.
m21e_master1:
    dc.l $00000000,$00000000,$00000000   ; PF1 local pen 0
    dc.l $ffffffff,$00000000,$00000000   ; PF1 local pen 1
    dc.l $22222222,$ffffffff,$00000000   ; PF1 local pen 2
    dc.l $ffffffff,$ffffffff,$00000000   ; PF1 local pen 3
    dc.l $22222222,$00000000,$ffffffff   ; PF1 local pen 4
    dc.l $ffffffff,$00000000,$ffffffff   ; PF1 local pen 5
    dc.l $22222222,$ffffffff,$ffffffff   ; PF1 local pen 6
    dc.l $ffffffff,$ffffffff,$ffffffff   ; PF1 local pen 7
    dc.l $77777777,$55555555,$33333333   ; PF1 local pen 8
    dc.l $ffffffff,$55555555,$33333333   ; PF1 local pen 9
    dc.l $77777777,$ffffffff,$33333333   ; PF1 local pen 10
    dc.l $ffffffff,$ffffffff,$33333333   ; PF1 local pen 11
    dc.l $77777777,$55555555,$ffffffff   ; PF1 local pen 12
    dc.l $ffffffff,$55555555,$ffffffff   ; PF1 local pen 13
    dc.l $77777777,$ffffffff,$ffffffff   ; PF1 local pen 14
    dc.l $ffffffff,$ffffffff,$ffffffff   ; PF1 local pen 15
m21e_master2:
    dc.l $00000000,$00000000,$00000000   ; PF2 local pen 0
    dc.l $ffffffff,$33333333,$66666666   ; PF2 local pen 1
    dc.l $00000000,$ffffffff,$66666666   ; PF2 local pen 2
    dc.l $ffffffff,$ffffffff,$66666666   ; PF2 local pen 3
    dc.l $00000000,$33333333,$ffffffff   ; PF2 local pen 4
    dc.l $ffffffff,$33333333,$ffffffff   ; PF2 local pen 5
    dc.l $00000000,$ffffffff,$ffffffff   ; PF2 local pen 6
    dc.l $ffffffff,$ffffffff,$ffffffff   ; PF2 local pen 7
    dc.l $55555555,$77777777,$ffffffff   ; PF2 local pen 8
    dc.l $ffffffff,$77777777,$ffffffff   ; PF2 local pen 9
    dc.l $55555555,$ffffffff,$ffffffff   ; PF2 local pen 10
    dc.l $ffffffff,$ffffffff,$ffffffff   ; PF2 local pen 11
    dc.l $55555555,$77777777,$ffffffff   ; PF2 local pen 12
    dc.l $ffffffff,$77777777,$ffffffff   ; PF2 local pen 13
    dc.l $55555555,$ffffffff,$ffffffff   ; PF2 local pen 14
    dc.l $ffffffff,$ffffffff,$ffffffff   ; PF2 local pen 15
