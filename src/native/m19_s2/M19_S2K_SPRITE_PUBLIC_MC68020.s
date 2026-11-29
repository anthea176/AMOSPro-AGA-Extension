; AGA_NATIVE_MIN_CPU: MC68020
; S2k-P2a public Sprite/Sprite only, in the existing Sprite island.
; One exact owner borrow, two checked receipts, no allocation, no DMA
; access, no bank selection or callbacks to the BOBS island.
; GETP D3 mode, A3 -> B then A. Return D3=1/0/-1, D2=0.
S2K_BID equ I_FRAME
S2K_QUERY_MODE equ I_FRAME+4
S2K_DESC_A equ I_FRAME+8
S2K_DESC_B equ I_FRAME+64
S2K_QUERY_FRAME equ I_FRAME+120

s2k_public_sprite:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -S2K_QUERY_FRAME(sp),sp
    movea.l sp,a2
    move.l d3,S2K_QUERY_MODE(a2)
    move.l (a3)+,S2K_BID(a2)
    move.l (a3)+,I_ID(a2)
    move.l a3,I_ARGS(a2)
    bsr.w p2i_init
    move.l #-1,I_RESULT(a2)
    tst.l d0
    beq.w s2k_pub_done
    cmpi.l #1,S2K_QUERY_MODE(a2)
    bhi.w s2k_pub_done
    move.l S2K_BID(a2),d0
    cmpi.l #1,d0
    bcs.w s2k_pub_done
    cmpi.l #64,d0
    bhi.w s2k_pub_done
    cmp.l I_ID(a2),d0
    beq.w s2k_pub_done
    bsr.w p2i_context
    tst.l d0
    beq.w s2k_pub_done
    bsr.w p2i_display_mode
    tst.l d0
    beq.w s2k_pub_done
    bsr.w s2d_pub_context_now
    tst.l d0
    beq.w s2k_pub_done
    movea.l I_CELL(a2),a0
    tst.l (a0)
    beq.w s2k_pub_done
    bsr.w p2i_live
    tst.l d0
    beq.w s2k_pub_done
    move.l I_REC(a2),d0
    beq.w s2k_pub_done
    movea.l d0,a4
    lea S2K_DESC_A(a2),a1
    bsr.w s2k_sprite_desc
    tst.l d0
    beq.w s2k_pub_done
    ; SCAN preserves A2; the same borrow covers both sources.
    movea.l I_ROOT(a2),a0
    move.l S2K_BID(a2),d0
    bsr.w AGSP_S2B_SCAN
    tst.l d1
    bmi.w s2k_pub_done
    tst.l d0
    beq.w s2k_pub_done
    movea.l d0,a4
    lea S2K_DESC_B(a2),a1
    bsr.w s2k_sprite_desc
    tst.l d0
    beq.w s2k_pub_done
    bsr.w s2d_pub_context_now
    tst.l d0
    beq.w s2k_pub_done
    movea.l I_CELL(a2),a0
    move.l (a0),d0
    cmp.l I_ROOT(a2),d0
    bne.w s2k_pub_done
    lea S2K_DESC_A(a2),a0
    lea S2K_DESC_B(a2),a1
    move.l S2K_QUERY_MODE(a2),d0
    bsr.w AGSP_S2K_COLLISION
    move.l d0,I_RESULT(a2)
s2k_pub_done:
    movea.l I_ROOT(a2),a0
    move.l a0,d0
    beq.s s2k_pub_return
    bsr.w s2b_p2h_leave
    tst.l d0
    bne.s s2k_pub_return
    move.l #-1,I_RESULT(a2)
s2k_pub_return:
    move.l I_RESULT(a2),d3
    movea.l I_ARGS(a2),a3
    lea S2K_QUERY_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
