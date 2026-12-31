; AGA_NATIVE_MIN_CPU: MC68020
; One DPF-owned OS font, independent of legacy R37/R38. Serialized AMOS.
; +852 reserved allocation base for later BankFont; no bank ownership yet.
G4B_FONT equ 848
G4B_ALLOC equ 852
G4B_KIND equ 856
G4B_FRAME equ 160

m21_g4b1_font_select:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -G4B_FRAME(sp),sp
    move.l d3,d7
    movea.l (a3)+,a4
    bsr.w g4b_owner
    tst.l d0
    beq.w g4b_no
    movea.l a0,a2
    move.l 100(a2),d6
    move.l a6,d5
    ; Valid AMOS string descriptor, even and both ends in managed memory.
    move.l a4,d0
    bne.s g4b_descriptor
    tst.l d7                   ; legacy empty-string NULL sentinel
    bne.w g4b_no
    moveq #0,d4
    bra.w g4b_commit
g4b_descriptor:
    cmpi.l #4096,d0
    blo.w g4b_no
    btst #0,d0
    bne.w g4b_no
    bsr.l g4_mem
    tst.l d0
    beq.w g4b_no
    move.l a4,d0
    addq.l #1,d0
    bsr.l g4_mem
    tst.l d0
    beq.w g4b_no
    moveq #0,d4
    move.w (a4),d4
    tst.l d7
    bne.s g4b_load
    tst.l d4
    bne.w g4b_no
    ; Reset: no new font, release exactly one previous reference.
    moveq #0,d4
    bra.w g4b_commit

g4b_load:
    cmpi.l #255,d7
    bhi.w g4b_no
    tst.l d4
    beq.w g4b_no
    cmpi.l #127,d4
    bhi.w g4b_no
    move.l a4,d0
    addq.l #1,d0
    add.l d4,d0
    bcs.w g4b_no
    bsr.l g4_mem
    tst.l d0
    beq.w g4b_no
    ; TextAttr 0..7, name 8..135; library name is PIC constant.
    lea 8(sp),a0
    move.l a0,(sp)
    move.w d7,4(sp)
    clr.w 6(sp)
    lea 2(a4),a1
    subq.l #1,d4
g4b_name:
    move.b (a1)+,d0
    beq.w g4b_no
    move.b d0,(a0)+
    dbf d4,g4b_name
    clr.b (a0)
    lea g4b_diskfont(pc),a1
    moveq #0,d0
    movea.l 4.w,a6
    jsr -552(a6)               ; OpenLibrary
    tst.l d0
    beq.w g4b_no
    movea.l d0,a6
    movea.l sp,a0
    jsr -30(a6)                ; OpenDiskFont, A0 TextAttr
    move.l d0,d4
    movea.l a6,a1
    movea.l 4.w,a6
    jsr -414(a6)               ; CloseLibrary even when OpenDiskFont fails
    tst.l d4
    beq.w g4b_no
    movea.l d4,a0
    bsr.w g4b_valid_font
    tst.l d0
    beq.w g4b_discard

g4b_commit:
    ; The owner may not be changed across any OS call. A5 unchanged.
    bsr.w g4b_owner
    tst.l d0
    beq.w g4b_discard
    cmpa.l a2,a0
    bne.w g4b_discard
    cmp.l 100(a2),d6
    bne.w g4b_discard
    cmpa.l d5,a6
    bne.w g4b_discard
    ifd M21_G4B2
    bra.w g4b2_os_commit        ; same 4 bytes, releases either kind
    else
    movea.l G4B_FONT(a2),a1
    endc
    move.l d4,G4B_FONT(a2)
    clr.l G4B_ALLOC(a2)
    clr.l G4B_KIND(a2)
    tst.l d4
    beq.s g4b_release_old
    move.l #1,G4B_KIND(a2)
g4b_release_old:
    cmpa.w #0,a1
    beq.s g4b_yes
    ; Same pointer still means two OpenDiskFont references: close one.
    jsr -78(a6)
g4b_yes:
    moveq #1,d3
    bra.s g4b_out
g4b_discard:
    tst.l d4
    beq.s g4b_no
    movea.l d4,a1
    movea.l d5,a6
    jsr -78(a6)
g4b_no:
    moveq #0,d3
g4b_out:
    lea G4B_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Selection does not require DB/Safe or mutable PF2. Only committed live
; screen, generation and pinned GfxBase; no graphics changes.
g4b_owner:
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.s g4b_owner_no
    cmpi.l #3,(a0)
    bne.s g4b_owner_no
    cmpi.l #1,96(a0)
    bne.s g4b_owner_no
    cmpi.l #3,536(a0)           ; palette grant revoked on first Close attempt
    bne.s g4b_owner_no
    tst.l 100(a0)
    beq.s g4b_owner_no
    movea.l M21_GFX(a0),a6
    move.l a6,d0
    cmpi.l #4096,d0
    blo.s g4b_owner_no
    btst #0,d0
    bne.s g4b_owner_no
    cmpi.w #39,20(a6)
    blo.s g4b_owner_no
    cmpi.w #960,16(a6)
    blo.s g4b_owner_no
    moveq #1,d0
    rts
g4b_owner_no:
    moveq #0,d0
    rts

; Validate OS-owned monochrome TextFont. Ownership guarantees storage;
; check metrics and all CharLoc entries incl. fallback before commit.
; A0 font, D0 bool; preserve D4-D7/A2-A5.
g4b_valid_font:
    movem.l d2-d3/a1,-(sp)
    btst #6,22(a0)
    bne.w g4b_font_no
    moveq #0,d0
    move.w 20(a0),d0
    beq.w g4b_font_no
    cmpi.l #32767,d0
    bhi.w g4b_font_no
    cmp.w 26(a0),d0
    bls.w g4b_font_no
    moveq #0,d0
    move.w 24(a0),d0
    beq.w g4b_font_no
    cmpi.l #32767,d0
    bhi.w g4b_font_no
    tst.l 34(a0)               ; tf_CharData
    beq.w g4b_font_no
    moveq #0,d2
    move.w 38(a0),d2           ; tf_Modulo
    beq.w g4b_font_no
    lsl.l #3,d2
    move.l 40(a0),d0
    beq.w g4b_font_no
    btst #0,d0
    bne.w g4b_font_no
    movea.l d0,a1
    move.l 44(a0),d0
    move.l 48(a0),d1
    tst.l d0
    beq.s g4b_fixed
    tst.l d1
    beq.w g4b_font_no
    or.l d1,d0
    btst #0,d0
    bne.w g4b_font_no
    bra.s g4b_range
g4b_fixed:
    tst.l d1
    bne.w g4b_font_no
g4b_range:
    moveq #0,d0
    move.b 32(a0),d0
    moveq #0,d3
    move.b 33(a0),d3
    sub.l d0,d3
    bcs.w g4b_font_no
    addq.l #1,d3               ; DBF counts hi-lo+2 entries
g4b_loc:
    moveq #0,d0
    move.w (a1)+,d0
    moveq #0,d1
    move.w (a1)+,d1
    add.l d1,d0
    cmp.l d2,d0
    bhi.w g4b_font_no
    dbf d3,g4b_loc
    moveq #1,d0
    bra.s g4b_font_out
g4b_font_no:
    moveq #0,d0
g4b_font_out:
    movem.l (sp)+,d2-d3/a1
    rts

; G4A InitRastPort call replacement, with explicit SetFont before metrics.
g4b_init_rp:
    jsr -198(a6)
    movea.l C1_OWNER(a2),a0
    movea.l G4B_FONT(a0),a0
    cmpa.w #0,a0
    beq.s g4b_rp_done
    lea G4_RP(a2),a1
    jsr -66(a6)                ; SetFont(RastPort A1, TextFont A0)
g4b_rp_done:
    rts

; Called in public_free after successful retire, or initial Open failure.
; Failed Close never enters public_free. Restore displaced A2/A6 setup.
g4b_free_prepare:
    movea.l a0,a2
    movea.l G4B_FONT(a2),a1
    cmpa.w #0,a1
    beq.s g4b_free_done
    clr.l G4B_FONT(a2)
    clr.l G4B_KIND(a2)
    movea.l M21_GFX(a2),a6
    jsr -78(a6)
g4b_free_done:
    movea.l 4.w,a6
    rts

g4b_diskfont: dc.b "diskfont.library",0
    even
