; AGA_NATIVE_MIN_CPU: MC68020
; G015 variable indexed single-playfield overlay of S2g-P2. D3=mode.
; No persistent data or direct writes to OS structures/Copper/registries.
; Requires private native display, before DB and sprite acquisition.
; Geometry and effective ModeID pinned; DisplayInfo and both fields audited.
; NDK graphics/view.h 39.34, displayinfo.h, copper.h, gfxbase.h 39.21.
; PF_CELL_DELTA emitted by exact alpha27 source witness builder.
PF_MODE equ 0
PF_STATE equ 4
PF_SCREEN equ 8
PF_GFX equ 12
PF_INTUI equ 16
PF_WIN equ 20
PF_VP equ 24
PF_CM equ 28
PF_OLD equ 32
PF_OLDBPL equ 36
PF_NOW equ 40
PF_BPL equ 44
PF_VIEW equ 48
PF_CPR equ 52
PF_LOF equ 56
PF_DSP equ 60
PF_COUNT equ 64
PF_FLAG equ 68
PF_TAG equ 72
PF_INFO equ 104
PF_WIDTH equ 168
PF_HEIGHT equ 172
PF_COLORS equ 176
PF_DEPTH equ 180
PF_MODEID equ 184
PF_LACE equ 188
PF_BPL2 equ 192
PF_OLDBPL2 equ 196
PF_FIRSTCPR equ 200
PF_FIRSTBASE equ 204
PF_FIRSTCOUNT equ 208
PF_FIRSTDSP equ 212
PF_FIRSTBPL equ 216
PF_FRAME equ 220

pf_entry:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -PF_FRAME(sp),sp
    movea.l sp,a2
    move.l d3,PF_MODE(a2)
    cmpi.l #3,d3
    bhi.w pf_refuse
    addq.l #1,PF_MODE(a2)
    bsr.w pf_snapshot
    tst.l d0
    beq.w pf_refuse
    bsr.w pf_capability
    tst.l d0
    beq.w pf_refuse
    bsr.w pf_observe
    tst.l d0
    beq.w pf_refuse
    move.l PF_NOW(a2),PF_OLD(a2)
    move.l PF_BPL(a2),PF_OLDBPL(a2)
    move.l PF_BPL2(a2),PF_OLDBPL2(a2)
    move.l PF_OLD(a2),d0
    bsr.w pf_matches
    tst.l d0
    beq.w pf_refuse
    move.l PF_MODE(a2),d0
    cmp.l PF_OLD(a2),d0
    beq.w pf_success
    bsr.w pf_set_rebuild
    tst.l d0
    beq.w pf_recover
    bsr.w pf_observe
    tst.l d0
    beq.w pf_recover
    move.l PF_MODE(a2),d0
    bsr.w pf_matches
    tst.l d0
    bne.w pf_success
pf_recover:
    ; Return zero only if the old GET and effective list are verified.
    bsr.w pf_observe
    tst.l d0
    beq.s pf_try_restore
    move.l PF_OLD(a2),d0
    bsr.w pf_matches
    tst.l d0
    bne.w pf_refuse
pf_try_restore:
    move.l PF_OLD(a2),d0
    bsr.w pf_set_rebuild
    tst.l d0
    beq.w pf_uncertain
    bsr.w pf_observe
    tst.l d0
    beq.w pf_uncertain
    move.l PF_OLD(a2),d0
    bsr.w pf_matches
    tst.l d0
    beq.w pf_uncertain
pf_refuse:
    moveq #0,d3
    bra.s pf_return
pf_uncertain:
    move.l #-211,d3
    bra.s pf_return
pf_success:
    moveq #1,d3
pf_return:
    lea PF_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Read-only span guard, based on the existing TypeOfMem pattern.
; D0 returns intersected memory flags, A0 and nonvolatile registers preserved.
pf_span:
    movem.l d1-d3/a0-a1/a6,-(sp)
    move.l a0,d1
    cmpi.l #4096,d1
    bcs.s pf_span_bad
    btst #0,d1
    bne.s pf_span_bad
    tst.l d0
    beq.s pf_span_bad
    subq.l #1,d0
    add.l d1,d0
    bcs.s pf_span_bad
    move.l d0,d3
    movea.l $4.w,a6
    move.l a6,d0
    beq.s pf_span_bad
    btst #0,d0
    bne.s pf_span_bad
    cmpi.w #594,16(a6)
    bcs.s pf_span_bad
    cmpi.w #39,20(a6)
    bcs.s pf_span_bad
    movea.l a0,a1
    jsr -534(a6)
    move.l d0,d1
    beq.s pf_span_bad
    ; TypeOfMem may clobber D1: save flags around the second call.
    move.l d1,-(sp)
    movea.l d3,a1
    jsr -534(a6)
    and.l (sp)+,d0
    bra.s pf_span_done
pf_span_bad:
    moveq #0,d0
pf_span_done:
    movem.l (sp)+,d1-d3/a0-a1/a6
    rts

pf_snapshot:
    movea.l 456(a5),a0
    moveq #40,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    move.l a0,PF_STATE(a2)
    move.l (a0),PF_SCREEN(a2)
    move.l 4(a0),PF_INTUI(a2)
    move.l 8(a0),PF_GFX(a2)
    move.l 36(a0),PF_WIN(a2)
    move.l 12(a0),PF_WIDTH(a2)
    move.l 16(a0),PF_HEIGHT(a2)
    move.l 20(a0),PF_COLORS(a2)
    move.l 28(a0),PF_DEPTH(a2)
    move.l #-1,PF_MODEID(a2)
    clr.l PF_LACE(a2)
    movea.l PF_SCREEN(a2),a0
    moveq #84,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    lea 44(a0),a0
    move.l a0,PF_VP(a2)
    move.l 4(a0),PF_CM(a2)
    bra.w pf_context

pf_context:
    move.l 456(a5),d0
    cmp.l PF_STATE(a2),d0
    bne.w pf_no
    movea.l d0,a0
    moveq #40,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    move.l (a0),d0
    cmp.l PF_SCREEN(a2),d0
    bne.w pf_no
    move.l 4(a0),d0
    cmp.l PF_INTUI(a2),d0
    bne.w pf_no
    move.l 8(a0),d0
    cmp.l PF_GFX(a2),d0
    bne.w pf_no
    move.l 36(a0),d0
    cmp.l PF_WIN(a2),d0
    bne.w pf_no
    move.l 12(a0),d0
    cmp.l PF_WIDTH(a2),d0
    bne.w pf_no
    cmpi.l #16,d0
    bcs.w pf_no
    cmpi.l #32767,d0
    bhi.w pf_no
    move.l 16(a0),d0
    cmp.l PF_HEIGHT(a2),d0
    bne.w pf_no
    tst.l d0
    beq.w pf_no
    cmpi.l #32767,d0
    bhi.w pf_no
    move.l 28(a0),d0
    cmp.l PF_DEPTH(a2),d0
    bne.w pf_no
    cmpi.l #1,d0
    bcs.w pf_no
    cmpi.l #8,d0
    bhi.w pf_no
    moveq #1,d1
    lsl.l d0,d1
    cmp.l PF_COLORS(a2),d1
    bne.w pf_no
    cmp.l 20(a0),d1
    bne.w pf_no
    tst.l 32(a0)
    bne.w pf_no
    move.l a0,d0
    addi.l #PF_CELL_DELTA,d0
    bcs.w pf_no
    movea.l d0,a0
    moveq #16,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    tst.l (a0)
    bne.w pf_no
    cmpi.l #$41475349,4(a0)
    bne.w pf_no
    cmpi.l #$00010010,8(a0)
    bne.w pf_no
    movea.l PF_WIN(a2),a0
    moveq #50,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    move.l 46(a0),d0
    cmp.l PF_SCREEN(a2),d0
    bne.w pf_no
    movea.l PF_SCREEN(a2),a0
    moveq #84,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    lea 44(a0),a0
    cmpa.l PF_VP(a2),a0
    bne.w pf_no
    move.l 4(a0),d0
    cmp.l PF_CM(a2),d0
    bne.w pf_no
    moveq #0,d0
    move.w 24(a0),d0
    cmp.l PF_WIDTH(a2),d0
    bne.w pf_no
    move.w 26(a0),d0
    cmp.l PF_HEIGHT(a2),d0
    bne.w pf_no
    move.w 32(a0),d0
    andi.w #$5000,d0
    cmpi.w #$5000,d0
    bne.w pf_no
    move.w 32(a0),d0
    andi.w #$2dc2,d0
    bne.w pf_no
    tst.l 12(a0)
    bne.w pf_no
    tst.l 20(a0)
    bne.w pf_no
    movea.l PF_CM(a2),a0
    moveq #52,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    cmpi.b #2,1(a0)
    bne.w pf_no
    moveq #0,d0
    move.w 2(a0),d0
    cmpi.l #32,d0
    bcs.w pf_no
    cmp.l PF_COLORS(a2),d0
    bcs.w pf_no
    cmpi.b #1,18(a0)
    bne.w pf_no
    movea.l PF_INTUI(a2),a0
    moveq #34,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    cmpi.w #390,16(a0)
    bcs.w pf_no
    cmpi.w #39,20(a0)
    bcs.w pf_no
    movea.l PF_GFX(a2),a0
    move.l #450,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    cmpi.w #792,16(a0)
    bcs.w pf_no
    cmpi.w #450,18(a0)
    bcs.w pf_no
    cmpi.w #39,20(a0)
    bcs.w pf_no
    move.b 166(a0),d0
    andi.b #$fc,d0
    bne.w pf_no
    movea.l 34(a0),a0
    moveq #18,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    move.l a0,PF_VIEW(a2)
    move.l (a0),d0
    cmp.l PF_VP(a2),d0
    bne.w pf_no
    movea.l d0,a0
    moveq #15,d4
pf_vp_loop:
    move.l (a0),d0
    beq.s pf_vp_done
    cmp.l PF_VP(a2),d0
    beq.w pf_no
    cmpa.l d0,a0
    beq.w pf_no
    movea.l d0,a0
    moveq #40,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    move.w 32(a0),d0
    andi.w #$2000,d0
    beq.w pf_no
    dbra d4,pf_vp_loop
    tst.l (a0)
    bne.w pf_no
pf_vp_done:
    ; Refuse any named registry, including retired/pending foreign records.
    ; Forbid is only held around the nonblocking lookup.
    movea.l $4.w,a6
    jsr -132(a6)
    lea pf_registry_name(pc),a1
    jsr -594(a6)
    move.l d0,d4
    jsr -138(a6)
    tst.l d4
    bne.w pf_no
    ; Pin the effective ModeID, never infer properties from its bits.
    movea.l PF_GFX(a2),a6
    movea.l PF_VP(a2),a0
    jsr -792(a6)
    cmpi.l #-1,d0
    beq.w pf_no
    cmpi.l #-1,PF_MODEID(a2)
    bne.s pf_mode_check
    move.l d0,PF_MODEID(a2)
pf_mode_check:
    cmp.l PF_MODEID(a2),d0
    bne.w pf_no
    moveq #1,d0
    rts

pf_capability:
    movea.l PF_GFX(a2),a6
    move.l PF_MODEID(a2),d2
    lea PF_INFO(a2),a1
    movea.l a1,a0
    moveq #15,d0
pf_info_zero:
    clr.l (a0)+
    dbra d0,pf_info_zero
    suba.l a0,a0
    moveq #64,d0
    move.l #$80000000,d1
    jsr -756(a6)
    cmpi.l #22,d0
    bcs.w pf_no
    cmpi.l #64,d0
    bhi.w pf_no
    cmpi.l #$80000000,PF_INFO(a2)
    bne.w pf_no
    tst.w PF_INFO+16(a2)
    bne.w pf_no
    move.l PF_INFO+18(a2),d0
    ; Native single indexed mode with sprite-priority capability.
    btst #19,d0
    beq.w pf_no
    btst #6,d0
    beq.w pf_no
    move.l d0,d1
    andi.l #$8000100e,d1
    bne.w pf_no
    andi.l #1,d0
    move.l d0,PF_LACE(a2)
    moveq #1,d0
    rts

pf_observe:
    bsr.w pf_context
    tst.l d0
    beq.w pf_no
    lea PF_TAG(a2),a1
    move.l #$80000034,(a1)
    move.l #-1,4(a1)
    move.l #$80000036,8(a1)
    move.l #-1,12(a1)
    clr.l 16(a1)
    clr.l 20(a1)
    movea.l PF_CM(a2),a0
    movea.l PF_GFX(a2),a6
    jsr -708(a6)
    tst.l d0
    bne.w pf_no
    cmpi.l #4,PF_TAG+4(a2)
    bne.w pf_no
    move.l PF_TAG+12(a2),d0
    cmpi.l #1,d0
    bcs.w pf_no
    cmpi.l #4,d0
    bhi.w pf_no
    move.l d0,PF_NOW(a2)
    lsl.l #3,d0
    addq.l #4,d0
    movea.l PF_VP(a2),a0
    moveq #0,d1
    move.b 34(a0),d1
    andi.l #$3f,d1
    cmp.l d0,d1
    bne.w pf_no
    bra.w pf_copper

; The actual View and GfxBase must agree with the effective mode.
; Progressive ignores only the residual GfxBase SHF pointer; interlace
; requires both active lists and corresponding CopLStart/CopSStart.
pf_copper:
    movea.l PF_VIEW(a2),a0
    moveq #0,d0
    move.w 16(a0),d0
    andi.l #4,d0
    lsr.l #2,d0
    cmp.l PF_LACE(a2),d0
    bne.w pf_no
    movea.l PF_GFX(a2),a0
    moveq #0,d0
    move.w 158(a0),d0
    andi.l #4,d0
    lsr.l #2,d0
    cmp.l PF_LACE(a2),d0
    bne.w pf_no
    moveq #0,d6
    bsr.w pf_copper_one
    tst.l d0
    beq.w pf_no
    clr.l PF_BPL2(a2)
    tst.l PF_LACE(a2)
    bne.s pf_copper_short
    movea.l PF_VIEW(a2),a0
    tst.l 8(a0)
    bne.w pf_no
    moveq #1,d0
    rts
pf_copper_short:
    move.l PF_CPR(a2),PF_FIRSTCPR(a2)
    move.l PF_LOF(a2),PF_FIRSTBASE(a2)
    move.l PF_COUNT(a2),PF_FIRSTCOUNT(a2)
    move.l PF_DSP(a2),PF_FIRSTDSP(a2)
    move.l PF_BPL(a2),PF_FIRSTBPL(a2)
    moveq #4,d6
    bsr.w pf_copper_one
    tst.l d0
    beq.w pf_no
    move.l PF_BPL(a2),PF_BPL2(a2)
    move.l PF_FIRSTBPL(a2),PF_BPL(a2)
    ; Recheck long-field anchors after the short-field read.
    movea.l PF_VIEW(a2),a0
    move.l 4(a0),d0
    cmp.l PF_FIRSTCPR(a2),d0
    bne.w pf_no
    movea.l d0,a0
    move.l 4(a0),d0
    cmp.l PF_FIRSTBASE(a2),d0
    bne.w pf_no
    moveq #0,d0
    move.w 8(a0),d0
    cmp.l PF_FIRSTCOUNT(a2),d0
    bne.w pf_no
    movea.l PF_GFX(a2),a0
    move.l 50(a0),d0
    cmp.l PF_FIRSTBASE(a2),d0
    bne.w pf_no
    move.l PF_DSP(a2),d0
    cmp.l PF_FIRSTDSP(a2),d0
    bne.w pf_no
    movea.l d0,a0
    move.l 20(a0),d0
    cmp.l PF_FIRSTBASE(a2),d0
    bne.w pf_no
    moveq #1,d0
    rts

; D6 = 0 for LOF or 4 for SHF; each list is independently bounded.
pf_copper_one:
    movea.l PF_VIEW(a2),a0
    move.l 4(a0,d6.l),PF_CPR(a2)
    movea.l PF_CPR(a2),a0
    moveq #10,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    move.l 4(a0),PF_LOF(a2)
    moveq #0,d0
    move.w 8(a0),d0
    beq.w pf_no
    cmpi.l #8192,d0
    bhi.w pf_no
    move.l d0,PF_COUNT(a2)
    lsl.l #2,d0
    movea.l PF_LOF(a2),a0
    bsr.w pf_span
    btst #1,d0
    beq.w pf_no
    movea.l PF_GFX(a2),a0
    move.l 50(a0,d6.l),d0
    cmp.l PF_LOF(a2),d0
    bne.w pf_no
    movea.l PF_VP(a2),a0
    move.l 8(a0),PF_DSP(a2)
    movea.l PF_DSP(a2),a0
    moveq #28,d0
    bsr.w pf_span
    tst.l d0
    beq.w pf_no
    move.l 20(a0,d6.l),d0
    cmp.l PF_LOF(a2),d0
    bne.w pf_no
    movea.l PF_LOF(a2),a0
    move.l PF_COUNT(a2),d4
    subq.w #1,d4
    moveq #-1,d5
pf_scan:
    move.l (a0)+,d0
    cmpi.l #$fffffffe,d0
    beq.s pf_scan_end
    move.l d0,d1
    swap d1
    btst #0,d1
    beq.s pf_scan_move
    ; SKIP may bypass the priority witness: refuse ambiguous lists.
    btst #0,d0
    bne.w pf_no
    bra.s pf_scan_next
pf_scan_move:
    andi.w #$01fe,d1
    cmpi.w #$88,d1
    beq.w pf_no
    cmpi.w #$8a,d1
    beq.w pf_no
    cmpi.w #$104,d1
    bne.s pf_scan_next
    andi.l #$ffff,d0
    tst.l d5
    bmi.s pf_scan_first
    cmp.l d0,d5
    bne.w pf_no
pf_scan_first:
    move.l d0,d5
pf_scan_next:
    dbra d4,pf_scan
    bra.w pf_no
pf_scan_end:
    tst.l d5
    bmi.w pf_no
    move.l d5,PF_BPL(a2)
    movea.l PF_GFX(a2),a0
    move.l 34(a0),d0
    cmp.l PF_VIEW(a2),d0
    bne.w pf_no
    move.l 50(a0,d6.l),d0
    cmp.l PF_LOF(a2),d0
    bne.w pf_no
    movea.l PF_VIEW(a2),a0
    move.l 4(a0,d6.l),d0
    cmp.l PF_CPR(a2),d0
    bne.w pf_no
    movea.l d0,a0
    move.l 4(a0),d0
    cmp.l PF_LOF(a2),d0
    bne.w pf_no
    moveq #0,d0
    move.w 8(a0),d0
    cmp.l PF_COUNT(a2),d0
    bne.w pf_no
    movea.l PF_VP(a2),a0
    move.l 8(a0),d0
    cmp.l PF_DSP(a2),d0
    bne.w pf_no
    movea.l d0,a0
    move.l 20(a0,d6.l),d0
    cmp.l PF_LOF(a2),d0
    bne.w pf_no
    moveq #1,d0
    rts

; D0 requested threshold. Preserve all non-priority BPLCON2 bits.
pf_matches:
    cmp.l PF_NOW(a2),d0
    bne.w pf_no
    lsl.l #3,d0
    addq.l #4,d0
    move.l PF_OLDBPL(a2),d1
    andi.l #$ffc0,d1
    or.l d1,d0
    cmp.l PF_BPL(a2),d0
    bne.w pf_no
    tst.l PF_LACE(a2)
    beq.s pf_matches_done
    andi.l #$3f,d0
    move.l PF_OLDBPL2(a2),d1
    andi.l #$ffc0,d1
    or.l d1,d0
    cmp.l PF_BPL2(a2),d0
    bne.w pf_no
pf_matches_done:
    moveq #1,d0
    rts

; D0 threshold. Recheck safe context before mutation and before each
; reconstruction. Always rebuild a changed threshold (V40 proof).
pf_set_rebuild:
    move.l d0,d7
    bsr.w pf_context
    tst.l d0
    beq.w pf_no
    lea PF_TAG(a2),a1
    move.l #$80000035,(a1)
    move.l d7,4(a1)
    move.l #$80000037,8(a1)
    lea PF_FLAG(a2),a0
    move.l a0,12(a1)
    move.l #-1,(a0)
    clr.l 16(a1)
    clr.l 20(a1)
    movea.l PF_CM(a2),a0
    movea.l PF_GFX(a2),a6
    jsr -708(a6)
    tst.l d0
    bne.w pf_no
    bsr.w pf_context
    tst.l d0
    beq.w pf_no
    movea.l PF_SCREEN(a2),a0
    movea.l PF_INTUI(a2),a6
    jsr -378(a6)
    tst.l d0
    bne.w pf_no
    ; Recheck lifetime anchors/guards; do not require the old Copper.
    bsr.w pf_context
    tst.l d0
    beq.w pf_no
    movea.l PF_INTUI(a2),a6
    jsr -390(a6)
    tst.l d0
    bne.w pf_no
    movea.l PF_GFX(a2),a6
    jsr -270(a6)
    jsr -270(a6)
    moveq #1,d0
    rts

pf_no:
    moveq #0,d0
    rts
pf_registry_name:
    dc.b "AMOSPro.AGA.AGSP.S1.root.v1",0
    even
