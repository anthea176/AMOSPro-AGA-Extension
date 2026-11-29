; AGA_NATIVE_MIN_CPU: MC68020
; S2k-P2b: private single Bob resolver, include after P1 core.
; D0=id, A1=trusted writable 56B result, A4=trusted source callbacks,
; A5=owner. D0=1/0, other regs preserved. Output unchanged on refusal.
; Callbacks +0 p1c_context, +4 P0f identity_check_entry,
; +8 P0j explicit_image_resolve_entry, +12 P2a pair_hotspot,
; +16 P0j explicit_bank_lookup_entry, +20 p2b_mode.
; No allocation, selected bank change, drawing or flip variant.
; Same synchronous lifetime contract as existing Bob Col. The future
; mixed caller must hold the Sprite v10 borrow throughout comparison.
; All caller pointers/callbacks are engine-private, never AMOS inputs.

BR_ID equ 0
BR_OUT equ 4
BR_CB equ 8
BR_PAIR equ 12
BR_HOT equ 132
BR_AGAIN equ 140
BR_CTX equ 200
BR_CTX2 equ 248
BR_DESC equ 296
BR_FRAME equ 352

s2k_bob_resolve:
    movem.l d1-d7/a0-a6,-(sp)
    lea -BR_FRAME(sp),sp
    movea.l sp,a2
    move.l d0,BR_ID(a2)
    move.l a1,BR_OUT(a2)
    move.l a4,BR_CB(a2)
    cmpi.l #1,d0
    bcs.w br_fail
    cmpi.l #64,d0
    bhi.w br_fail
    move.l a1,d0
    beq.w br_fail
    btst #0,d0
    bne.w br_fail
    addi.l #56,d0
    bcs.w br_fail
    move.l a4,d0
    beq.w br_fail
    btst #0,d0
    bne.w br_fail
    addi.l #24,d0
    bcs.w br_fail
    movea.l a4,a0
    moveq #5,d1
br_check_cb:
    move.l (a0)+,d0
    beq.w br_fail
    btst #0,d0
    bne.w br_fail
    dbra d1,br_check_cb
    lea BR_CTX(a2),a1
    bsr.w br_context
    tst.l d0
    beq.w br_fail
    lea BR_PAIR(a2),a1
    bsr.w br_checked_image
    tst.l d0
    beq.w br_fail
    ; Reuse existing signed hotspot scanner, with two copies of the
    ; single checked record. It checks both original bank identities.
    ; This is NOT a same-ID public Bob/Bob query.
    lea BR_PAIR(a2),a0
    lea BR_PAIR+60(a2),a1
    moveq #14,d0
br_duplicate:
    move.l (a0)+,(a1)+
    dbra d0,br_duplicate
    lea BR_PAIR(a2),a0
    lea BR_HOT(a2),a1
    movea.l BR_CB(a2),a4
    movea.l 12(a4),a6
    movea.l 16(a4),a4
    jsr (a6)
    tst.l d3
    beq.w br_fail
    move.l BR_HOT(a2),d0
    cmp.l BR_HOT+4(a2),d0
    bne.w br_fail
    lea BR_AGAIN(a2),a1
    bsr.w br_checked_image
    tst.l d0
    beq.w br_fail
    lea BR_PAIR(a2),a0
    lea BR_AGAIN(a2),a1
    moveq #14,d0
br_compare:
    cmpm.l (a0)+,(a1)+
    dbne d0,br_compare
    bne.w br_fail
    lea BR_CTX2(a2),a1
    bsr.w br_context
    tst.l d0
    beq.w br_fail
    lea BR_CTX(a2),a0
    lea BR_CTX2(a2),a1
    moveq #11,d0
br_compare_ctx:
    cmpm.l (a0)+,(a1)+
    dbne d0,br_compare_ctx
    bne.w br_fail
    bsr.w br_geometry
    tst.l d0
    beq.w br_fail
    lea BR_DESC(a2),a0
    movea.l BR_OUT(a2),a1
    moveq #13,d0
br_publish:
    move.l (a0)+,(a1)+
    dbra d0,br_publish
    moveq #1,d0
    bra.w br_return
br_fail:
    moveq #0,d0
br_return:
    lea BR_FRAME(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; A1 trusted 60-byte stack buffer, A2 outer frame.
br_checked_image:
    movem.l d1-d7/a0-a1/a3-a6,-(sp)
    movea.l a1,a3
    move.l BR_ID(a2),d0
    movea.l BR_CB(a2),a4
    movea.l 4(a4),a6
    jsr (a6)
    tst.l d3
    beq.w bci_fail
    cmpi.l #1,16(a3)
    bne.w bci_fail
    tst.l 20(a3)
    bne.w bci_fail
    move.l (a3),d3
    cmpi.l #5,d3
    bcs.w bci_fail
    cmpi.l #65535,d3
    bhi.w bci_fail
    move.l 4(a3),d0
    cmpi.l #1,d0
    bcs.w bci_fail
    cmpi.l #4096,d0
    bhi.w bci_fail
    lea 24(a3),a1
    movea.l BR_CB(a2),a4
    movea.l 8(a4),a6
    jsr (a6)
    tst.l d3
    beq.w bci_fail
    moveq #1,d0
    bra.w bci_return
bci_fail:
    moveq #0,d0
bci_return:
    movem.l (sp)+,d1-d7/a0-a1/a3-a6
    rts

; 48-byte context snapshot: context/state/screen/mode then global/local
; signed L,T,R,B. P1c context validates owner and State; source-private
; contract guarantees P1d's complete 65*16 byte table at context+8.
br_context:
    movem.l d1-d7/a0-a1/a3-a6,-(sp)
    movea.l a1,a3
    movea.l BR_CB(a2),a4
    movea.l (a4),a6
    jsr (a6)
    move.l a0,d0
    beq.w bc_fail
    btst #0,d0
    bne.w bc_fail
    addi.l #1048,d0
    bcs.w bc_fail
    move.l a5,d0
    cmp.l (a0),d0
    bne.w bc_fail
    move.l a0,(a3)
    movea.l 456(a5),a1
    move.l a1,d0
    beq.w bc_fail
    btst #0,d0
    bne.w bc_fail
    move.l a1,4(a3)
    move.l (a1),d0
    beq.w bc_fail
    move.l d0,8(a3)
    cmpi.l #320,12(a1)
    bne.w bc_fail
    cmpi.l #256,16(a1)
    bne.w bc_fail
    lea 8(a0),a0
    move.l (a0),16(a3)
    move.l 4(a0),20(a3)
    move.l 8(a0),24(a3)
    move.l 12(a0),28(a3)
    move.l BR_ID(a2),d0
    lsl.l #4,d0
    adda.l d0,a0
    move.l (a0),32(a3)
    move.l 4(a0),36(a3)
    move.l 8(a0),40(a3)
    move.l 12(a0),44(a3)
    move.l BR_ID(a2),d0
    movea.l BR_CB(a2),a4
    movea.l 20(a4),a6
    jsr (a6)
    cmpi.l #3,d3
    bhi.w bc_fail
    move.l d3,12(a3)
    moveq #1,d0
    bra.w bc_return
bc_fail:
    moveq #0,d0
bc_return:
    movem.l (sp)+,d1-d7/a0-a1/a3-a6
    rts

; Original P0j image: pixels,mask,w,h,stride,depth,plane,chip,alloc.
; Construct private descriptor from original independent mask, not pens
; or flipped variant. No mask means fully opaque.
br_geometry:
    movem.l d1-d7/a0-a1/a3-a6,-(sp)
    lea BR_PAIR(a2),a0
    lea BR_DESC(a2),a1
    move.l 32(a0),d4
    cmpi.l #1,d4
    bcs.w bg_fail
    cmpi.l #4096,d4
    bhi.w bg_fail
    move.l 36(a0),d5
    cmpi.l #1,d5
    bcs.w bg_fail
    cmpi.l #4096,d5
    bhi.w bg_fail
    move.l d4,C_W(a1)
    move.l d5,C_H(a1)
    move.l 40(a0),C_STRIDE(a1)
    move.l 48(a0),C_PLANE(a1)
    move.l BR_CTX+12(a2),d6
    move.l d6,C_MODE(a1)
    clr.l C_N(a1)
    clr.l C_DATA(a1)
    clr.l C_LEN(a1)
    move.l 28(a0),d0
    beq.w bg_origin
    move.l 52(a0),d1
    beq.w bg_fail
    cmp.l d1,d0
    bcs.w bg_fail
    add.l 56(a0),d1
    bcs.w bg_fail
    move.l d0,d2
    add.l C_PLANE(a1),d2
    bcs.w bg_fail
    cmp.l d1,d2
    bhi.w bg_fail
    move.l d0,C_DATA(a1)
    move.l #1,C_N(a1)
    move.l C_PLANE(a1),C_LEN(a1)
bg_origin:
    move.w BR_HOT(a2),d0
    ext.l d0
    btst #0,d6
    beq.w bg_hot_x
    move.l d4,d1
    subq.l #1,d1
    sub.l d0,d1
    move.l d1,d0
bg_hot_x:
    move.l 8(a0),d2
    sub.l d0,d2
    bvs.w bg_fail
    move.l d2,C_OX(a1)
    move.w BR_HOT+2(a2),d0
    ext.l d0
    btst #1,d6
    beq.w bg_hot_y
    move.l d5,d1
    subq.l #1,d1
    sub.l d0,d1
    move.l d1,d0
bg_hot_y:
    move.l 12(a0),d3
    sub.l d0,d3
    bvs.w bg_fail
    move.l d3,C_OY(a1)
    clr.l C_L(a1)
    clr.l C_T(a1)
    clr.l C_R(a1)
    clr.l C_B(a1)
    ; Bound the positive origin before adding dimensions. Negative
    ; origin plus positive extent cannot overflow.
    cmpi.l #320,d2
    bge.w bg_limits
    cmpi.l #256,d3
    bge.w bg_limits
    add.l d2,d4
    add.l d3,d5
    tst.l d4
    ble.w bg_limits
    tst.l d5
    ble.w bg_limits
    tst.l d2
    bpl.w bg_left
    moveq #0,d2
bg_left:
    tst.l d3
    bpl.w bg_top
    moveq #0,d3
bg_top:
    cmpi.l #320,d4
    ble.w bg_right
    move.l #320,d4
bg_right:
    cmpi.l #256,d5
    ble.w bg_bottom
    move.l #256,d5
bg_bottom:
    move.l d2,C_L(a1)
    move.l d3,C_T(a1)
    move.l d4,C_R(a1)
    move.l d5,C_B(a1)
bg_limits:
    lea BR_CTX+16(a2),a0
    bsr.w br_limit
    tst.l d0
    beq.w bg_fail
    lea BR_CTX+32(a2),a0
    bsr.w br_limit
    tst.l d0
    beq.w bg_fail
    move.l C_R(a1),d0
    cmp.l C_L(a1),d0
    ble.w bg_empty
    move.l C_B(a1),d0
    cmp.l C_T(a1),d0
    bgt.w bg_validate
bg_empty:
    clr.l C_L(a1)
    clr.l C_T(a1)
    clr.l C_R(a1)
    clr.l C_B(a1)
bg_validate:
    movea.l a1,a4
    bsr.w s2k_validate
    bra.w bg_return
bg_fail:
    moveq #0,d0
bg_return:
    movem.l (sp)+,d1-d7/a0-a1/a3-a6
    rts

; Validate BOTH limits, including for an invisible Bob.
br_limit:
    move.l (a0),d0
    move.l 4(a0),d1
    move.l 8(a0),d2
    move.l 12(a0),d3
    move.l d0,d7
    or.l d1,d7
    or.l d2,d7
    or.l d3,d7
    beq.w bl_ok
    cmp.l d0,d2
    ble.w bl_fail
    cmp.l d1,d3
    ble.w bl_fail
    cmp.l C_L(a1),d0
    ble.w bl_l
    move.l d0,C_L(a1)
bl_l:
    cmp.l C_T(a1),d1
    ble.w bl_t
    move.l d1,C_T(a1)
bl_t:
    cmp.l C_R(a1),d2
    bge.w bl_r
    move.l d2,C_R(a1)
bl_r:
    cmp.l C_B(a1),d3
    bge.w bl_b
    move.l d3,C_B(a1)
bl_b:
bl_ok:
    moveq #1,d0
    rts
bl_fail:
    moveq #0,d0
    rts
