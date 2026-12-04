; AGA_NATIVE_MIN_CPU: MC68020
; I2b private ATTACH16 witnesses. No AMOS/AP20 linkage or publication.
; Reuse exact I1e.2/I1e.4 source, without editing either legacy routine.
; I1e.2 blob 27661f29a20336b0ec7682c9a88167203ee5d636;
; I1e.4 blob 67bbc5e6395e02abf6e0cddef77ce3a38112f43e;
; P3a.1 2047c4e4f28c3c955392aee4f4d7661f62f25d5d;
; P4c 4c3eb24505b7f064257cd4d83bec28673b150483.
; Entry +0 fusion: same 56o receipt and actions/proof as I1e.2.
; Entry +4 context: same 64o witness and args as I1e.4.
; Entry +8 raster: same register ABI as I1e.4, but exact odd ATTACH.
; Caller selects this mode for the whole lifecycle, owns/pins disjoint
; receipt, neutral sprite, UCL and two immutable 4096o CHIP allocations;
; no writer may change the pair during a call (including Make/WaitTOF).
; No extra state layout or mode inference from a live OS descriptor.
; TypeOfMem endpoints corroborate, not proof of extent or ownership.
; Check private headers and terminators before fusion/recheck/context;
; recheck after successful fusion. No scan of the entire live zero guard.
; Invalid detached pair -> 0; invalid owned live pair -> sticky state3,
; -211; preserve all allocations. Context request shape is checked first.
; No additional direct register writes, Disable, Free or allocation.
; Raster check is pure and does not prove actual timing/focus/DB safety.

    bra.w i2b_fusion
    bra.w i2b_context
    bra.w i2b_raster

i2b_fusion:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d1
    bne.w i2b_fusion_delegate
    move.l d0,d7
    cmpi.l #3,d7
    bcs.w i2b_fusion_delegate
    cmpi.l #4,d7
    bhi.w i2b_fusion_delegate
    movea.l a0,a5
    bsr.w i2b_receipt
    tst.l d0
    beq.w i2b_no
    cmpi.l #3,d7
    bne.s i2b_fusion_live
    cmpi.l #2,(a5)
    bne.w i2b_no
    bra.s i2b_fusion_pair
i2b_fusion_live:
    cmpi.l #4,(a5)
    bne.w i2b_no
i2b_fusion_pair:
    bsr.w i2b_pair
    tst.l d0
    bne.s i2b_fusion_call
    cmpi.l #2,(a5)
    beq.w i2b_no
    bra.w i2b_lost
i2b_fusion_call:
    move.l d7,d0
    movem.l (sp),d1-d7/a0-a6
    bsr.w AGSP_S3A3_PAIR_FUSION
    cmpi.l #1,d0
    bne.w i2b_out
    ; OS calls may have yielded. Recheck after the actual fused-list
    ; witness before returning accepted; loss cannot be rolled back.
    movea.l a0,a5
    bsr.w i2b_pair
    tst.l d0
    beq.w i2b_lost
    bra.w i2b_out
i2b_fusion_delegate:
    movem.l (sp)+,d1-d7/a0-a6
    bra.w AGSP_S3A3_PAIR_FUSION

i2b_context:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d1
    bne.w i2b_context_delegate
    cmpi.l #2,d0
    bhi.w i2b_context_delegate
    move.l d0,d7
    movea.l a0,a5
    movea.l a1,a4
    movea.l a2,a3
    bsr.w i2b_receipt
    tst.l d0
    beq.w i2b_no
    cmpi.l #4,(a5)
    bne.w i2b_context_action
    ; Preserve I1e.4 clean-refusal semantics for malformed witness requests.
    move.l a4,d0
    moveq #64,d1
    bsr.w s3f_type
    tst.l d0
    beq.w i2b_no
    move.l a4,d0
    move.l a5,d1
    cmp.l d1,d0
    bcs.s i2b_context_before
    sub.l d1,d0
    cmpi.l #56,d0
    bcs.w i2b_no
    bra.s i2b_context_shape
i2b_context_before:
    sub.l d0,d1
    cmpi.l #64,d1
    bcs.w i2b_no
i2b_context_shape:
    tst.l d7
    bne.s i2b_context_existing
    movea.l a4,a0
    moveq #15,d0
i2b_context_zero:
    tst.l (a0)+
    bne.w i2b_no
    dbra d0,i2b_context_zero
    bra.s i2b_context_pair
i2b_context_existing:
    cmpi.l #1,(a4)
    bne.w i2b_no
    cmpa.l 4(a4),a5
    bne.w i2b_no
    cmpa.l 8(a4),a3
    bne.w i2b_no
i2b_context_pair:
    bsr.w i2b_pair
    tst.l d0
    beq.w i2b_lost
i2b_context_action:
    move.l d7,d0
i2b_context_delegate:
    movem.l (sp)+,d1-d7/a0-a6
    bra.w AGSP_S3A3_CONTEXT_WITNESS

i2b_lost:
    move.l #3,(a5)
    move.l #-211,d0
    bra.s i2b_out
i2b_no:
    moveq #0,d0
i2b_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

i2b_receipt:
    move.l a5,d0
    moveq #56,d1
    bra.w s3f_type

; A5 validated receipt. Result 1 or 0, all other registers preserved.
; Only private pinned data, never the graphics.library slot0 descriptor.
i2b_pair:
    movem.l d1-d7/a0-a6,-(sp)
    move.l 36(a5),d6
    move.l 40(a5),d7
    move.l d6,d0
    ifd S3A3_PAIR_WIDE
    addi.l #S3W_ALLOC,d0
    else
    addi.l #4096,d0
    endc
    ifd S3A3_PAIR_WIDE
    bcs.w i2b_pair_no
    else
    bcs.s i2b_pair_no
    endc
    move.l d7,d0
    ifd S3A3_PAIR_WIDE
    addi.l #S3W_ALLOC,d0
    else
    addi.l #4096,d0
    endc
    ifd S3A3_PAIR_WIDE
    bcs.w i2b_pair_no
    else
    bcs.s i2b_pair_no
    endc
    move.l d6,d0
    ifd S3A3_PAIR_WIDE
    move.l #S3W_ALLOC,d1
    else
    move.l #4096,d1
    endc
    bsr.w s3f_type
    btst #1,d0
    ifd S3A3_PAIR_WIDE
    beq.w i2b_pair_no
    else
    beq.s i2b_pair_no
    endc
    move.l d7,d0
    ifd S3A3_PAIR_WIDE
    move.l #S3W_ALLOC,d1
    else
    move.l #4096,d1
    endc
    bsr.w s3f_type
    btst #1,d0
    ifd S3A3_PAIR_WIDE
    beq.w i2b_pair_no
    else
    beq.s i2b_pair_no
    endc
    move.l d6,d2
    move.l d7,d3
    cmp.l d3,d2
    bcs.s i2b_pair_order
    exg d2,d3
i2b_pair_order:
    ifd S3A3_PAIR_WIDE
    addi.l #S3W_ALLOC,d2
    else
    addi.l #4096,d2
    endc
    cmp.l d3,d2
    ifd S3A3_PAIR_WIDE
    bhi.w i2b_pair_no
    else
    bhi.s i2b_pair_no
    endc
    movea.l d6,a0
    movea.l d7,a1
    ifd S3A3_PAIR_WIDE
    ; Verify actual DMA CTL, padding and complete terminator.
    move.l d6,d0
    or.l d7,d0
    andi.l #S3W_ALIGN_MASK,d0
    bne.w i2b_pair_no
    move.w 2(a0),d0
    cmp.w S3W_CTL(a0),d0
    bne.w i2b_pair_no
    move.w 2(a1),d0
    cmp.w S3W_CTL(a1),d0
    bne.w i2b_pair_no
    tst.w S3W_CTL+2(a0)
    bne.w i2b_pair_no
    tst.w S3W_CTL+2(a1)
    bne.w i2b_pair_no
    ifd S3A3_PAIR_WIDE64
    tst.l 4(a0)
    bne.w i2b_pair_no
    tst.l 4(a1)
    bne.w i2b_pair_no
    tst.l 12(a0)
    bne.w i2b_pair_no
    tst.l 12(a1)
    bne.w i2b_pair_no
    endc
    lea S3W_TAIL(a0),a2
    lea S3W_TAIL(a1),a3
    moveq #(S3W_HEAD/4)-1,d0
i2b_wide_tail:
    tst.l (a2)+
    bne.w i2b_pair_no
    tst.l (a3)+
    bne.w i2b_pair_no
    dbra d0,i2b_wide_tail
    else
    tst.l 68(a0)
    bne.s i2b_pair_no
    tst.l 68(a1)
    bne.s i2b_pair_no
    endc
    move.l 44(a5),d0
    move.l (a0),d1
    move.l (a1),d2
    moveq #0,d3
    moveq #-1,d4
    bsr.w i2b_raster
    bra.s i2b_pair_out
i2b_pair_no:
    moveq #0,d0
i2b_pair_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Exact even/odd relation, then reuse the existing pure sample/geometry
; guard with only the odd ATTACH bit removed in a temporary register.
i2b_raster:
    ifd S3A3_WIDE_SIMPLE
    bra.w AGSP_S3A3_RASTER_WITNESS
    else
    movem.l d1-d2/d5,-(sp)
    btst #7,d1
    bne.s i2b_raster_bad
    move.l d1,d5
    ori.l #$80,d5
    cmp.l d2,d5
    bne.s i2b_raster_bad
    andi.l #$ffffff7f,d2
    bsr.w AGSP_S3A3_RASTER_WITNESS
    bra.s i2b_raster_out
i2b_raster_bad:
    moveq #0,d0
    cmpi.l #-1,d4
    beq.s i2b_raster_out
    move.l #-211,d0
i2b_raster_out:
    movem.l (sp)+,d1-d2/d5
    rts
    endc

    include "M19_S3A3_EXCLUSIVE_WITNESS_MC68020.s"
