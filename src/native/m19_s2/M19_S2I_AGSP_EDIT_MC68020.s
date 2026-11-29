; AGA_NATIVE_MIN_CPU: MC68020
; S2i: append-only native bank edit API on exact S2h v9 source.
; Entry table is appended after the existing Sprite island. No DMA work.
; D3=last LONG, A3 consumes earlier LONGs in reverse order, D2=0.
; Mutations use an exact-size detached payload and the guarded P1i commit.
; The live AMOS task owns the bank; arbitrary concurrent Poke is unsupported.
    bra.w s2i_delete
    bra.w s2i_insert
    bra.w s2i_palette

J_OP     equ I_FRAME
J_FIRST  equ I_FRAME+4
J_LAST   equ I_FRAME+8
J_DEPTH  equ I_FRAME+12
J_WIDTH  equ I_FRAME+16
J_HEIGHT equ I_FRAME+20
J_STAGE  equ I_FRAME+24
J_SIZE   equ I_FRAME+28
J_COUNT  equ I_FRAME+32
J_PLANES equ I_FRAME+36
J_DATA   equ I_FRAME+40
J_PEN    equ I_FRAME+44
J_COMMIT equ I_FRAME+48
J_FRAME  equ I_FRAME+84

s2i_delete:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -J_FRAME(sp),sp
    movea.l sp,a2
    clr.l J_OP(a2)
    move.l d3,J_LAST(a2)
    move.l (a3)+,J_FIRST(a2)
    bra.w s2i_common
s2i_insert:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -J_FRAME(sp),sp
    movea.l sp,a2
    move.l #1,J_OP(a2)
    move.l d3,J_DEPTH(a2)
    move.l (a3)+,J_HEIGHT(a2)
    move.l (a3)+,J_WIDTH(a2)
    move.l (a3)+,J_FIRST(a2)
    bra.w s2i_common
s2i_palette:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -J_FRAME(sp),sp
    movea.l sp,a2
    move.l #2,J_OP(a2)
    move.l d3,J_PEN(a2)
    move.l (a3)+,J_FIRST(a2)
s2i_common:
    move.l a3,I_ARGS(a2)
    clr.l J_STAGE(a2)
    bsr.w p2i_zero
    cmpi.l #2,J_OP(a2)
    bne.w s2i_args
    move.l #-1,I_RESULT(a2)
s2i_args:
    cmpi.l #1,J_FIRST(a2)
    bcs.w s2i_finish
    cmpi.l #4096,J_FIRST(a2)
    bhi.w s2i_finish
    move.l J_OP(a2),d0
    beq.w s2i_del_args
    cmpi.l #1,d0
    beq.w s2i_ins_args
    cmpi.l #15,J_PEN(a2)
    bhi.w s2i_finish
    bra.w s2i_context
s2i_del_args:
    move.l J_LAST(a2),d0
    cmp.l J_FIRST(a2),d0
    bcs.w s2i_finish
    cmpi.l #4096,d0
    bhi.w s2i_finish
    bra.w s2i_context
s2i_ins_args:
    move.l J_WIDTH(a2),d0
    cmpi.l #16,d0
    beq.w s2i_width_ok
    cmpi.l #32,d0
    beq.w s2i_width_ok
    cmpi.l #64,d0
    bne.w s2i_finish
s2i_width_ok:
    lsr.l #3,d0
    cmpi.l #1,J_HEIGHT(a2)
    bcs.w s2i_finish
    cmpi.l #256,J_HEIGHT(a2)
    bhi.w s2i_finish
    mulu.w J_HEIGHT+2(a2),d0
    cmpi.l #2,J_DEPTH(a2)
    beq.w s2i_depth_ok
    cmpi.l #4,J_DEPTH(a2)
    bne.w s2i_finish
s2i_depth_ok:
    mulu.w J_DEPTH+2(a2),d0
    move.l d0,J_PLANES(a2)
s2i_context:
    bsr.w p2i_context
    tst.l d0
    beq.w s2i_finish
    cmpi.l #2,J_OP(a2)
    beq.w s2i_resolve_call
    bsr.w s2h_no_registry
    tst.l d0
    beq.w s2i_finish
s2i_resolve_call:
    bsr.w s2i_resolve
    tst.l d0
    beq.w s2i_finish
    cmpi.l #2,J_OP(a2)
    beq.w s2i_read_palette
    bsr.w s2i_guard
    tst.l d0
    beq.w s2i_finish
    bsr.w s2i_plan
    movea.l I_ARGS(a2),a3
    tst.l d0
    beq.w s2i_finish

    move.l J_SIZE(a2),d0
    move.l #$00010001,d1
    movea.l $0004.w,a6
    jsr -684(a6)             ; AllocVec, private exact-size detached stage
    tst.l d0
    beq.w s2i_finish
    move.l d0,J_STAGE(a2)
    bsr.w s2i_guard
    tst.l d0
    beq.w s2i_finish
    bsr.w s2i_emit
    movea.l I_ARGS(a2),a3
    movea.l $0004.w,a6
    tst.l d0
    beq.w s2i_finish
    bsr.w s2i_guard
    tst.l d0
    beq.w s2i_finish

    lea J_COMMIT(a2),a4
    move.l J_STAGE(a2),(a4)
    move.l J_SIZE(a2),4(a4)
    lea I_SNAPSHOT(a2),a0
    lea 8(a4),a1
    moveq #5,d7
s2i_copy_snapshot:
    move.l (a0)+,(a1)+
    dbra d7,s2i_copy_snapshot
    move.l a2,32(a4)         ; trusted wrapper frame for prepublication guard
    movea.l a4,a0
    bsr.w S2I_C_AGSP_P1C_BANK_COMMIT
    move.l d3,I_RESULT(a2)
    bra.w s2i_finish

; Resolve the selected *bank*, not the Show image resolver. In particular
; empty AGSP and blank four-plane images are valid data, even if not Showable.
s2i_resolve:
    lea agsp_s1_selection_state(pc),a4
    move.l a5,d0
    cmp.l (a4),d0
    bne.w s2i_no
    movea.l 8(a4),a0
    bsr.w AGSP_I_OWNER
    tst.l d0
    beq.w s2i_no
    move.l a0,I_SNAPSHOT(a2)
    move.l 4(a4),d0
    cmpi.l #5,d0
    bcs.w s2i_no
    cmpi.l #65535,d0
    bhi.w s2i_no
    move.l d0,I_BANK(a2)
    move.l d0,I_SNAPSHOT+4(a2)
    dc.w $FE11,$F700,797
    move.l a0,I_SNAPSHOT+8(a2)
    move.l I_BANK(a2),d0
    bsr.w AGSP_I_LIVE
    tst.l d0
    beq.w s2i_no
    move.l d1,I_SNAPSHOT+12(a2)
    move.l d2,I_SNAPSHOT+16(a2)
    move.l d3,I_SNAPSHOT+20(a2)
    bra.w s2d_pub_expect

; Keep the original State, Screen, graphics and registry anchor.
; Do not silently accept a different screen or selection after allocation.
s2i_context_stable:
    move.l 456(a5),d0
    cmp.l I_STATE(a2),d0
    bne.w s2i_no
    movea.l d0,a0
    moveq #40,d0
    bsr.w AGSP_I_SPAN
    tst.l d0
    beq.w s2i_no
    move.l (a0),d0
    cmp.l I_SCREEN(a2),d0
    bne.w s2i_no
    move.l 8(a0),d0
    cmp.l I_GFX(a2),d0
    bne.w s2i_no
    movea.l I_CELL(a2),a0
    moveq #16,d0
    bsr.w AGSP_I_SPAN
    tst.l d0
    beq.w s2i_no
    cmpi.l #$41475349,4(a0)
    bne.w s2i_no
    cmpi.l #$00010010,8(a0)
    bne.w s2i_no
    moveq #1,d0
    rts
s2i_guard:
    bsr.w s2i_context_stable
    tst.l d0
    beq.w s2i_no
    bsr.w s2h_no_registry
    tst.l d0
    beq.w s2i_no
    bra.w s2d_pub_expect

s2i_read_palette:
    bsr.w s2i_context_stable
    tst.l d0
    beq.w s2i_finish
    bsr.w s2d_pub_expect
    tst.l d0
    beq.w s2i_finish
    movea.l I_SNAPSHOT+8(a2),a0
    moveq #0,d6
    move.w 8(a0),d6
    lea 32(a0),a4
s2i_palette_scan:
    tst.l d6
    beq.w s2i_finish
    moveq #0,d0
    move.w (a4),d0
    cmp.l J_FIRST(a2),d0
    beq.w s2i_palette_found
    bhi.w s2i_finish
    adda.w #48,a4
    subq.l #1,d6
    bra.w s2i_palette_scan
s2i_palette_found:
    adda.l 20(a4),a0
    move.l J_PEN(a2),d0
    mulu.w #3,d0
    adda.l d0,a0
    moveq #0,d0
    move.b (a0)+,d0
    lsl.l #8,d0
    move.b (a0)+,d0
    lsl.l #8,d0
    move.b (a0),d0
    move.l d0,I_RESULT(a2)
    bra.w s2i_finish

; Plan only after the inherited full AGSP validation and snapshot check.
; All image blocks have a multiple-of-four size; no read outside directory.
s2i_plan:
    cmpi.l #$FFFFFFFF,I_SNAPSHOT+16(a2)
    beq.w s2i_no
    movea.l I_SNAPSHOT+8(a2),a0
    moveq #0,d6
    move.w 8(a0),d6
    move.l d6,J_COUNT(a2)
    move.l I_SNAPSHOT+12(a2),J_SIZE(a2)
    lea 32(a0),a3
    tst.l J_OP(a2)
    beq.w s2i_plan_delete
    cmpi.l #4096,d6
    bcc.w s2i_no
s2i_plan_insert_loop:
    tst.l d6
    beq.w s2i_plan_insert_ok
    moveq #0,d0
    move.w (a3),d0
    cmp.l J_FIRST(a2),d0
    beq.w s2i_no
    bhi.w s2i_plan_insert_ok
    adda.w #48,a3
    subq.l #1,d6
    bra.w s2i_plan_insert_loop
s2i_plan_insert_ok:
    addq.l #1,J_COUNT(a2)
    move.l J_PLANES(a2),d0
    addi.l #96,d0
    add.l d0,J_SIZE(a2)
    bcs.w s2i_no
    cmpi.l #$01000000,J_SIZE(a2)
    bhi.w s2i_no
    bra.w s2i_plan_ok
s2i_plan_delete:
    moveq #0,d5
s2i_plan_delete_loop:
    tst.l d6
    beq.w s2i_plan_delete_end
    moveq #0,d0
    move.w (a3),d0
    cmp.l J_FIRST(a2),d0
    bcs.w s2i_plan_delete_next
    cmp.l J_LAST(a2),d0
    bhi.w s2i_plan_delete_end
    move.l 16(a3),d0
    addi.l #96,d0
    sub.l d0,J_SIZE(a2)
    bcs.w s2i_no
    subq.l #1,J_COUNT(a2)
    addq.l #1,d5
s2i_plan_delete_next:
    adda.w #48,a3
    subq.l #1,d6
    bra.w s2i_plan_delete_loop
s2i_plan_delete_end:
    tst.l d5
    beq.w s2i_no
s2i_plan_ok:
    move.l J_COUNT(a2),d0
    mulu.w #48,d0
    addi.l #32,d0
    move.l d0,J_DATA(a2)
    cmp.l J_SIZE(a2),d0
    bhi.w s2i_no
    moveq #1,d0
    rts

; Emit one canonical payload to the private stage. No OS or Main calls.
; A3=old row, A4=new row, A6=new data cursor. D6=remaining old rows,
; D5=inserted flag. Source owner and generation were just revalidated.
s2i_emit:
    movea.l J_STAGE(a2),a0
    move.l #$41475350,(a0)
    move.w #1,4(a0)
    clr.w 6(a0)
    move.w J_COUNT+2(a2),8(a0)
    move.w #48,10(a0)
    move.l #32,12(a0)
    move.l J_DATA(a2),16(a0)
    move.l J_SIZE(a2),20(a0)
    move.l I_SNAPSHOT+16(a2),d0
    addq.l #1,d0
    move.l d0,24(a0)
    clr.l 28(a0)
    lea 32(a0),a4
    movea.l a0,a6
    adda.l J_DATA(a2),a6
    movea.l I_SNAPSHOT+8(a2),a3
    moveq #0,d6
    move.w 8(a3),d6
    adda.w #32,a3
    moveq #0,d5
s2i_emit_loop:
    tst.l d6
    beq.w s2i_emit_end
    moveq #0,d0
    move.w (a3),d0
    tst.l J_OP(a2)
    beq.w s2i_emit_delete
    tst.l d5
    bne.w s2i_emit_keep
    cmp.l J_FIRST(a2),d0
    bls.w s2i_emit_keep
    bsr.w s2i_emit_blank
    moveq #1,d5
    bra.w s2i_emit_keep
s2i_emit_delete:
    cmp.l J_FIRST(a2),d0
    bcs.w s2i_emit_keep
    cmp.l J_LAST(a2),d0
    bls.w s2i_emit_next
s2i_emit_keep:
    bsr.w s2i_emit_old
s2i_emit_next:
    adda.w #48,a3
    subq.l #1,d6
    bra.w s2i_emit_loop
s2i_emit_end:
    tst.l J_OP(a2)
    beq.w s2i_emit_check
    tst.l d5
    bne.w s2i_emit_check
    bsr.w s2i_emit_blank
s2i_emit_check:
    move.l a6,d0
    sub.l J_STAGE(a2),d0
    cmp.l J_SIZE(a2),d0
    bne.w s2i_no
    move.l a4,d0
    sub.l J_STAGE(a2),d0
    cmp.l J_DATA(a2),d0
    bne.w s2i_no
    moveq #1,d0
    rts

s2i_emit_old:
    movea.l a4,a1
    movea.l a3,a0
    moveq #11,d7
s2i_copy_row:
    move.l (a0)+,(a4)+
    dbra d7,s2i_copy_row
    move.l a6,d0
    sub.l J_STAGE(a2),d0
    move.l d0,12(a1)
    move.l 16(a3),d7
    add.l d7,d0
    move.l d0,20(a1)
    movea.l I_SNAPSHOT+8(a2),a0
    adda.l 12(a3),a0
    addi.l #48,d7
    lsr.l #2,d7
s2i_copy_block:
    move.l (a0)+,(a6)+
    subq.l #1,d7
    bne.w s2i_copy_block
    rts

s2i_emit_blank:
    move.w J_FIRST+2(a2),(a4)
    move.w J_WIDTH+2(a2),2(a4)
    move.w J_HEIGHT+2(a2),4(a4)
    move.w J_DEPTH+2(a2),6(a4)
    move.l J_WIDTH(a2),d0
    lsr.l #3,d0
    move.w d0,8(a4)
    clr.w 10(a4)
    move.l a6,d0
    sub.l J_STAGE(a2),d0
    move.l d0,12(a4)
    move.l J_PLANES(a2),d7
    move.l d7,16(a4)
    add.l d7,d0
    move.l d0,20(a4)
    move.l #48,24(a4)
    clr.l 28(a4)              ; hotspot X/Y
    clr.l 32(a4)              ; opaque count/source pen
    clr.l 36(a4)
    clr.l 40(a4)
    clr.l 44(a4)
    adda.w #48,a4
    addi.l #48,d7
    lsr.l #2,d7
s2i_zero_block:
    clr.l (a6)+
    subq.l #1,d7
    bne.w s2i_zero_block
    rts

s2i_no:
    moveq #0,d0
    rts
s2i_finish:
    move.l J_STAGE(a2),d0
    beq.w s2i_release
    movea.l d0,a1
    movea.l $0004.w,a6
    jsr -690(a6)              ; free only private stage, never the live bank
s2i_release:
    movea.l I_ROOT(a2),a0
    move.l a0,d0
    beq.w s2i_return
    bsr.w s2b_p2h_leave       ; only a refusal can have borrowed a registry
    clr.l I_RESULT(a2)
s2i_return:
    move.l I_RESULT(a2),d3
    movea.l I_ARGS(a2),a3
    lea J_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
