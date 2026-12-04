; AGA_NATIVE_MIN_CPU: MC68020
; I1e.2 private 16px acquisition / calibration / Copper fusion receipt.
; Source only: NEVER linked until retirement and focus/DB proofs exist.
; P3a.1 2047c4e4f28c3c955392aee4f4d7661f62f25d5d;
; graphics V40 simplesprites.asm 9795ab23dfb810f04511002fc05d20df48203027;
; graphics autodocs c67b2348eb66ed9f6994b1c87abd367febd54e4f;
; intuition autodocs d1cae1ed0b13976df39e17f3c090d79e0732d866.
; A0 pinned 56-byte receipt, D0 action 1 Get, 2 calibrate, 3 fuse, 4 recheck.
; D1=1 caller proof: own private non-draggable exclusive PAL 320x256x8,
; pinned and disjoint extents, correct ABI/OS context, exclusive local
; serialization, all other reserved channels are our compatible hard sprites.
; Action 2 additionally proves cursor reapplied after width negotiation.
; Action 3 proves exact immutable I1e.1 prepared detached UCL/CHIP streams.
; Receipt longs: state, gfx, intuition, screen, VP, neutral ExtSprite,
; neutral data, other hard mask (bits2..7), UCL, stream0, stream1,
; calibrated top, initial width in words, initial sprite FMODE.
; State 0 vacant, 1 exact Get, 2 calibrated, 3 attached/pending,
; 4 selected-list witness, 5 ambiguous Get, 6 owned reservation pending.
; No implicit retirement. All receipts retained on uncertainty.
; D0=1 accepted, 0 clean refusal/no mutation, -211 pending.
; Preserve D1-D7/A0-A6/A7. No public tokens or persistent State offsets.
; No direct custom writes, no FreeSprite, no allocation/free, no Get(0).
; Forbid only bounded checks/attachment; never across Get/Move/Make/
; Rethink/WaitTOF. TypeOfMem endpoints corroborate, not allocation proof.

    bra.w AGSP_S3A3_PAIR_FUSION
AGSP_S3A3_PAIR_FUSION:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d1
    bne.w s3f_no
    move.l d0,d7
    movea.l a0,a5
    move.l a5,d0
    moveq #56,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_no
    movea.l 4(a5),a6
    cmpi.l #1,d7
    beq.w s3f_get
    cmpi.l #2,d7
    beq.w s3f_calibrate
    cmpi.l #3,d7
    beq.w s3f_fuse
    cmpi.l #4,d7
    bne.w s3f_no
    cmpi.l #4,(a5)
    bne.w s3f_no
    bra.w s3f_recheck

s3f_get:
    tst.l (a5)
    bne.w s3f_no
    tst.l 44(a5)
    bne.w s3f_no
    move.l 48(a5),d0
    or.l 52(a5),d0
    bne.w s3f_no
    bsr.w s3f_lock
    moveq #0,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3f_unlock_no
    moveq #0,d0
    move.w 444(a6),d0
    move.l d0,48(a5)
    moveq #0,d0
    move.w 446(a6),d0
    move.l d0,52(a5)
    move.l #5,(a5)
    bsr.w s3f_unlock
    lea s3f_get_tags(pc),a1
    movea.l 20(a5),a2
    jsr -930(a6)
    cmpi.l #1,d0
    beq.s s3f_got
    cmpi.l #-1,d0
    bne.w s3f_pending
    ; A reported failure is clean only with the pre-Get witnesses intact.
    bsr.w s3f_lock
    moveq #0,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3f_unlock_pending
    move.w 444(a6),d0
    cmp.w 50(a5),d0
    bne.w s3f_unlock_pending
    move.w 446(a6),d0
    cmp.w 54(a5),d0
    bne.w s3f_unlock_pending
    clr.l 48(a5)
    clr.l 52(a5)
    clr.l (a5)
    bra.w s3f_unlock_no
s3f_got:
    move.l #6,(a5)
    bsr.w s3f_lock
    moveq #1,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3f_unlock_pending
    move.l #1,(a5)
    bra.w s3f_unlock_yes

s3f_calibrate:
    cmpi.l #1,(a5)
    bne.w s3f_no
    bsr.w s3f_lock
    moveq #1,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3f_unlock_no
    btst #0,452(a6)
    bne.w s3f_unlock_no
    move.l #6,(a5)
    bsr.w s3f_unlock
    movea.l 16(a5),a0
    movea.l 20(a5),a1
    moveq #20,d0
    moveq #96,d1
    jsr -426(a6)
    bsr.w s3f_lock
    moveq #2,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3f_unlock_pending
    movea.l 24(a5),a0
    move.w 2(a0),d1
    andi.w #$e6,d1
    bne.w s3f_unlock_pending
    btst #7,1(a0)
    bne.w s3f_unlock_pending
    moveq #0,d0
    move.w (a0),d0
    lsr.w #8,d0
    cmpi.w #96,d0
    bcs.w s3f_unlock_pending
    cmpi.w #160,d0
    bhi.w s3f_unlock_pending
    move.w 2(a0),d1
    lsr.w #8,d1
    move.w d0,d2
    addi.w #16,d2
    cmp.w d2,d1
    bne.w s3f_unlock_pending
    subi.w #96,d0
    move.l d0,44(a5)
    move.l #2,(a5)
    bra.w s3f_unlock_yes

s3f_fuse:
    cmpi.l #2,(a5)
    bne.w s3f_no
    bsr.w s3f_lock
    moveq #2,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3f_unlock_no
    bsr.w s3f_ucl
    tst.l d0
    beq.w s3f_unlock_no
    movea.l 16(a5),a0
    move.l 32(a5),20(a0)
    move.l #3,(a5)
    bsr.w s3f_unlock
    movea.l 8(a5),a6
    movea.l 12(a5),a0
    jsr -378(a6)
    tst.l d0
    bne.w s3f_pending
    jsr -390(a6)
    tst.l d0
    bne.w s3f_pending
    movea.l 4(a5),a6
    jsr -270(a6)
    jsr -270(a6)
s3f_recheck:
    bsr.w s3f_lock
    move.l #3,(a5)
    moveq #3,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3f_unlock_pending
    bsr.w s3f_scan
    tst.l d0
    beq.w s3f_unlock_pending
    moveq #3,d2
    bsr.w s3f_context
    tst.l d0
    beq.w s3f_unlock_pending
    move.l #4,(a5)
s3f_unlock_yes:
    bsr.w s3f_unlock
    moveq #1,d0
    bra.s s3f_out
s3f_unlock_no:
    bsr.w s3f_unlock
s3f_no:
    moveq #0,d0
    bra.s s3f_out
s3f_unlock_pending:
    bsr.w s3f_unlock
s3f_pending:
    move.l #-211,d0
s3f_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3f_lock:
    movem.l d0-d1/a0-a1/a6,-(sp)
    movea.l 4.w,a6
    jsr -132(a6)
    movem.l (sp)+,d0-d1/a0-a1/a6
    rts
s3f_unlock:
    movem.l d0-d1/a0-a1/a6,-(sp)
    movea.l 4.w,a6
    jsr -138(a6)
    movem.l (sp)+,d0-d1/a0-a1/a6
    rts

; D0 address, D1 length; result intersected TypeOfMem flags or zero.
s3f_type:
    movem.l d1-d3/a0-a1/a6,-(sp)
    tst.l d0
    beq.s s3f_type_no
    btst #0,d0
    bne.s s3f_type_no
    tst.l d1
    beq.s s3f_type_no
    move.l d0,d2
    move.l d0,d3
    subq.l #1,d1
    add.l d1,d3
    bcs.s s3f_type_no
    movea.l 4.w,a6
    movea.l d2,a1
    jsr -534(a6)
    tst.l d0
    beq.s s3f_type_no
    move.l d0,d2
    movea.l d3,a1
    jsr -534(a6)
    and.l d2,d0
    bra.s s3f_type_out
s3f_type_no:
    moveq #0,d0
s3f_type_out:
    movem.l (sp)+,d1-d3/a0-a1/a6
    rts

; D2 expected context: 0 vacant, 1 Get only, 2 neutral shown,
; 3 attached. Never follow foreign slot0. Gfx/Intuition extents pinned.
s3f_context:
    movem.l d1-d7/a0-a4,-(sp)
    move.l a6,d0
    moveq #22,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ctx_no
    cmpi.w #39,20(a6)
    bcs.w s3f_ctx_no
    cmpi.w #930,16(a6)
    bcs.w s3f_ctx_no
    cmpi.w #453,18(a6)
    bcs.w s3f_ctx_no
    move.l a6,d0
    move.l #453,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ctx_no
    move.l 8(a5),d0
    moveq #22,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ctx_no
    movea.l 8(a5),a0
    cmpi.w #39,20(a0)
    bcs.w s3f_ctx_no
    cmpi.w #390,16(a0)
    bcs.w s3f_ctx_no
    move.l 12(a5),d0
    moveq #86,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ctx_no
    movea.l 12(a5),a4
    lea 44(a4),a4
    cmpa.l 16(a5),a4
    bne.w s3f_ctx_no
    cmpi.w #320,24(a4)
    bne.w s3f_ctx_no
    cmpi.w #256,26(a4)
    bne.w s3f_ctx_no
    btst #5,32(a4)
    bne.w s3f_ctx_no
    move.l 34(a6),d0
    moveq #18,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ctx_no
    movea.l 34(a6),a0
    cmpa.l (a0),a4
    bne.w s3f_ctx_no
    tst.l 8(a0)
    bne.w s3f_ctx_no
    btst #2,17(a0)
    bne.w s3f_ctx_no
    btst #2,159(a6)
    bne.w s3f_ctx_no
    cmpi.l #3,d2
    beq.s s3f_ctx_attached
    tst.l 20(a4)
    bne.w s3f_ctx_no
    bra.s s3f_ctx_mask
s3f_ctx_attached:
    move.l 32(a5),d0
    beq.w s3f_ctx_no
    cmp.l 20(a4),d0
    bne.w s3f_ctx_no
s3f_ctx_mask:
    move.l 28(a5),d3
    move.l d3,d0
    andi.l #$ffffff03,d0
    bne.w s3f_ctx_no
    ori.b #1,d3
    tst.l d2
    beq.s s3f_ctx_res
    ori.b #2,d3
s3f_ctx_res:
    cmp.b 166(a6),d3
    bne.w s3f_ctx_no
    cmpi.b #1,448(a6)
    bne.w s3f_ctx_no
    btst #1,452(a6)
    bne.w s3f_ctx_no
    cmpi.l #1,d2
    beq.s s3f_ctx_width
    btst #0,452(a6)
    bne.w s3f_ctx_no
s3f_ctx_width:
    cmpi.b #3,237(a6)
    bhi.w s3f_ctx_no
    moveq #0,d4
    move.w 444(a6),d4
    moveq #0,d5
    move.w 446(a6),d5
    ifd S3A3_PAIR_WIDE
    ; Requested capability and width, without direct FMODE writes.
    ifd S3A3_PAIR_WIDE64
    cmpi.b #3,237(a6)
    bne.w s3f_ctx_no
    else
    tst.b 237(a6)
    beq.w s3f_ctx_no
    endc
    cmpi.w #S3W_WORDS,d4
    beq.s s3f_wide_target
    tst.l d2
    bne.w s3f_ctx_no
    tst.l 28(a5)
    bne.w s3f_ctx_no
    cmpi.w #1,d4
    bne.s s3f_wide_old32
    tst.w d5
    bne.w s3f_ctx_no
    bra.s s3f_ctx_table
s3f_wide_old32:
    cmpi.w #2,d4
    bne.s s3f_wide_old64
    cmpi.w #4,d5
    beq.s s3f_ctx_table
    cmpi.w #8,d5
    bne.w s3f_ctx_no
    bra.s s3f_ctx_table
s3f_wide_old64:
    cmpi.w #4,d4
    bne.w s3f_ctx_no
    cmpi.b #3,237(a6)
    bne.w s3f_ctx_no
    cmpi.w #12,d5
    bne.w s3f_ctx_no
    bra.s s3f_ctx_table
s3f_wide_target:
    ifd S3A3_PAIR_WIDE64
    cmpi.w #12,d5
    bne.w s3f_ctx_no
    else
    cmpi.w #4,d5
    beq.s s3f_ctx_table
    cmpi.w #8,d5
    bne.w s3f_ctx_no
    endc
    else
    cmpi.w #1,d4
    beq.s s3f_ctx_16
    tst.l d2
    bne.w s3f_ctx_no
    tst.l 28(a5)
    bne.w s3f_ctx_no
    tst.b 237(a6)
    beq.w s3f_ctx_no
    cmpi.w #2,d4
    bne.s s3f_ctx_64
    cmpi.w #4,d5
    beq.s s3f_ctx_table
    cmpi.w #8,d5
    bne.w s3f_ctx_no
    bra.s s3f_ctx_table
s3f_ctx_64:
    cmpi.w #4,d4
    bne.w s3f_ctx_no
    cmpi.b #3,237(a6)
    bne.w s3f_ctx_no
    cmpi.w #12,d5
    bne.w s3f_ctx_no
    bra.s s3f_ctx_table
s3f_ctx_16:
    tst.w d5
    bne.w s3f_ctx_no
    endc
s3f_ctx_table:
    move.l 208(a6),d0
    moveq #32,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ctx_no
    movea.l 208(a6),a3
    move.l (a3),d0
    beq.w s3f_ctx_no
    btst #0,d0
    bne.w s3f_ctx_no
    cmp.l 20(a5),d0
    beq.w s3f_ctx_no
    cmpi.l #2,d2
    bcs.s s3f_ctx_vacant
    move.l 20(a5),d0
    cmp.l 4(a3),d0
    bne.w s3f_ctx_no
    bra.s s3f_ctx_neutral
s3f_ctx_vacant:
    tst.l 4(a3)
    bne.w s3f_ctx_no
s3f_ctx_neutral:
    move.l 20(a5),d0
    moveq #16,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ctx_no
    movea.l 20(a5),a0
    move.l 24(a5),d0
    cmp.l (a0),d0
    bne.w s3f_ctx_no
    cmpi.w #16,4(a0)
    bne.w s3f_ctx_no
    ifd S3A3_PAIR_WIDE
    cmpi.w #S3W_WORDS,12(a0)
    else
    cmpi.w #1,12(a0)
    endc
    bne.w s3f_ctx_no
    tst.l d2
    beq.s s3f_ctx_data
    cmpi.w #1,10(a0)
    bne.w s3f_ctx_no
s3f_ctx_data:
    ifd S3A3_PAIR_WIDE
    move.l d0,d1
    andi.l #S3W_ALIGN_MASK,d1
    bne.w s3f_ctx_no
    move.l #S3W_BYTES,d1
    bsr.w s3f_type
    else
    moveq #72,d1
    bsr.w s3f_type
    endc
    btst #1,d0
    beq.w s3f_ctx_no
    movea.l 24(a5),a0
    btst #7,3(a0)
    bne.w s3f_ctx_no
    ifd S3A3_PAIR_WIDE
    btst #7,S3W_CTL+1(a0)
    bne.w s3f_ctx_no
    cmpi.l #2,d2
    bcs.s s3f_wide_blank
    move.w 2(a0),d0
    cmp.w S3W_CTL(a0),d0
    bne.w s3f_ctx_no
s3f_wide_blank:
    adda.w #S3W_HEAD,a0
    move.w #((S3W_BYTES-S3W_HEAD)/4)-1,d6
    else
    addq.l #4,a0
    moveq #16,d6
    endc
s3f_ctx_blank:
    tst.l (a0)+
    bne.w s3f_ctx_no
    dbra d6,s3f_ctx_blank
    move.l 38(a6),d0
    move.l #192,d1
    bsr.w s3f_type
    btst #1,d0
    beq.w s3f_ctx_no
    movea.l 38(a6),a0
    cmpi.w #$1fc,28(a0)
    bne.w s3f_ctx_no
    move.w 30(a0),d0
    andi.w #$c,d0
    cmp.w d5,d0
    bne.w s3f_ctx_no
    cmpi.w #$124,96(a0)
    bne.w s3f_ctx_no
    cmpi.w #$126,100(a0)
    bne.w s3f_ctx_no
    cmpi.l #2,d2
    bcs.s s3f_ctx_yes
    move.l 24(a5),d0
    cmp.w 102(a0),d0
    bne.w s3f_ctx_no
    swap d0
    cmp.w 98(a0),d0
    bne.w s3f_ctx_no
    ifd I2G_NATURAL
    ; P9d CopInit startup witness, read-only within validated CHIP span.
    cmpi.l #$0c01fffe,152(a0)
    bne.w s3f_ctx_no
    cmpi.l #$0c01fffe,156(a0)
    bne.w s3f_ctx_no
    cmpi.l #$008a0000,160(a0)
    bne.w s3f_ctx_no
    endc
s3f_ctx_yes:
    moveq #1,d0
    bra.s s3f_ctx_out
s3f_ctx_no:
    moveq #0,d0
s3f_ctx_out:
    movem.l (sp)+,d1-d7/a0-a4
    rts

; A2 points to 32 bytes of caller stack for expected hardware moves.
s3f_expected:
    move.l #$01200000,(a2)+
    move.w 36(a5),-2(a2)
    move.l #$01220000,(a2)+
    move.w 38(a5),-2(a2)
    move.l #$01240000,(a2)+
    move.w 40(a5),-2(a2)
    move.l #$01260000,(a2)+
    move.w 42(a5),-2(a2)
    ifd I2G_NATURAL
    else
    move.l 44(a5),d0
    ifd S3A3_PAIR_FULL
    subi.w #3,d0
    else
    addi.w #33,d0
    endc
    lsl.w #8,d0
    move.l #$01400000,(a2)+
    move.w d0,-2(a2)
    move.l #$01420000,(a2)+
    move.w d0,-2(a2)
    move.l #$01480000,(a2)+
    move.w d0,-2(a2)
    move.l #$014a0000,(a2)+
    move.w d0,-2(a2)
    endc
    rts

; Detached prepared intermediate list, revalidate every instruction.
s3f_ucl:
    suba.w #32,sp
    ifd I2G_NATURAL
    cmpi.l #44,44(a5)
    bne.w s3f_ucl_no
    else
    ifd S3A3_PAIR_FULL
    cmpi.l #30,44(a5)
    bcs.w s3f_ucl_no
    cmpi.l #48,44(a5)
    else
    cmpi.l #64,44(a5)
    endc
    bhi.w s3f_ucl_no
    endc
    move.l 36(a5),d0
    ifd S3A3_PAIR_WIDE
    move.l #S3W_ALLOC,d1
    else
    move.l #4096,d1
    endc
    bsr.w s3f_type
    btst #1,d0
    beq.w s3f_ucl_no
    move.l 40(a5),d0
    ifd S3A3_PAIR_WIDE
    move.l #S3W_ALLOC,d1
    else
    move.l #4096,d1
    endc
    bsr.w s3f_type
    btst #1,d0
    beq.w s3f_ucl_no
    move.l 36(a5),d0
    move.l 40(a5),d1
    cmp.l d1,d0
    bcs.s s3f_ucl_order
    exg d0,d1
s3f_ucl_order:
    ifd S3A3_PAIR_WIDE
    addi.l #S3W_ALLOC,d0
    else
    addi.l #4096,d0
    endc
    bcs.w s3f_ucl_no
    cmp.l d1,d0
    bhi.w s3f_ucl_no
    move.l 32(a5),d0
    moveq #12,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ucl_no
    movea.l 32(a5),a0
    tst.l (a0)
    bne.w s3f_ucl_no
    move.l 4(a0),d0
    cmp.l 8(a0),d0
    bne.w s3f_ucl_no
    moveq #32,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_ucl_no
    movea.l 4(a0),a0
    tst.l (a0)
    bne.w s3f_ucl_no
    ifd I2G_NATURAL
    cmpi.w #6,28(a0)
    bne.w s3f_ucl_no
    else
    cmpi.w #10,28(a0)
    bne.w s3f_ucl_no
    endc
    cmpi.w #12,30(a0)
    bcs.w s3f_ucl_no
    move.l 12(a0),d0
    ifd I2G_NATURAL
    moveq #36,d1
    bsr.w s3f_type
    else
    moveq #60,d1
    bsr.w s3f_type
    endc
    tst.l d0
    beq.w s3f_ucl_no
    movea.l 12(a0),a3
    ifd I2H_SWAP
    ; V40 MrgCop/append_clist/mark_coplist sets CPR_NT_SYS ($2000)
    ; on WAIT and MOVEs (not CEND) when VTAG_USERCLIP_SET is active.
    ; Only an already selected state4 may accept this exact mark.
    ; Detached preparation remains strict; reject mixed/other flags.
    move.w (a3)+,d1
    cmpi.w #1,d1
    beq.s s3f_ucl_mark
    cmpi.w #$2001,d1
    bne.w s3f_ucl_no
    cmpi.l #4,(a5)
    bne.w s3f_ucl_no
s3f_ucl_mark:
    subq.w #1,d1
    else
    cmpi.w #1,(a3)+
    bne.w s3f_ucl_no
    endc
    ifd I2G_NATURAL
    cmpi.l #$ffe20040,(a3)+
    else
    ifd S3A3_PAIR_FULL
    cmpi.l #$fffc0040,(a3)+
    else
    cmpi.l #$00200040,(a3)+
    endc
    endc
    bne.w s3f_ucl_no
    movea.l sp,a2
    bsr.w s3f_expected
    movea.l sp,a2
    ifd I2G_NATURAL
    moveq #3,d6
    else
    moveq #7,d6
    endc
s3f_ucl_moves:
    ifd I2H_SWAP
    cmp.w (a3)+,d1
    else
    tst.w (a3)+
    endc
    bne.s s3f_ucl_no
    move.w (a3)+,d0
    andi.w #$1ff,d0
    cmp.w (a2)+,d0
    bne.s s3f_ucl_no
    cmpm.w (a2)+,(a3)+
    bne.s s3f_ucl_no
    dbra d6,s3f_ucl_moves
    cmpi.w #1,(a3)+
    bne.s s3f_ucl_no
    cmpi.l #$271000ff,(a3)
    bne.s s3f_ucl_no
    moveq #1,d0
    bra.s s3f_ucl_out
s3f_ucl_no:
    moveq #0,d0
s3f_ucl_out:
    adda.w #32,sp
    rts

; Actual selected progressive LOF, not user-list pointer alone.
; Ignore residual gb_SHFlist only when View and Gfx are noninterlaced.
; Reject SKIP, Copper jumps/pointer changes, competing pair0 writes,
; wrong mapping/FM ODE, wrong WAIT, truncation/duplicates.
s3f_scan:
    suba.w #44,sp
    movea.l 34(a6),a0
    move.l a0,40(sp)
    move.l 4(a0),d0
    moveq #10,d1
    bsr.w s3f_type
    tst.l d0
    beq.w s3f_scan_no
    movea.l 4(a0),a0
    move.l a0,36(sp)
    tst.l (a0)
    bne.w s3f_scan_no
    move.l 4(a0),d0
    cmp.l 50(a6),d0
    bne.w s3f_scan_no
    move.l d0,32(sp)
    moveq #0,d6
    move.w 8(a0),d6
    beq.w s3f_scan_no
    cmpi.l #8192,d6
    bhi.w s3f_scan_no
    move.l d6,d1
    lsl.l #2,d1
    bsr.w s3f_type
    btst #1,d0
    beq.w s3f_scan_no
    movea.l 32(sp),a3
    movea.l sp,a2
    bsr.w s3f_expected
    movea.l sp,a2
    ifd I2G_NATURAL
    cmpi.l #44,44(a5)
    bne.w s3f_scan_no
    move.l #$0e41fffe,d3
    else
    move.l 44(a5),d3
    ifd S3A3_PAIR_FULL
    cmpi.l #30,d3
    bcs.w s3f_scan_no
    cmpi.l #48,d3
    bhi.w s3f_scan_no
    subq.l #4,d3
    else
    addi.l #32,d3
    endc
    lsl.l #8,d3
    ori.w #$41,d3
    swap d3
    move.w #$fffe,d3
    endc
    movea.l 16(a5),a4
    moveq #0,d2
    move.b 34(a4),d2
    andi.w #$3f,d2
    moveq #0,d4
    moveq #0,d5
    moveq #0,d7
s3f_scan_loop:
    move.l (a3)+,d0
    cmpi.l #$fffffffe,d0
    beq.w s3f_scan_end
    move.l d0,d1
    swap d1
    btst #0,d1
    beq.s s3f_scan_move
    btst #0,d0
    bne.w s3f_scan_no
    move.l d0,d5
    bra.w s3f_scan_next
s3f_scan_move:
    andi.w #$1fe,d1
    cmpi.w #$80,d1
    bcs.s s3f_scan_pair
    cmpi.w #$8a,d1
    bls.w s3f_scan_no
s3f_scan_pair:
    cmpi.w #$120,d1
    bcs.s s3f_scan_map
    cmpi.w #$126,d1
    bls.s s3f_scan_match
    cmpi.w #$140,d1
    bcs.s s3f_scan_map
    cmpi.w #$14e,d1
    bhi.s s3f_scan_map
s3f_scan_match:
    cmp.l d3,d5
    bne.w s3f_scan_no
    ifd I2G_NATURAL
    cmpi.l #4,d4
    bcc.w s3f_scan_no
    else
    cmpi.l #8,d4
    bcc.w s3f_scan_no
    endc
    cmp.l (a2,d4.l*4),d0
    bne.w s3f_scan_no
    addq.l #1,d4
    bra.s s3f_scan_next
s3f_scan_map:
    cmpi.w #$104,d1
    bne.s s3f_scan_palette
    andi.w #$3f,d0
    cmp.w d2,d0
    bne.w s3f_scan_no
    bset #0,d7
    bra.s s3f_scan_next
s3f_scan_palette:
    cmpi.w #$10c,d1
    bne.s s3f_scan_fmode
    cmpi.b #$11,d0
    bne.w s3f_scan_no
    bset #1,d7
    bra.s s3f_scan_next
s3f_scan_fmode:
    cmpi.w #$1fc,d1
    bne.s s3f_scan_next
    ifd S3A3_PAIR_WIDE
    andi.w #$c,d0
    move.w 446(a6),d1
    andi.w #$c,d1
    cmp.w d1,d0
    bne.w s3f_scan_no
    else
    andi.w #$c,d0
    bne.w s3f_scan_no
    endc
    bset #2,d7
s3f_scan_next:
    subq.l #1,d6
    bne.w s3f_scan_loop
    bra.s s3f_scan_no
s3f_scan_end:
    ifd I2G_NATURAL
    cmpi.l #4,d4
    bne.s s3f_scan_no
    else
    cmpi.l #8,d4
    bne.s s3f_scan_no
    endc
    cmpi.l #7,d7
    bne.s s3f_scan_no
    move.l 40(sp),d0
    cmp.l 34(a6),d0
    bne.s s3f_scan_no
    movea.l d0,a0
    move.l 36(sp),d0
    cmp.l 4(a0),d0
    bne.s s3f_scan_no
    tst.l 8(a0)
    bne.s s3f_scan_no
    movea.l d0,a0
    move.l 32(sp),d0
    cmp.l 4(a0),d0
    bne.s s3f_scan_no
    cmp.l 50(a6),d0
    bne.s s3f_scan_no
    ifd S3A3_PAIR_FULL
    bsr.w i2g_ordered
    cmpi.l #1,d0
    bne.s s3f_scan_no
    endc
    moveq #1,d0
    bra.s s3f_scan_out
s3f_scan_no:
    moveq #0,d0
s3f_scan_out:
    adda.w #44,sp
    rts

s3f_get_tags:
    dc.l $82000020,1,0,0
