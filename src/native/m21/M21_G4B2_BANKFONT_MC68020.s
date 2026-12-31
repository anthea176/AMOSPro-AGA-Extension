; AGA_NATIVE_MIN_CPU: MC68020
; Shared DPF BankFont selection. Format checks source-derived from
; tools/m14_font_bank_r38_emit.py; Bnk.GetAdr ABI from R54 / G3C1.
; One owner, private CHIP allocation; no writes to the AMOS bank.
B2_OWNER equ 0
B2_GEN equ 4
B2_GFX equ 8
B2_NUM equ 12
B2_ALLOC equ 16
B2_FRAME equ 20

m21_g4b2_bank_ptr:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    movea.l (a3)+,a4
    move.l d3,d7
    moveq #-1,d4
    bra.s g4b2_begin
m21_g4b2_bank_num:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d4
    cmpi.l #5,d4
    blo.w g4b2_early_no
    cmpi.l #65535,d4
    bhi.w g4b2_early_no
    moveq #0,d7
g4b2_begin:
    lea -B2_FRAME(sp),sp
    movea.l sp,a2
    clr.l B2_ALLOC(a2)
    bsr.l g4b_owner
    tst.l d0
    beq.w g4b2_no
    move.l a0,B2_OWNER(a2)
    move.l 100(a0),B2_GEN(a2)
    move.l a6,B2_GFX(a2)
    tst.l d4
    bmi.s g4b2_header
    move.l d4,d0
    bsr.w g4b2_getadr
    movea.l a0,a4
g4b2_header:
    tst.l d4
    bpl.s g4b2_address
    cmpi.l #112,d7
    blo.w g4b2_no
    cmpi.l #65535,d7
    bhi.w g4b2_no
    move.l a4,d0
    add.l d7,d0
    bcs.w g4b2_no
g4b2_address:
    move.l a4,d0
    cmpi.l #4096+24,d0
    blo.w g4b2_no
    btst #0,d0
    bne.w g4b2_no
    subi.l #24,d0
    bsr.l g4_mem
    tst.l d0
    beq.w g4b2_no
    move.l a4,d0
    subq.l #1,d0
    bsr.l g4_mem
    tst.l d0
    beq.w g4b2_no
    ; Native AMOS header, NOT the on-disk AmBk envelope.
    move.l -20(a4),d0
    cmpi.l #112+16,d0
    blo.w g4b2_no
    subi.l #16,d0
    cmpi.l #65535,d0
    bhi.w g4b2_no
    tst.l d4
    bpl.s g4b2_number_len
    cmp.l d7,d0
    bne.w g4b2_no
    bra.s g4b2_len_ok
g4b2_number_len:
    move.l d0,d7
g4b2_len_ok:
    move.l -16(a4),d0
    cmpi.l #5,d0
    blo.w g4b2_no
    cmpi.l #65535,d0
    bhi.w g4b2_no
    tst.l d4
    bmi.s g4b2_raw_num
    cmp.l d4,d0
    bne.w g4b2_no
g4b2_raw_num:
    move.l d0,B2_NUM(a2)
    ; Both APIs require a genuine currently linked AMOS bank.
    bsr.w g4b2_getadr
    cmpa.l a4,a0
    bne.w g4b2_no
    move.l a4,d0
    add.l d7,d0
    bcs.w g4b2_no
    subq.l #1,d0
    bsr.l g4_mem
    tst.l d0
    beq.w g4b2_no
    move.l a4,d0
    bsr.l g4_mem
    tst.l d0
    beq.w g4b2_no
    move.w -12(a4),d0
    andi.w #$fffc,d0
    bne.w g4b2_no
    cmpi.l #$42616e6b,-8(a4)   ; BankFont
    bne.w g4b2_no
    cmpi.l #$466f6e74,-4(a4)
    bne.w g4b2_no
    cmpi.l #$464f4e54,(a4)     ; FONT
    bne.w g4b2_no
    cmpi.b #12,32(a4)          ; NT_FONT
    bne.w g4b2_no
    moveq #0,d4
    move.w 10(a4),d4          ; bitmap offset
    moveq #0,d5
    move.w 14(a4),d5          ; CharLoc offset
    cmpi.l #78,d4
    blo.w g4b2_no
    cmp.l d4,d5
    bls.w g4b2_no
    cmp.l d7,d5
    bhs.w g4b2_no
    move.l d4,d0
    or.l d5,d0
    btst #0,d0
    bne.w g4b2_no
    moveq #0,d0
    move.w 44(a4),d0          ; YSize
    beq.w g4b2_no
    cmpi.l #255,d0
    bhi.w g4b2_no
    moveq #0,d3
    move.w 48(a4),d3          ; XSize
    beq.w g4b2_no
    cmpi.l #255,d3
    bhi.w g4b2_no
    cmp.w 50(a4),d0           ; baseline < ysize
    bls.w g4b2_no
    btst #6,46(a4)            ; no colorfont
    bne.w g4b2_no
    tst.l 68(a4)              ; AMCAF saved CharSpace/Kern are zero
    bne.w g4b2_no
    tst.l 72(a4)
    bne.w g4b2_no
    moveq #0,d6
    move.b 57(a4),d6
    moveq #0,d1
    move.b 56(a4),d1
    sub.l d1,d6
    bcs.w g4b2_no
    addq.l #2,d6              ; includes fallback
    move.l d6,d1
    lsl.l #2,d1
    btst #5,47(a4)
    beq.s g4b2_table_size
    add.l d1,d1
g4b2_table_size:
    add.l d5,d1
    cmp.l d7,d1
    bne.w g4b2_no             ; all tables end at payload length
    moveq #0,d1
    move.w 62(a4),d1          ; modulo
    beq.w g4b2_no
    btst #0,d1
    bne.w g4b2_no
    cmpi.l #32767,d1
    bhi.w g4b2_no
    move.l d1,d2
    lsl.l #3,d2
    mulu.w d1,d0
    move.l d5,d1
    sub.l d4,d1
    cmp.l d1,d0
    bne.w g4b2_no
    ; Name NUL bounded by start of strike; no saved pointer dereferenced.
    lea 76(a4),a1
    move.l d4,d1
    subi.l #76,d1
    tst.b (a1)
    beq.w g4b2_no
g4b2_name:
    move.b (a1)+,d0
    beq.s g4b2_name_ok
    subq.l #1,d1
    bne.s g4b2_name
    bra.w g4b2_no
g4b2_name_ok:
    lea (a4,d5.l),a1
    btst #5,47(a4)
    beq.s g4b2_locs
    move.l #256,d3
g4b2_locs:
    move.l d6,d0
    subq.l #1,d0
    move.l d0,-(sp)
g4b2_loc_loop:
    moveq #0,d0
    move.w (a1)+,d0
    moveq #0,d1
    move.w (a1)+,d1
    cmp.l d3,d1
    bhi.w g4b2_bad_loc
    add.l d1,d0
    cmp.l d2,d0
    bhi.w g4b2_bad_loc
    subq.l #1,(sp)
    bpl.s g4b2_loc_loop
    addq.l #4,sp
    ; All offsets are bounded. New allocation is not yet a Gfx font.
    move.l d7,d0
    move.l #$10003,d1         ; MEMF_PUBLIC|CHIP|CLEAR
    movea.l 4.w,a6
    jsr -684(a6)              ; AllocVec
    tst.l d0
    beq.w g4b2_no
    move.l d0,B2_ALLOC(a2)
    ; Verify owner and that serialized bank has not been detached.
    bsr.w g4b2_revalidate
    tst.l d0
    beq.w g4b2_discard
    move.l B2_NUM(a2),d0
    bsr.w g4b2_getadr
    cmpa.l a4,a0
    bne.w g4b2_discard
    move.l -20(a4),d0
    subi.l #16,d0
    cmp.l d7,d0
    bne.w g4b2_discard
    move.l d7,d0
    movea.l a4,a0
    movea.l B2_ALLOC(a2),a1
    movea.l 4.w,a6
    jsr -624(a6)              ; CopyMem
    movea.l B2_ALLOC(a2),a4
    ; Rebuild all pointers, reset ownership and stale message/link state.
    clr.l 24(a4)
    clr.l 28(a4)
    lea 76(a4),a0
    move.l a0,34(a4)
    clr.l 38(a4)
    clr.w 42(a4)
    clr.w 54(a4)
    lea (a4,d4.l),a0
    move.l a0,58(a4)
    lea (a4,d5.l),a0
    move.l a0,64(a4)
    clr.l 68(a4)
    clr.l 72(a4)
    btst #5,47(a4)
    beq.s g4b2_pointers
    lea (a0,d6.l*4),a0
    move.l a0,68(a4)
    lea (a0,d6.l*2),a0
    move.l a0,72(a4)
g4b2_pointers:
    andi.b #$fc,47(a4)
    lea 24(a4),a0
    bsr.l g4b_valid_font
    tst.l d0
    beq.w g4b2_discard
    bsr.w g4b2_revalidate
    tst.l d0
    beq.w g4b2_discard
    ; A0 owner, A6 pinned GfxBase. Publish before freeing previous.
    movea.l G4B_FONT(a0),a1
    movea.l G4B_ALLOC(a0),a4
    move.l G4B_KIND(a0),d0
    move.l B2_ALLOC(a2),d1
    move.l d1,G4B_ALLOC(a0)
    addi.l #24,d1
    move.l d1,G4B_FONT(a0)
    move.l #2,G4B_KIND(a0)
    bsr.w g4b2_release
    moveq #1,d3
    bra.s g4b2_done
g4b2_bad_loc:
    addq.l #4,sp
    bra.s g4b2_no
g4b2_discard:
    ; No SetFont/ExtendFont occurred on the uncommitted private copy.
    movea.l B2_ALLOC(a2),a1
    movea.l 4.w,a6
    jsr -690(a6)
g4b2_no:
    moveq #0,d3
g4b2_done:
    lea B2_FRAME(sp),sp
    bra.s g4b2_restore
g4b2_early_no:
    moveq #0,d3
g4b2_restore:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

g4b2_getadr:
    movem.l a2-a3,-(sp)
    dc.w $fe11,$f700,$031d     ; Rjsr Bnk.GetAdr #797
    movem.l (sp)+,a2-a3
    rts

g4b2_revalidate:
    bsr.l g4b_owner
    tst.l d0
    beq.s g4b2_owner_no
    cmpa.l B2_OWNER(a2),a0
    bne.s g4b2_owner_no
    cmpa.l B2_GFX(a2),a6
    bne.s g4b2_owner_no
    move.l 100(a0),d0
    cmp.l B2_GEN(a2),d0
    bne.s g4b2_owner_no
    moveq #1,d0
    rts
g4b2_owner_no:
    moveq #0,d0
    rts

; G4B1 successful diskfont/reset commit branches here after owner check.
; Preserve its entry frame and return path; acquire-before-release.
g4b2_os_commit:
    movea.l G4B_FONT(a2),a1
    movea.l G4B_ALLOC(a2),a4
    move.l G4B_KIND(a2),d0
    move.l d4,G4B_FONT(a2)
    clr.l G4B_ALLOC(a2)
    clr.l G4B_KIND(a2)
    tst.l d4
    beq.s g4b2_os_release
    move.l #1,G4B_KIND(a2)
g4b2_os_release:
    bsr.w g4b2_release
    bra.l g4b_yes

; On successful owner retire only; initial Open failure has zero state.
g4b2_free_prepare:
    movea.l a0,a2
    movea.l G4B_FONT(a2),a1
    movea.l G4B_ALLOC(a2),a4
    move.l G4B_KIND(a2),d0
    clr.l G4B_FONT(a2)
    clr.l G4B_ALLOC(a2)
    clr.l G4B_KIND(a2)
    movea.l M21_GFX(a2),a6
    bsr.s g4b2_release
    movea.l 4.w,a6
    rts

; A1 TextFont, A4 private base, D0 kind, A6 GfxBase.
; OS fonts: reference counting. Bank fonts: StripFont then Exec FreeVec.
g4b2_release:
    cmpa.w #0,a1
    beq.s g4b2_release_done
    cmpi.l #2,d0
    bne.s g4b2_release_os
    movea.l a1,a0
    jsr -822(a6)              ; StripFont
    movea.l a4,a1
    movea.l 4.w,a6
    jsr -690(a6)              ; FreeVec
    bra.s g4b2_release_done
g4b2_release_os:
    jsr -78(a6)               ; CloseFont
g4b2_release_done:
    rts
