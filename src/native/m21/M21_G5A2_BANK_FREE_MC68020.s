; AGA_NATIVE_MIN_CPU: MC68020
; D3 bank, no stack args. Metadata-only; no page/DB/PF write grant.
; Reuse exact M19 registry release and same-owner orientation purge.
m21_g5a2_bank_free:
    movem.l d0-d3/a0-a2/a4,-(sp)
    cmpi.l #5,d3
    blo.s g5a2_free_out
    cmpi.l #65535,d3
    bhi.s g5a2_free_out
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.s g5a2_free_out
    cmpi.l #3,(a0)
    bne.s g5a2_free_out
    movea.l M21_GFX(a0),a4
    cmpa.w #0,a4
    beq.s g5a2_free_out
    movea.l M21_BOB_BASE(a0),a1
    cmpa.w #0,a1
    beq.s g5a2_free_out
    move.l DPF_BOB_P2B_OWNER(a1),d0
    beq.s g5a2_owner_ok
    cmp.l a5,d0
    bne.s g5a2_free_out
g5a2_owner_ok:
    lea DPF_BOB_BANK_ACTIVE_STATE(a1),a2
    cmp.l (a2),d3
    bne.s g5a2_release
    move.l 8(a2),d0
    beq.s g5a2_free_out
    cmp.l $5ea(a5),d0
    bne.s g5a2_free_out
g5a2_release:
    move.l d3,-(sp)
    jsr DPF_BOB_P2B_BANK_FREE(a1)
    move.l (sp)+,d0
    tst.l d3
    beq.s g5a2_free_out
    cmp.l (a2),d0
    bne.s g5a2_free_out
    clr.l (a2)
    clr.l 4(a2)
    clr.l 8(a2)
g5a2_free_out:
    movem.l (sp)+,d0-d3/a0-a2/a4
    rts
