; AGA_NATIVE_MIN_CPU: MC68020
; S2k-P2c public Sprite/Bob. GETP D3 mode, A3 -> Bob then Sprite.
; Same frame and cleanup as P2a. One exclusive Sprite receipt borrow.
; Bob source is resolved synchronously after Sprite validation, then the
; common read-only kernel runs without another OS or AMOS callback.
; Return D3=1/0/-1, D2=0. Equal logical IDs are allowed across types.

s2k_public_mixed:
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
    ; Complete the Sprite context checks BEFORE the synchronous Bob query.
    bsr.w s2d_pub_context_now
    tst.l d0
    beq.w s2k_pub_done
    movea.l I_CELL(a2),a0
    move.l (a0),d0
    cmp.l I_ROOT(a2),d0
    bne.w s2k_pub_done
    move.l S2K_BID(a2),d0
    lea S2K_DESC_B(a2),a1
    bsr.w s2k_mixed_bob_call
    tst.l d0
    beq.w s2k_pub_done
    ; No callback between the Bob's final revalidation and the kernel.
    ; Root remains borrowed; reject any observed owner/State drift.
    move.l 456(a5),d0
    cmp.l I_STATE(a2),d0
    bne.w s2k_pub_done
    movea.l I_CELL(a2),a0
    move.l (a0),d0
    cmp.l I_ROOT(a2),d0
    bne.w s2k_pub_done
    lea S2K_DESC_A(a2),a0
    lea S2K_DESC_B(a2),a1
    move.l S2K_QUERY_MODE(a2),d0
    bsr.w AGSP_S2K_COLLISION
    move.l d0,I_RESULT(a2)
    bra.w s2k_pub_done

s2k_mixed_bob_call:
    ; Final six-byte AP20 relocation slot. The builder replaces this
    ; unique non-executable placeholder with Rbsr/group/unsigned offset.
    ; AMOS and Compiler resolve the four-byte BSR, not an expanded JSR.
    dc.w $A55A,$53A2,$CAFE
    rts
