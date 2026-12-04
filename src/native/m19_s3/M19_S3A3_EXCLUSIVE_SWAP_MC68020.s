; AGA_NATIVE_MIN_CPU: MC68020
; I2h: private double bank publication, included by I2g -DI2H_SWAP=1.
; Author approved the narrow merged-Copper exception 04/12/2026.
; Entry +28: D0 action, D1 proof (=1 adopt/publish, =2 reclaim, =3 dispose).
; A0 I2g receipt56, A1 witness64, A2 legacy State40, A3 cursor8,
; A4 swap receipt32 (caller-owned). Immutable longs +4 receipt identity,
; +8/+12 bank A pair, +16/+20 bank B pair, all FOUR independent exact
; S3W_ALLOC CHIP allocations; +0 phase, +24 front(0/1), +28 generation.
; Adopt (0): caller fills only immutable fields; phase/index/gen=0,
; current I2g overlay state4, A is current; B is detached.
; Publish (1): phase1 only. Caller has packed detached pair using I2e.3.
; Reclaim (2): phase2 only; TWO additional WaitTOF and strict context.
; Proof2 additionally requires native DMA fence/alternate-list proof;
; two TOFs and a software scan do NOT by themselves establish DMA safety.
; Dispose (3): after I2g closed retirement (D2=1) and explicit no-DMA
; proof; free remaining independent pair once. Caller retains all four
; pointers until disposal. No live frees. Phase4 means free attempted.
; Phases 1 ready, 2 old bank quarantined, 3 uncertain, 4 dispose pending,
; 5 disposed. Return 1 accepted, 0 clean refusal, -211 pending.
; No implicit reuse of old bank, no rollback after publication.
; Caller pins exact disjoint extents, valid private progressive PAL view,
; no competing IRQ writer/rebuild or alternate selectable lists, no
; cache-incoherent CHIP, no task lock on entry, serializes all access.
; WaitTOF outside Forbid. Nested Forbid around context/scan and commit;
; Disable only fixed comparisons, two VBeamPos samples and four WORD
; address operands in owned intermediate list + four in selected LOF.
; No change to instruction opcodes, reset words, foreign lists or pixels.
; I2G_NATURAL: first LOF block, WAIT14, four MOVEs, no reset. Recheck
; CopInit witness under Disable. Pre <=6, post <10; clean late refusal.
; On a slow CPU the window may be missed: no throughput claim.
; Early pre <= WAIT-8; post < WAIT-4, nondecreasing. These conservative
; samples are NOT a hardware execution/timing proof or a 50Hz guarantee.
; All registers except D0 preserved. Never callable as an AP20 command.

H_R       equ 0
H_W       equ 4
H_STATE   equ 8
H_CACHE   equ 12
H_CTL     equ 16
H_ACT     equ 20
H_INDEX   equ 24
H_OLD0    equ 28
H_OLD1    equ 32
H_NEW0    equ 36
H_NEW1    equ 40
H_BLOCK   equ 44
H_INS     equ 48
H_CL      equ 52
H_COUNT   equ 56
H_TABLE   equ 60
H_BEAM    equ 64
H_TOP     equ 68
H_EXPECT  equ 72
H_SHADOW  equ 104
; Reuse the dead shadow receipt after buffer validation.
H_MARK    equ H_SHADOW
H_RAW     equ H_SHADOW+4
H_SPANS   equ 160
H_SIZE    equ 272

i2h_swap:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #H_SIZE,sp
    movem.l a0-a4,(sp)
    movea.l sp,a2
    movea.l a0,a5
    move.l d0,H_ACT(a2)
    ifd I2H_PROBE_REPLAY
    ; Private immutable replay ONLY. Both banks remain pinned and
    ; read-only; phase1 here grants no permission to overwrite either.
    cmpi.l #4,d0
    bne.w i2h_normal_proof
    cmpi.l #1,d1
    bne.w i2h_no
    moveq #2,d0
    move.l d0,H_ACT(a2)
    bra.w i2h_proof_ok
i2h_normal_proof:
    endc
    cmpi.l #3,d0
    bhi.w i2h_no
    cmpi.l #2,d0
    bcs.w i2h_proof_one
    cmp.l d0,d1
    bne.w i2h_no
    bra.w i2h_proof_ok
i2h_proof_one:
    cmpi.l #1,d1
    bne.w i2h_no
i2h_proof_ok:
    move.l a5,d0
    moveq #56,d1
    bsr.w s3f_type
    tst.l d0
    beq.w i2h_no
    move.l a4,d0
    moveq #32,d1
    bsr.w s3f_type
    tst.l d0
    beq.w i2h_no
    cmpa.l 4(a4),a5
    bne.w i2h_no
    ; Check R/control disjoint before any phase mutation.
    move.l a5,d0
    move.l a4,d1
    cmp.l d1,d0
    bcs.w i2h_r_first
    sub.l d1,d0
    cmpi.l #32,d0
    bcs.w i2h_no
    bra.w i2h_r_ok
i2h_r_first:
    sub.l d0,d1
    cmpi.l #56,d1
    bcs.w i2h_no
i2h_r_ok:
    move.l 24(a4),d0
    cmpi.l #1,d0
    bhi.w i2h_no
    move.l d0,H_INDEX(a2)
    move.l 8(a4),d2
    move.l 12(a4),d3
    move.l 16(a4),d4
    move.l 20(a4),d5
    tst.l d0
    beq.w i2h_index
    exg d2,d4
    exg d3,d5
i2h_index:
    movem.l d2-d5,H_OLD0(a2)
    cmpi.l #3,H_ACT(a2)
    beq.w i2h_dispose
    cmpi.l #3,(a4)
    beq.w i2h_pending
    cmpi.l #3,(a5)
    beq.w i2h_lost
    cmpi.l #4,(a5)
    bne.w i2h_no
    move.l H_ACT(a2),d0
    cmp.l (a4),d0
    bne.w i2h_no
    tst.l d0
    bne.w i2h_gen
    move.l 24(a4),d1
    or.l 28(a4),d1
    bne.w i2h_no
i2h_gen:
    cmpi.l #1,d0
    bne.w i2h_front
    cmpi.l #-1,28(a4)
    beq.w i2h_no
i2h_front:
    move.l H_OLD0(a2),d0
    cmp.l 36(a5),d0
    bne.w i2h_no
    move.l H_OLD1(a2),d0
    cmp.l 40(a5),d0
    bne.w i2h_no
    bsr.w i2h_buffers
    tst.l d0
    beq.w i2h_no
    ; Prove the current view before a wait; no waits in Forbid/Disable.
    bsr.w i2h_check
    cmpi.l #-211,d0
    beq.w i2h_lost
    cmpi.l #1,d0
    bne.w i2h_no
    movea.l 4(a5),a6
    tst.l H_ACT(a2)
    beq.w i2h_after_wait
    jsr -270(a6)
    cmpi.l #2,H_ACT(a2)
    bne.w i2h_after_wait
    jsr -270(a6)
i2h_after_wait:
    ; Exec Forbid is nestable. Keep task serialization from the full
    ; renewed context witness to the actual write. Interrupts stay on
    ; during the complete scans and range checking.
    bsr.w s3f_lock
    bsr.w i2h_check
    cmpi.l #-211,d0
    beq.w i2h_unlock_lost
    cmpi.l #1,d0
    bne.w i2h_unlock_no
    movea.l 4(a5),a6
    bsr.w i2h_locate
    tst.l d0
    beq.w i2h_unlock_lost
    tst.l H_ACT(a2)
    beq.w i2h_ready
    cmpi.l #2,H_ACT(a2)
    beq.w i2h_ready
    movea.l 4.w,a6
    jsr -120(a6)
    bsr.w i2h_identity
    tst.l d0
    beq.w i2h_irq_lost
    jsr -384(a6)
    ifd I2G_NATURAL
    moveq #6,d1
    else
    move.l H_TOP(a2),d1
    subi.l #12,d1
    endc
    cmp.l d1,d0
    bhi.w i2h_irq_late
    move.l d0,H_BEAM(a2)
    ; Exactly four data words in each list. No pixel copy under IRQ.
    movea.l H_BLOCK(a2),a0
    movea.l H_INS(a2),a1
    move.w H_NEW0(a2),6(a0)
    move.w H_NEW0+2(a2),10(a0)
    move.w H_NEW1(a2),14(a0)
    move.w H_NEW1+2(a2),18(a0)
    move.w H_NEW0(a2),10(a1)
    move.w H_NEW0+2(a2),16(a1)
    move.w H_NEW1(a2),22(a1)
    move.w H_NEW1+2(a2),28(a1)
    move.l H_NEW0(a2),36(a5)
    move.l H_NEW1(a2),40(a5)
    eori.l #1,24(a4)
    addq.l #1,28(a4)
    move.l #2,(a4)
    jsr -384(a6)
    cmp.l H_BEAM(a2),d0
    bcs.w i2h_irq_lost
    ifd I2G_NATURAL
    moveq #10,d1
    else
    move.l H_TOP(a2),d1
    subq.l #8,d1
    endc
    cmp.l d1,d0
    bcc.w i2h_irq_lost
    bsr.w i2h_enable
    ; Recheck both the selected LOF and intermediate source with the
    ; NEW receipt. Even a DB pending result after a write is uncertain.
    bsr.w i2h_check
    cmpi.l #1,d0
    bne.w i2h_unlock_lost
    movea.l 4(a5),a6
    bsr.w s3f_ucl
    tst.l d0
    beq.w i2h_unlock_lost
    bsr.w s3f_unlock
    moveq #1,d0
    bra.w i2h_out
i2h_ready:
    move.l #1,(a4)
    bsr.w s3f_unlock
    moveq #1,d0
    bra.w i2h_out
i2h_irq_late:
    bsr.w i2h_enable
    bra.w i2h_unlock_no
i2h_irq_lost:
    move.l #3,(a5)
    move.l #3,(a4)
    bsr.w i2h_enable
i2h_unlock_lost:
    move.l #3,(a5)
    move.l #3,(a4)
    bsr.w s3f_unlock
    bra.w i2h_pending
i2h_lost:
    move.l #3,(a5)
    move.l #3,(a4)
i2h_pending:
    move.l #-211,d0
    bra.w i2h_out
i2h_unlock_no:
    bsr.w s3f_unlock
i2h_no:
    moveq #0,d0
i2h_out:
    adda.w #H_SIZE,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
i2h_enable:
    movea.l 4.w,a6
    jsr -126(a6)
    rts

; Use the exact I2g strict context. Preserve A2 frame base.
i2h_check:
    movem.l a0-a4,-(sp)
    movem.l (a2),a0-a3
    moveq #1,d0
    moveq #1,d1
    bsr.w i2g_context
    movem.l (sp)+,a0-a4
    rts

; Verify five structures and four allocations as half-open spans.
; Validate the detached pair with a shadow receipt, never edit the
; active receipt before the actual transaction.
i2h_buffers:
    movem.l d1-d7/a0-a6,-(sp)
    lea H_SPANS(a2),a3
    movea.l a2,a1
    lea i2h_lengths(pc),a0
    moveq #4,d7
i2h_structs:
    move.l (a1)+,d0
    move.l (a0)+,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_buffers_no
    dbra d7,i2h_structs
    lea H_OLD0(a2),a1
    moveq #3,d7
i2h_streams:
    move.l (a1)+,d0
    move.l d0,d1
    andi.l #S3W_ALIGN_MASK,d1
    bne.w i2h_buffers_no
    move.l #S3W_ALLOC,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_buffers_no
    btst #1,d0
    beq.w i2h_buffers_no
    dbra d7,i2h_streams
    moveq #9,d7
    bsr.w i2h_disjoint
    tst.l d0
    beq.w i2h_buffers_no
    movea.l a5,a0
    lea H_SHADOW(a2),a1
    moveq #13,d7
i2h_shadow:
    move.l (a0)+,(a1)+
    dbra d7,i2h_shadow
    lea H_SHADOW(a2),a5
    move.l H_NEW0(a2),36(a5)
    move.l H_NEW1(a2),40(a5)
    bsr.w i2g_pair
    bra.w i2h_buffers_out
i2h_buffers_no:
    moveq #0,d0
i2h_buffers_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D7 count >=2; A2 frame. Read-only all pairs, no overflow.
i2h_disjoint:
    movem.l d1-d7/a0-a1,-(sp)
    lea H_SPANS(a2),a0
    subq.w #1,d7
i2h_outer:
    move.l (a0),d2
    move.l 4(a0),d3
    lea 8(a0),a1
    move.w d7,d6
i2h_inner:
    cmp.l 4(a1),d2
    bcc.w i2h_next
    cmp.l (a1),d3
    bhi.w i2h_overlap
i2h_next:
    addq.l #8,a1
    subq.w #1,d6
    bne.w i2h_inner
    addq.l #8,a0
    subq.w #1,d7
    bne.w i2h_outer
    moveq #1,d0
    bra.w i2h_disjoint_out
i2h_overlap:
    moveq #0,d0
i2h_disjoint_out:
    movem.l (sp)+,d1-d7/a0-a1
    rts

; Caller just performed full I2g context/ordered-list scan under Forbid.
; Locate exact private UCL and its eight-MOVE block in selected LOF.
; No cached addresses survive this invocation or a yield.
i2h_locate:
    movem.l d1-d7/a0-a4,-(sp)
    move.l a2,-(sp)
    bsr.w s3f_ucl
    movea.l (sp)+,a2
    tst.l d0
    beq.w i2h_locate_no
    movea.l 32(a5),a0
    movea.l 4(a0),a1
    move.l a1,H_CL(a2)
    move.l 12(a1),H_INS(a2)
    movea.l H_W(a2),a4
    movea.l 20(a4),a0
    moveq #0,d6
    move.w 8(a0),d6
    move.l d6,H_COUNT(a2)
    move.l 208(a6),H_TABLE(a2)
    move.l 44(a5),H_TOP(a2)
    ; Check list extents against all input/stream spans before writing.
    lea H_SPANS+72(a2),a3
    move.l 32(a5),d0
    moveq #12,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_locate_no
    move.l H_CL(a2),d0
    moveq #32,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_locate_no
    ifd I2G_NATURAL
    move.l H_INS(a2),d0
    moveq #36,d1
    else
    move.l H_INS(a2),d0
    moveq #60,d1
    endc
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_locate_no
    move.l 20(a4),d0
    moveq #10,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_locate_no
    move.l 24(a4),d0
    move.l d6,d1
    lsl.l #2,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_locate_no
    btst #1,d0
    beq.w i2h_locate_no
    moveq #14,d7
    bsr.w i2h_disjoint
    tst.l d0
    beq.w i2h_locate_no
    ifd I2G_NATURAL
    cmpi.l #7,d6
    bcs.w i2h_locate_no
    movea.l 24(a4),a0
    cmpi.l #$0e41fffe,(a0)
    bne.w i2h_locate_no
    else
    move.l H_TOP(a2),d3
    subq.l #4,d3
    lsl.l #8,d3
    ori.w #$41,d3
    swap d3
    move.w #$fffe,d3
    movea.l 24(a4),a0
i2h_find:
    cmpi.l #9,d6
    bcs.w i2h_locate_no
    cmp.l (a0),d3
    beq.w i2h_found
    addq.l #4,a0
    subq.l #1,d6
    bra.w i2h_find
    endc
i2h_found:
    move.l a0,H_BLOCK(a2)
    move.l a2,-(sp)
    lea H_EXPECT(a2),a2
    bsr.w s3f_expected
    movea.l (sp)+,a2
    ; Snapshot raw intermediate operands, including the OS user clip
    ; mark and upper destination bits stripped by MrgCop.
    movea.l H_INS(a2),a0
    move.w (a0),d0
    cmpi.w #1,d0
    beq.s i2h_mark
    cmpi.w #$2001,d0
    bne.w i2h_locate_no
i2h_mark:
    move.w d0,H_MARK(a2)
    subq.w #1,d0
    lea 6(a0),a1
    lea H_RAW(a2),a3
    lea H_EXPECT(a2),a0
    ifd I2G_NATURAL
    moveq #3,d7
    else
    moveq #7,d7
    endc
i2h_snapshot:
    move.l (a1),d1
    move.l d1,(a3)+
    swap d1
    cmp.w d0,d1
    bne.w i2h_locate_no
    swap d1
    andi.w #$01ff,d1
    cmp.w (a0),d1
    bne.w i2h_locate_no
    addq.l #4,a0
    addq.l #6,a1
    dbra d7,i2h_snapshot
    moveq #1,d0
    bra.w i2h_locate_out
i2h_locate_no:
    moveq #0,d0
i2h_locate_out:
    movem.l (sp)+,d1-d7/a0-a4
    rts

; Fixed identities and exactly the eight MOVEs. No loop, allocation,
; TypeOfMem, wait, scan, or blocking OS call under Disable.
i2h_identity:
    movem.l d1-d7/a0-a4,-(sp)
    movea.l H_W(a2),a3
    movea.l H_STATE(a2),a1
    cmpi.l #4,(a5)
    bne.w i2h_id_no
    cmpi.l #1,(a4)
    bne.w i2h_id_no
    move.l H_INDEX(a2),d0
    cmp.l 24(a4),d0
    bne.w i2h_id_no
    move.l H_TOP(a2),d0
    cmp.l 44(a5),d0
    bne.w i2h_id_no
    move.l H_OLD0(a2),d0
    cmp.l 36(a5),d0
    bne.w i2h_id_no
    move.l H_OLD1(a2),d0
    cmp.l 40(a5),d0
    bne.w i2h_id_no
    cmpa.l 4(a3),a5
    bne.w i2h_id_no
    cmpa.l 8(a3),a1
    bne.w i2h_id_no
    movea.l 4(a5),a6
    cmpa.l 8(a1),a6
    bne.w i2h_id_no
    cmpi.w #S3W_WORDS,444(a6)
    bne.w i2h_id_no
    move.w 446(a6),d0
    ifd FULL64
    cmpi.w #12,d0
    else
    ifd FULL32
    cmpi.w #4,d0
    beq.w i2h_id_width
    cmpi.w #8,d0
    else
    tst.w d0
    endc
    endc
    bne.w i2h_id_no
i2h_id_width:
    cmpi.b #1,448(a6)
    bne.w i2h_id_no
    move.b 452(a6),d0
    andi.b #3,d0
    bne.w i2h_id_no
    move.l 28(a5),d0
    ori.b #3,d0
    cmp.b 166(a6),d0
    bne.w i2h_id_no
    movea.l H_TABLE(a2),a0
    cmpa.l 208(a6),a0
    bne.w i2h_id_no
    move.l 20(a5),d0
    cmp.l 4(a0),d0
    bne.w i2h_id_no
    move.l 28(a3),d0
    cmp.l 38(a6),d0
    bne.w i2h_id_no
    ifd I2G_NATURAL
    movea.l d0,a0
    cmpi.l #$0c01fffe,152(a0)
    bne.w i2h_id_no
    cmpi.l #$0c01fffe,156(a0)
    bne.w i2h_id_no
    cmpi.l #$008a0000,160(a0)
    bne.w i2h_id_no
    endc
    movea.l 16(a3),a0
    cmpa.l 34(a6),a0
    bne.w i2h_id_no
    tst.l 8(a0)
    bne.w i2h_id_no
    btst #2,17(a0)
    bne.w i2h_id_no
    btst #2,159(a6)
    bne.w i2h_id_no
    move.l 52(a3),d0
    cmp.l 12(a0),d0
    bne.w i2h_id_no
    movea.l 16(a5),a4
    cmpa.l (a0),a4
    bne.w i2h_id_no
    move.l 20(a3),d0
    cmp.l 4(a0),d0
    bne.w i2h_id_no
    movea.l d0,a0
    tst.l (a0)
    bne.w i2h_id_no
    move.l H_COUNT(a2),d0
    cmp.w 8(a0),d0
    bne.w i2h_id_no
    move.l 24(a3),d0
    cmp.l 4(a0),d0
    bne.w i2h_id_no
    cmp.l 50(a6),d0
    bne.w i2h_id_no
    btst #5,32(a4)
    bne.w i2h_id_no
    move.l 32(a5),d0
    cmp.l 20(a4),d0
    bne.w i2h_id_no
    move.l 60(a3),d1
    cmp.l d1,d0
    bne.w i2h_id_no
    movea.l d0,a0
    tst.l (a0)
    bne.w i2h_id_no
    move.l H_CL(a2),d0
    cmp.l 4(a0),d0
    bne.w i2h_id_no
    cmp.l 8(a0),d0
    bne.w i2h_id_no
    movea.l d0,a0
    tst.l (a0)
    bne.w i2h_id_no
    ifd I2G_NATURAL
    cmpi.w #6,28(a0)
    bne.w i2h_id_no
    else
    cmpi.w #10,28(a0)
    bne.w i2h_id_no
    endc
    move.l H_INS(a2),d0
    cmp.l 12(a0),d0
    bne.w i2h_id_no
    move.l 48(a3),d0
    cmp.l 28(a4),d0
    bne.w i2h_id_no
    movea.l 32(a3),a0
    cmpa.l 36(a4),a0
    bne.w i2h_id_no
    tst.l (a0)
    bne.w i2h_id_no
    move.l 40(a3),d0
    cmp.l 4(a0),d0
    bne.w i2h_id_no
    move.l 56(a3),d0
    cmp.l 8(a0),d0
    bne.w i2h_id_no
    movea.l 12(a3),a0
    cmpa.l 36(a1),a0
    bne.w i2h_id_no
    movea.l 12(a5),a4
    cmpa.l (a1),a4
    bne.w i2h_id_no
    cmpa.l 46(a0),a4
    bne.w i2h_id_no
    cmpa.l 4(a4),a0
    bne.w i2h_id_no
    tst.l (a0)
    bne.w i2h_id_no
    tst.l 36(a0)
    bne.w i2h_id_no
    tst.w 44(a0)
    bne.w i2h_id_no
    move.l 24(a0),d0
    andi.l #$e000,d0
    cmpi.l #$2000,d0
    bne.w i2h_id_no
    movea.l H_CACHE(a2),a4
    cmpa.l 4(a4),a0
    bne.w i2h_id_no
    move.l (a4),d0
    cmp.l 74(a0),d0
    bne.w i2h_id_no
    cmpi.l #$10100000,78(a0)
    bne.w i2h_id_no
    move.l 36(a3),d0
    cmp.l 32(a1),d0
    bne.w i2h_id_no
    tst.l d0
    beq.w i2h_id_block
    movea.l d0,a0
    tst.l 20(a0)
    bne.w i2h_id_no
    move.l 44(a3),d0
    cmp.l 8(a0),d0
    bne.w i2h_id_no
i2h_id_block:
    movea.l H_BLOCK(a2),a0
    ifd I2G_NATURAL
    move.l #$0e41fffe,d0
    else
    move.l H_TOP(a2),d0
    subq.l #4,d0
    lsl.l #8,d0
    ori.w #$41,d0
    swap d0
    move.w #$fffe,d0
    endc
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    move.l H_EXPECT+0(a2),d0
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    move.l H_EXPECT+4(a2),d0
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    move.l H_EXPECT+8(a2),d0
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    move.l H_EXPECT+12(a2),d0
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    ifd I2G_NATURAL
    cmpi.l #$2201fffe,(a0)
    bne.w i2h_id_no
    else
    move.l H_EXPECT+16(a2),d0
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    move.l H_EXPECT+20(a2),d0
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    move.l H_EXPECT+24(a2),d0
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    move.l H_EXPECT+28(a2),d0
    cmp.l (a0)+,d0
    bne.w i2h_id_no
    endc
    movea.l H_INS(a2),a0
    move.w H_MARK(a2),d0
    cmp.w (a0),d0
    bne.w i2h_id_no
    ifd I2G_NATURAL
    cmpi.l #$ffe20040,2(a0)
    bne.w i2h_id_no
    else
    cmpi.l #$fffc0040,2(a0)
    bne.w i2h_id_no
    endc
    move.l H_RAW+0(a2),d0
    cmp.l 6(a0),d0
    bne.w i2h_id_no
    move.w H_EXPECT+2(a2),d0
    cmp.w 10(a0),d0
    bne.w i2h_id_no
    move.l H_RAW+4(a2),d0
    cmp.l 12(a0),d0
    bne.w i2h_id_no
    move.w H_EXPECT+6(a2),d0
    cmp.w 16(a0),d0
    bne.w i2h_id_no
    move.l H_RAW+8(a2),d0
    cmp.l 18(a0),d0
    bne.w i2h_id_no
    move.w H_EXPECT+10(a2),d0
    cmp.w 22(a0),d0
    bne.w i2h_id_no
    move.l H_RAW+12(a2),d0
    cmp.l 24(a0),d0
    bne.w i2h_id_no
    move.w H_EXPECT+14(a2),d0
    cmp.w 28(a0),d0
    bne.w i2h_id_no
    ifd I2G_NATURAL
    cmpi.w #1,30(a0)
    bne.w i2h_id_no
    cmpi.l #$271000ff,32(a0)
    bne.w i2h_id_no
    else
    move.l H_RAW+16(a2),d0
    cmp.l 30(a0),d0
    bne.w i2h_id_no
    move.w H_EXPECT+18(a2),d0
    cmp.w 34(a0),d0
    bne.w i2h_id_no
    move.l H_RAW+20(a2),d0
    cmp.l 36(a0),d0
    bne.w i2h_id_no
    move.w H_EXPECT+22(a2),d0
    cmp.w 40(a0),d0
    bne.w i2h_id_no
    move.l H_RAW+24(a2),d0
    cmp.l 42(a0),d0
    bne.w i2h_id_no
    move.w H_EXPECT+26(a2),d0
    cmp.w 46(a0),d0
    bne.w i2h_id_no
    move.l H_RAW+28(a2),d0
    cmp.l 48(a0),d0
    bne.w i2h_id_no
    move.w H_EXPECT+30(a2),d0
    cmp.w 52(a0),d0
    bne.w i2h_id_no
    cmpi.w #1,54(a0)
    bne.w i2h_id_no
    cmpi.l #$271000ff,56(a0)
    bne.w i2h_id_no
    endc
    moveq #1,d0
    bra.w i2h_id_out
i2h_id_no:
    moveq #0,d0
i2h_id_out:
    movem.l (sp)+,d1-d7/a0-a4
    rts

; Existing I2g retire has freed the CURRENT pair after actual closure.
; Exact independent old allocations retained in the private receipt.
; Proof3 covers closure/fences, all selectable lists, exact ownership.
i2h_dispose:
    cmpi.l #11,(a5)
    bne.w i2h_no
    move.l 36(a5),d0
    or.l 40(a5),d0
    bne.w i2h_no
    cmpi.l #5,(a4)
    beq.w i2h_dispose_yes
    cmpi.l #4,(a4)
    beq.w i2h_pending
    move.l (a4),d0
    beq.w i2h_no
    cmpi.l #3,d0
    bhi.w i2h_no
    ; Recheck the two live allocation extents and their disjointness
    ; from R/control and each other. Do not query already freed front.
    lea H_SPANS(a2),a3
    move.l a5,d0
    moveq #56,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_no
    move.l a4,d0
    moveq #32,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_no
    move.l H_NEW0(a2),d0
    move.l #S3W_ALLOC,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_no
    btst #1,d0
    beq.w i2h_no
    move.l H_NEW1(a2),d0
    move.l #S3W_ALLOC,d1
    bsr.w i2g_span
    tst.l d1
    beq.w i2h_no
    btst #1,d0
    beq.w i2h_no
    moveq #4,d7
    bsr.w i2h_disjoint
    tst.l d0
    beq.w i2h_no
    move.l #4,(a4)
    movea.l 4.w,a6
    movea.l H_NEW0(a2),a1
    move.l #S3W_ALLOC,d0
    jsr -210(a6)
    movea.l H_NEW1(a2),a1
    move.l #S3W_ALLOC,d0
    jsr -210(a6)
    move.l #5,(a4)
i2h_dispose_yes:
    moveq #1,d0
    bra.w i2h_out

i2h_lengths:
    dc.l 56,64,40,8,32
