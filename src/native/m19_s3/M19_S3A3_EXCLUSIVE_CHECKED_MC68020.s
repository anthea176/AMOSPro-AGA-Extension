; AGA_NATIVE_MIN_CPU: MC68020
; Private checked transaction gateway. Parent I3c-frame SHA256
; 172df4de50480c351d4ea6a9f5a001ec8280f0a5b7a95a68b33f1e416cfa245e.
; Reuse exact qualified S3a.2 LIFE s2d_r_validate and S2f cache
; validator (source-linked below by emitter). No binary-derived code.
; A0 borrowed v14 root, A1 frame request (operation3), A3 cursor cache,
; A5 owner AMOS. D0 op: 0 audit, 1 acquire owner, 2 initial lease,
; 3 frame prepare/publish, 4 publish retry, 5 reclaim lease.
; D1 common width, D2=1 caller proof, D3 claimed upper OS mask.
; All except D0 preserved. 1/0/-211. Caller still proves exact
; allocation provenance and pinned private context, palette mapping/
; live RGB, bank lifetime and no concurrent writers. This gate
; validates actual upper receipts, not only caller's mask. No low
; logical record accepted yet; no public activation or retirement API.
; Audit is read-only except private stack. No allocation, wait or
; VideoControl while Forbid held. Never follow a foreign table entry.
; All used descriptor/stream/cache spans and private pair allocations
; must be pairwise disjoint; endpoint TypeOfMem is not ownership.
; No hardware/OS writes here. On successful effect followed by failed
; upper recheck, retain resources and set sticky journal -211.
U_ROOT equ 0
U_WIDTH equ 4
U_MASK equ 8
U_GFX equ 12
U_VP equ 16
U_VIEW equ 20
U_CI equ 24
U_TAB equ 28
U_CM equ 32
U_USED equ 36
U_CH equ 40
U_REC equ 44
U_J equ 48
U_LEN equ 52
U_PTR equ 56
U_RANGES equ 64
U_MAX equ 100
U_SIZE equ U_RANGES+8*U_MAX

AGSP_S3A3_CHECKED:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #5,d0
    bhi.w s3x_ck_no
    move.l d0,-(sp)
    bsr.w s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_ck_pop
    move.l (sp),d0
    beq.w s3x_ck_pop_yes
    cmpi.l #1,d0
    beq.s s3x_ck_owner
    cmpi.l #2,d0
    beq.s s3x_ck_lease0
    cmpi.l #3,d0
    beq.s s3x_ck_frame0
    cmpi.l #4,d0
    beq.s s3x_ck_frame1
    moveq #1,d0
    bsr.l AGSP_S3A3_LEASE
    bra.s s3x_ck_result
s3x_ck_owner:
    moveq #0,d0
    bsr.l AGSP_S3A3_OWNER
    bra.s s3x_ck_result
s3x_ck_lease0:
    moveq #0,d0
    bsr.l AGSP_S3A3_LEASE
    bra.s s3x_ck_result
s3x_ck_frame0:
    moveq #0,d0
    bsr.l AGSP_S3A3_FRAME
    bra.s s3x_ck_result
s3x_ck_frame1:
    moveq #1,d0
    bsr.l AGSP_S3A3_FRAME
s3x_ck_result:
    ; A clean pre-beam refusal may have packed the detached bank.
    ; Recheck after either 0 or 1; never turn a dirty result into PASS.
    cmpi.l #-211,d0
    beq.s s3x_ck_pop
    move.l d0,(sp)
    bsr.w s3x_up_audit
    cmpi.l #1,d0
    bne.s s3x_ck_lost
    move.l (sp),d0
    bra.s s3x_ck_pop
s3x_ck_lost:
    ; The named borrow was proved before effect and held by the caller.
    ; If no private allocation remains, refuse; otherwise retain.
    tst.l S3X_ALLOC_JOURNAL(a0)
    beq.s s3x_ck_no_pop
    bset #7,S3X_ALLOC_JOURNAL(a0)
    move.l #-211,d0
    bra.s s3x_ck_pop
s3x_ck_no_pop:
    moveq #0,d0
    bra.s s3x_ck_pop
s3x_ck_pop_yes:
    moveq #1,d0
s3x_ck_pop:
    addq.l #4,sp
    bra.s s3x_ck_out
s3x_ck_no:
    moveq #0,d0
s3x_ck_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3x_up_audit:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #U_SIZE,sp
    cmpi.l #1,d2
    bne.w s3x_up_no
    move.l d1,d7
    cmpi.l #16,d7
    beq.s s3x_up_width
    cmpi.l #32,d7
    beq.s s3x_up_width
    cmpi.l #64,d7
    bne.w s3x_up_no
s3x_up_width:
    move.l d3,d5
    andi.l #$ffffff03,d3
    bne.w s3x_up_no
    movea.l a0,a4
    moveq #0,d4
    bsr.l i3c16_s3f_lock
    bsr.l s3x_ow_owner
    tst.l d0
    beq.w s3x_up_unlock_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    bmi.w s3x_up_pending
    bsr.l s3x_ow_cursor
    tst.l d0
    beq.w s3x_up_unlock_no
    movea.l sp,a2
    move.l a4,U_ROOT(a2)
    move.l d7,U_WIDTH(a2)
    move.l d5,U_MASK(a2)
    clr.l U_USED(a2)
    movea.l S3X_RESERVED(a4),a5
    move.l a5,U_GFX(a2)
    move.l 34(a5),d0
    moveq #18,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_up_unlock_no
    movea.l 34(a5),a0
    move.l a0,U_VIEW(a2)
    move.l (a0),d0
    moveq #40,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_up_unlock_no
    movea.l S3X_SESSION+4(a4),a1
    lea 44(a1),a1
    cmpa.l (a0),a1
    bne.w s3x_up_unlock_no
    move.l a1,U_VP(a2)
    move.l 4(a1),U_CM(a2)
    move.l 38(a5),d0
    move.l #192,d1
    bsr.l i3c16_s3f_type
    btst #1,d0
    beq.w s3x_up_unlock_no
    move.l 38(a5),U_CI(a2)
    move.l 208(a5),d0
    moveq #32,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_up_unlock_no
    move.l 208(a5),U_TAB(a2)
    ; Actual mask, not just the value computed from logical records.
    move.l U_MASK(a2),d0
    ori.b #1,d0
    tst.l S3X_ALLOC_JOURNAL(a4)
    beq.s s3x_up_armed
    cmp.l S3X_ALLOC_JOURNAL(a4),d7
    bne.w s3x_up_unlock_no
    cmpi.l #4,S3X_PAIR(a4)
    bne.w s3x_up_unlock_no
    ori.b #2,d0
    bra.s s3x_up_mask
s3x_up_armed:
    tst.l S3X_PAIR(a4)
    bne.w s3x_up_unlock_no
s3x_up_mask:
    cmp.b 166(a5),d0
    bne.w s3x_up_unlock_no
    move.b 448(a5),d1
    and.b U_MASK+3(a2),d1
    bne.w s3x_up_unlock_no
    tst.l U_MASK(a2)
    beq.s s3x_up_root_span
    move.l U_WIDTH(a2),d0
    lsr.l #4,d0
    cmp.w 444(a5),d0
    bne.w s3x_up_unlock_no
s3x_up_root_span:
    move.l a4,d0
    sub.l #56,d0
    move.l #S3X_ANCHOR_BYTES,d1
    bsr.w s3x_up_span
    tst.l d0
    beq.w s3x_up_unlock_no
    ; Shared OS structures must never alias our owned allocations.
    move.l U_CI(a2),d0
    move.l #192,d1
    bsr.w s3x_up_span
    tst.l d0
    beq.w s3x_up_unlock_no
    move.l U_TAB(a2),d0
    moveq #32,d1
    bsr.w s3x_up_span
    tst.l d0
    beq.w s3x_up_unlock_no
    tst.l S3X_ALLOC_JOURNAL(a4)
    beq.w s3x_up_records
    ; Actual private four CHIP allocations. Include neutral ExtSprite
    ; used header/data and UCL header in the same interval ledger.
    lea S3X_SWAP+8(a4),a1
    moveq #3,d3
s3x_up_banks:
    move.l (a1)+,d0
    move.l #4096,d1
    cmpi.l #64,U_WIDTH(a2)
    bne.s s3x_up_bank_size
    move.l #8192,d1
s3x_up_bank_size:
    bsr.w s3x_up_chip_span
    tst.l d0
    beq.w s3x_up_unlock_no
    dbra d3,s3x_up_banks
    move.l S3X_PAIR+20(a4),d0
    moveq #16,d1
    bsr.w s3x_up_span
    tst.l d0
    beq.w s3x_up_unlock_no
    move.l S3X_PAIR+24(a4),d0
    move.l U_WIDTH(a2),d1
    lsr.l #2,d1
    mulu.w #18,d1
    bsr.w s3x_up_chip_span
    tst.l d0
    beq.w s3x_up_unlock_no
    move.l S3X_PAIR+32(a4),d0
    moveq #12,d1
    bsr.w s3x_up_span
    tst.l d0
    beq.w s3x_up_unlock_no
s3x_up_records:
    move.l #2,U_CH(a2)
    lea 52(a4),a3
s3x_up_record:
    move.l a3,U_REC(a2)
    tst.l 96(a3)
    beq.w s3x_up_next
    cmpi.l #64,96(a3)
    bhi.w s3x_up_unlock_no
    cmpi.l #5,100(a3)
    bcs.w s3x_up_unlock_no
    cmpi.l #65535,100(a3)
    bhi.w s3x_up_unlock_no
    move.l 104(a3),d0
    beq.w s3x_up_unlock_no
    cmpi.l #4096,d0
    bhi.w s3x_up_unlock_no
    tst.l 108(a3)
    beq.w s3x_up_unlock_no
    cmpa.l (a3),a5
    bne.w s3x_up_unlock_no
    move.l U_VP(a2),d0
    cmp.l 36(a3),d0
    bne.w s3x_up_unlock_no
    move.l U_VIEW(a2),d0
    cmp.l 40(a3),d0
    bne.w s3x_up_unlock_no
    move.l U_CI(a2),d0
    cmp.l 44(a3),d0
    bne.w s3x_up_unlock_no
    move.l U_TAB(a2),d0
    cmp.l 48(a3),d0
    bne.w s3x_up_unlock_no
    move.l U_CM(a2),d0
    beq.w s3x_up_unlock_no
    cmp.l 64(a3),d0
    bne.w s3x_up_unlock_no
    cmpi.l #3,196(a3)
    bhi.w s3x_up_unlock_no
    cmpi.l #2,80(a3)
    beq.w s3x_up_unlock_no       ; possibly exposed stage is not ready
    cmpi.l #3,80(a3)
    bhi.w s3x_up_unlock_no
    move.l 116(a3),d0
    cmpi.l #2,16(a3)
    bne.s s3x_up_att_cols
    cmpi.l #3,d0
    bhi.w s3x_up_unlock_no
    bra.s s3x_up_stage_meta
s3x_up_att_cols:
    cmpi.l #4,d0
    bcs.w s3x_up_unlock_no
    cmpi.l #15,d0
    bhi.w s3x_up_unlock_no
s3x_up_stage_meta:
    tst.l 80(a3)
    bne.s s3x_up_stage_id
    tst.l 112(a3)
    bne.w s3x_up_unlock_no
    bra.s s3x_up_unique
s3x_up_stage_id:
    move.l 112(a3),d0
    beq.w s3x_up_unlock_no
    cmpi.l #4096,d0
    bhi.w s3x_up_unlock_no
    cmpi.l #3,208(a3)
    bhi.w s3x_up_unlock_no
s3x_up_unique:
    movea.l U_ROOT(a2),a0
    lea 52(a0),a0
    move.l 96(a3),d0
s3x_up_peer:
    cmpa.l a3,a0
    beq.s s3x_up_native
    cmp.l 96(a0),d0
    beq.w s3x_up_unlock_no
    lea 228(a0),a0
    bra.s s3x_up_peer
s3x_up_native:
    ; The actual qualified LIFE validator: state, kind, height,
    ; Gfx extent, each ExtSprite and CHIP endpoint, intra-record aliases.
    movem.l d1-d7/a0-a6,-(sp)
    bsr.l s2d_r_validate
    movem.l (sp)+,d1-d7/a0-a6
    tst.l d0
    beq.w s3x_up_unlock_no
    ; Exact source-linked immutable cache metadata check.
    movem.l d1-d7/a0-a6,-(sp)
    bsr.l s3x_up_reg_validate
    movem.l (sp)+,d1-d7/a0-a6
    tst.l d0
    beq.w s3x_up_unlock_no
    ; Every allocation is submitted to the cross-record ledger.
    clr.l U_J(a2)
s3x_up_desc:
    move.l U_J(a2),d2
    lea s3x_up_offsets(pc),a0
    moveq #0,d0
    move.b (a0,d2.l),d0
    move.l (a3,d0.l),d0
    beq.w s3x_up_desc_next
    move.l d0,U_PTR(a2)
    moveq #12,d1
    bsr.w s3x_up_span
    tst.l d0
    beq.w s3x_up_unlock_no
    movea.l U_PTR(a2),a0
    move.l (a0),d0
    moveq #1,d1
    cmpi.l #2,U_J(a2)
    bcs.s s3x_up_desc_size
    move.l 60(a3),d1
s3x_up_desc_size:
    addq.l #2,d1
    move.l U_WIDTH(a2),d2
    lsr.l #2,d2
    mulu.w d2,d1
    move.l d1,U_LEN(a2)
    bsr.w s3x_up_chip_span
    tst.l d0
    beq.w s3x_up_unlock_no
    bsr.w s3x_up_refs
    tst.l d0
    beq.w s3x_up_unlock_no
s3x_up_desc_next:
    addq.l #1,U_J(a2)
    cmpi.l #6,U_J(a2)
    bcs.w s3x_up_desc
    move.l 172(a3),d0
    bsr.w s3x_up_cache_span
    tst.l d0
    beq.w s3x_up_unlock_no
    move.l 180(a3),d0
    beq.s s3x_up_next
    bsr.w s3x_up_cache_span
    tst.l d0
    beq.w s3x_up_unlock_no
s3x_up_next:
    lea 228(a3),a3
    addq.l #1,U_CH(a2)
    cmpi.l #8,U_CH(a2)
    bcs.w s3x_up_record
    ; Unreserved upper slots must actually be neutral, not just absent
    ; from the record list. Check all register identities without
    ; dereferencing any foreign descriptor.
    movea.l U_CI(a2),a0
    lea 88(a0),a0
    movea.l U_TAB(a2),a1
    moveq #0,d2
    move.w #$120,d3
s3x_up_os_slots:
    cmp.w (a0),d3
    bne.w s3x_up_unlock_no
    addq.w #2,d3
    cmp.w 4(a0),d3
    bne.w s3x_up_unlock_no
    addq.w #2,d3
    cmpi.l #2,d2
    bcs.s s3x_up_os_next
    move.l U_MASK(a2),d0
    btst d2,d0
    bne.s s3x_up_os_next
    tst.l (a1)
    bne.w s3x_up_unlock_no
    moveq #0,d0
    move.w 2(a0),d0
    swap d0
    move.w 6(a0),d0
    move.l U_CI(a2),d1
    addi.l #176,d1
    cmp.l d1,d0
    bne.w s3x_up_unlock_no
s3x_up_os_next:
    lea 8(a0),a0
    addq.l #4,a1
    addq.l #1,d2
    cmpi.l #8,d2
    bcs.s s3x_up_os_slots
    moveq #1,d0
    bra.s s3x_up_unlock
s3x_up_pending:
    move.l #-211,d0
    bra.s s3x_up_unlock
s3x_up_unlock_no:
    moveq #0,d0
s3x_up_unlock:
    bsr.l i3c16_s3f_unlock
    bra.s s3x_up_out
s3x_up_no:
    moveq #0,d0
s3x_up_out:
    adda.w #U_SIZE,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Descriptor refs: current (+52/+56) must match its exact OS channel,
; all other sampled channels must not alias descriptor or stream.
; Blanks and staged frames must be unreferenced. Caller already ran
; the qualified extent validator, including descriptor/stream mapping.
s3x_up_refs:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l U_PTR(a2),a4
    move.l (a4),d4
    move.l d4,d5
    add.l U_LEN(a2),d5
    bcs.w s3x_up_refs_no
    moveq #-1,d6
    move.l U_J(a2),d0
    cmpi.l #2,d0
    beq.s s3x_up_refs_current
    cmpi.l #3,d0
    bne.s s3x_up_refs_begin
s3x_up_refs_current:
    move.l U_CH(a2),d6
    andi.l #1,d0
    add.l d0,d6
    cmp.w 10(a4),d6
    bne.w s3x_up_refs_no
    ; Exact ATTACH shape on both relevant CTL copies as in
    ; s2d_c_descriptor; the source validator already proved their span.
    movea.l d4,a6
    moveq #0,d1
    move.b 3(a6),d1
    lsr.b #7,d1
    cmp.b d0,d1
    bne.w s3x_up_refs_no
    move.l U_WIDTH(a2),d2
    lsr.l #3,d2
    moveq #0,d1
    move.b 1(a6,d2.l),d1
    lsr.b #7,d1
    cmp.b d0,d1
    bne.w s3x_up_refs_no
s3x_up_refs_begin:
    movea.l U_CI(a2),a0
    lea 88(a0),a0
    movea.l U_TAB(a2),a1
    moveq #0,d7
s3x_up_ref_loop:
    move.l (a1)+,d1
    moveq #0,d0
    move.w 2(a0),d0
    swap d0
    move.w 6(a0),d0
    cmp.l d6,d7
    bne.s s3x_up_ref_other
    cmpa.l d1,a4
    bne.s s3x_up_refs_no
    cmp.l d4,d0
    bne.s s3x_up_refs_no
    bra.s s3x_up_ref_next
s3x_up_ref_other:
    cmpa.l d1,a4
    beq.s s3x_up_refs_no
    cmp.l d4,d0
    bcs.s s3x_up_ref_next
    cmp.l d5,d0
    bcs.s s3x_up_refs_no
s3x_up_ref_next:
    lea 8(a0),a0
    addq.l #1,d7
    cmpi.l #8,d7
    bcs.s s3x_up_ref_loop
    moveq #1,d0
    bra.s s3x_up_refs_out
s3x_up_refs_no:
    moveq #0,d0
s3x_up_refs_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Exact cache header size validated by S2f above. Check the RGB24
; copy matches the record as an additional metadata witness. Live
; ColorMap query/mapping remains a separate caller obligation.
s3x_up_cache_span:
    movem.l d1-d3/a0-a1,-(sp)
    movea.l d0,a0
    move.l 4(a0),d1
    bsr.w s3x_up_span
    tst.l d0
    beq.s s3x_up_cache_out
    lea 36(a0),a0
    lea 120(a3),a1
    moveq #11,d2
s3x_up_cache_rgb:
    cmpm.l (a0)+,(a1)+
    bne.s s3x_up_cache_no
    dbra d2,s3x_up_cache_rgb
    moveq #1,d0
    bra.s s3x_up_cache_out
s3x_up_cache_no:
    moveq #0,d0
s3x_up_cache_out:
    movem.l (sp)+,d1-d3/a0-a1
    rts

s3x_up_chip_span:
    movem.l d0-d1,-(sp)
    bsr.l i3c16_s3f_type
    btst #1,d0
    movem.l (sp)+,d0-d1
    beq.s s3x_up_span_no
s3x_up_span:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d0,d4
    move.l d1,d5
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.s s3x_up_range_bad
    add.l d4,d5
    bcs.s s3x_up_range_bad
    move.l U_USED(a2),d6
    cmpi.l #U_MAX,d6
    bcc.s s3x_up_range_bad
    lea U_RANGES(a2),a0
    tst.l d6
    beq.s s3x_up_range_add
    subq.w #1,d6
s3x_up_range_next:
    cmp.l (a0),d5
    bls.s s3x_up_range_skip
    cmp.l 4(a0),d4
    bcs.s s3x_up_range_bad
s3x_up_range_skip:
    addq.l #8,a0
    dbra d6,s3x_up_range_next
s3x_up_range_add:
    move.l d4,(a0)+
    move.l d5,(a0)
    addq.l #1,U_USED(a2)
    moveq #1,d0
    bra.s s3x_up_range_out
s3x_up_range_bad:
    moveq #0,d0
s3x_up_range_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
s3x_up_span_no:
    moveq #0,d0
    rts
s3x_up_offsets:
    dc.b 4,8,52,56,72,76
    even
