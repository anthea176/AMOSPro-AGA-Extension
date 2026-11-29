; AGA_NATIVE_MIN_CPU: MC68020
; S2j v10: published and staged raster keys are independent.
; Desired bounds: LR bit31 enables; LR=TB=0 disables;
; $80000000/0 is an enabled empty intersection.
; Included after s2f_pub_prepare_current, preserving its fallthrough.

s2f_pub_render:
    move.l W_KEY(a2),d2
    moveq #0,d3
    cmpi.l #$80000000,d2
    beq.w s2j_render_blank
    move.l d2,d3
    swap d2
    ext.l d2
    ext.l d3
    bra.w s2j_render_args
s2j_render_blank:
    moveq #0,d2
s2j_render_args:
    move.l K_MODE(a2),d1
    move.l K_MLR(a2),d4
    move.l K_MTB(a2),d5
    movea.l I_GFX(a2),a6
    bsr.w AGSP_S2J_CACHE_RENDER
    move.l d0,W_E(a2)
    move.l d1,W_O(a2)
    tst.l d0
    beq.w p2i_no
    moveq #1,d0
    rts

s2d_pub_geometry:
    lea K_G_IN(a2),a0
    move.l H_X(a2),G_X(a0)
    move.l H_Y(a2),G_Y(a0)
    move.l W_HOT(a2),d0
    swap d0
    ext.l d0
    move.l d0,G_HX(a0)
    move.w W_HOT+2(a2),d0
    ext.l d0
    move.l d0,G_HY(a0)
    move.l W_WIDTH(a2),G_W(a0)
    move.l W_HEIGHT(a2),G_H(a0)
    move.l K_MODE(a2),G_MODE(a0)
    clr.l G_L(a0)
    clr.l G_T(a0)
    move.l #320,G_R(a0)
    move.l #256,G_B(a0)
    movea.l I_ROOT(a2),a4
    move.l W_G_LIMITLR(a4),d0
    move.l W_G_LIMITTB(a4),d1
    bsr.w s2j_intersect
    tst.l d0
    beq.w p2i_no
    move.l I_REC(a2),d0
    beq.w s2j_geometry_run
    movea.l d0,a4
    move.l W_R_LIMITLR(a4),d0
    move.l W_R_LIMITTB(a4),d1
    bsr.w s2j_intersect
    tst.l d0
    beq.w p2i_no
s2j_geometry_run:
    lea K_G_OUT(a2),a1
    bsr.w AGSP_S2J_GEOMETRY
    tst.l d0
    beq.w p2i_no
    move.l (a1),I_X(a2)
    move.l 4(a1),I_Y(a2)
    cmpi.l #3,d0
    bne.w s2j_geometry_key
    move.l #$80000000,W_KEY(a2)
    clr.l K_MLR(a2)
    clr.l K_MTB(a2)
    rts
s2j_geometry_key:
    move.l 8(a1),d1
    swap d1
    move.w 14(a1),d1
    move.l d1,W_KEY(a2)
    move.l 16(a1),d1
    swap d1
    move.w 26(a1),d1
    move.l d1,K_MLR(a2)
    move.l 20(a1),d1
    swap d1
    move.w 30(a1),d1
    move.l d1,K_MTB(a2)
    rts

; A0 geometry request, D0/D1 packed desired limit, 1/0.
s2j_intersect:
    tst.l d0
    bne.w s2j_int_enabled
    tst.l d1
    bne.w p2i_no
    moveq #1,d0
    rts
s2j_int_enabled:
    bpl.w p2i_no
    andi.l #$7fffffff,d0
    moveq #0,d2
    move.w d0,d2
    swap d0
    andi.l #$ffff,d0
    cmpi.l #320,d2
    bhi.w p2i_no
    cmp.l d0,d2
    bcs.w p2i_no
    moveq #0,d3
    move.w d1,d3
    swap d1
    andi.l #$ffff,d1
    cmpi.l #256,d3
    bhi.w p2i_no
    cmp.l d1,d3
    bcs.w p2i_no
    cmp.l G_L(a0),d0
    bls.w s2j_int_top
    move.l d0,G_L(a0)
s2j_int_top:
    cmp.l G_T(a0),d1
    bls.w s2j_int_right
    move.l d1,G_T(a0)
s2j_int_right:
    cmp.l G_R(a0),d2
    bcc.w s2j_int_bottom
    move.l d2,G_R(a0)
s2j_int_bottom:
    cmp.l G_B(a0),d3
    bcc.w s2j_int_empty_check
    move.l d3,G_B(a0)
s2j_int_empty_check:
    move.l G_L(a0),d0
    cmp.l G_R(a0),d0
    bcc.w s2j_int_empty
    move.l G_T(a0),d0
    cmp.l G_B(a0),d0
    bcs.w s2j_int_yes
s2j_int_empty:
    clr.l G_L(a0)
    clr.l G_T(a0)
    clr.l G_R(a0)
    clr.l G_B(a0)
s2j_int_yes:
    moveq #1,d0
    rts

; Same-frame Move is bound to the immutable current original.
s2j_current_key:
    move.l W_KEY(a2),d0
    cmp.l W_R_KEY(a4),d0
    bne.w p2i_no
    move.l K_MODE(a2),d0
    cmp.l W_R_MODE(a4),d0
    bne.w p2i_no
    move.l K_MLR(a2),d0
    cmp.l W_R_MLR(a4),d0
    bne.w p2i_no
    move.l K_MTB(a2),d0
    cmp.l W_R_MTB(a4),d0
    bne.w p2i_no
    moveq #1,d0
    rts

s2j_stage_key:
    move.l W_KEY(a2),d0
    cmp.l W_R_STAGEKEY(a4),d0
    bne.w p2i_no
    move.l K_MODE(a2),d0
    cmp.l W_R_STAGEMODE(a4),d0
    bne.w p2i_no
    move.l K_MLR(a2),d0
    cmp.l W_R_STAGEMLR(a4),d0
    bne.w p2i_no
    move.l K_MTB(a2),d0
    cmp.l W_R_STAGEMTB(a4),d0
    bne.w p2i_no
    tst.l W_SAME(a2)
    bne.w s2j_stage_shared
    ; Different image: compare exact validated source, not just ID.
    movem.l d2-d7/a0-a1/a3-a4,-(sp)
    movea.l W_R_STAGECACHE(a4),a0
    movea.l H_ENTRY(a2),a3
    move.l 28(a3),d0
    cmp.l S2F_C_HOT(a0),d0
    bne.w s2j_stage_source_bad
    move.l 32(a3),d0
    cmp.l S2F_C_COLORS(a0),d0
    bne.w s2j_stage_source_bad
    move.l 16(a3),d0
    move.l S2F_C_LEN(a0),d1
    subi.l #S2F_C_DATA,d1
    cmp.l d1,d0
    bne.w s2j_stage_source_bad
    move.l d0,d7
    movea.l I_SNAPSHOT+8(a2),a1
    adda.l 20(a3),a1
    lea S2F_C_PAL(a0),a0
    moveq #11,d0
s2j_stage_pal_loop:
    cmpm.l (a0)+,(a1)+
    bne.w s2j_stage_source_bad
    dbra d0,s2j_stage_pal_loop
    movea.l I_SNAPSHOT+8(a2),a1
    adda.l 12(a3),a1
    lsr.l #1,d7
    subq.w #1,d7
s2j_stage_data_loop:
    cmpm.w (a0)+,(a1)+
    bne.w s2j_stage_source_bad
    dbra d7,s2j_stage_data_loop
    moveq #1,d0
    bra.w s2j_stage_source_return
s2j_stage_source_bad:
    moveq #0,d0
s2j_stage_source_return:
    movem.l (sp)+,d2-d7/a0-a1/a3-a4
    rts
s2j_stage_shared:
    tst.l W_R_STAGECACHE(a4)
    bne.w p2i_no
    moveq #1,d0
    rts

; Swap metadata only after confirmed pointer exchange.
s2j_exchange_keys:
    move.l W_R_MODE(a4),d0
    move.l W_R_STAGEMODE(a4),W_R_MODE(a4)
    move.l d0,W_R_STAGEMODE(a4)
    move.l W_R_MLR(a4),d0
    move.l W_R_STAGEMLR(a4),W_R_MLR(a4)
    move.l d0,W_R_STAGEMLR(a4)
    move.l W_R_MTB(a4),d0
    move.l W_R_STAGEMTB(a4),W_R_MTB(a4)
    move.l d0,W_R_STAGEMTB(a4)
    rts

; Flip: same-image Move/Exchange, no bank read, 1/0 return.
s2j_flip:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -I_FRAME(sp),sp
    movea.l sp,a2
    move.l (a3)+,I_ID(a2)
    move.l a3,I_ARGS(a2)
    move.l d3,-(sp)
    bsr.w p2i_init
    move.l (sp)+,K_MODE(a2)
    tst.l d0
    beq.w p2i_end
    cmpi.l #3,K_MODE(a2)
    bhi.w p2i_end
    move.l #1,K_FLIP(a2)
    clr.l W_LAYER(a2)
    bsr.w p2i_context
    tst.l d0
    beq.w p2i_end
    bsr.w p2i_display_mode
    tst.l d0
    beq.w p2i_end
    bsr.w s2d_pub_context_now
    tst.l d0
    beq.w p2i_end
    movea.l I_CELL(a2),a0
    tst.l (a0)
    beq.w p2i_end
    bsr.w p2i_live
    tst.l d0
    beq.w p2i_end
    move.l I_REC(a2),d0
    beq.w p2i_end
    movea.l d0,a4
    cmpi.l #31,24(a4)
    bne.w p2i_end
    cmpi.l #2,80(a4)
    beq.w p2i_end
    move.l W_R_X(a4),H_X(a2)
    move.l W_R_Y(a4),H_Y(a2)
    move.l W_R_X(a4),I_X(a2)
    move.l W_R_Y(a4),I_Y(a2)
    move.l W_R_IMAGE(a4),I_IMAGE(a2)
    bra.w s2d_pub_active

; Limit: D3=H, preceding W,Y,X,N. No DMA publication.
s2j_limit:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -I_FRAME(sp),sp
    movea.l sp,a2
    lea K_G_IN(a2),a0
    move.l d3,12(a0)
    move.l (a3)+,8(a0)
    move.l (a3)+,4(a0)
    move.l (a3)+,(a0)
    move.l (a3)+,I_ID(a2)
    move.l a3,I_ARGS(a2)
    bsr.w p2i_zero
    cmpi.l #64,I_ID(a2)
    bhi.w p2i_end
    bsr.w s2j_normalize
    tst.l d0
    beq.w p2i_end
    bsr.w p2i_context
    tst.l d0
    beq.w p2i_end
    bsr.w p2i_display_mode
    tst.l d0
    beq.w p2i_end
    bsr.w s2d_pub_context_now
    tst.l d0
    beq.w p2i_end
    movea.l I_CELL(a2),a0
    tst.l (a0)
    bne.w s2j_limit_linked
    tst.l I_ID(a2)
    bne.w p2i_end
    moveq #0,d0
    bsr.w s2b_p2h_enter
    tst.l d0
    beq.w s2j_limit_absent
    move.l d0,I_ROOT(a2)
    bra.w p2i_end
s2j_limit_absent:
    cmpi.l #1,d1
    bne.w p2i_end
    tst.l K_MLR(a2)
    beq.w p2i_success
    moveq #1,d0
    bsr.w s2b_p2h_enter
    tst.l d0
    beq.w p2i_end
    move.l d0,I_ROOT(a2)
    movea.l d0,a0
    move.l (a0),d0
    or.l 4(a0),d0
    or.l 8(a0),d0
    or.l 12(a0),d0
    or.l 48(a0),d0
    or.l W_G_LIMITLR(a0),d0
    or.l W_G_LIMITTB(a0),d0
    bne.w p2i_end
    moveq #0,d0
    bsr.w AGSP_S2B_SCAN
    cmpi.l #7,d1
    bne.w p2i_end
    bsr.w s2d_pub_context_now
    tst.l d0
    beq.w p2i_end
    movea.l I_CELL(a2),a1
    tst.l (a1)
    bne.w p2i_end
    movea.l I_ROOT(a2),a0
    move.l 16(a0),48(a0)
    move.l a5,4(a0)
    move.l I_STATE(a2),8(a0)
    move.l I_SCREEN(a2),12(a0)
    move.l a0,(a1)
    bra.w s2j_limit_global
s2j_limit_linked:
    bsr.w p2i_live
    tst.l d0
    beq.w p2i_end
    movea.l I_ROOT(a2),a0
    lea 52(a0),a4
    moveq #2,d7
s2j_limit_scan:
    tst.l W_R_ID(a4)
    beq.w s2j_limit_next
    cmpi.l #31,24(a4)
    bne.w p2i_end
    cmpi.l #2,80(a4)
    beq.w p2i_end
s2j_limit_next:
    lea W_REC_BYTES(a4),a4
    dbra d7,s2j_limit_scan
    tst.l I_ID(a2)
    beq.w s2j_limit_global
    move.l I_REC(a2),d0
    beq.w p2i_end
    movea.l d0,a4
    move.l K_MLR(a2),W_R_LIMITLR(a4)
    move.l K_MTB(a2),W_R_LIMITTB(a4)
    bra.w p2i_success
s2j_limit_global:
    movea.l I_ROOT(a2),a0
    move.l K_MLR(a2),W_G_LIMITLR(a0)
    move.l K_MTB(a2),W_G_LIMITTB(a0)
    tst.l K_MLR(a2)
    bne.w p2i_success
    tst.l (a0)
    bne.w p2i_success
    clr.l 4(a0)
    clr.l 8(a0)
    clr.l 12(a0)
    clr.l 48(a0)
    movea.l I_CELL(a2),a1
    clr.l (a1)
    bra.w p2i_success

; Normalize a signed rectangle before touching the lifetime root.
s2j_normalize:
    lea K_G_IN(a2),a0
    move.l (a0),d2
    move.l 4(a0),d3
    move.l 8(a0),d4
    move.l 12(a0),d5
    move.l d2,d0
    or.l d3,d0
    or.l d4,d0
    or.l d5,d0
    bne.w s2j_normalize_rect
    clr.l K_MLR(a2)
    clr.l K_MTB(a2)
    moveq #1,d0
    rts
s2j_normalize_rect:
    tst.l d4
    ble.w p2i_no
    tst.l d5
    ble.w p2i_no
    add.l d2,d4
    bvs.w p2i_no
    add.l d3,d5
    bvs.w p2i_no
    tst.l d4
    ble.w s2j_norm_empty
    tst.l d5
    ble.w s2j_norm_empty
    cmpi.l #320,d2
    bge.w s2j_norm_empty
    cmpi.l #256,d3
    bge.w s2j_norm_empty
    tst.l d2
    bpl.w s2j_norm_top
    moveq #0,d2
s2j_norm_top:
    tst.l d3
    bpl.w s2j_norm_right
    moveq #0,d3
s2j_norm_right:
    cmpi.l #320,d4
    ble.w s2j_norm_bottom
    move.l #320,d4
s2j_norm_bottom:
    cmpi.l #256,d5
    ble.w s2j_norm_pack
    move.l #256,d5
s2j_norm_pack:
    swap d2
    move.w d4,d2
    ori.l #$80000000,d2
    swap d3
    move.w d5,d3
    move.l d2,K_MLR(a2)
    move.l d3,K_MTB(a2)
    moveq #1,d0
    rts
s2j_norm_empty:
    move.l #$80000000,K_MLR(a2)
    clr.l K_MTB(a2)
    moveq #1,d0
    rts

; S2h/S2i may edit banks with an empty same-owner global-limit root.
; Borrow only for validation, release before bank work; repeat at
; the existing final guard. Foreign/pending/unlinked roots still refuse.
s2j_no_active_registry:
    movem.l d2-d7/a3-a4,-(sp)
    movea.l I_CELL(a2),a0
    tst.l (a0)
    beq.w s2j_no_active_unlinked
    clr.l I_ID(a2)
    bsr.w p2i_live
    tst.l d0
    beq.w s2j_no_active_bad
    movea.l I_ROOT(a2),a4
    tst.l (a4)
    bne.w s2j_no_active_bad
    move.l W_G_LIMITLR(a4),d0
    bpl.w s2j_no_active_bad
    move.l W_G_LIMITTB(a4),d1
    lea K_G_IN(a2),a0
    clr.l G_L(a0)
    clr.l G_T(a0)
    move.l #320,G_R(a0)
    move.l #256,G_B(a0)
    bsr.w s2j_intersect
    tst.l d0
    beq.w s2j_no_active_bad
    movea.l I_ROOT(a2),a0
    bsr.w s2b_p2h_leave
    tst.l d0
    beq.w s2j_no_active_bad
    clr.l I_ROOT(a2)
    bra.w s2j_no_active_yes
s2j_no_active_unlinked:
    moveq #0,d0
    bsr.w s2b_p2h_enter
    tst.l d0
    beq.w s2j_no_active_absent
    move.l d0,I_ROOT(a2)
    bra.w s2j_no_active_bad
s2j_no_active_absent:
    cmpi.l #1,d1
    bne.w s2j_no_active_bad
s2j_no_active_yes:
    moveq #1,d0
    bra.w s2j_no_active_return
s2j_no_active_bad:
    moveq #0,d0
s2j_no_active_return:
    movem.l (sp)+,d2-d7/a3-a4
    rts
