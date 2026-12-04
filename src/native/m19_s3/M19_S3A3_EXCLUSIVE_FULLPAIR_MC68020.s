; AGA_NATIVE_MIN_CPU: MC68020
; I2g private full-height pair: I2e.3/I2f + existing receipt/context/retire.
; Previous fusion blob fdb1bc756d97d6cc5fc9a61a5bcaa7732f4321fc:
; default build remains byte-identical. I2G_NATURAL opts into P9d
; phase3 (top44, WAIT14, four pointer MOVEs, no reset).
; Standard PAL, top 30..48, I2f envelope 0..256, SSCAN2 disabled.
; This is an experimental eligibility gate, NOT a public screen restriction.
; Width default16, FULL32 or FULL64 assembly define. ATTACH=1 selects pair;
; otherwise two independent simple sprites. No change of mode in a lifetime.
; +0 fuse/get/calibrate/recheck (receipt56/action/proof as I1e.2)
; +4 context (I1e.4 witness64/state40/cursor8)
; +8 prepare detached UCL (A0 receipt56, D0=D1=1, state2)
; +12 retire (I1e.3 same receipt and exact allocation shape)
; +16 validate complete pair headers/terminators (A0 receipt, D0=1)
; +20 I2f geometry, +24 I2e.3 detached packing, unchanged ABIs.
; Caller pins all exact extents, pre-packs both complete CHIP streams,
; including zero guards, owns zeroed UCL and serializes all mutations.
; No changes to live stream or fused list. No automatic focus recovery.
; 0 clean refusal, 1 accepted, -211 uncertain/retain; failed CINIT after
; allocation retains state2 and detached resources for explicit retirement.
; Does NOT establish hardware DMA timing or gapless large-frame publication.
S3A3_PAIR_FULL equ 1
    ifd I2G_NATURAL
I2F_NATURAL equ 1
    endc
    ifd FULL64
S3A3_PAIR_WIDE equ 1
S3A3_PAIR_WIDE64 equ 1
S3W_WORDS equ 4
S3W_ALLOC equ 8192
    else
    ifd FULL32
S3A3_PAIR_WIDE equ 1
S3W_WORDS equ 2
S3W_ALLOC equ 4096
    else
S3W_WORDS equ 1
S3W_ALLOC equ 4096
    endc
    endc
S3W_CTL equ S3W_WORDS*2
S3W_ALIGN_MASK equ S3W_CTL-1
S3W_HEAD equ S3W_WORDS*4
; These sizes describe ONLY the unchanged OS-neutral 16-row descriptor.
S3W_BYTES equ 18*S3W_HEAD

    bra.w i2g_fusion
    bra.w i2g_context
    bra.w i2g_prepare
    bra.w AGSP_S3A3_PAIR_RETIRE
    bra.w i2g_validate
    bra.w i2f_plan
    bra.w i2k_pack
    ifd I2H_SWAP
    bra.w i2h_swap
    endc

i2g_fusion:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d1
    bne.w i2g_fusion_delegate
    cmpi.l #3,d0
    bcs.w i2g_fusion_delegate
    cmpi.l #4,d0
    bhi.w i2g_fusion_delegate
    move.l d0,d7
    movea.l a0,a5
    bsr.w i2g_receipt
    tst.l d0
    beq.w i2g_no
    cmpi.l #3,d7
    bne.s i2g_recheck
    cmpi.l #2,(a5)
    bne.w i2g_no
    bra.s i2g_before
i2g_recheck:
    cmpi.l #4,(a5)
    bne.w i2g_no
i2g_before:
    bsr.w i2g_pair
    tst.l d0
    bne.s i2g_fuse_call
    cmpi.l #4,(a5)
    beq.w i2g_lost
    bra.w i2g_no
i2g_fuse_call:
    move.l d7,d0
    movem.l (sp),d1-d7/a0-a6
    bsr.w AGSP_S3A3_PAIR_FUSION
    cmpi.l #1,d0
    bne.w i2g_out
    movea.l a0,a5
    bsr.w i2g_pair
    tst.l d0
    beq.w i2g_lost
    bra.w i2g_out
i2g_fusion_delegate:
    movem.l (sp)+,d1-d7/a0-a6
    bra.w AGSP_S3A3_PAIR_FUSION

i2g_context:
    movem.l d1-d7/a0-a6,-(sp)
    bsr.w AGSP_S3A3_CONTEXT_WITNESS
    cmpi.l #1,d0
    bne.w i2g_out
    movea.l a0,a5
    bsr.w i2g_pair
    tst.l d0
    beq.w i2g_lost
    bra.w i2g_out

i2g_validate:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d0
    bne.w i2g_no
    movea.l a0,a5
    bsr.w i2g_receipt
    tst.l d0
    beq.w i2g_no
    bsr.w i2g_pair
    bra.w i2g_out
i2g_lost:
    move.l #3,(a5)
    move.l #-211,d0
    bra.s i2g_out
i2g_no:
    moveq #0,d0
i2g_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

i2g_receipt:
    move.l a5,d0
    moveq #56,d1
    bra.w s3f_type

; A5 validated receipt. Read-only pair validation, disjoint exact spans.
; Guard beyond the verified terminator stays caller-pinned and zero.
i2g_pair:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #32,sp
    ifd I2G_NATURAL
    cmpi.l #44,44(a5)
    bne.w i2g_pair_no
    else
    cmpi.l #30,44(a5)
    bcs.w i2g_pair_no
    cmpi.l #48,44(a5)
    bhi.w i2g_pair_no
    endc
    movea.l sp,a3
    move.l a5,d0
    moveq #56,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2g_pair_no
    move.l 32(a5),d0
    moveq #12,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2g_pair_no
    move.l 36(a5),d0
    or.l 40(a5),d0
    andi.l #S3W_ALIGN_MASK,d0
    bne.w i2g_pair_no
    move.l 36(a5),d0
    move.l #S3W_ALLOC,d1
    bsr.w i2g_span
    btst #1,d0
    beq.w i2g_pair_no
    tst.l d1
    beq.w i2g_pair_no
    move.l 40(a5),d0
    move.l #S3W_ALLOC,d1
    bsr.w i2g_span
    btst #1,d0
    beq.w i2g_pair_no
    tst.l d1
    beq.w i2g_pair_no
    movea.l sp,a1
    moveq #3,d7
i2g_outer:
    move.l (a1),d2
    move.l 4(a1),d3
    lea 8(a1),a2
    move.w d7,d6
i2g_inner:
    cmp.l 4(a2),d2
    bcc.s i2g_next
    cmp.l (a2),d3
    bhi.w i2g_pair_no
i2g_next:
    addq.l #8,a2
    subq.w #1,d6
    bne.s i2g_inner
    addq.l #8,a1
    subq.w #1,d7
    bne.s i2g_outer
    movea.l 36(a5),a0
    movea.l 40(a5),a1
    move.l (a0),d7
    btst #7,d7
    bne.w i2g_pair_no
    ifd ATTACH
    move.l d7,d0
    beq.s i2g_compare
    ori.l #$80,d0
i2g_compare:
    cmp.l (a1),d0
    bne.w i2g_pair_no
    else
    btst #7,3(a1)
    bne.w i2g_pair_no
    endc
    bsr.w i2g_one
    tst.l d0
    beq.w i2g_pair_no
    movea.l 40(a5),a0
    bsr.w i2g_one
    bra.s i2g_pair_out
i2g_pair_no:
    moveq #0,d0
i2g_pair_out:
    adda.w #32,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 address, D1 size, A3 next half-open span. D0 flags, D1=end or 0.
i2g_span:
    move.l d0,d2
    bsr.w s3f_type
    tst.l d0
    beq.s i2g_span_no
    add.l d2,d1
    bcs.s i2g_span_no
    move.l d2,(a3)+
    move.l d1,(a3)+
    rts
i2g_span_no:
    moveq #0,d1
    rts

; A0 stream, A5 receipt. Exact lowres 9-bit geometry and wide CTL copy.
i2g_one:
    move.l (a0),d0
    move.l d0,d1
    andi.w #$78,d1
    bne.w i2g_one_no
    ifd S3A3_PAIR_WIDE
    cmp.w S3W_CTL(a0),d0
    bne.w i2g_one_no
    tst.w S3W_CTL+2(a0)
    bne.w i2g_one_no
    ifd S3A3_PAIR_WIDE64
    tst.l 4(a0)
    bne.w i2g_one_no
    tst.l 12(a0)
    bne.w i2g_one_no
    endc
    endc
    tst.l d0
    beq.s i2g_hidden
    move.l d0,d2
    swap d2
    lsr.w #8,d2
    andi.l #$ff,d2
    btst #2,d0
    beq.s i2g_start
    ori.l #$100,d2
i2g_start:
    cmp.l 44(a5),d2
    bcs.s i2g_one_no
    move.l d0,d3
    lsr.w #8,d3
    andi.l #$ff,d3
    btst #1,d0
    beq.s i2g_stop
    ori.l #$100,d3
i2g_stop:
    move.l 44(a5),d4
    addi.l #256,d4
    cmp.l d4,d3
    bhi.s i2g_one_no
    cmp.l d2,d3
    bls.s i2g_one_no
    sub.l d2,d3
    mulu.w #S3W_HEAD,d3
    adda.l d3,a0
i2g_hidden:
    adda.w #S3W_HEAD,a0
    moveq #(S3W_HEAD/4)-1,d1
i2g_tail:
    tst.l (a0)+
    bne.s i2g_one_no
    dbra d1,i2g_tail
    moveq #1,d0
    rts
i2g_one_no:
    moveq #0,d0
    rts

; A5/A6 existing locked fusion context. Supplement map/FMODE and
; identity checks with the exact I2f scanner on the same selected LOF.
i2g_ordered:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #24,sp
    move.l 50(a6),(sp)
    movea.l 34(a6),a0
    movea.l 4(a0),a0
    moveq #0,d0
    move.w 8(a0),d0
    move.l d0,4(sp)
    ifd I2G_NATURAL
    move.l #$0e41fffe,8(sp)
    else
    move.l 44(a5),d0
    subq.l #4,d0
    lsl.l #8,d0
    ori.w #$41,d0
    swap d0
    move.w #$fffe,d0
    move.l d0,8(sp)
    endc
    move.l 36(a5),12(sp)
    move.l 40(a5),16(sp)
    ifd I2G_NATURAL
    clr.l 20(sp)
    else
    move.l 44(a5),d0
    subq.l #3,d0
    lsl.l #8,d0
    move.l d0,20(sp)
    endc
    movea.l sp,a0
    moveq #1,d0
    bsr.w i2f_scan
    adda.w #24,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Build only a detached UCL after actual calibrated pair preparation.
i2g_prepare:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #32,sp
    cmpi.l #1,d0
    bne.w i2g_p_no
    cmpi.l #1,d1
    bne.w i2g_p_no
    movea.l a0,a5
    bsr.w i2g_receipt
    tst.l d0
    beq.w i2g_p_no
    cmpi.l #2,(a5)
    bne.w i2g_p_no
    bsr.w i2g_pair
    tst.l d0
    beq.w i2g_p_no
    movea.l 32(a5),a4
    move.l (a4),d0
    or.l 4(a4),d0
    or.l 8(a4),d0
    bne.w i2g_p_no
    movea.l 4(a5),a6
    bsr.w s3f_lock
    moveq #2,d2
    bsr.w s3f_context
    bsr.w s3f_unlock
    tst.l d0
    beq.w i2g_p_no
    movea.l a4,a0
    moveq #12,d0
    jsr -594(a6)
    tst.l d0
    bne.s i2g_p_init
    move.l (a4),d0
    or.l 4(a4),d0
    or.l 8(a4),d0
    bne.w i2g_p_pending
    bra.w i2g_p_no
i2g_p_init:
    movea.l d0,a3
    cmp.l 4(a4),d0
    bne.w i2g_p_pending
    cmp.l 8(a4),d0
    bne.w i2g_p_pending
    moveq #32,d1
    bsr.w s3f_type
    tst.l d0
    beq.w i2g_p_pending
    tst.l (a3)
    bne.w i2g_p_pending
    tst.w 28(a3)
    bne.w i2g_p_pending
    cmpi.w #12,30(a3)
    bcs.w i2g_p_pending
    movea.l sp,a2
    bsr.w s3f_expected
    movea.l sp,a2
    ifd I2G_NATURAL
    moveq #-30,d0
    moveq #$40,d1
    bsr.s i2g_wait
    moveq #3,d7
    else
    moveq #-4,d0
    moveq #$40,d1
    bsr.s i2g_wait
    moveq #7,d7
    endc
i2g_moves:
    move.l (a2)+,d1
    move.l d1,d0
    swap d0
    andi.l #$1ff,d0
    ori.l #$dff000,d0
    andi.l #$ffff,d1
    movea.l a4,a1
    jsr -372(a6)
    movea.l a4,a1
    jsr -366(a6)
    dbra d7,i2g_moves
    move.l #10000,d0
    move.l #255,d1
    bsr.s i2g_wait
    bsr.w s3f_ucl
    tst.l d0
    beq.s i2g_p_pending
    moveq #1,d0
    bra.s i2g_p_out
i2g_p_pending:
    move.l #-211,d0
    bra.s i2g_p_out
i2g_p_no:
    moveq #0,d0
i2g_p_out:
    adda.w #32,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
i2g_wait:
    movea.l a4,a1
    jsr -378(a6)
    movea.l a4,a1
    jsr -366(a6)
    rts

    include "M19_S3A3_EXCLUSIVE_WITNESS_MC68020.s"
    include "M19_S3A3_EXCLUSIVE_RETIRE_MC68020.s"
    include "M19_S3A3_EXCLUSIVE_RASTER_MC68020.s"
    include "M19_S3A3_EXCLUSIVE_STREAM_MC68020.s"

    ifd I2H_SWAP
    include "M19_S3A3_EXCLUSIVE_SWAP_MC68020.s"
    endc
