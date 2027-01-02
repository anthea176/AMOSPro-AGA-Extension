; AGA_NATIVE_MIN_CPU: MC68020
; Private probe only. No dispatcher route, no publication authority.
; A5 AMOS, A0 trusted private disjoint 184-byte receipt. Caller pins
; owner, OS objects and execution context; not callable from interrupts.
; D0=1 stable observation (even when overlap); D0=0 receipt unchanged.
; Preserve D1-D7/A0-A6. Two full observations around registry checks.
C2_LEN equ 184
C2_FIRST equ 64
C2_SECOND equ 248
C2_TAGS equ 432
C2_OUT equ 496
C2_FRAME equ 500

G5C2A_OBSERVE:
    movem.l d1-d7/a0-a6,-(sp)
    lea -C2_FRAME(sp),sp
    movea.l sp,a2
    move.l a0,C2_OUT(a2)
    bsr.w g5c_context
    tst.l d0
    beq.w c2_fail
    bsr.w g5c_registry
    tst.l d0
    beq.w c2_fail
    lea C2_FIRST(a2),a3
    bsr.w c2_snapshot
    tst.l d0
    beq.w c2_fail
    bsr.w g5c_stable
    tst.l d0
    beq.w c2_fail
    bsr.w g5c_registry
    tst.l d0
    beq.w c2_fail
    lea C2_SECOND(a2),a3
    bsr.w c2_snapshot
    tst.l d0
    beq.w c2_fail
    bsr.w g5c_stable
    tst.l d0
    beq.w c2_fail
    lea C2_FIRST(a2),a0
    lea C2_SECOND(a2),a1
    moveq #C2_LEN/4-1,d7
c2_compare:
    cmpm.l (a0)+,(a1)+
    dbne d7,c2_compare
    bne.w c2_fail
    lea C2_FIRST(a2),a0
    movea.l C2_OUT(a2),a1
    moveq #C2_LEN/4-1,d7
c2_copy:
    move.l (a0)+,(a1)+
    dbra d7,c2_copy
    moveq #1,d0
    bra.w c2_done
c2_fail:
    moveq #0,d0
c2_done:
    lea C2_FRAME(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

c2_snapshot:
    movea.l a3,a0
    moveq #C2_LEN/4-1,d7
c2_zero:
    clr.l (a0)+
    dbra d7,c2_zero
    movea.l I_SCREEN(a2),a4
    movea.l a4,a0
    move.l #3056,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    move.l a4,(a3)
    move.l I_STATE(a2),4(a3)
    move.l 100(a4),8(a3)
    move.l 4(a4),12(a3)
    move.l 12(a4),16(a3)
    move.l 512(a4),20(a3)
    move.l 548(a4),24(a3)
    move.l 60(a4),28(a3)
    move.l 572(a4),32(a3)
    move.l 576(a4),36(a3)
    move.l 180(a4),40(a3)
    cmpi.l #1,40(a3)
    bne.w c2_no
    move.l 184(a4),44(a3)
    move.l 620(a4),48(a3)
    move.l 744(a4),52(a3)
    move.l 760(a4),56(a3)
    move.l 748(a4),160(a3)
    move.l 188(a4),164(a3)
    tst.l 52(a3)             ; asynchronous scroll not qualified
    bne.w c2_no
    tst.l 56(a3)
    bne.w c2_no
    tst.l 3052(a4)
    bne.w c2_no
    move.l 192(a4),168(a3)
    cmpi.l #1,168(a3)
    bhi.w c2_no
    move.l 528(a4),60(a3)
    move.l 532(a4),64(a3)
    move.l 32(a3),d0
    bsr.w c2_depth
    tst.l d0
    beq.w c2_no
    move.l 36(a3),d0
    bsr.w c2_depth
    tst.l d0
    beq.w c2_no
    movea.l 12(a3),a0
    move.l #86,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    lea 44(a0),a1
    cmpa.l 16(a3),a1
    bne.w c2_no
    movea.l a1,a0
    move.l 4(a0),d0
    cmp.l 20(a3),d0
    bne.w c2_no
    btst #2,32(a0)           ; VP.Modes DUALPF, high byte
    beq.w c2_no
    tst.l 12(a0)             ; VP.Sprite/UCopList not qualified
    bne.w c2_no
    tst.l 20(a0)
    bne.w c2_no
    moveq #0,d0
    move.w 24(a0),d0
    cmp.l 36(a4),d0
    bne.w c2_no
    move.w 26(a0),d0
    cmp.l 40(a4),d0
    bne.w c2_no
    ; Match the observed PF2 physical publication witness, not a
    ; fabricated mono-PF context. Source: m21db_chain (owner+16/+64).
    bsr.w c2_pf2_witness
    tst.l d0
    beq.w c2_no
    move.l d1,176(a3)
    move.l d2,180(a3)
    movea.l 20(a3),a0
    moveq #19,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    cmpi.w #256,2(a0)
    bcs.w c2_no
    cmpi.b #1,18(a0)
    bne.w c2_no
    movea.l 24(a3),a0
    move.l #453,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    movea.l a0,a6
    cmpi.w #39,20(a6)
    bcs.w c2_no
    cmpi.w #453,18(a6)
    bcs.w c2_no
    cmpi.w #792,16(a6)
    bcs.w c2_no
    movea.l 16(a3),a0
    jsr -792(a6)            ; GetVPModeID
    cmp.l 28(a3),d0
    bne.w c2_no
    lea C2_TAGS(a2),a1
    move.l #$80000026,(a1)
    move.l #$80000027,8(a1)
    move.l #$80000028,16(a1)
    move.l #$80000029,24(a1)
    move.l #$80000032,32(a1)
    move.l #$80000034,40(a1)
    move.l #$80000039,48(a1)
    moveq #6,d7
    lea 4(a1),a0
c2_tags_init:
    move.l #$6a5a5a5a,(a0)
    addq.l #8,a0
    dbra d7,c2_tags_init
    clr.l 56(a1)
    clr.l 60(a1)
    movea.l 20(a3),a0
    jsr -708(a6)            ; VideoControl GET only
    tst.l d0
    bne.w c2_no
    lea C2_TAGS(a2),a1
    cmpi.l #$8000002a,(a1)
    bne.w c2_no
    cmpi.l #$8000002b,8(a1)
    bne.w c2_no
    cmpi.l #$80000038,48(a1)
    bne.w c2_no
    move.l 4(a1),d0
    cmp.l 60(a3),d0
    bne.w c2_no
    move.l 12(a1),d1
    cmp.l 64(a3),d1
    bne.w c2_no
    move.l 52(a1),172(a3)
    cmpi.l #1,172(a3)
    beq.w c2_full_true
    cmpi.l #-1,172(a3)     ; actual V40 observation (48/48)
    bne.w c2_no
c2_full_true:
    ; Only the existing owner pair 0/16 or 16/0 is qualified.
    move.l d0,d2
    or.l d1,d2
    cmpi.l #16,d2
    bne.w c2_no
    and.l d1,d0
    bne.w c2_no
    move.l 16(a1),152(a3)
    move.l 24(a1),156(a3)
    move.l 20(a1),68(a3)
    move.l 28(a1),72(a3)
    move.l 36(a1),76(a3)
    move.l 44(a1),80(a3)
    move.l 68(a3),d0
    bsr.w c2_base
    tst.l d0
    beq.w c2_no
    move.l 72(a3),d0
    bsr.w c2_base
    tst.l d0
    beq.w c2_no
    cmpi.l #255,76(a3)      ; qualified legacy GET witness only
    bne.w c2_no
    cmpi.l #4,80(a3)
    bne.w c2_no
    moveq #0,d0
    move.w 444(a6),d0
    move.l d0,84(a3)
    move.w 446(a6),d0
    move.l d0,88(a3)
    moveq #0,d0
    move.b 166(a6),d0
    move.l d0,92(a3)
    move.b 452(a6),d0
    move.l d0,96(a3)
    move.b 448(a6),d0
    move.l d0,100(a3)
    move.b 237(a6),d0
    move.l d0,104(a3)
    ; Width/fetch consistency, not approval of any width change.
    cmpi.l #3,104(a3)
    bhi.w c2_no
    cmpi.l #1,84(a3)
    bne.w c2_wide
    tst.l 88(a3)
    bne.w c2_no
    bra.w c2_width_ok
c2_wide:
    tst.l 104(a3)
    beq.w c2_no
    cmpi.l #2,84(a3)
    bne.w c2_four
    cmpi.l #4,88(a3)
    beq.w c2_width_ok
    cmpi.l #8,88(a3)
    bne.w c2_no
    bra.w c2_width_ok
c2_four:
    cmpi.l #4,84(a3)
    bne.w c2_no
    cmpi.l #3,104(a3)
    bne.w c2_no
    cmpi.l #12,88(a3)
    bne.w c2_no
c2_width_ok:
    movea.l 208(a6),a0
    move.l a0,108(a3)
    moveq #32,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    moveq #0,d1
    moveq #0,d2
c2_slots:
    tst.l (a0)+
    beq.w c2_slot_next
    bset d2,d1
c2_slot_next:
    addq.l #1,d2
    cmpi.l #8,d2
    bne.w c2_slots
    move.l d1,112(a3)
    movea.l 34(a6),a0
    move.l a0,116(a3)
    moveq #18,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    move.l (a0),d0
    cmp.l 16(a3),d0
    bne.w c2_no
    move.l 4(a0),120(a3)
    move.l 8(a0),124(a3)
    movea.l 16(a3),a0
    moveq #15,d7
    moveq #0,d5
c2_chain:
    move.l (a0),d0
    beq.w c2_chain_done
    rol.l #3,d5
    eor.l d0,d5
    movea.l d0,a0
    moveq #42,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    dbra d7,c2_chain
    bra.w c2_no
c2_chain_done:
    move.l d5,148(a3)
    move.l 50(a6),128(a3)
    movea.l 120(a3),a0
    move.l 128(a3),d6
    bsr.w c2_list
    tst.l d0
    beq.w c2_no
    tst.l 124(a3)
    beq.w c2_progressive
    move.l 54(a6),132(a3)
    movea.l 124(a3),a0
    move.l 132(a3),d6
    bsr.w c2_list
    tst.l d0
    beq.w c2_no
    bra.w c2_masks
c2_progressive:
    movea.l 116(a3),a0
    btst #2,17(a0)
    bne.w c2_no
    btst #2,159(a6)
    bne.w c2_no
c2_masks:
    ; Simple channels 2..7: exact even/odd base + 4*(ch/2)+1..3.
    ; Report overlap independently of reservation. No eligibility claim.
    moveq #2,d7
    moveq #0,d5
c2_overlap_loop:
    move.l 68(a3),d1
    btst #0,d7
    beq.w c2_even
    move.l 72(a3),d1
c2_even:
    move.l d7,d0
    andi.l #$fffffffe,d0
    add.l d0,d0
    add.l d0,d1
    addq.l #1,d1
    move.l d1,d2
    addq.l #2,d2
    bsr.w c2_intersects
    tst.l d0
    beq.w c2_overlap_next
    bset d7,d5
c2_overlap_next:
    addq.l #1,d7
    cmpi.l #8,d7
    bne.w c2_overlap_loop
    move.l d5,136(a3)
    move.l 92(a3),d0
    or.l 96(a3),d0
    or.l 112(a3),d0
    not.l d0
    andi.l #$fc,d0
    move.l d0,140(a3)      ; observed vacancy, NOT grant
    moveq #1,d0
    move.l 68(a3),d1
    cmp.l 72(a3),d1
    bne.w c2_attached
    addq.l #1,d1
    move.l d1,d2
    addi.l #14,d2
    bsr.w c2_intersects
c2_attached:
    move.l d0,144(a3)      ; attached conflict or unknown
    ; OS GET can yield. Catch changes AFTER the second snapshot's
    ; initial owner read too, not only between snapshots.
    movea.l I_SCREEN(a2),a4
    move.l 100(a4),d0
    cmp.l 8(a3),d0
    bne.w c2_no
    move.l 4(a4),d0
    cmp.l 12(a3),d0
    bne.w c2_no
    move.l 12(a4),d0
    cmp.l 16(a3),d0
    bne.w c2_no
    move.l 512(a4),d0
    cmp.l 20(a3),d0
    bne.w c2_no
    move.l 548(a4),d0
    cmp.l 24(a3),d0
    bne.w c2_no
    move.l 180(a4),d0
    cmp.l 40(a3),d0
    bne.w c2_no
    move.l 184(a4),d0
    cmp.l 44(a3),d0
    bne.w c2_no
    move.l 620(a4),d0
    cmp.l 48(a3),d0
    bne.w c2_no
    move.l 744(a4),d0
    cmp.l 52(a3),d0
    bne.w c2_no
    move.l 760(a4),d0
    cmp.l 56(a3),d0
    bne.w c2_no
    move.l 748(a4),d0
    cmp.l 160(a3),d0
    bne.w c2_no
    move.l 188(a4),d0
    cmp.l 164(a3),d0
    bne.w c2_no
    move.l 192(a4),d0
    cmp.l 168(a3),d0
    bne.w c2_no
    bsr.w c2_pf2_witness
    tst.l d0
    beq.w c2_no
    cmp.l 176(a3),d1
    bne.w c2_no
    cmp.l 180(a3),d2
    bne.w c2_no
    tst.l 3052(a4)
    bne.w c2_no
    move.l 34(a6),d0
    cmp.l 116(a3),d0
    bne.w c2_no
    move.l 50(a6),d0
    cmp.l 128(a3),d0
    bne.w c2_no
    move.l 208(a6),d0
    cmp.l 108(a3),d0
    bne.w c2_no
    movea.l 116(a3),a0
    move.l (a0),d0
    cmp.l 16(a3),d0
    bne.w c2_no
    move.l 4(a0),d0
    cmp.l 120(a3),d0
    bne.w c2_no
    move.l 8(a0),d0
    cmp.l 124(a3),d0
    bne.w c2_no
    tst.l 124(a3)
    beq.w c2_final_ok
    move.l 54(a6),d0
    cmp.l 132(a3),d0
    bne.w c2_no
c2_final_ok:
    moveq #1,d0
    rts
; A4 pinned owner, A3 receipt; return D1 selected PF2 bitmap,
; D2 PF1 RasInfo identity. Never follow unqualified bitmap memory.
; Verify VP.RasInfo, linked PF2 RasInfo and selected bitmap identity.
; D0=1 observation only, no DMA/publication authority.
c2_pf2_witness:
    movea.l 16(a3),a0
    moveq #42,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    move.l 36(a0),d2
    cmp.l 16(a4),d2
    bne.w c2_no
    movea.l d2,a0
    moveq #12,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_no
    lea 64(a4),a1
    cmpa.l (a0),a1
    bne.w c2_no
    tst.l (a1)
    bne.w c2_no
    tst.l 8(a1)
    bne.w c2_no
    move.l 8(a4),d1
    tst.l 168(a3)
    beq.w c2_pf2_bitmap
    move.l 200(a4),d1
c2_pf2_bitmap:
    tst.l d1
    beq.w c2_no
    btst #0,d1
    bne.w c2_no
    cmp.l 4(a1),d1
    bne.w c2_no
    moveq #1,d0
    rts
c2_depth:
    cmpi.l #2,d0
    beq.w c2_yes
    cmpi.l #4,d0
    beq.w c2_yes
    bra.w c2_no
c2_base:
    cmpi.l #240,d0
    bhi.w c2_no
    andi.l #15,d0
    bne.w c2_no
c2_yes:
    moveq #1,d0
    rts
c2_no:
    moveq #0,d0
    rts
; D1..D2 inclusive sprite pens; PF1=0..(2^depth-1),
; PF2=16..(16+2^depth-1). Bases already checked.
c2_intersects:
    moveq #1,d0
    move.l 32(a3),d3
    lsl.l d3,d0
    cmp.l d0,d1
    bcs.w c2_yes
    cmpi.l #16,d2
    bcs.w c2_no
    moveq #1,d0
    move.l 36(a3),d3
    lsl.l d3,d0
    addi.l #16,d0
    cmp.l d0,d1
    bcs.w c2_yes
    bra.w c2_no

; A0 CprList, D6 actual active base. Bounded and Chip endpoint checked.
; Require uniform BPLCON4 low byte and FMODE sprite bits before end.
; G5C2p OS B/C: even=16 odd=32 -> low byte $12, restored $11.
; Other unequal pairs remain unqualified.
c2_list:
    movem.l d1-d7/a0-a1/a6,-(sp)
    moveq #10,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_list_no
    cmp.l 4(a0),d6
    bne.w c2_list_no
    moveq #0,d7
    move.w 8(a0),d7
    beq.w c2_list_no
    cmpi.l #8192,d7
    bhi.w c2_list_no
    movea.l d6,a0
    move.l d7,d0
    lsl.l #2,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w c2_list_no
    movea.l 4.w,a6
    movea.l a0,a1
    jsr -534(a6)
    btst #1,d0
    beq.w c2_list_no
    move.l d7,d0
    lsl.l #2,d0
    subq.l #1,d0
    movea.l d6,a0
    lea (a0,d0.l),a1
    jsr -534(a6)
    btst #1,d0
    beq.w c2_list_no
    movea.l d6,a0
    move.l 68(a3),d5
    move.l 72(a3),d4
    cmp.l d4,d5
    beq.s c2_list_base_ok
    cmpi.l #16,d5
    bne.w c2_list_no
    cmpi.l #32,d4
    bne.w c2_list_no
c2_list_base_ok:
    lsr.l #4,d4
    or.l d4,d5
    moveq #0,d4
    subq.w #1,d7
c2_list_loop:
    move.l (a0)+,d0
    cmpi.l #$fffffffe,d0
    beq.w c2_list_end
    move.l d0,d1
    swap d1
    btst #0,d1
    beq.w c2_move
    btst #0,d0
    bne.w c2_list_no
    bra.w c2_list_next
c2_move:
    andi.w #$01fe,d1
    cmpi.w #$88,d1
    beq.w c2_list_no
    cmpi.w #$8a,d1
    beq.w c2_list_no
    cmpi.w #$10c,d1
    bne.w c2_fmode
    cmp.b d5,d0
    bne.w c2_list_no
    bset #0,d4
    bra.w c2_list_next
c2_fmode:
    cmpi.w #$1fc,d1
    bne.w c2_list_next
    andi.l #12,d0
    cmp.l 88(a3),d0
    bne.w c2_list_no
    bset #1,d4
c2_list_next:
    dbra d7,c2_list_loop
    bra.w c2_list_no
c2_list_end:
    cmpi.l #3,d4
    bne.w c2_list_no
    moveq #1,d0
    bra.w c2_list_done
c2_list_no:
    moveq #0,d0
c2_list_done:
    movem.l (sp)+,d1-d7/a0-a1/a6
    rts
