; AGA_NATIVE_MIN_CPU: MC68020
; Append behind G5C1a. No change to owner storage or selection.
C1B_REQ equ I_FRAME
C1B_X equ C1B_REQ
C1B_Y equ C1B_REQ+4
C1B_W equ C1B_REQ+8
C1B_H equ C1B_REQ+12
C1B_TRANS equ C1B_REQ+16
C1B_OLD equ C1B_REQ+20
C1B_OLDLEN equ C1B_REQ+24
C1B_WORK equ C1B_REQ+28
C1B_WORKLEN equ C1B_REQ+32
C1B_STAGE equ C1B_REQ+36
C1B_CAP equ C1B_REQ+40
C1B_COMMIT equ C1B_REQ+44
C1B_REPACK equ C1B_REQ+80
C1B_WIT equ C1B_REQ+120
C1B_FRAME equ C1B_WIT+960

g5c1b_gate:
    move.l d0,-(sp)
    cmpi.l #8,d0
    bne.s c1b_old
    movea.l 456(a5),a0
    move.l a0,d0
    cmpi.l #4096,d0
    blo.s c1b_old
    btst #0,d0
    bne.s c1b_old
    tst.l 64926(a0)
    beq.s c1b_old
    lea c1b_get(pc),a0
    move.l a0,12(sp)
    addq.l #4,sp
    movem.l (sp)+,d0/a0
    rts
c1b_old:
    move.l (sp)+,d0
    bra.l g5c_gate

c1b_get:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -C1B_FRAME(sp),sp
    movea.l sp,a2
    move.l d3,C1B_TRANS(a2)
    move.l (a3)+,d4           ; inclusive Y2
    move.l (a3)+,d5           ; inclusive X2
    move.l (a3)+,C1B_Y(a2)
    move.l (a3)+,C1B_X(a2)
    move.l (a3)+,I_ID(a2)
    move.l a3,I_ARGS(a2)
    clr.l I_RESULT(a2)
    clr.l C1B_WORK(a2)
    clr.l C1B_STAGE(a2)
    clr.l C1B_WORKLEN(a2)
    clr.l C1B_CAP(a2)
    cmpi.l #1,I_ID(a2)
    blo.w c1b_finish
    cmpi.l #4096,I_ID(a2)
    bhi.w c1b_finish
    cmpi.l #4095,d4
    bhi.w c1b_finish
    cmpi.l #4095,d5
    bhi.w c1b_finish
    sub.l C1B_Y(a2),d4
    bcs.w c1b_finish
    sub.l C1B_X(a2),d5
    bcs.w c1b_finish
    addq.l #1,d4
    addq.l #1,d5
    cmpi.l #256,d4
    bhi.w c1b_finish
    cmpi.l #16,d5
    beq.s c1b_width
    cmpi.l #32,d5
    beq.s c1b_width
    cmpi.l #64,d5
    bne.w c1b_finish
c1b_width:
    move.l d4,C1B_H(a2)
    move.l d5,C1B_W(a2)
    bsr.l g5c_context
    tst.l d0
    beq.w c1b_finish
    bsr.l g5c_registry
    tst.l d0
    beq.w c1b_finish
    bsr.l c1_s2i_resolve
    tst.l d0
    beq.w c1b_finish
    cmpi.l #$ffffffff,I_SNAPSHOT+16(a2)
    beq.w c1b_finish
    move.l I_SNAPSHOT+8(a2),C1B_OLD(a2)
    move.l I_SNAPSHOT+12(a2),C1B_OLDLEN(a2)
    ; Preflight full geometry, owner and palette before allocating.
    lea C1B_WIT(a2),a1
    bsr.w c1b_snapshot
    tst.l d0
    beq.w c1b_finish
    move.l C1B_W(a2),d0
    lsl.l #7,d0
    addi.l #4120,d0
    bsr.w c1b_alloc
    tst.l d0
    beq.w c1b_finish
    move.l d0,C1B_WORK(a2)
    move.l C1B_W(a2),d0
    lsl.l #7,d0
    addi.l #4120,d0
    move.l d0,C1B_WORKLEN(a2)
    move.l C1B_W(a2),d0
    mulu.w C1B_H+2(a2),d0
    lsr.l #1,d0
    addi.l #96,d0
    add.l C1B_OLDLEN(a2),d0
    bcs.w c1b_finish
    cmpi.l #$01000000,d0
    bhi.w c1b_finish
    move.l d0,d4
    bsr.w c1b_alloc
    tst.l d0
    beq.w c1b_finish
    move.l d0,C1B_STAGE(a2)
    move.l d4,C1B_CAP(a2)
    bsr.w c1b_guard
    tst.l d0
    beq.w c1b_finish
    movea.l C1B_WIT+92(a2),a6
    jsr -228(a6)
    bsr.w c1b_guard
    tst.l d0
    beq.w c1b_finish
    ; Private descriptor and fixed 48-byte output palette.
    movea.l C1B_WORK(a2),a4
    lea 960(a4),a1
    lea C1B_WIT(a2),a0
    moveq #15,d0
c1b_copy_desc:
    move.l (a0)+,(a1)+
    dbra d0,c1b_copy_desc
    lea C1B_WIT+192(a2),a0
    move.l a0,992(a4)
    lea 4120(a4),a0
    move.l a0,996(a4)
    lea 1024(a4),a0
    move.l a0,1000(a4)
    lea 960(a4),a0
    bsr.l AGSP_S2D_CAPTURE
    tst.l d0
    beq.w c1b_finish
    move.l d1,d5
    bsr.w c1b_guard
    tst.l d0
    beq.w c1b_finish
    lea C1B_REPACK(a2),a4
    move.l C1B_OLD(a2),(a4)
    move.l C1B_OLDLEN(a2),4(a4)
    movea.l C1B_WORK(a2),a0
    lea 4120(a0),a1
    move.l a1,8(a4)
    lea 1024(a0),a1
    move.l a1,12(a4)
    move.l C1B_STAGE(a2),16(a4)
    move.l C1B_CAP(a2),20(a4)
    move.w I_ID+2(a2),24(a4)
    move.w C1B_H+2(a2),26(a4)
    move.w d5,28(a4)
    move.w C1B_TRANS+2(a2),30(a4)
    clr.l 32(a4)
    move.w C1B_W+2(a2),36(a4)
    clr.w 38(a4)
    movea.l a4,a0
    bsr.l AGSP_S2D_REPACK_ONE
    tst.l d1
    beq.w c1b_finish
    tst.l d0
    beq.w c1b_finish
    move.l d0,d4
    movea.l C1B_STAGE(a2),a0
    bsr.l AGSP_P1C_VALIDATE
    tst.l d0
    beq.w c1b_finish
    bsr.w c1b_guard
    tst.l d0
    beq.w c1b_finish
    lea C1B_COMMIT(a2),a4
    move.l C1B_STAGE(a2),(a4)
    move.l d4,4(a4)
    lea I_SNAPSHOT(a2),a0
    lea 8(a4),a1
    moveq #5,d0
c1b_commit_snap:
    move.l (a0)+,(a1)+
    dbra d0,c1b_commit_snap
    move.l a2,32(a4)
    movea.l a4,a0
    bsr.l C1B_C_AGSP_P1C_BANK_COMMIT
    move.l d3,I_RESULT(a2)
c1b_finish:
    movea.l 4.w,a6
    move.l C1B_STAGE(a2),d0
    beq.s c1b_free_work
    movea.l d0,a1
    jsr -690(a6)
c1b_free_work:
    move.l C1B_WORK(a2),d0
    beq.s c1b_return
    movea.l d0,a1
    jsr -690(a6)
c1b_return:
    movea.l I_ARGS(a2),a3
    move.l I_RESULT(a2),d3
    lea C1B_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

c1b_alloc:
    movea.l 4.w,a6
    move.l #$00010001,d1
    jsr -684(a6)
    rts

; Guard all bank/owner identities plus full bitmap/palette witness.
; Preserve D4-D7 (length/color count), A2 frame. Facade preserves all
; registers except result; group203 never executes private callback
; until A5-owned canonical context and resolver signature are proved.
c1b_guard:
    bsr.l c1_s2i_guard
    tst.l d0
    beq.s c1b_guard_no
    movea.l C1B_WORK(a2),a1
    bsr.w c1b_snapshot
    tst.l d0
    beq.s c1b_guard_no
    movea.l C1B_WORK(a2),a0
    lea C1B_WIT(a2),a1
    move.w #239,d0
c1b_compare:
    cmpm.l (a0)+,(a1)+
    bne.s c1b_guard_no
    dbra d0,c1b_compare
    moveq #1,d0
    rts
c1b_guard_no:
    moveq #0,d0
    rts
c1b_snapshot:
    movem.l d1-d7/a0-a1/a3-a6,-(sp)
    movea.l a1,a3
    bsr.l g5c_stable
    tst.l d0
    beq.s c1b_snap_no
    movea.l a1,a0
    move.l #8332,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.s c1b_snap_no
    movea.l 540(a0),a0
    moveq #4,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.s c1b_snap_no
    cmpi.l #$41fa054a,(a0)
    bne.s c1b_snap_no
    adda.l #C1B_FACADE_DELTA,a0
    moveq #4,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.s c1b_snap_no
    movea.l a0,a6
    movea.l a3,a1
    move.w #239,d0
c1b_zero_witness:
    clr.l (a1)+
    dbra d0,c1b_zero_witness
    lea C1B_REQ(a2),a0
    movea.l a3,a1
    jsr (a6)
    bra.s c1b_snap_out
c1b_snap_no:
    moveq #0,d0
c1b_snap_out:
    movem.l (sp)+,d1-d7/a0-a1/a3-a6
    rts
