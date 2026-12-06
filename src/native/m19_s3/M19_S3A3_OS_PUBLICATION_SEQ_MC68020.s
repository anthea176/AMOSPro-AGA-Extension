; AGA_NATIVE_MIN_CPU: MC68020
; M19 P19: source-linked OS handoff from the REAL packed FRAME (v15).
; Call only after AGSP_S3A3_OS_FRAME has proved the private task borrow,
; locked, completed both detached writes and set S3X_READY=3.
; The frame releases the task Forbid before this call. No IRQ context.
;
; A4 borrowed root, A3 live AMOS cursor cache, A5 owning AMOS,
; D7 exact width, D5 exact OS upper owned mask. Other registers preserved.
; Return D0=2 ONLY for OS request plus CPU-visible LOF pointer witness.
; D0=2 is NOT public RC1, hardware DMA adoption, or retire permission.
; Return D0=0 if preconditions absent; -211 if any post-pack ambiguity.
; Actions 3/4/5 use the same validated OWNER entry, no direct LOF writes,
; no VBeamPos deadline, no back-buffer overwrite or FreeMem.
; After any action3 attempt, both CHIP pairs and both UCL generations
; remain pinned; journal remains sticky. This is a one-way first handoff
; only, NOT a repeated frame update or a complete public transaction.
;
AGSP_S3A3_OS_PUBLICATION_SEQ:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a4,a0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    cmpi.l #3,S3X_READY(a4)
    bne.w s3x_osp_no
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_osp_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_osp_pending
    moveq #3,d0
    bsr.w s3x_osp_call
    cmpi.l #1,d0
    bne.w s3x_osp_pending
    ; A valid detached B UCL exists, but it is not selected yet.
    cmpi.l #3,S3X_READY(a4)
    bne.w s3x_osp_pending
    moveq #4,d0
    bsr.w s3x_osp_call
    cmpi.l #1,d0
    bne.w s3x_osp_pending
    ; P2/Intuition ACK makes all old and new streams nonreclaimable.
    ; LOF CPU readback is a DISTINCT action, not an ACK alias.
    moveq #5,d0
    bsr.w s3x_osp_call
    cmpi.l #1,d0
    bne.w s3x_osp_pending
    cmpi.l #3,S3X_READY(a4)
    bne.w s3x_osp_pending
    cmpi.l #1,S3X_SWAP(a4)
    bne.w s3x_osp_pending
    ; Preserve READY3, actual SWAP/front/generation and records.
    ; A public logical commit MUST supply a real adoption/fence proof.
    moveq #2,d0
    bra.s s3x_osp_out
s3x_osp_call:
    ; Refresh ABI for each action; OWNER preserves all but D0.
    movea.l a4,a0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l AGSP_S3A3_OWNER
    rts
s3x_osp_pending:
    ; No recovery by undoing OS attachment or reusing bank A.
    bset #7,S3X_ALLOC_JOURNAL(a4)
    move.l #-211,d0
    bra.s s3x_osp_out
s3x_osp_no:
    moveq #0,d0
s3x_osp_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
