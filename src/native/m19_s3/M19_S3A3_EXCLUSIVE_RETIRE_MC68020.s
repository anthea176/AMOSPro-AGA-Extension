; AGA_NATIVE_MIN_CPU: MC68020
; I1e.3 private pair0/1 retirement. Same 56-byte receipt as I1e.2.
; P5a c3945eb456143e2568c64988e29a879491a3cd6c, P5c
; f32441a81c3ecf7c9854cce4e41881c771870db4. V40 FreeSprite
; 9795ab23dfb810f04511002fc05d20df48203027, FreeCopList
; c207d7835da5cb3f4a84a8fae9fe7a6ea87731cd, freevportcoplists.c
; 47db7081228c260195555fb0f84d705e147f60d1.
; A0 receipt, D0=1 retire live, D1=1 pinned caller ownership proof.
; D0=2 dispose after verified CloseWindow/CloseScreen + fences, D1=2
; caller proof including no retained/alternate DB view references.
; D2=1 two independent 4096-byte AllocMem blocks, 2 one 8192 block;
; D3=1 exact OS consumption of attached UCL on successful CloseScreen,
; D3=0 UCL detached/never attached/already consumed. Closed proof MUST
; also prove exact original allocations, not just TypeOfMem endpoints.
; Caller serializes all mutations, pins libraries, extents and ownership;
; no foreign pointer publication, no hostile OS patches. No native link.
; State 7 detached/pending, 8 UCL retired/1 still owned, 9 release
; attempted (never repeat FreeSprite), 10 off/retain data, 11 disposed.
; State5 ambiguous Get quarantined. State0 never acquired (may have UCL).
; D0=1 complete for requested action, 0 invalid action/proof, -211 pending.
; No implicit ClearPointer, CloseScreen, FreeSprite(0), direct FMODE,
; or freeing data in live mode. Other hard channels remain untouched.
; Preserve D1-D7/A0-A6/A7.

    bra.w AGSP_S3A3_PAIR_RETIRE
AGSP_S3A3_PAIR_RETIRE:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d0,d7
    move.l d2,d6
    move.l d3,d5
    cmpi.l #1,d7
    beq.s s3r_proof
    cmpi.l #2,d7
    bne.w s3r_no
s3r_proof:
    cmp.l d7,d1
    bne.w s3r_no
    movea.l a0,a5
    move.l a5,d0
    moveq #56,d1
    bsr.w s3r_type
    tst.l d0
    beq.w s3r_no
    move.l (a5),d4
    cmpi.l #11,d4
    bhi.w s3r_no
    cmpi.l #11,d4
    beq.w s3r_yes
    cmpi.l #5,d4
    beq.w s3r_pending
    cmpi.l #1,d7
    bne.s s3r_closed_args
    cmpi.l #10,d4
    beq.w s3r_yes
    bra.s s3r_base
s3r_closed_args:
    cmpi.l #1,d6
    beq.s s3r_closed_d3
    cmpi.l #2,d6
    bne.w s3r_no
s3r_closed_d3:
    cmpi.l #3,d4
    beq.s s3r_os_ucl
    cmpi.l #4,d4
    beq.s s3r_os_ucl
    tst.l d5
    bne.w s3r_pending
    bra.s s3r_base
s3r_os_ucl:
    cmpi.l #1,d5
    bne.w s3r_pending
    tst.l 32(a5)
    beq.w s3r_pending
s3r_base:
    movea.l 4(a5),a6
    move.l a6,d0
    move.l #453,d1
    bsr.w s3r_type
    tst.l d0
    beq.w s3r_pending
    cmpi.w #39,20(a6)
    bcs.w s3r_pending
    cmpi.w #1032,16(a6)
    bcs.w s3r_pending
    cmpi.w #453,18(a6)
    bcs.w s3r_pending
    bsr.w s3r_data
    tst.l d0
    beq.w s3r_pending
    cmpi.l #2,d7
    bne.s s3r_route
    ; Check allocation shape before any free. Actual extents are caller proof.
    cmpi.l #2,d6
    bne.s s3r_route
    move.l 36(a5),d0
    ifd S3A3_PAIR_WIDE
    addi.l #S3W_ALLOC,d0
    else
    addi.l #4096,d0
    endc
    bcs.w s3r_pending
    cmp.l 40(a5),d0
    bne.w s3r_pending
s3r_route:
    cmpi.l #10,d4
    beq.w s3r_dispose
    cmpi.l #9,d4
    beq.w s3r_post_release
    cmpi.l #8,d4
    beq.w s3r_release
    ; States 0,1,2,3,4,6,7. Verify identity before detaching anything.
    bsr.w s3r_lock
    moveq #1,d2
    tst.l d4
    bne.s s3r_pre_context
    moveq #0,d2
s3r_pre_context:
    bsr.w s3r_context
    tst.l d0
    beq.w s3r_unlock_pending
    cmpi.l #2,d7
    beq.s s3r_closed_detach
    movea.l 16(a5),a0
    cmpi.l #3,d4
    beq.s s3r_detach
    cmpi.l #4,d4
    beq.s s3r_detach
    tst.l 20(a0)
    bne.w s3r_unlock_pending
    bra.s s3r_mark_detached
s3r_detach:
    move.l 32(a5),d0
    beq.w s3r_unlock_pending
    cmp.l 20(a0),d0
    bne.w s3r_unlock_pending
    clr.l 20(a0)
s3r_mark_detached:
    tst.l d4
    beq.s s3r_rebuild
    move.l #7,(a5)
s3r_rebuild:
    bsr.w s3r_unlock
    movea.l 8(a5),a6
    movea.l 12(a5),a0
    jsr -378(a6)                ; MakeScreen, V39 result
    tst.l d0
    bne.w s3r_pending
    jsr -390(a6)                ; RethinkDisplay
    tst.l d0
    bne.w s3r_pending
    movea.l 4(a5),a6
    bra.s s3r_fence_detach
s3r_closed_detach:
    ; The caller proved actual OS consumption; never follow freed UCL.
    tst.l d5
    beq.s s3r_closed_mark
    clr.l 32(a5)
s3r_closed_mark:
    tst.l d4
    beq.s s3r_closed_unlock
    move.l #7,(a5)
s3r_closed_unlock:
    bsr.w s3r_unlock
s3r_fence_detach:
    bsr.w s3r_two_frames
    bsr.w s3r_lock
    moveq #1,d2
    tst.l d4
    bne.s s3r_detached_context
    moveq #0,d2
s3r_detached_context:
    bsr.w s3r_context
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_off_view
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_scan
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_ucl_guard
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_unlock
    ; Only exact caller-owned detached intermediate list, after proof.
    move.l 32(a5),d0
    beq.s s3r_ucl_done
    movea.l d0,a0
    move.l 4(a0),d0
    beq.s s3r_free_header
    movea.l d0,a0
    jsr -546(a6)
s3r_free_header:
    movea.l 32(a5),a1
    moveq #12,d0
    movea.l 4.w,a6
    jsr -210(a6)
    clr.l 32(a5)
    movea.l 4(a5),a6
s3r_ucl_done:
    tst.l d4
    beq.w s3r_mark_off
    move.l #8,(a5)
s3r_release:
    ; No double free after a void FreeSprite result. Guard owned bit,
    ; table, descriptor, blank copinit, detached active list once more.
    bsr.w s3r_lock
    tst.l 32(a5)
    bne.w s3r_unlock_pending
    moveq #1,d2
    bsr.w s3r_context
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_off_view
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_scan
    tst.l d0
    beq.w s3r_unlock_pending
    move.l #9,(a5)
    bsr.w s3r_unlock
    moveq #1,d0
    jsr -414(a6)                ; FreeSprite(1) only, may renegotiate width
s3r_post_release:
    bsr.w s3r_two_frames
    bsr.w s3r_lock
    moveq #2,d2
    bsr.w s3r_context
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_off_view
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_scan
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_unlock
s3r_mark_off:
    move.l #10,(a5)
    cmpi.l #2,d7
    bne.w s3r_yes
s3r_dispose:
    ; Keep DMA allocations for the entire live screen lifetime.
    ; Only closed proof permits freeing. No access to closed Screen/VP.
    bsr.w s3r_lock
    tst.l 32(a5)
    bne.w s3r_unlock_pending
    moveq #2,d2
    bsr.w s3r_context
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_scan
    tst.l d0
    beq.w s3r_unlock_pending
    bsr.w s3r_unlock
    movea.l 20(a5),a2
    jsr -1032(a6)               ; FreeSpriteData on exact owned ExtSprite
    clr.l 20(a5)
    clr.l 24(a5)
    movea.l 4.w,a6
    movea.l 36(a5),a1
    ifd S3A3_PAIR_WIDE
    move.l #S3W_ALLOC,d0
    else
    move.l #4096,d0
    endc
    cmpi.l #2,d6
    bne.s s3r_free_first
    add.l d0,d0
s3r_free_first:
    jsr -210(a6)
    clr.l 36(a5)
    cmpi.l #2,d6
    beq.s s3r_free_done
    movea.l 40(a5),a1
    ifd S3A3_PAIR_WIDE
    move.l #S3W_ALLOC,d0
    else
    move.l #4096,d0
    endc
    jsr -210(a6)
s3r_free_done:
    clr.l 40(a5)
    clr.l 12(a5)
    clr.l 16(a5)
    clr.l 44(a5)
    clr.l 48(a5)
    clr.l 52(a5)
    move.l #11,(a5)
s3r_yes:
    moveq #1,d0
    bra.s s3r_out
s3r_unlock_pending:
    bsr.w s3r_unlock
s3r_pending:
    move.l #-211,d0
    bra.s s3r_out
s3r_no:
    moveq #0,d0
s3r_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3r_lock:
    movem.l d0-d1/a0-a1/a6,-(sp)
    movea.l 4.w,a6
    jsr -132(a6)
    movem.l (sp)+,d0-d1/a0-a1/a6
    rts
s3r_unlock:
    movem.l d0-d1/a0-a1/a6,-(sp)
    movea.l 4.w,a6
    jsr -138(a6)
    movem.l (sp)+,d0-d1/a0-a1/a6
    rts
s3r_two_frames:
    jsr -270(a6)
    jsr -270(a6)
    rts

; D0 address D1 length, intersected TypeOfMem flags. No extent invention.
s3r_type:
    movem.l d1-d3/a0-a1/a6,-(sp)
    tst.l d0
    beq.s s3r_type_no
    btst #0,d0
    bne.s s3r_type_no
    tst.l d1
    beq.s s3r_type_no
    move.l d0,d2
    move.l d0,d3
    subq.l #1,d1
    add.l d1,d3
    bcs.s s3r_type_no
    movea.l 4.w,a6
    movea.l d2,a1
    jsr -534(a6)
    tst.l d0
    beq.s s3r_type_no
    move.l d0,d2
    movea.l d3,a1
    jsr -534(a6)
    and.l d2,d0
    bra.s s3r_type_out
s3r_type_no:
    moveq #0,d0
s3r_type_out:
    movem.l (sp)+,d1-d3/a0-a1/a6
    rts

; Exact detached allocations. No writes. Caller also proves no overlap
; with receipt, library, stack, screen and other live allocations.
s3r_data:
    movem.l d1-d3/a0,-(sp)
    move.l 20(a5),d0
    moveq #16,d1
    bsr.w s3r_type
    tst.l d0
    beq.w s3r_data_no
    movea.l 20(a5),a0
    move.l 24(a5),d0
    cmp.l (a0),d0
    bne.w s3r_data_no
    cmpi.w #16,4(a0)
    bne.w s3r_data_no
    ifd S3A3_PAIR_WIDE
    cmpi.w #S3W_WORDS,12(a0)
    else
    cmpi.w #1,12(a0)
    endc
    bne.w s3r_data_no
    ifd S3A3_PAIR_WIDE
    move.l d0,d1
    andi.l #S3W_ALIGN_MASK,d1
    bne.w s3r_data_no
    move.l #S3W_BYTES,d1
    else
    moveq #72,d1
    endc
    bsr.w s3r_type
    btst #1,d0
    beq.s s3r_data_no
    ifd S3A3_PAIR_WIDE
    move.l 36(a5),d0
    or.l 40(a5),d0
    andi.l #S3W_ALIGN_MASK,d0
    bne.w s3r_data_no
    endc
    move.l 36(a5),d0
    ifd S3A3_PAIR_WIDE
    move.l #S3W_ALLOC,d1
    else
    move.l #4096,d1
    endc
    bsr.w s3r_type
    btst #1,d0
    beq.s s3r_data_no
    move.l 40(a5),d0
    bsr.w s3r_type
    btst #1,d0
    beq.s s3r_data_no
    move.l 36(a5),d0
    move.l 40(a5),d1
    cmp.l d1,d0
    bcs.s s3r_data_order
    exg d0,d1
s3r_data_order:
    ifd S3A3_PAIR_WIDE
    addi.l #S3W_ALLOC,d0
    else
    addi.l #4096,d0
    endc
    bcs.s s3r_data_no
    cmp.l d1,d0
    bhi.s s3r_data_no
    moveq #1,d0
    bra.s s3r_data_out
s3r_data_no:
    moveq #0,d0
s3r_data_out:
    movem.l (sp)+,d1-d3/a0
    rts

; D0 pointer: 1 if outside all three private DMA spans, otherwise 0.
s3r_not_private:
    movem.l d1-d2,-(sp)
    move.l d0,d1
    sub.l 36(a5),d1
    ifd S3A3_PAIR_WIDE
    cmpi.l #S3W_ALLOC,d1
    else
    cmpi.l #4096,d1
    endc
    bcs.s s3r_private_no
    move.l d0,d1
    sub.l 40(a5),d1
    ifd S3A3_PAIR_WIDE
    cmpi.l #S3W_ALLOC,d1
    else
    cmpi.l #4096,d1
    endc
    bcs.s s3r_private_no
    move.l d0,d1
    sub.l 24(a5),d1
    ifd S3A3_PAIR_WIDE
    cmpi.l #S3W_BYTES,d1
    else
    cmpi.l #72,d1
    endc
    bcs.s s3r_private_no
    moveq #1,d0
    bra.s s3r_private_out
s3r_private_no:
    moveq #0,d0
s3r_private_out:
    movem.l (sp)+,d1-d2
    rts

; D2=0 vacant before Get, 1 exact owned reservation, 2 post-release.
; D7=1 live private head, 2 closed (never dereference old screen/VP).
s3r_context:
    movem.l d1-d7/a0-a4,-(sp)
    move.l 28(a5),d3
    move.l d3,d0
    andi.l #$ffffff03,d0
    bne.w s3r_ctx_no
    ori.b #1,d3
    cmpi.l #1,d2
    bne.s s3r_ctx_mask
    ori.b #2,d3
s3r_ctx_mask:
    cmp.b 166(a6),d3
    bne.w s3r_ctx_no
    cmpi.b #1,448(a6)
    bne.w s3r_ctx_no
    move.w 444(a6),d4
    move.w 446(a6),d5
    ifd S3A3_PAIR_WIDE
    cmpi.w #S3W_WORDS,d4
    beq.s s3r_wide_target
    ; Owned 1 or remaining hard channels require target width.
    cmpi.l #1,d2
    beq.w s3r_ctx_no
    tst.l 28(a5)
    bne.w s3r_ctx_no
    cmpi.w #1,d4
    bne.s s3r_wide_old32
    tst.w d5
    bne.w s3r_ctx_no
    bra.s s3r_ctx_table
s3r_wide_old32:
    tst.b 237(a6)
    beq.w s3r_ctx_no
    cmpi.w #2,d4
    bne.s s3r_wide_old64
    cmpi.w #4,d5
    beq.s s3r_ctx_table
    cmpi.w #8,d5
    bne.w s3r_ctx_no
    bra.s s3r_ctx_table
s3r_wide_old64:
    cmpi.w #4,d4
    bne.w s3r_ctx_no
    cmpi.b #3,237(a6)
    bne.w s3r_ctx_no
    cmpi.w #12,d5
    bne.w s3r_ctx_no
    bra.s s3r_ctx_table
s3r_wide_target:
    ifd S3A3_PAIR_WIDE64
    cmpi.b #3,237(a6)
    bne.w s3r_ctx_no
    cmpi.w #12,d5
    bne.w s3r_ctx_no
    else
    tst.b 237(a6)
    beq.w s3r_ctx_no
    cmpi.w #4,d5
    beq.s s3r_ctx_table
    cmpi.w #8,d5
    bne.w s3r_ctx_no
    endc
    else
    cmpi.w #1,d4
    beq.s s3r_ctx_16
    cmpi.l #1,d2
    beq.w s3r_ctx_no
    tst.l 28(a5)
    bne.w s3r_ctx_no
    tst.b 237(a6)
    beq.w s3r_ctx_no
    cmpi.w #2,d4
    bne.s s3r_ctx_64
    cmpi.w #4,d5
    beq.s s3r_ctx_table
    cmpi.w #8,d5
    bne.w s3r_ctx_no
    bra.s s3r_ctx_table
s3r_ctx_64:
    cmpi.w #4,d4
    bne.w s3r_ctx_no
    cmpi.b #3,237(a6)
    bne.w s3r_ctx_no
    cmpi.w #12,d5
    bne.w s3r_ctx_no
    bra.s s3r_ctx_table
s3r_ctx_16:
    tst.w d5
    bne.w s3r_ctx_no
    endc
s3r_ctx_table:
    move.l 208(a6),d0
    moveq #32,d1
    bsr.w s3r_type
    tst.l d0
    beq.w s3r_ctx_no
    movea.l 208(a6),a3
    move.l (a3),d0
    beq.w s3r_ctx_no
    btst #0,d0
    bne.w s3r_ctx_no
    cmp.l 20(a5),d0
    beq.w s3r_ctx_no
    move.l 4(a3),d6
    cmpi.l #1,d2
    bne.s s3r_ctx_vacant
    movea.l 20(a5),a0
    cmpi.w #1,10(a0)
    bne.w s3r_ctx_no
    tst.l d6
    beq.s s3r_ctx_ci
    cmp.l 20(a5),d6
    bne.w s3r_ctx_no
    bra.s s3r_ctx_ci
s3r_ctx_vacant:
    tst.l d6
    bne.w s3r_ctx_no
s3r_ctx_ci:
    move.l 38(a6),d0
    move.l #192,d1
    bsr.w s3r_type
    btst #1,d0
    beq.w s3r_ctx_no
    movea.l 38(a6),a3
    cmpi.w #$1fc,28(a3)
    bne.w s3r_ctx_no
    move.w 30(a3),d0
    andi.w #$c,d0
    cmp.w d5,d0
    bne.w s3r_ctx_no
    cmpi.w #$120,88(a3)
    bne.w s3r_ctx_no
    cmpi.w #$122,92(a3)
    bne.w s3r_ctx_no
    cmpi.w #$124,96(a3)
    bne.w s3r_ctx_no
    cmpi.w #$126,100(a3)
    bne.w s3r_ctx_no
    move.w 90(a3),d0
    swap d0
    move.w 94(a3),d0
    bsr.w s3r_not_private
    tst.l d0
    beq.w s3r_ctx_no
    move.w 98(a3),d0
    swap d0
    move.w 102(a3),d0
    lea 176(a3),a0
    cmp.l a0,d0
    beq.s s3r_ctx_view
    cmpi.l #1,d2
    bne.w s3r_ctx_no
    tst.l d6
    beq.w s3r_ctx_no
    cmp.l 24(a5),d0
    bne.w s3r_ctx_no
s3r_ctx_view:
    move.l 34(a6),d0
    moveq #18,d1
    bsr.w s3r_type
    tst.l d0
    beq.w s3r_ctx_no
    movea.l 34(a6),a0
    tst.l 8(a0)
    bne.w s3r_ctx_no
    btst #2,17(a0)
    bne.w s3r_ctx_no
    btst #2,159(a6)
    bne.w s3r_ctx_no
    movea.l (a0),a4
    cmpi.l #2,d7
    beq.s s3r_ctx_closed
    move.l 12(a5),d0
    moveq #86,d1
    bsr.w s3r_type
    tst.l d0
    beq.w s3r_ctx_no
    movea.l 12(a5),a0
    lea 44(a0),a0
    cmpa.l 16(a5),a0
    bne.w s3r_ctx_no
    cmpa.l a0,a4
    bne.w s3r_ctx_no
    cmpi.w #320,24(a4)
    bne.w s3r_ctx_no
    cmpi.w #256,26(a4)
    bne.w s3r_ctx_no
    btst #5,32(a4)
    bne.w s3r_ctx_no
    move.l 8(a5),d0
    moveq #22,d1
    bsr.w s3r_type
    tst.l d0
    beq.w s3r_ctx_no
    movea.l 8(a5),a0
    cmpi.w #39,20(a0)
    bcs.w s3r_ctx_no
    cmpi.w #390,16(a0)
    bcs.w s3r_ctx_no
    bra.s s3r_ctx_yes
s3r_ctx_closed:
    ; Refuse if old viewport still occurs anywhere in active chain.
    ; A bounded read-only corroboration, not proof of CloseScreen itself.
    moveq #15,d6
s3r_ctx_chain:
    move.l a4,d0
    beq.s s3r_ctx_yes
    cmp.l 16(a5),d0
    beq.s s3r_ctx_no
    moveq #42,d1
    bsr.w s3r_type
    tst.l d0
    beq.s s3r_ctx_no
    movea.l (a4),a4
    dbra d6,s3r_ctx_chain
    move.l a4,d0
    bne.s s3r_ctx_no
s3r_ctx_yes:
    moveq #1,d0
    bra.s s3r_ctx_out
s3r_ctx_no:
    moveq #0,d0
s3r_ctx_out:
    movem.l (sp)+,d1-d7/a0-a4
    rts

s3r_off_view:
    cmpi.l #2,d7
    beq.s s3r_off_yes
    movea.l 16(a5),a0
    tst.l 20(a0)
    bne.s s3r_off_no
s3r_off_yes:
    moveq #1,d0
    rts
s3r_off_no:
    moveq #0,d0
    rts

; Detached UCL exact single block. Partial CINIT accepted only all-null.
; Never follow unknown extension chains or free an inconsistent header.
s3r_ucl_guard:
    move.l 32(a5),d0
    beq.s s3r_ucl_yes
    moveq #12,d1
    bsr.w s3r_type
    tst.l d0
    beq.s s3r_ucl_no
    movea.l 32(a5),a0
    tst.l (a0)
    bne.s s3r_ucl_no
    move.l 4(a0),d0
    cmp.l 8(a0),d0
    bne.s s3r_ucl_no
    tst.l d0
    beq.s s3r_ucl_yes
    moveq #36,d1
    bsr.w s3r_type
    tst.l d0
    beq.s s3r_ucl_no
    movea.l 4(a0),a0
    tst.l (a0)
    bne.s s3r_ucl_no
    cmpi.w #12,30(a0)
    bne.s s3r_ucl_no
    move.l 12(a0),d0
    moveq #72,d1
    bsr.w s3r_type
    tst.l d0
    beq.s s3r_ucl_no
s3r_ucl_yes:
    moveq #1,d0
    rts
s3r_ucl_no:
    moveq #0,d0
    rts

; Actual selected progressive LOF: no pair0/1 MOVE whatsoever after
; detach, no SKIP/jumps, all FMODE witnesses agree, bounded end marker.
; Other sprite streams cannot alias our allocations by caller proof.
; Residual gb_SHFlist ignored only for progressive View/Gfx.
s3r_scan:
    movem.l d1-d7/a0-a4,-(sp)
    movea.l 34(a6),a4
    move.l 4(a4),d0
    moveq #10,d1
    bsr.w s3r_type
    tst.l d0
    beq.w s3r_scan_no
    movea.l 4(a4),a3
    tst.l (a3)
    bne.w s3r_scan_no
    move.l 4(a3),d0
    cmp.l 50(a6),d0
    bne.w s3r_scan_no
    movea.l d0,a2
    moveq #0,d6
    move.w 8(a3),d6
    beq.w s3r_scan_no
    cmpi.l #8192,d6
    bhi.w s3r_scan_no
    move.l d6,d1
    lsl.l #2,d1
    bsr.w s3r_type
    btst #1,d0
    beq.w s3r_scan_no
    movea.l a2,a1
    moveq #0,d5
    move.w 446(a6),d4
s3r_scan_loop:
    move.l (a1)+,d0
    cmpi.l #$fffffffe,d0
    beq.s s3r_scan_end
    move.l d0,d1
    swap d1
    btst #0,d1
    beq.s s3r_scan_move
    btst #0,d0
    bne.s s3r_scan_no
    bra.s s3r_scan_next
s3r_scan_move:
    andi.w #$1fe,d1
    cmpi.w #$80,d1
    bcs.s s3r_scan_pair
    cmpi.w #$8a,d1
    bls.s s3r_scan_no
s3r_scan_pair:
    cmpi.w #$120,d1
    bcs.s s3r_scan_mode
    cmpi.w #$126,d1
    bls.s s3r_scan_no
    cmpi.w #$140,d1
    bcs.s s3r_scan_mode
    cmpi.w #$14e,d1
    bls.s s3r_scan_no
s3r_scan_mode:
    cmpi.w #$1fc,d1
    bne.s s3r_scan_next
    andi.w #$c,d0
    cmp.w d4,d0
    bne.s s3r_scan_no
    moveq #1,d5
s3r_scan_next:
    subq.l #1,d6
    bne.s s3r_scan_loop
    bra.s s3r_scan_no
s3r_scan_end:
    tst.l d5
    beq.s s3r_scan_no
    cmpa.l 34(a6),a4
    bne.s s3r_scan_no
    cmpa.l 4(a4),a3
    bne.s s3r_scan_no
    tst.l 8(a4)
    bne.s s3r_scan_no
    cmpa.l 4(a3),a2
    bne.s s3r_scan_no
    cmpa.l 50(a6),a2
    bne.s s3r_scan_no
    moveq #1,d0
    bra.s s3r_scan_out
s3r_scan_no:
    moveq #0,d0
s3r_scan_out:
    movem.l (sp)+,d1-d7/a0-a4
    rts
