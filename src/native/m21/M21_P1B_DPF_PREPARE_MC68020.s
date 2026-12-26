; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1b source-only: prepare one standard Intuition Screen and a DETACHED
; second RasInfo/BitMap, then close without ever enabling DUALPF.
; Independent effective dimensions/depth/stride, OS ownership, rollback.
; NOT AP20 / NOT an AMOS API / NOT proof of a displayed dual playfield.
; A0 = caller-owned >=96 byte context, initialized as below and pinned.
; A5 = caller-pinned intuition.library V39+; A6 = graphics.library V39+.
; PRESERVES D2-D7/A0-A6. D0 result: 1 prepared / 0 clean refusal /
; -211 = CloseScreen refused; caller MUST preserve context and retry Close.
; D1 reason: 0 OK, 1 preflight, 2 OpenScreen failed,
; 3 invalid standard Screen, 4 PF2 allocation, 5 PF2 attributes,
; 6 CloseScreen refused; no other statuses promise DPF compatibility.
; Entry 0 PREPARE, entry +4 CLOSE, both branch.w, relocatable -Fbin.
; NO Intuition/graphics library is opened/closed by this module.
;
; Context layout (all offsets bytes, caller owns lifetime):
; +0  LONG state: 0 idle, 1 prepared, 2 rollback needed
; +4  Screen*, +8 owned PF2 BitMap*, +12 ViewPort*, +16 RasInfo1*
; +20..+31 reserved by caller, zero before use
; +32 LONG requested STANDARD ModeID (opaque, not a DPF ModeID)
; +36/+40/+44 LONG PF1 width/height/depth (depth 1..4)
; +48/+52/+56 LONG PF2 allocation width/height/depth (depth 1..4)
; +60 reserved (future candidate DPF mode, not touched here)
; +64 RasInfo2.Next (0), +68 RasInfo2.BitMap, +72 RxOffset/RyOffset (0)
; +76/+80/+84/+88/+92 LONG effective PF2 width/height/depth/flags/stride.
; Caller must supply a valid native standard DisplayInfo ModeID and an
; actually allocated context, not merely an aligned arbitrary pointer.
; Expected PF2 allocation >= visible size, independent stride measured.
; Proof of target DPF mode, color bases and MakeScreen is a LATER step.
;
; NDK: intuition/screens.i SA_Width=$80000023, SA_Height=$80000024,
; SA_Depth=$80000025, SA_Title=$80000028, SA_DisplayID=$80000032,
; SA_Quiet=$80000038, SA_FullPalette=$8000003B,
; SA_ColorMapEntries=$8000003C. Screen.ViewPort at +44 (screens.i).
; graphics/view.i: ViewPort.Modes+32, RasInfo+36, RasInfo.Next+0,
; RasInfo.BitMap+4; gfx.h: BMA_HEIGHT=0, DEPTH=4, WIDTH=8,
; FLAGS=12, BMF_CLEAR=1, DISPLAYABLE=2, STANDARD=8.
; LVOs: gfx GetVPModeID -792, AllocBitMap -918,
; GetBitMapAttr -960, WaitBlit -228, FreeBitMap -924;
; Intuition OpenScreenTagList -612, CloseScreen -66.
; Never pass &Screen.BitMap as a modern friend BitMap.

    ifd M21_P1E_AGA44
M21B_TAG_BYTES  equ 72           ; 8 TagItems + TAG_DONE
    else
M21B_TAG_BYTES  equ 56           ; frozen P1d / E22 / E33
    endc
M21B_STATE      equ 0
M21B_SCREEN     equ 4
M21B_BM2        equ 8
M21B_VP         equ 12
M21B_RI1        equ 16
M21B_MODE       equ 32
M21B_W1         equ 36
M21B_H1         equ 40
M21B_D1         equ 44
M21B_W2         equ 48
M21B_H2         equ 52
M21B_D2         equ 56
M21B_RI2        equ 64
M21B_RI2_BM     equ 68
M21B_RI2_OFF    equ 72
M21B_EW2        equ 76
M21B_EH2        equ 80
M21B_ED2        equ 84
M21B_EFLAGS2    equ 88
M21B_ESTRIDE2   equ 92

M21B_PREPARE:
    bra.w m21b_prepare_body
M21B_CLOSE:
    bra.w m21b_close_entry

m21b_prepare_body:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    moveq #1,d1
    move.l a4,d0
    cmpi.l #4096,d0
    bcs.w m21b_pre_refuse
    btst #0,d0
    bne.w m21b_pre_refuse
    tst.l M21B_STATE(a4)
    bne.w m21b_pre_refuse
    tst.l M21B_SCREEN(a4)
    bne.w m21b_pre_refuse
    tst.l M21B_BM2(a4)
    bne.w m21b_pre_refuse
    tst.l M21B_VP(a4)
    bne.w m21b_pre_refuse
    tst.l M21B_RI1(a4)
    bne.w m21b_pre_refuse
    move.l a5,d0
    cmpi.l #4096,d0
    bcs.w m21b_pre_refuse
    btst #0,d0
    bne.w m21b_pre_refuse
    cmpi.w #39,20(a5)
    bcs.w m21b_pre_refuse
    cmpi.w #612,16(a5)
    bcs.w m21b_pre_refuse
    move.l a6,d0
    cmpi.l #4096,d0
    bcs.w m21b_pre_refuse
    btst #0,d0
    bne.w m21b_pre_refuse
    cmpi.w #39,20(a6)
    bcs.w m21b_pre_refuse
    cmpi.w #960,16(a6)
    bcs.w m21b_pre_refuse

    move.l M21B_W1(a4),d0
    ifd M21_ALPHA36
    cmpi.l #1,d0                 ; OS DimensionInfo qualified before Prepare
    else
    cmpi.l #16,d0
    endc
    bcs.w m21b_pre_refuse
    cmpi.l #32767,d0
    bhi.w m21b_pre_refuse
    move.l M21B_H1(a4),d0
    cmpi.l #1,d0
    bcs.w m21b_pre_refuse
    cmpi.l #32767,d0
    bhi.w m21b_pre_refuse
    move.l M21B_D1(a4),d0
    cmpi.l #1,d0
    bcs.w m21b_pre_refuse
    cmpi.l #4,d0
    bhi.w m21b_pre_refuse
    move.l M21B_D2(a4),d2
    cmpi.l #1,d2
    bcs.w m21b_pre_refuse
    cmpi.l #4,d2
    bhi.w m21b_pre_refuse
    add.l d2,d0
    cmpi.l #8,d0
    bhi.w m21b_pre_refuse
    move.l M21B_W2(a4),d0
    cmp.l M21B_W1(a4),d0
    bcs.w m21b_pre_refuse
    cmpi.l #32767,d0
    bhi.w m21b_pre_refuse
    move.l M21B_H2(a4),d0
    cmp.l M21B_H1(a4),d0
    bcs.w m21b_pre_refuse
    cmpi.l #32767,d0
    bhi.w m21b_pre_refuse

    ; The STANDARD mode is provided by caller; never derive it by
    ; clearing a DPF flag from a 32-bit display mode.
    lea -M21B_TAG_BYTES(sp),sp
    movea.l sp,a1
    move.l #$80000023,(a1)+
    move.l M21B_W1(a4),(a1)+
    move.l #$80000024,(a1)+
    move.l M21B_H1(a4),(a1)+
    move.l #$80000025,(a1)+
    move.l M21B_D1(a4),(a1)+
    move.l #$80000032,(a1)+
    move.l M21B_MODE(a4),(a1)+
    move.l #$80000028,(a1)+
    lea m21b_title(pc),a2
    move.l a2,(a1)+
    ifd M21_P1E_AGA44
    move.l #$80000038,(a1)+        ; SA_Quiet
    move.l #1,(a1)+
    move.l #$8000003C,(a1)+        ; SA_ColorMapEntries for VTAG_FULLPALETTE
    move.l #256,(a1)+
    endc
    move.l #$8000003B,(a1)+        ; SA_FullPalette (Intuition defaults)
    moveq #1,d0
    move.l d0,(a1)+
    clr.l (a1)+
    clr.l (a1)+
    movea.l sp,a1
    suba.l a0,a0
    move.l a6,-(sp)                ; OS library base MUST be in A6
    movea.l a5,a6
    jsr -612(a6)                   ; OpenScreenTagList(NULL, tags)
    movea.l (sp)+,a6
    lea M21B_TAG_BYTES(sp),sp
    tst.l d0
    beq.w m21b_open_fail
    move.l d0,M21B_SCREEN(a4)
    moveq #2,d0
    move.l d0,M21B_STATE(a4)       ; OPEN partial: rollback must close

    movea.l M21B_SCREEN(a4),a2
    lea 44(a2),a3                  ; Screen.ViewPort
    move.l a3,M21B_VP(a4)
    move.w 32(a3),d0               ; ViewPort.Modes
    andi.w #$0400,d0
    bne.w m21b_bad_screen         ; refuse already-DPF standard Open
    movea.l a3,a0
    jsr -792(a6)                   ; GetVPModeID(ViewPort)
    cmpi.l #-1,d0
    beq.w m21b_bad_screen
    cmp.l M21B_MODE(a4),d0
    bne.w m21b_bad_screen
    movea.l M21B_VP(a4),a3
    movea.l 36(a3),a2              ; ViewPort.RasInfo, OS-owned
    move.l a2,d0
    beq.w m21b_bad_screen
    move.l a2,M21B_RI1(a4)
    tst.l (a2)                     ; RasInfo.Next must be zero
    bne.w m21b_bad_screen
    tst.l 4(a2)                    ; RasInfo.BitMap must exist
    beq.w m21b_bad_screen

    move.l M21B_W2(a4),d0
    move.l M21B_H2(a4),d1
    move.l M21B_D2(a4),d2
    moveq #3,d3                    ; BMF_CLEAR | BMF_DISPLAYABLE
    suba.l a0,a0                   ; no friend BitMap assumption
    jsr -918(a6)                   ; AllocBitMap
    tst.l d0
    beq.w m21b_bad_alloc
    move.l d0,M21B_BM2(a4)

    movea.l M21B_BM2(a4),a0
    moveq #8,d1                    ; BMA_WIDTH
    jsr -960(a6)
    cmp.l M21B_W2(a4),d0
    bcs.w m21b_bad_attrs
    move.l d0,M21B_EW2(a4)
    movea.l M21B_BM2(a4),a0
    moveq #0,d1                    ; BMA_HEIGHT
    jsr -960(a6)
    cmp.l M21B_H2(a4),d0
    bcs.w m21b_bad_attrs
    move.l d0,M21B_EH2(a4)
    movea.l M21B_BM2(a4),a0
    moveq #4,d1                    ; BMA_DEPTH
    jsr -960(a6)
    cmp.l M21B_D2(a4),d0
    bcs.w m21b_bad_attrs
    cmpi.l #4,d0
    bhi.w m21b_bad_attrs
    move.l d0,M21B_ED2(a4)
    movea.l M21B_BM2(a4),a0
    moveq #12,d1                   ; BMA_FLAGS
    jsr -960(a6)
    move.l d0,M21B_EFLAGS2(a4)
    andi.l #10,d0                  ; DISPLAYABLE | STANDARD planar Chip
    cmpi.l #10,d0
    bne.w m21b_bad_attrs
    movea.l M21B_BM2(a4),a0
    moveq #0,d0
    move.w (a0),d0                 ; only after BMA_FLAGS STANDARD
    beq.w m21b_bad_attrs
    move.l d0,M21B_ESTRIDE2(a4)
    lsl.l #3,d0
    cmp.l M21B_W2(a4),d0
    bcs.w m21b_bad_attrs

    ; RasInfo2 exists in PERSISTENT caller context, detached from ViewPort.
    clr.l M21B_RI2(a4)
    move.l M21B_BM2(a4),d0
    move.l d0,M21B_RI2_BM(a4)
    clr.l M21B_RI2_OFF(a4)
    moveq #1,d0
    move.l d0,M21B_STATE(a4)
    moveq #0,d1
    bra.w m21b_return

m21b_bad_screen:
    moveq #3,d7
    bra.s m21b_rollback
m21b_bad_alloc:
    moveq #4,d7
    bra.s m21b_rollback
m21b_bad_attrs:
    moveq #5,d7
m21b_rollback:
    bsr.w m21b_close_body
    cmpi.l #-211,d0
    beq.s m21b_return
    moveq #0,d0                    ; closed and resources retired
    move.l d7,d1
    bra.s m21b_return

m21b_open_fail:
    moveq #0,d0
    moveq #2,d1
    bra.s m21b_return
m21b_pre_refuse:
    moveq #0,d0
    moveq #1,d1
m21b_return:
    movem.l (sp)+,d2-d7/a0-a6
    rts

m21b_close_entry:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    moveq #1,d1
    move.l a4,d0
    cmpi.l #4096,d0
    bcs.s m21b_close_refuse
    btst #0,d0
    bne.s m21b_close_refuse
    move.l M21B_STATE(a4),d0
    cmpi.l #1,d0
    beq.s m21b_close_live
    cmpi.l #2,d0
    bne.s m21b_close_refuse
m21b_close_live:
    bsr.w m21b_close_body
    bra.s m21b_close_done
m21b_close_refuse:
    moveq #0,d0
m21b_close_done:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; Owned context in A4. Called only with pinned A5 Intuition, A6 Graphics.
; On CloseScreen failure, never free PF2 or erase pointers: RETRYABLE.
m21b_close_body:
    move.l M21B_SCREEN(a4),d0
    beq.s m21b_close_no_screen
    movea.l d0,a0
    move.l a6,-(sp)
    movea.l a5,a6
    jsr -66(a6)                    ; CloseScreen(Screen), BOOL success
    movea.l (sp)+,a6
    tst.l d0
    beq.w m21b_close_uncertain
    clr.l M21B_SCREEN(a4)
m21b_close_no_screen:
    tst.l M21B_BM2(a4)
    beq.s m21b_close_no_bitmap
    jsr -228(a6)                   ; WaitBlit before FreeBitMap
    movea.l M21B_BM2(a4),a0
    jsr -924(a6)                   ; FreeBitMap, owned PF2 only
    clr.l M21B_BM2(a4)
m21b_close_no_bitmap:
    clr.l M21B_VP(a4)
    clr.l M21B_RI1(a4)
    clr.l M21B_RI2(a4)
    clr.l M21B_RI2_BM(a4)
    clr.l M21B_RI2_OFF(a4)
    clr.l M21B_EW2(a4)
    clr.l M21B_EH2(a4)
    clr.l M21B_ED2(a4)
    clr.l M21B_EFLAGS2(a4)
    clr.l M21B_ESTRIDE2(a4)
    clr.l M21B_STATE(a4)
    moveq #1,d0
    moveq #0,d1
    rts
m21b_close_uncertain:
    move.l #2,M21B_STATE(a4)
    move.l #-211,d0
    moveq #6,d1
    rts

m21b_title:
    dc.b "M21 private DPF preparation",0
    even
