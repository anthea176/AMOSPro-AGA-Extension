; AGA_NATIVE_MIN_CPU: MC68020
; Command-to-transaction adapter on the exact I3c Close parent.
; Caller: same pinned v14 named borrow, actual cursor cache, validated
; public bank snapshot and immutable S2FC cache (not an AMOS bank pointer).
; A0 root, A1 44-byte request:
;   ID, bank, cache, X, Y, flip, limitLR, limitTB, planned channel,
;   caller-owned 16384-byte scratch, reserved=0.
; A3 cursor cache, A5 AMOS, D1 width, D2 proof 1, D3 upper mask.
; D0 0 Show (new/cache replacement/move), 1 Off, 2 Flip, 3 Bank Free,
; 4 local Limit (already normalized by exact public geometry helper),
; 5 Layer. 1 accepted, 0 clean refusal, 2 delegate to OS upper path,
; -211 uncertain. Layer returns 1 for a matching low slot: public rank0.
; Caller supplies exact plan result for new Show; existing ID never moves.
; New cache transfers only on successful Show; pending retains it.
; On success the exact old cache receipts are consumed here, never
; streams. No bank Erase or selection mutation in this private adapter.
; Caller publishes the AMOS integer result and releases named borrow.
; This does not yet replace the legacy public Sprite token paths.
S3XP_R0 equ 1848
S3XP_R1 equ 1420
S3XP_J equ 1844
S3XP_P equ 1676
S3XP_IN equ 44
S3XP_REQ equ 0
S3XP_OP equ 76
S3XP_SRC equ 80
S3XP_WIDTH equ 84
S3XP_MASK equ 88
S3XP_MATCH equ 92
S3XP_FRAME equ 96

s3xp_low:
    movem.l d1-d7/a0-a6,-(sp)
    lea -S3XP_FRAME(sp),sp
    movea.l sp,a2
    move.l d0,S3XP_OP(a2)
    move.l a1,S3XP_SRC(a2)
    move.l d1,S3XP_WIDTH(a2)
    move.l d3,S3XP_MASK(a2)
    clr.l S3XP_MATCH(a2)
    movea.l a0,a4
    cmpi.l #5,d0
    bhi.w s3xp_low_no
    ; The actual typed audit authenticates the root and all receipts
    ; before this adapter reads any inline record.
    moveq #0,d0
    bsr.l S3XP_CHECKED
    cmpi.l #1,d0
    bne.w s3xp_low_out
    move.l S3XP_SRC(a2),d0
    moveq #44,d1
    bsr.l S3XP_TYPE
    tst.l d0
    beq.w s3xp_low_no
    movea.l S3XP_SRC(a2),a1
    tst.l 40(a1)
    bne.w s3xp_low_no
    move.l (a1),d5
    cmpi.l #3,S3XP_OP(a2)
    beq.s s3xp_bank_id
    cmpi.l #1,d5
    bcs.w s3xp_low_no
    cmpi.l #64,d5
    bhi.w s3xp_low_no
    bra.s s3xp_find_upper
s3xp_bank_id:
    cmpi.l #5,d5
    bcs.w s3xp_low_no
    cmpi.l #65535,d5
    bhi.w s3xp_low_no
s3xp_find_upper:
    ; The legacy OS engine still owns every upper receipt. A caller
    ; must route the whole operation there, never partially clear
    ; a Bank Free spanning both engines.
    lea 52(a4),a0
    moveq #5,d6
s3xp_upper_next:
    tst.l 96(a0)
    beq.s s3xp_upper_skip
    cmpi.l #3,S3XP_OP(a2)
    beq.s s3xp_upper_bank
    cmp.l 96(a0),d5
    beq.w s3xp_low_delegate
    bra.s s3xp_upper_skip
s3xp_upper_bank:
    cmp.l 100(a0),d5
    beq.w s3xp_low_delegate
s3xp_upper_skip:
    lea 228(a0),a0
    dbra d6,s3xp_upper_next
    lea S3XP_REQ(a2),a6
    lea S3XP_R0(a4),a0
    bsr.w s3xp_copy_item
    lea S3XP_R1(a4),a0
    bsr.w s3xp_copy_item
    clr.l 68(a2)
    clr.l 72(a2)
    movea.l S3XP_SRC(a2),a1
    move.l 36(a1),64(a2)
    cmpi.l #3,S3XP_OP(a2)
    beq.w s3xp_bank_free
    lea S3XP_REQ(a2),a6
    cmp.l (a6),d5
    beq.s s3xp_found
    lea 32(a6),a6
    cmp.l (a6),d5
    beq.s s3xp_found
    suba.l a6,a6
    bra.s s3xp_route
s3xp_found:
    move.l a6,S3XP_MATCH(a2)
s3xp_route:
    move.l S3XP_OP(a2),d0
    beq.w s3xp_show
    cmpi.l #1,d0
    beq.w s3xp_off
    move.l a6,d1
    beq.w s3xp_low_no
    cmpi.l #5,d0
    beq.w s3xp_low_yes
    cmpi.l #4,d0
    beq.w s3xp_limit
    ; Flip is a same-image logical republish; no bank lookup.
    move.l 20(a1),d0
    cmpi.l #3,d0
    bhi.w s3xp_low_no
    cmp.l 20(a6),d0
    beq.w s3xp_low_yes
    move.l d0,20(a6)
    bra.w s3xp_publish

s3xp_show:
    ; New ID uses the previously selected physical slot; a move
    ; or image change cannot migrate an existing record.
    move.l 32(a1),d0
    cmpi.l #1,d0
    bhi.w s3xp_low_no
    lsl.l #5,d0
    lea S3XP_REQ(a2),a0
    adda.l d0,a0
    move.l a6,d1
    beq.s s3xp_show_new
    cmpa.l a6,a0
    bne.w s3xp_low_no
    ; Preserve logical bank, flip and local Limit on same-ID Show.
    ; Public cache resolution proves the requested image/generation.
    move.l 4(a1),d0
    cmp.l 4(a0),d0
    bne.w s3xp_low_no
    move.l 8(a1),8(a0)
    move.l 12(a1),12(a0)
    move.l 16(a1),16(a0)
    bra.s s3xp_publish
s3xp_show_new:
    tst.l (a0)
    bne.w s3xp_low_no
    move.l #7,d0
s3xp_show_copy:
    move.l (a1)+,(a0)+
    dbra d0,s3xp_show_copy
    bra.s s3xp_publish

s3xp_off:
    move.l a6,d0
    beq.w s3xp_low_yes
    bsr.w s3xp_clear_item
    bra.s s3xp_publish

s3xp_bank_free:
    moveq #0,d6
    lea S3XP_REQ(a2),a6
    bsr.w s3xp_clear_bank
    lea 32(a2),a6
    bsr.w s3xp_clear_bank
    tst.l d6
    beq.w s3xp_low_yes

s3xp_publish:
    ; Detached pair acquisition precedes the first logical transaction.
    ; No public low record is installed by the acquisition operation.
    tst.l S3XP_J(a4)
    bne.s s3xp_have_pair
    moveq #1,d0
    bsr.w s3xp_call_checked
    cmpi.l #1,d0
    bne.w s3xp_low_out
s3xp_have_pair:
    cmpi.l #4,S3XP_P(a4)
    bne.w s3xp_low_no
    moveq #6,d0
    bsr.w s3xp_call_checked
    cmpi.l #1,d0
    bne.w s3xp_low_out
    ; The transaction returned only unreferenced previous cache
    ; pointers, after confirmed publication and record commit.
    move.l 68(a2),d0
    bsr.w s3xp_free
    move.l 72(a2),d0
    bsr.w s3xp_free
    move.l S3XP_REQ(a2),d0
    or.l 32(a2),d0
    bne.w s3xp_low_yes
    ; Last lower object: detach only the owned pair. CHIP streams
    ; stay pinned until the actual positive CloseScreen receipt.
    moveq #1,d0
    movea.l a4,a0
    move.l S3XP_WIDTH(a2),d1
    moveq #1,d2
    move.l S3XP_MASK(a2),d3
    bsr.l S3XP_OWNER
    cmpi.l #1,d0
    beq.w s3xp_low_yes
    ; The logical commit happened; a failed detach is not clean refusal.
    bset #7,S3XP_J(a4)
    move.l #-211,d0
    bra.w s3xp_low_out

s3xp_limit:
    ; Store the already normalized desired local rectangle, just as
    ; S2j Limit. It is applied by the following Show/Flip transaction.
    ; The caller must have normalized using the established helper.
    lea S3XP_R0(a4),a0
    cmp.l 96(a0),d5
    beq.s s3xp_limit_record
    lea S3XP_R1(a4),a0
s3xp_limit_record:
    move.l 24(a1),d0
    move.l 28(a1),d1
    tst.l d0
    bne.s s3xp_limit_nonzero
    tst.l d1
    bne.w s3xp_low_no
    bra.s s3xp_limit_store
s3xp_limit_nonzero:
    btst #31,d0
    beq.w s3xp_low_no
    cmpi.l #$80000000,d0
    bne.s s3xp_limit_rect
    tst.l d1
    bne.w s3xp_low_no
    bra.s s3xp_limit_store
s3xp_limit_rect:
    move.l d0,d6
    swap d6
    andi.l #$7fff,d6
    cmp.w d0,d6
    bcc.w s3xp_low_no
    cmpi.w #320,d0
    bhi.w s3xp_low_no
    move.l d1,d6
    swap d6
    cmp.w d1,d6
    bcc.w s3xp_low_no
    cmpi.w #256,d1
    bhi.w s3xp_low_no
s3xp_limit_store:
    move.l 24(a1),220(a0)
    move.l 28(a1),224(a0)
s3xp_low_yes:
    moveq #1,d0
    bra.w s3xp_low_out
s3xp_low_delegate:
    moveq #2,d0
    bra.w s3xp_low_out
s3xp_low_no:
    moveq #0,d0
s3xp_low_out:
    lea S3XP_FRAME(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3xp_call_checked:
    movea.l a4,a0
    lea S3XP_REQ(a2),a1
    move.l S3XP_WIDTH(a2),d1
    moveq #1,d2
    move.l S3XP_MASK(a2),d3
    bsr.l S3XP_CHECKED
    rts

s3xp_copy_item:
    move.l 96(a0),(a6)+
    move.l 100(a0),(a6)+
    move.l 172(a0),(a6)+
    move.l 188(a0),(a6)+
    move.l 192(a0),(a6)+
    move.l 196(a0),(a6)+
    move.l 220(a0),(a6)+
    move.l 224(a0),(a6)+
    rts
s3xp_clear_bank:
    tst.l (a6)
    beq.s s3xp_clear_return
    cmp.l 4(a6),d5
    bne.s s3xp_clear_return
    moveq #1,d6
s3xp_clear_item:
    movem.l d0/a6,-(sp)
    moveq #7,d0
s3xp_clear_loop:
    clr.l (a6)+
    dbra d0,s3xp_clear_loop
    movem.l (sp)+,d0/a6
s3xp_clear_return:
    rts
s3xp_free:
    tst.l d0
    beq.s s3xp_free_return
    movea.l d0,a1
    movea.l $4.w,a6
    jsr -690(a6)
s3xp_free_return:
    rts

; Exact endpoint-check algorithm from the qualified s3f_type helper.
; It is a read-only range check, not an allocator/ownership witness.
S3XP_TYPE:
    movem.l d1-d3/a0-a1/a6,-(sp)
    tst.l d0
    beq.s s3xp_type_no
    btst #0,d0
    bne.s s3xp_type_no
    tst.l d1
    beq.s s3xp_type_no
    move.l d0,d2
    move.l d0,d3
    subq.l #1,d1
    add.l d1,d3
    bcs.s s3xp_type_no
    movea.l 4.w,a6
    movea.l d2,a1
    jsr -534(a6)
    tst.l d0
    beq.s s3xp_type_no
    move.l d0,d2
    movea.l d3,a1
    jsr -534(a6)
    and.l d2,d0
    bra.s s3xp_type_out
s3xp_type_no:
    moveq #0,d0
s3xp_type_out:
    movem.l (sp)+,d1-d3/a0-a1/a6
    rts
