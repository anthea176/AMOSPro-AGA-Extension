; AGA_NATIVE_MIN_CPU: MC68020
; The live group gate publishes its actual relocated native base (no absolute
; pointers). All cache ownership, notifications, staging and painting reuse M19.
; Inputs to check: AMOS A5/A3. Outputs A4 owner, A2 detached descriptor,
; D0 logical depth. Zero D0 on refusal. No AMOS args consumed.
m21_bob_check:
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.w m21_bob_invalid
    movea.l a0,a4
    cmpi.l #3,(a4)
    bne.w m21_bob_invalid
    cmpi.l #1,M21A36D_DBSTATE(a4)
    bne.w m21_bob_invalid
    cmpi.l #1,96(a4)
    bne.w m21_bob_invalid
    move.l 100(a4),d0
    beq.w m21_bob_invalid
    lea 108(a4),a2
    lea 144(a4),a1
    cmp.l 28(a2),d0
    bne.w m21_bob_invalid
    cmp.l 28(a1),d0
    bne.w m21_bob_invalid
    move.l M21A36D_SELECT(a4),d0
    cmpi.l #1,d0
    beq.s m21_bob_selected
    cmpi.l #2,d0
    bne.w m21_bob_invalid
    exg a2,a1
    tst.l 192(a4)
    bne.w m21_bob_invalid
m21_bob_selected:
    cmpi.l #1,32(a2)
    bne.w m21_bob_invalid
    move.l a3,-(sp)
    movea.l a1,a3
    bsr.w m21db_disjoint
    movea.l (sp)+,a3
    tst.l d0
    beq.w m21_bob_invalid
    move.l M21A36D_SELECT(a4),d0
    cmpi.l #1,d0
    beq.s m21_bob_log1
    move.l M21_LOG2(a4),d0
    bra.s m21_bob_log
m21_bob_log1:
    move.l M21_LOG1(a4),d0
m21_bob_log:
    cmpi.l #1,d0
    blo.s m21_bob_invalid
    cmp.l 12(a2),d0
    bhi.s m21_bob_invalid
    tst.l M21_BOB_BASE(a4)
    beq.s m21_bob_invalid
    rts
m21_bob_invalid:
    moveq #0,d0
    rts

; Metadata-only bank operations have no target surface.
m21_bob_bank:
    movem.l d0-d3/a0-a1,-(sp)
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.s m21_bob_bank_out
    movea.l M21_BOB_BASE(a0),a0
    jsr DPF_BOB_BANK_BANK_SELECT(a0)
m21_bob_bank_out:
    movem.l (sp)+,d0-d3/a0-a1
    rts
m21_bob_mask:
    movem.l d0-d3/a0-a1,-(sp)
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.s m21_bob_mask_bad
    movea.l M21_BOB_BASE(a0),a0
    jsr DPF_BOB_MASK_MAKE_ENTRY(a0)
    bra.s m21_bob_mask_out
m21_bob_mask_bad:
    addq.l #4,a3
m21_bob_mask_out:
    movem.l (sp)+,d0-d3/a0-a1
    rts

m21_bob_get:
    movem.l d0-d7/a0-a2/a4-a6,-(sp)
    bsr.w m21_bob_check
    tst.l d0
    beq.s m21_bob_get_bad
    movea.l M21_BOB_BASE(a4),a1
    lea DPF_BOB_BANK_ACTIVE_STATE(a1),a1
    movea.l a2,a0
    movea.l M21_GFX(a4),a6
    bsr.w m21_bob_capture_body+DPF_BOB_CAPTURE_ENTRY
    bra.s m21_bob_get_out
m21_bob_get_bad:
    lea 16(a3),a3
    moveq #0,d3
m21_bob_get_out:
    movem.l (sp)+,d0-d7/a0-a2/a4-a6
    rts

; Stack locals: image desc 0..35; stage desc 36..63; ctx, target, logical,
; x,y,id,bank, saved args pointer. Native M19 helpers preserve A4 and A5.
m21_bob_blit:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -96(sp),sp
    move.l d3,80(sp)
    move.l (a3)+,76(sp)
    move.l (a3)+,84(sp)
    move.l a3,92(sp)
    bsr.w m21_bob_check
    tst.l d0
    beq.w m21_bob_blit_bad
    move.l a4,64(sp)
    move.l a2,68(sp)
    move.l d0,72(sp)
    movea.l M21_BOB_BASE(a4),a0
    move.l DPF_BOB_BANK_ACTIVE_STATE(a0),d3
    move.l d3,88(sp)
    cmpi.l #5,d3
    blo.w m21_bob_blit_bad
    cmpi.l #65535,d3
    bhi.w m21_bob_blit_bad
    cmpi.l #1,84(sp)
    blo.w m21_bob_blit_bad
    cmpi.l #4096,84(sp)
    bhi.w m21_bob_blit_bad
    ; Cache-hit path: the existing image resolver checks live epoch,
    ; physical bank size, ownership and spans. No duplicate stage lookup.
    tst.l M21_BOB_USED(a4)
    beq.s m21_bob_blit_arm
    bsr.w m21_bob_resolve_image
    tst.l d3
    bne.s m21_bob_blit_ready
    bra.s m21_bob_blit_stage
m21_bob_blit_arm:
    jsr DPF_BOB_ARM_ENTRY(a0)
    tst.l d3
    beq.w m21_bob_blit_bad
    move.l #1,M21_BOB_USED(a4)
m21_bob_blit_stage:
    movea.l 64(sp),a4
    movea.l M21_BOB_BASE(a4),a0
    movea.l M21_GFX(a4),a4
    lea 36(sp),a1
    move.l 88(sp),d3
    jsr DPF_BOB_P2B_RESOLVE_ENTRY(a0)
    tst.l d3
    beq.w m21_bob_blit_bad
    bsr.w m21_bob_resolve_image
    tst.l d3
    beq.w m21_bob_blit_bad
m21_bob_blit_ready:
    move.l 20(sp),d6
    cmp.l 72(sp),d6
    bhi.w m21_bob_blit_bad
    ; Existing MC68020 painter handles equal-depth Blitter and mixed-depth
    ; CPU fallback, clipping and WaitBlit. Use real physical bitmap.
    ifd HWARF_DPF2E
    ifd HWARF_DPF2F
    move.l 76(sp),d0             ; X
    move.l 80(sp),d1             ; Y
    move.l 8(sp),d2              ; width in pixels (16 = stride)
    move.l 12(sp),d3             ; height
    bsr.w m21f_mark_size
    else
    move.l 80(sp),d0
    move.l 12(sp),d1
    bsr.w m21e_mark_height
    endc
    endc
    movea.l 68(sp),a2
    lea 4(a2),a3
    movea.l (a2),a2
    movea.l M21_GFX(a4),a6
    movea.l M21_BOB_BASE(a4),a4
    movea.l (sp),a0
    movea.l 4(sp),a1
    move.l 76(sp),d0
    move.l 80(sp),d1
    move.l 16(sp),d3
    move.l 8(sp),d4
    move.l 12(sp),d5
    move.l 24(sp),d7
    jsr DPF_BOB_PRIVATE_BOB_BLIT_ENTRY(a4)
    tst.l d3
    beq.s m21_bob_blit_out
    movea.l 64(sp),a4
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.s m21_bob_blit_out
    move.l #1,M21A36D_PF2DIRTY(a4)
    bra.s m21_bob_blit_out
m21_bob_blit_bad:
    moveq #0,d3
m21_bob_blit_out:
    movea.l 92(sp),a3
    lea 96(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
m21_bob_resolve_image:
    movea.l 68(sp),a4
    movea.l M21_BOB_BASE(a4),a0
    lea 4(sp),a1
    move.l 92(sp),d3
    move.l 88(sp),d0
    jsr DPF_BOB_EXPLICIT_IMAGE_RESOLVE_ENTRY(a0)
    rts
m21_bob_capture_body:
    incbin "hwarf_dpf_bob_capture.bin"
