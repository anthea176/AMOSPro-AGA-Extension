; AGA_NATIVE_MIN_CPU: MC68020
; G5C1a DPF metadata-only gate. Exact historical native helper symbols
; supplied by the parent-source builder. No owner growth, no DMA paths.
; Dispatcher stack at entry: saved D0, saved A0, target, return.
g5c_gate:
    move.l d0,-(sp)
    movea.l 456(a5),a0
    move.l a0,d0
    cmpi.l #4096,d0
    blo.w g5c_old
    btst #0,d0
    bne.w g5c_old
    tst.l 64926(a0)
    beq.w g5c_old
    move.l (sp),d0
    cmpi.l #$0000,d0
    beq.w g5c_route_bank
    cmpi.l #$18e8,d0
    beq.w g5c_route_free
    cmpi.l #$1900,d0
    beq.w g5c_route_hotspot
    cmpi.l #$7038,d0
    beq.w g5c_route_delete
    cmpi.l #$703c,d0
    beq.w g5c_route_insert
    cmpi.l #$7040,d0
    beq.w g5c_route_palette
g5c_old:
    move.l (sp)+,d0
    bra.l G5C_OLD_GATE
g5c_route_bank:
    lea g5c_bank(pc),a0
    bra.w g5c_route
g5c_route_free:
    lea g5c_free(pc),a0
    bra.w g5c_route
g5c_route_hotspot:
    lea g5c_hotspot(pc),a0
    bra.w g5c_route
g5c_route_delete:
    lea c1_s2i_delete(pc),a0
    bra.w g5c_route
g5c_route_insert:
    lea c1_s2i_insert(pc),a0
    bra.w g5c_route
g5c_route_palette:
    lea c1_s2i_palette(pc),a0
g5c_route:
    move.l a0,12(sp)
    addq.l #4,sp
    movem.l (sp)+,d0/a0
    rts

; Selection address is PIC even if the group grows past PC16.
g5c_selection_a4:
    lea g5c_gate(pc),a4
    adda.l #G5C_SELECTION-G5C_ADDON,a4
    rts

; Resolve live DPF context. Only endpoint checks supplement canonical
; anchored owner; not a claim about arbitrary corrupt memory.
; A2 trusted frame. D0 boolean. A0 legacy State, A1 owner, A4 cell,
; D1 generation. Other volatile registers not relied upon.
g5c_resolve_context:
    movea.l 456(a5),a0
    move.l #64930,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w g5c_no
    tst.l (a0)                     ; no mono-PF Screen while DPF live
    bne.w g5c_no
    movea.l a0,a4
    movea.l 64926(a4),a0
    move.l #564,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w g5c_no
    cmpa.l 552(a0),a5
    bne.w g5c_no
    cmpi.l #3,(a0)
    bne.w g5c_no
    cmpi.l #1,96(a0)
    bne.w g5c_no
    cmpi.l #3,536(a0)
    bne.w g5c_no
    move.l 100(a0),d1
    tst.l d1
    beq.w g5c_no
    movea.l a0,a1
    movea.l a4,a0
    lea 62884(a4),a4               ; exact alpha60 AGSI core-relative cell
    move.l a0,-(sp)
    movea.l a4,a0
    moveq #16,d0
    bsr.l AGSP_I_SPAN
    movea.l (sp)+,a0
    tst.l d0
    beq.w g5c_no
    cmpi.l #$41475349,4(a4)
    bne.w g5c_no
    cmpi.l #$00010010,8(a4)
    bne.w g5c_no
    moveq #1,d0
    rts
g5c_no:
    moveq #0,d0
    rts
g5c_context:
    bsr.w g5c_resolve_context
    tst.l d0
    beq.w g5c_no
    move.l a0,I_STATE(a2)
    move.l a1,I_SCREEN(a2)          ; DPF owner, not old Screen
    move.l a4,I_CELL(a2)
    move.l d1,I_GFX(a2)            ; owner generation witness
    moveq #1,d0
    rts
g5c_stable:
    bsr.w g5c_resolve_context
    tst.l d0
    beq.w g5c_no
    cmpa.l I_STATE(a2),a0
    bne.w g5c_no
    cmpa.l I_SCREEN(a2),a1
    bne.w g5c_no
    cmpa.l I_CELL(a2),a4
    bne.w g5c_no
    cmp.l I_GFX(a2),d1
    bne.w g5c_no
    moveq #1,d0
    rts

; Check actual named registry, never infer absence from a null link.
; Reuse source-proven semaphore protocol. Linked root permitted only
; when no record exists, with same task/AMOS/State/Screen and valid
; global-only clipping bounds. Never allocate/acquire a Sprite channel.
g5c_registry:
    movem.l d1-d7/a0-a1/a3-a6,-(sp)
    movea.l I_CELL(a2),a4
    move.l (a4),d5
    moveq #0,d0
    bsr.l s2b_p2h_enter
    tst.l d0
    bne.w g5c_registry_root
    cmpi.l #1,d1
    bne.w g5c_registry_no
    tst.l d5
    bne.w g5c_registry_no
    bra.w g5c_registry_yes
g5c_registry_root:
    movea.l d0,a3
    moveq #0,d6
    cmp.l d5,d0
    bne.w g5c_registry_leave
    tst.l (a3)
    bne.w g5c_registry_leave
    move.l 16(a3),d0
    cmp.l 48(a3),d0
    bne.w g5c_registry_leave
    cmpa.l 4(a3),a5
    bne.w g5c_registry_leave
    move.l I_STATE(a2),d0
    cmp.l 8(a3),d0
    bne.w g5c_registry_leave
    movea.l I_SCREEN(a2),a0
    move.l 4(a0),d0
    cmp.l 12(a3),d0
    bne.w g5c_registry_leave
    moveq #0,d0
    movea.l a3,a0
    bsr.l AGSP_S2B_SCAN
    cmpi.l #127,d1
    bne.w g5c_registry_leave
    ; Same normalized packed limits as G4: inclusive validation of
    ; exclusive endpoints (empty rectangles valid), inside owner W/H.
    movea.l I_SCREEN(a2),a0
    move.l 1648(a3),d0
    bpl.w g5c_registry_leave
    move.l d0,d1
    andi.l #$7fff0000,d0
    swap d0
    andi.l #$0000ffff,d1
    cmp.l d0,d1
    blo.w g5c_registry_leave
    cmp.l 36(a0),d1
    bhi.w g5c_registry_leave
    move.l 1652(a3),d0
    moveq #0,d1
    move.w d0,d1
    swap d0
    andi.l #$ffff,d0
    cmp.l d0,d1
    blo.w g5c_registry_leave
    cmp.l 40(a0),d1
    bhi.w g5c_registry_leave
    moveq #1,d6
g5c_registry_leave:
    movea.l a3,a0
    bsr.w g5c_release_only
    tst.l d0
    beq.w g5c_registry_no
    tst.l d6
    beq.w g5c_registry_no
g5c_registry_yes:
    moveq #1,d0
    bra.w g5c_registry_return
g5c_registry_no:
    moveq #0,d0
g5c_registry_return:
    movem.l (sp)+,d1-d7/a0-a1/a3-a6
    rts

; Release only the named semaphore borrowed by enter. Preserve even
; an unrelated empty registered root: historical leave may reclaim it.
; Same validation and nesting checks as S2d/S3a.2 leave, without removal.
g5c_release_only:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a3
    moveq #0,d5
    bsr.l s2b_p2h_exec_task
    tst.l d0
    beq.w g5c_release_return
    move.l d0,d3
    jsr -132(a6)
    bsr.l s2b_p2h_find
    tst.l d0
    beq.w g5c_release_permit
    movea.l d0,a4
    bsr.l s2b_p2h_validate
    tst.l d0
    beq.w g5c_release_permit
    lea 56(a4),a0
    cmpa.l a0,a3
    bne.w g5c_release_permit
    cmp.l 72(a4),d3
    bne.w g5c_release_permit
    cmp.l 40(a4),d3
    bne.w g5c_release_permit
    cmpi.w #1,14(a4)
    bne.w g5c_release_permit
    tst.w 44(a4)
    bne.w g5c_release_permit
    clr.l 72(a4)
    movea.l a4,a0
    jsr -570(a6)
    moveq #1,d5
g5c_release_permit:
    jsr -138(a6)
g5c_release_return:
    move.l d5,d0
    movem.l (sp)+,d2-d7/a0-a6
    rts

; Guard used by cloned publisher after Lst.Cree. The original owner
; and selection must still match. Creation has an expected empty
; selection (J_OP=3); mutations use original S2i snapshot guard.
g5c_commit_guard:
    cmpi.l #3,c1_J_OP(a2)
    bne.w c1_s2i_guard
    bsr.w g5c_stable
    tst.l d0
    beq.w g5c_no
    bsr.w g5c_registry
    tst.l d0
    beq.w g5c_no
    bsr.w g5c_stable
    tst.l d0
    beq.w g5c_no
    bsr.w g5c_selection_a4
    move.l (a4),d0
    or.l 4(a4),d0
    or.l 8(a4),d0
    bne.w g5c_no
    moveq #1,d0
    rts

; Bank selector. A real instruction preserves D2/D3. Clear old selection
; on every attempt, as historical mono-PF. Existing bank is read-only.
g5c_bank:
    movem.l d0-d7/a0-a2/a4-a6,-(sp)
    lea -c1_J_FRAME(sp),sp
    movea.l sp,a2
    move.l d3,I_BANK(a2)
    bsr.w g5c_selection_a4
    clr.l (a4)
    clr.l 4(a4)
    clr.l 8(a4)
    cmpi.l #5,I_BANK(a2)
    blo.w g5c_bank_out
    cmpi.l #65535,I_BANK(a2)
    bhi.w g5c_bank_out
    bsr.w g5c_context
    tst.l d0
    beq.w g5c_bank_out
    movea.l $05ea(a5),a0
    bsr.l AGSP_I_OWNER
    tst.l d0
    beq.w g5c_bank_out
    move.l a0,I_SNAPSHOT(a2)
    move.l I_BANK(a2),d0
    move.l d0,I_SNAPSHOT+4(a2)
    dc.w $fe11,$f700,797
    move.l a0,d0
    bne.w g5c_bank_have
    bsr.w g5c_registry
    tst.l d0
    beq.w g5c_bank_out
    move.l #3,c1_J_OP(a2)
    lea c1_J_COMMIT(a2),a4
    lea g5c_empty(pc),a0
    move.l a0,(a4)
    move.l #32,4(a4)
    move.l I_SNAPSHOT(a2),8(a4)
    move.l I_BANK(a2),12(a4)
    clr.l 16(a4)
    clr.l 20(a4)
    clr.l 24(a4)
    clr.l 28(a4)
    move.l a2,32(a4)
    movea.l a4,a0
    bsr.w G5C_C_AGSP_P1C_BANK_COMMIT
    tst.l d3
    beq.w g5c_bank_out
    move.l I_BANK(a2),d0
    dc.w $fe11,$f700,797
g5c_bank_have:
    move.l I_BANK(a2),d0
    bsr.l AGSP_I_LIVE
    tst.l d0
    beq.w g5c_bank_out
    bsr.w g5c_stable
    tst.l d0
    beq.w g5c_bank_out
    movea.l I_SNAPSHOT(a2),a0
    bsr.l AGSP_I_OWNER
    tst.l d0
    beq.w g5c_bank_out
    bsr.w g5c_selection_a4
    move.l (a4),d0
    or.l 4(a4),d0
    or.l 8(a4),d0
    bne.w g5c_bank_out
    move.l a5,(a4)
    move.l I_BANK(a2),4(a4)
    move.l I_SNAPSHOT(a2),8(a4)
g5c_bank_out:
    lea c1_J_FRAME(sp),sp
    movem.l (sp)+,d0-d7/a0-a2/a4-a6
    rts
g5c_empty:
    dc.l $41475350
    dc.w 1,0,0,48
    dc.l 32,32,32,1,0

; Free never calls the old drain path. Clear only matching selection,
; after exact context + canonical registry absence proof.
g5c_free:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -I_FRAME(sp),sp
    movea.l sp,a2
    move.l d3,I_BANK(a2)
    clr.l I_RESULT(a2)
    cmpi.l #5,d3
    blo.w g5c_free_out
    cmpi.l #65535,d3
    bhi.w g5c_free_out
    bsr.w g5c_context
    tst.l d0
    beq.w g5c_free_out
    bsr.w g5c_registry
    tst.l d0
    beq.w g5c_free_out
    bsr.w g5c_stable
    tst.l d0
    beq.w g5c_free_out
    bsr.w g5c_selection_a4
    cmpa.l (a4),a5
    bne.w g5c_free_ok
    move.l I_BANK(a2),d0
    cmp.l 4(a4),d0
    bne.w g5c_free_ok
    movea.l 8(a4),a0
    bsr.l AGSP_I_OWNER
    tst.l d0
    beq.w g5c_free_out
    clr.l (a4)
    clr.l 4(a4)
    clr.l 8(a4)
g5c_free_ok:
    moveq #1,d0
    move.l d0,I_RESULT(a2)
g5c_free_out:
    move.l I_RESULT(a2),d3
    lea I_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Hotspot retains original selected-image eligibility and signed bounds.
g5c_hotspot:
    movem.l d0-d2/d4-d7/a0-a2/a4-a6,-(sp)
    lea -I_FRAME(sp),sp
    movea.l sp,a2
    move.l d3,H_Y(a2)
    move.l (a3)+,H_X(a2)
    move.l (a3)+,I_IMAGE(a2)
    move.l a3,I_ARGS(a2)
    clr.l I_RESULT(a2)
    move.l H_X(a2),d0
    move.w d0,d1
    ext.l d1
    cmp.l d0,d1
    bne.w g5c_hot_out
    move.l H_Y(a2),d0
    move.w d0,d1
    ext.l d1
    cmp.l d0,d1
    bne.w g5c_hot_out
    cmpi.l #1,I_IMAGE(a2)
    blo.w g5c_hot_out
    cmpi.l #4096,I_IMAGE(a2)
    bhi.w g5c_hot_out
    bsr.w g5c_context
    tst.l d0
    beq.w g5c_hot_out
    bsr.w g5c_registry
    tst.l d0
    beq.w g5c_hot_out
    bsr.l s2d_pub_bank
    tst.l d0
    beq.w g5c_hot_out
    bsr.w g5c_stable
    tst.l d0
    beq.w g5c_hot_out
    bsr.w g5c_registry
    tst.l d0
    beq.w g5c_hot_out
    bsr.w g5c_stable
    tst.l d0
    beq.w g5c_hot_out
    bsr.l s2d_pub_expect
    tst.l d0
    beq.w g5c_hot_out
    movea.l H_ENTRY(a2),a4
    movea.l I_SNAPSHOT+8(a2),a0
    move.l H_X(a2),d0
    swap d0
    move.w H_Y+2(a2),d0
    cmp.l 28(a4),d0
    beq.w g5c_hot_ok
    cmpi.l #-1,24(a0)
    beq.w g5c_hot_out
    move.l d0,28(a4)
    addq.l #1,24(a0)
g5c_hot_ok:
    moveq #1,d0
    move.l d0,I_RESULT(a2)
g5c_hot_out:
    move.l I_RESULT(a2),d3
    movea.l I_ARGS(a2),a3
    lea I_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
