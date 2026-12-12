; AGA_NATIVE_MIN_CPU: MC68020
; G6 CPU sandbox only. G6_PIN points to 32 bytes of private, pinned RAM.
; Test driver pins every extent and supplies the actual On result.
; +0 VP, +4 UCopList, +8 CopList, +12 CopIns, +16 Gfx, +20 View,
; +24 CprList, +28 LOF. Zero VP invalidates the entire capability.
; Never install: this test address has no meaning in AMOS.
g6_pick:
    bsr.w s2d_pub_pick
    tst.l d0
    beq.s g6_pick_out
    movea.l I_VP(a2),a0
    tst.l 20(a0)
    beq.s g6_pick_out
    movea.l I_ROOT(a2),a0
    tst.l (a0)
    bne.s g6_pick_bad
    cmpi.l #2,I_TYPE(a2)
    bne.s g6_pick_bad
    cmpi.l #2,W_CH(a2)
    bcs.s g6_pick_bad
    cmpi.l #7,W_CH(a2)
    bhi.s g6_pick_bad
    movea.l I_GFX(a2),a0
    moveq #0,d1
    move.w 444(a0),d1
    lsl.l #4,d1
    cmp.l W_WIDTH(a2),d1
    bne.s g6_pick_bad
g6_pick_out:
    rts
g6_pick_bad:
    moveq #0,d0
    rts

; Same Z contract as tst.l 20(a0). Preserve all data/address registers.
g6_check:
    tst.l 20(a0)
    bne.s g6_attached
    cmpa.l G6_PIN,a0
    bne.s g6_absent
    tst.l G6_PIN
    rts
g6_absent:
    tst.l 20(a0)
    rts
g6_attached:
    movem.l d0-d5/a0-a6,-(sp)
    bsr.w g6_scope
    lea G6_PIN,a6
    cmpa.l (a6),a0
    bne.w g6_no
    move.l 20(a0),d0
    cmp.l 4(a6),d0
    bne.w g6_no
    movea.l d0,a1
    ori.l #3,d0
    cmp.l 298(a0),d0
    bne.w g6_no
    tst.l (a1)
    bne.w g6_no
    move.l 4(a1),d0
    cmp.l 8(a6),d0
    bne.w g6_no
    cmp.l 8(a1),d0
    bne.w g6_no
    movea.l d0,a1
    tst.l (a1)
    bne.w g6_no
    cmpi.w #9,28(a1)
    bne.w g6_no
    cmpi.w #1024,30(a1)
    bne.w g6_no
    move.l 12(a1),d0
    cmp.l 12(a6),d0
    bne.w g6_no
    movea.l d0,a2
    addi.l #54,d0
    cmp.l 16(a1),d0
    bne.w g6_no
    movea.l 16(a6),a3
    movea.l 20(a6),a4
    cmpa.l 34(a3),a4
    bne.w g6_no
    cmpa.l (a4),a0
    bne.w g6_no
    tst.l 8(a4)
    bne.w g6_no
    btst #2,17(a4)
    bne.w g6_no
    btst #2,159(a3)
    bne.w g6_no
    btst #2,33(a0)
    bne.w g6_no
    movea.l 24(a6),a1
    cmpa.l 4(a4),a1
    bne.w g6_no
    ; MaxCount bounds the readable list. CEND, not MaxCount, ends it.
    ; The pinned fixture still requires exactly 567 used instructions.
    cmpi.w #567,8(a1)
    bcs.w g6_no
    cmpi.w #8192,8(a1)
    bhi.w g6_no
    movea.l 28(a6),a5
    cmpa.l 50(a3),a5
    bne.w g6_no
    cmpa.l 4(a1),a5
    bne.w g6_no
; Strict progressive OS fixture patterned after the captured COP2 list.
; Verify all register destinations, BANK/LOCT and the restored control.
; Data for the initial OS palette and bitplanes belong to the pinned model.
    cmpi.l #$2201fffe,(a5)+
    bne.w g6_no
    move.w 2(a5),d4
    move.w d4,d0
    andi.w #$e200,d0
    bne.w g6_no
    move.w d4,d3
    moveq #7,d1
g6_bank:
    moveq #1,d2
g6_half:
    cmpi.w #$0106,(a5)+
    bne.w g6_no
    cmp.w (a5)+,d3
    bne.w g6_no
    tst.l d5
    beq.s g6_colors
    lea 128(a5),a5
    bra.w g6_after_colors
g6_colors:
; A valid LONG is exactly COLORxx in the high word and 12 data bits.
; Neither the address nor the top nibble of the data can be ignored.
    moveq #-1,d0
    lsl.l #8,d0
    lsl.l #4,d0
g6_regnum set $180
    rept 32
    move.l (a5)+,d5
    and.l d0,d5
    cmpi.l #g6_regnum*65536,d5
    bne.w g6_no
g6_regnum set g6_regnum+2
    endr
    moveq #0,d5
g6_after_colors:
    eori.w #$0200,d3
    dbra d2,g6_half
    addi.w #$2000,d3
    dbra d1,g6_bank
    cmpi.l #$010c0011,(a5)+
    bne.w g6_no
    cmpi.w #$008e,(a5)+
    bne.w g6_no
    moveq #0,d3
    move.w (a5)+,d3
    lsr.w #8,d3
    cmpi.l #$01000210,(a5)+
    bne.w g6_no
    cmpi.w #$0104,(a5)+
    bne.w g6_no
    addq.l #2,a5
    cmpi.w #$0106,(a5)+
    bne.w g6_no
    cmp.w (a5)+,d4
    bne.w g6_no
    lea g6_regs(pc),a4
    moveq #22,d0
g6_reg:
    move.w (a4)+,d1
    cmp.w (a5)+,d1
    bne.w g6_no
    addq.l #2,a5
    dbra d0,g6_reg
    moveq #0,d0
    move.w 446(a3),d0
    ori.l #$01fc0003,d0
    cmp.l (a5)+,d0
    bne.w g6_no
    moveq #3,d1
    moveq #-1,d2
g6_pair:
    cmpi.w #1,(a2)+
    bne.w g6_no
    moveq #0,d0
    move.w (a2)+,d0
    cmp.w 26(a0),d0
    bcc.w g6_no
    cmp.l d2,d0
    ble.w g6_no
    move.l d0,d2
    tst.w (a2)+
    bne.w g6_no
    move.l (a5)+,d4
    move.l d4,d5
    andi.l #$00ffffff,d4
    cmpi.l #$0001fffe,d4
    bne.w g6_no
    rol.l #8,d5
    andi.l #255,d5
    sub.l d0,d5
    bmi.w g6_no
    cmp.l d3,d5
    bne.s g6_no
    cmpi.l #$00000180,(a2)+
    bne.s g6_no
    moveq #0,d0
    move.w (a2)+,d0
    cmpi.w #4095,d0
    bhi.s g6_no
    ori.l #$01800000,d0
    cmp.l (a5)+,d0
    bne.s g6_no
    dbra d1,g6_pair
    cmpi.l #$00012710,(a2)+
    bne.s g6_no
    cmpi.w #255,(a2)+
    bne.s g6_no
    cmpi.l #$fffffffe,(a5)
    bne.s g6_no
    move.l 28(a6),d0
    cmp.l 50(a3),d0
    bne.s g6_no
    cmp.l 4(a1),d0
    bne.s g6_no
    cmpa.l (a6),a0
    bne.s g6_no
    moveq #0,d0
    bra.s g6_return
g6_no:
    moveq #1,d0
g6_return:
    movem.l (sp)+,d0-d5/a0-a6
    rts
g6_regs:
    dc.w $90,$92,$94,$102,$108,$10a
    dc.w $e0,$e2,$e4,$e6,$e8,$ea,$ec,$ee
    dc.w $f0,$f2,$f4,$f6,$f8,$fa,$fc,$fe,$1e4

; Source-labelled continuations, exclusively in this pinned CPU model.
; No saved validation flag. An unknown caller always gets a full check.
; Stack: BSR scope + 13 saved longs + BSR check = 60 bytes.
; Public context: next PC is the direct continuation. For frame checks
; inspect the next level only for the two verified internal continuations.
g6_scope:
    moveq #0,d5
    movea.l 56(sp),a1
    lea g6_public_return(pc),a3
    cmpa.l a3,a1
    bne.s g6_frame_scope
    movea.l 60(sp),a1
    lea g6_after_entry(pc),a3
    cmpa.l a3,a1
    beq.s g6_repeat
    lea g6_after_pick(pc),a3
    cmpa.l a3,a1
    beq.s g6_repeat
    lea g6_before_claim(pc),a3
    cmpa.l a3,a1
    beq.s g6_repeat
    lea g6_after_prepare(pc),a3
    cmpa.l a3,a1
    beq.s g6_repeat
    rts
g6_frame_scope:
    lea g6_context_return(pc),a3
    cmpa.l a3,a1
    bne.s g6_full
    movea.l 60(sp),a1
    lea g6_hidden_return(pc),a3
    cmpa.l a3,a1
    bne.s g6_refs_scope
    lea g6_pre_hide(pc),a3
    cmpa.l 64(sp),a3
    beq.s g6_repeat
    rts
g6_refs_scope:
    lea g6_refs_return(pc),a3
    cmpa.l a3,a1
    bne.s g6_full
    movea.l 64(sp),a1
    lea g6_before_move(pc),a3
    cmpa.l a3,a1
    beq.s g6_repeat
    lea g6_before_exchange(pc),a3
    cmpa.l a3,a1
    beq.s g6_repeat
    lea g6_stage_clear(pc),a3
    cmpa.l a3,a1
    beq.s g6_repeat
    lea g6_commit(pc),a3
    cmpa.l a3,a1
    beq.s g6_repeat
g6_full:
    rts
g6_repeat:
    moveq #1,d5
    rts
