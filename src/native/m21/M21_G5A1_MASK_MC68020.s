; AGA_NATIVE_MIN_CPU: MC68020
; Metadata only: no detached bitmap access, no page grants or DMA.
; D3 = image ID, A3 unchanged (one instruction argument).
; Reuse the source-verified transactional AGBO mask removal and Bnk.Change.
m21_g5a1_no_mask:
    movem.l d0-d3/a0-a1,-(sp)
    bsr.l m21_public_ctx
    cmpa.w #0,a0
    beq.s g5a1_mask_out
    cmpi.l #3,(a0)
    bne.s g5a1_mask_out
    move.l M21_BOB_BASE(a0),d0
    beq.s g5a1_mask_out
    movea.l d0,a0
    jsr DPF_BOB_MASK_NO_ENTRY(a0)
g5a1_mask_out:
    movem.l (sp)+,d0-d3/a0-a1
    rts
