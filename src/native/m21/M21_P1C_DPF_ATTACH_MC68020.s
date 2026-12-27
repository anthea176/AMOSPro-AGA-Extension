; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1c - EXPERIMENTAL native DPF attach / detach, isolated from AP20.
; CALL ONLY on an exclusive, private, quiet Intuition screen prepared by P1b.
; CANDIDATE FULL 32-bit DPF ModeID at context +60 MUST come from P1a
; OS Display Database enumeration. Code NEVER synthesizes or truncates ID.
; V39+ legacy-only conversion: original and candidate HIGH WORDS == ZERO;
; candidate must equal original OR $400 (P1f: $440) (checked, not constructed).
; Extended PAL/NTSC AGA mode IDs are REFUSED, not assumed supported.
; 4+4 needs AGA Alice+Lisa ChipRevBits0 as well as MaxDepth >= 8;
; it remains UNPROVEN until real WinUAE/physical visual observation.
; No drawing, palette, Copper, direct DMA or library/Screen ownership changes.
;
; Call: A0 -> P1b owned 96-byte context; A5 IntuitionBase V39+;
;       A6 GfxBase V39+, both borrowed/pinned; 68020 user task only.
; Entry+0 ATTACH: state=1 -> state=3 if MakeScreen + Rethink succeed.
; Entry+4 DETACH: state=3/4 -> state=1 if rebuild + 2 WaitTOF succeed.
; D0=1,D1=0 success; D0=0,D1=1 bad state/ABI; D0=0,D1=2
; unsupported candidate/mismatch; D0=0,D1=3 ownership changed;
; D0=0,D1=4 attach failed but rollback was fully rebuilt;
; D0=-211,D1=5 uncertain post-publication state; preserve ALL ownership,
; NEVER run P1b Close/Free until DETACH succeeds (state=1).
; D2-D7/A0-A6 preserved, A3 unmodified, no AMOS stack/slots.
;
; P1b context offsets: state +0; Screen +4; bitmap2 +8;
; viewport +12; ras1 +16; old Next +20 (always zero); saved modes +24
; (word); candidate DPF ModeID +60; RasInfo2 in-place +64 to +75.
; P1b Close only accepts state 1/2, so state 3/4 fail-closed.
; IMPORTANT: locking/Forbid only covers the two ViewPort field writes;
; never call MakeScreen/RethinkDisplay while forbidden.
; Reference: AmigaOS Classic Intuition Screens dualplayfield.c explicitly
; forbids upper-half nonzero and uses Forbid/Permit, MakeScreen/Rethink.
; NDK graphics/view.i: ViewPort.Modes+32, RasInfo+36, V_DUALPF=$0400;
; RasInfo.Next+0. V39 MakeScreen/RethinkDisplay return 0 success.
; gfx NextDisplayInfo/DTAG_DISP/DTAG_DIMS as P1a; Check ABI on real OS.
; Library vectors: Exec Forbid -132, Permit -138; Intuition MakeScreen
; -378, RethinkDisplay -390; Gfx GetVPModeID -792,
; GetDisplayInfoData -756, WaitTOF -270.
; A successful RethinkDisplay + 2 WaitTOF is a PROTOCOL assumption until
; real chipset/DMA qualification; never call this from an interrupt.

    ifd M21_P1F_SCROLL
M21C_DPF_BITS   equ $0440        ; V_DUALPF | V_PFBA: pen 0 of PF2 reveals PF1
    else
M21C_DPF_BITS   equ $0400
    endc
M21C_STATE      equ 0
M21C_SCREEN     equ 4
M21C_BM2        equ 8
M21C_VP         equ 12
M21C_RI1        equ 16
M21C_OLD_NEXT   equ 20
M21C_OLD_MODES  equ 24
M21C_MODE       equ 32
M21C_D1         equ 44
M21C_D2         equ 56
M21C_DPF_ID     equ 60
M21C_RI2        equ 64
M21C_RI2_BM     equ 68
M21C_FRAME      equ 160

M21C_ATTACH:
    bra.w m21c_attach_entry
M21C_DETACH:
    bra.w m21c_detach_entry

m21c_attach_entry:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    moveq #1,d1
    bsr.w m21c_validate_bases
    tst.l d0
    beq.w m21c_return
    cmpi.l #1,M21C_STATE(a4)
    bne.w m21c_bad_state
    move.l M21C_RI1(a4),d0
    beq.w m21c_bad_state
    move.l M21C_VP(a4),d0
    beq.w m21c_bad_state
    move.l M21C_SCREEN(a4),d0
    beq.w m21c_bad_state
    tst.l M21C_BM2(a4)
    beq.w m21c_bad_state
    movea.l M21C_VP(a4),a3
    movea.l M21C_RI1(a4),a2
    move.l 36(a3),d0
    cmp.l a2,d0
    bne.w m21c_changed
    tst.l (a2)
    bne.w m21c_changed
    move.w 32(a3),d0
    andi.w #$0400,d0
    bne.w m21c_changed
    tst.l M21C_RI2(a4)
    bne.w m21c_bad_state
    move.l M21C_RI2_BM(a4),d0
    cmp.l M21C_BM2(a4),d0
    bne.w m21c_bad_state

    bsr.w m21c_qualified_mode
    tst.l d0
    beq.w m21c_unsupported
    ; Snapshot only the legacy word; never restore OS-owned VP_HIDE
    ; blindly after RethinkDisplay. Restore only the bits owned here.
    movea.l M21C_VP(a4),a3
    movea.l M21C_RI1(a4),a2
    move.l (a2),M21C_OLD_NEXT(a4)  ; zero is required
    move.w 32(a3),M21C_OLD_MODES(a4)
    move.l #4,M21C_STATE(a4)       ; ambiguous until proven published

    bsr.w m21c_link_fields
    bsr.w m21c_make_rethink
    tst.l d0
    bne.w m21c_attach_recover
    movea.l M21C_VP(a4),a3
    movea.l M21C_RI1(a4),a2
    move.l (a2),d0
    lea M21C_RI2(a4),a1
    cmp.l a1,d0
    bne.w m21c_attach_recover
    move.w 32(a3),d0
    andi.w #M21C_DPF_BITS,d0
    ifd M21_P1F_SCROLL
    cmpi.w #M21C_DPF_BITS,d0
    bne.w m21c_attach_recover
    else
    beq.w m21c_attach_recover
    endc
    move.l #3,M21C_STATE(a4)
    moveq #1,d0
    moveq #0,d1
    bra.w m21c_return

m21c_attach_recover:
    ; Recover via the same detachment & OS rebuild used on normal Close.
    bsr.w m21c_detach_body
    cmpi.l #1,d0
    bne.w m21c_uncertain
    moveq #0,d0
    moveq #4,d1
    bra.w m21c_return

m21c_detach_entry:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    moveq #1,d1
    bsr.w m21c_validate_bases
    tst.l d0
    beq.w m21c_return
    move.l M21C_STATE(a4),d0
    cmpi.l #3,d0
    beq.w m21c_detach_allowed
    cmpi.l #4,d0
    bne.w m21c_bad_state
m21c_detach_allowed:
    bsr.w m21c_detach_body
    cmpi.l #1,d0
    bne.w m21c_uncertain
    moveq #1,d0
    moveq #0,d1
    bra.w m21c_return

m21c_bad_state:
    moveq #0,d0
    moveq #1,d1
    bra.w m21c_return
m21c_unsupported:
    moveq #0,d0
    moveq #2,d1
    bra.w m21c_return
m21c_changed:
    moveq #0,d0
    moveq #3,d1
    bra.w m21c_return
m21c_uncertain:
    move.l #-211,d0
    moveq #5,d1
m21c_return:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; Precondition for both entrypoints: no null/misaligned pointers, pinned
; libraries, exact V39+ return codes and valid negative LVO vector extents.
; "Pointer is aligned" is NOT allocation provenance; caller owns lifetime.
m21c_validate_bases:
    moveq #0,d0
    move.l a4,d2
    cmpi.l #4096,d2
    bcs.s m21c_vb_no
    btst #0,d2
    bne.s m21c_vb_no
    move.l a5,d2
    cmpi.l #4096,d2
    bcs.s m21c_vb_no
    btst #0,d2
    bne.s m21c_vb_no
    cmpi.w #39,20(a5)
    bcs.s m21c_vb_no
    cmpi.w #390,16(a5)
    bcs.s m21c_vb_no
    move.l a6,d2
    cmpi.l #4096,d2
    bcs.s m21c_vb_no
    btst #0,d2
    bne.s m21c_vb_no
    cmpi.w #39,20(a6)
    bcs.s m21c_vb_no
    cmpi.w #792,16(a6)
    bcs.s m21c_vb_no
    moveq #1,d0
m21c_vb_no:
    rts

; P1a candidate already enumerated; fail CLOSED if full 32-bit ID is
; extended or not exactly the documented legacy DPF variant.
; Candidate is checked, NEVER generated or passed to VideoControl SET.
m21c_qualified_mode:
    ifd M21_ALPHA36
    movea.l M21C_VP(a4),a0
    jsr -792(a6)
    cmp.l M21C_MODE(a4),d0
    bne.s m21c_alpha36_no
    movea.l a4,a0
    bsr.w M21A36_MODE
    rts
m21c_alpha36_no:
    moveq #0,d0
    rts
    else
    move.l M21C_DPF_ID(a4),d5
    move.l d5,d0
    swap d0
    tst.w d0
    bne.w m21c_qno
    move.l M21C_MODE(a4),d6
    move.l d6,d0
    swap d0
    tst.w d0
    bne.w m21c_qno
    move.l d6,d0
    ori.l #M21C_DPF_BITS,d0
    cmp.l d5,d0
    bne.w m21c_qno
    movea.l M21C_VP(a4),a0
    jsr -792(a6)                  ; GetVPModeID, ULONG in D0
    cmp.l d6,d0
    bne.w m21c_qno

    lea -M21C_FRAME(sp),sp
    movea.l sp,a2
    suba.l a0,a0
    movea.l a2,a1
    moveq #64,d0
    move.l #$80000000,d1         ; DTAG_DISP
    move.l d5,d2
    jsr -756(a6)
    cmpi.l #22,d0
    bcs.w m21c_qbadframe
    cmpi.l #64,d0
    bhi.w m21c_qbadframe
    cmpi.l #$80000000,(a2)
    bne.w m21c_qbadframe
    tst.w 16(a2)                  ; NotAvailable
    bne.w m21c_qbadframe
    move.l 18(a2),d7             ; DIPF
    ifd M21_P1F_SCROLL
    btst #2,d7                   ; DIPF_IS_PF2PRI
    beq.w m21c_qbadframe
    endc
    btst #1,d7                   ; DIPF_IS_DUALPF
    beq.w m21c_qbadframe
    move.l d7,d0
    andi.l #$80001008,d0         ; FOREIGN | EHB | HAM
    bne.w m21c_qbadframe
    move.l M21C_D1(a4),d4
    add.l M21C_D2(a4),d4
    cmpi.l #8,d4
    bhi.w m21c_qbadframe
    cmpi.l #6,d4
    bls.s m21c_qdepth
    ifd M21_P1E_AGA44
    ; Special opt-in variant for M21E44 and M21F44. Standard P1c/M21VIEW,
    ; M21E22 and M21E33 retain byte-identical legacy behavior.
    ; A default-monitor legacy DPF record may report 8 MaxDepth but
    ; omit DIPF_IS_AA ($00010000). It is NOT a chip-presence test.
    ; For the 4+4 probe, require BOTH real AGA chips reported by the
    ; public graphics.library V39 GfxBase.ChipRevBits0 at offset $EC:
    ; GFXF_AA_ALICE=$04 and GFXF_AA_LISA=$08 (NDK gfxbase.i).
    ; Do not infer AGA from 8 MaxDepth alone or from emulator settings.
    ; Keep seven-plane configurations refused pending separate proof.
    cmpi.l #8,d4
    bne.w m21c_qbadframe
    moveq #0,d0
    move.b 236(a6),d0            ; ChipRevBits0 ($EC) V39 GraphicsBase
    andi.b #$0c,d0               ; Alice + Lisa, never just one chip
    cmpi.b #$0c,d0
    bne.w m21c_qbadframe
    else
    ; Legacy fixed gate remains unchanged in all pre-P1e44 builds.
    btst #16,d7                   ; >6 planes requires AA mode property
    beq.w m21c_qbadframe
    endc
m21c_qdepth:
    suba.l a0,a0
    lea 64(a2),a1
    moveq #88,d0
    move.l #$80001000,d1         ; DTAG_DIMS
    move.l d5,d2
    jsr -756(a6)
    cmpi.l #18,d0
    bcs.w m21c_qbadframe
    cmpi.l #88,d0
    bhi.w m21c_qbadframe
    cmpi.l #$80001000,64(a2)
    bne.w m21c_qbadframe
    moveq #0,d0
    move.w 80(a2),d0             ; DimensionInfo.MaxDepth
    cmp.l d4,d0
    bcs.w m21c_qbadframe
    lea M21C_FRAME(sp),sp
    moveq #1,d0
    rts
m21c_qbadframe:
    lea M21C_FRAME(sp),sp
m21c_qno:
    moveq #0,d0
    rts

    endc

; A4 owner context; A5 IntuitionBase, A6 GfxBase.
; Interleaving OS task switch is forbidden ONLY for paired field writes.
m21c_link_fields:
    move.l a6,-(sp)
    movea.l $0004.w,a6
    jsr -132(a6)                 ; Exec.Forbid
    movea.l (sp)+,a6
    movea.l M21C_RI1(a4),a2
    lea M21C_RI2(a4),a1
    move.l a1,(a2)
    movea.l M21C_VP(a4),a3
    ori.w #M21C_DPF_BITS,32(a3)  ; legacy flags only
    move.l a6,-(sp)
    movea.l $0004.w,a6
    jsr -138(a6)                 ; Exec.Permit
    movea.l (sp)+,a6
    rts

m21c_unlink_fields:
    move.l a6,-(sp)
    movea.l $0004.w,a6
    jsr -132(a6)
    movea.l (sp)+,a6
    movea.l M21C_RI1(a4),a2
    clr.l (a2)                   ; known old Next must be NULL
    movea.l M21C_VP(a4),a3
    ifd M21_P1F_SCROLL
    move.w M21C_OLD_MODES(a4),d0
    andi.w #M21C_DPF_BITS,d0
    move.w 32(a3),d1
    andi.w #$FBBF,d1             ; preserve live Intuition bits including HIDE
    or.w d1,d0
    move.w d0,32(a3)
    else
    andi.w #$FBFF,32(a3)         ; only remove our V_DUALPF bit
    endc
    move.l a6,-(sp)
    movea.l $0004.w,a6
    jsr -138(a6)
    movea.l (sp)+,a6
    rts

m21c_make_rethink:
    move.l a6,-(sp)
    movea.l a5,a6
    movea.l M21C_SCREEN(a4),a0
    jsr -378(a6)                 ; Intuition.MakeScreen
    movea.l (sp)+,a6
    tst.l d0
    bne.s m21c_mr_fail
    move.l a6,-(sp)
    movea.l a5,a6
    jsr -390(a6)                 ; Intuition.RethinkDisplay
    movea.l (sp)+,a6
    tst.l d0
    bne.s m21c_mr_fail
    moveq #0,d0
    rts
m21c_mr_fail:
    moveq #1,d0
    rts

; Common retirement or rollback. State 3/4 keeps ALL pointers alive until
; MakeScreen/RethinkDisplay succeed, then waits 2 tops of frame.
; If the OS or another actor has changed the ViewPort linkage, refuse to
; overwrite their pointer or free the bitmap; user must diagnose ownership.
m21c_detach_body:
    move.l #4,M21C_STATE(a4)
    movea.l M21C_VP(a4),a3
    movea.l M21C_RI1(a4),a2
    move.l a3,d0
    beq.w m21c_db_no
    move.l a2,d0
    beq.w m21c_db_no
    move.l 36(a3),d0
    cmp.l a2,d0
    bne.w m21c_db_no
    lea M21C_RI2(a4),a1
    move.l (a2),d0
    cmp.l a1,d0
    beq.s m21c_db_unlink
    tst.l d0
    bne.w m21c_db_no
m21c_db_unlink:
    bsr.w m21c_unlink_fields
    bsr.w m21c_make_rethink
    tst.l d0
    bne.w m21c_db_no
    movea.l M21C_RI1(a4),a2
    tst.l (a2)
    bne.w m21c_db_no
    movea.l M21C_VP(a4),a3
    move.w 32(a3),d0
    ifd M21_P1F_SCROLL
    move.w M21C_OLD_MODES(a4),d1
    eor.w d1,d0
    endc
    andi.w #M21C_DPF_BITS,d0
    bne.w m21c_db_no
    jsr -270(a6)                 ; WaitTOF twice before PF2 retire
    jsr -270(a6)
    clr.l M21C_OLD_NEXT(a4)
    clr.w M21C_OLD_MODES(a4)
    move.l #1,M21C_STATE(a4)
    moveq #1,d0
    rts
m21c_db_no:
    moveq #0,d0
    rts
