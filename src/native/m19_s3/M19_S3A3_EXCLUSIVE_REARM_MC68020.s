; AGA_NATIVE_MIN_CPU: MC68020
; Private retained-pair rearm, exact qualified mixed-acquire parent
; 7d67c376b0807912ac59a8fba53a2a1216c063ca831a9533261c73fbacc5be2b.
; No new token. Existing low relay: private op8, same owner/width/mask
; ABI; A1 is ignored for op8. Other operations tail-call old adapter.
; Same four pinned CHIP streams and neutral descriptor/data, fresh UCL.
; V40 progressive same-screen, no DB, no other producer, exact off scan,
; two checked VBL advances, stable selected-list and generation identity.
; Reuse source-linked owner Get1/cursor/calibrate/fuse/adopt and lease.
; The old hidden front becomes new bank A; no stream write or free here.
; OOM with intact off proof: clean refusal. After uncertain effect:
; sticky -211, retain journal/resources, never blind rollback.
; Public Show after Pair10 remains refused until this private delta
; is qualified. No physical DMA certification is implied.

RR_PAIR equ 1676
RR_W equ 1732
RR_CTL equ 1796
RR_VG equ 1828
RR_SG equ 1832
RR_READY equ 1836
RR_GFX equ 1840
RR_J equ 1844

s3x_rr_entry:
    cmpi.l #8,d0
    bne.l RR_OLD_LOW
    movem.l d1-d7/a0-a6,-(sp)
    lea -28(sp),sp
    movea.l sp,a2
    movea.l a0,a4
    move.l d1,d7
    move.l d3,d5
    moveq #10,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_rr_out
    cmpi.l #10,RR_PAIR(a4)
    bne.w s3x_rr_no
    cmp.l RR_J(a4),d7
    bne.w s3x_rr_no
    bsr.l i3c16_s3f_lock
    bsr.w s3x_rr_raw
    cmpi.l #1,d0
    bne.w s3x_rr_unlock_no
    movea.l RR_GFX(a4),a6
    move.l 472(a6),(a2)
    move.l 34(a6),4(a2)
    move.l 38(a6),8(a2)
    move.l 50(a6),12(a2)
    move.l 208(a6),16(a2)
    movea.l 34(a6),a0
    move.l 4(a0),20(a2)
    movea.l 4(a0),a0
    moveq #0,d0
    move.w 8(a0),d0
    move.l d0,24(a2)
    bsr.l i3c16_s3f_unlock
    move.l 500(a6),d6
    moveq #1,d4
s3x_rr_wait:
    movea.l RR_GFX(a4),a6
    jsr -270(a6)
    bsr.w s3x_rr_match
    cmpi.l #1,d0
    bne.w s3x_rr_no
    movea.l RR_GFX(a4),a6
    move.l 500(a6),d0
    move.l d0,d1
    sub.l d6,d1
    beq.w s3x_rr_no
    cmpi.l #16,d1
    bhi.w s3x_rr_no
    move.l d0,d6
    dbra d4,s3x_rr_wait
    ; No allocation or OS call has escaped the old receipt yet.
    bset #7,RR_J(a4)
    movea.l 4.w,a6
    moveq #12,d0
    move.l #$10001,d1
    jsr -198(a6)
    move.l d0,RR_PAIR+32(a4)
    beq.w s3x_rr_oom
    moveq #12,d1
    bsr.l s3x_ow_new_span
    tst.l d0
    beq.w s3x_rr_pending
    move.l RR_PAIR+32(a4),d0
    moveq #12,d1
    move.l RR_PAIR+20(a4),d2
    moveq #16,d3
    bsr.l s3x_ow_disjoint
    tst.l d0
    beq.w s3x_rr_pending
    move.l RR_PAIR+32(a4),d0
    moveq #12,d1
    move.l RR_PAIR+24(a4),d2
    move.l d7,d3
    lsr.l #2,d3
    mulu.w #18,d3
    bsr.l s3x_ow_disjoint
    tst.l d0
    beq.w s3x_rr_pending
    movea.l RR_PAIR+32(a4),a0
    move.l (a0),d0
    or.l 4(a0),d0
    or.l 8(a0),d0
    bne.w s3x_rr_pending
    bsr.l i3c16_s3f_lock
    bsr.w s3x_rr_same
    cmpi.l #1,d0
    bne.w s3x_rr_unlock_pending
    ; Rename the retained banks, never move/copy their contents.
    tst.l RR_CTL+24(a4)
    beq.s s3x_rr_epoch
    move.l RR_CTL+8(a4),d0
    move.l RR_CTL+12(a4),d1
    move.l RR_CTL+16(a4),RR_CTL+8(a4)
    move.l RR_CTL+20(a4),RR_CTL+12(a4)
    move.l d0,RR_CTL+16(a4)
    move.l d1,RR_CTL+20(a4)
s3x_rr_epoch:
    clr.l RR_PAIR(a4)
    clr.l RR_PAIR+44(a4)
    clr.l RR_PAIR+48(a4)
    clr.l RR_PAIR+52(a4)
    clr.l RR_CTL(a4)
    clr.l RR_CTL+24(a4)
    clr.l RR_CTL+28(a4)
    clr.l RR_VG(a4)
    clr.l RR_SG(a4)
    clr.l RR_READY(a4)
    lea RR_W(a4),a0
    moveq #15,d0
s3x_rr_clear_w:
    clr.l (a0)+
    dbra d0,s3x_rr_clear_w
    bsr.l i3c16_s3f_unlock

    ; Same source-linked steps as the qualified owner. Retained
    ; neutral descriptor has not been freed, and Get1 starts vacant.
    moveq #1,d0
    moveq #0,d6
    bsr.l s3x_ow_pair_call
    cmpi.l #1,d0
    bne.w s3x_rr_pending
    movea.l 1668(a4),a6
    movea.l 1664(a4),a0
    movea.l (a3),a1
    moveq #16,d0
    moveq #16,d1
    moveq #0,d2
    moveq #0,d3
    jsr -270(a6)
    movea.l RR_GFX(a4),a6
    jsr -270(a6)
    jsr -270(a6)
    movea.l 456(a5),a2
    bsr.l s3x_ow_cursor
    tst.l d0
    beq.w s3x_rr_pending
    moveq #2,d0
    moveq #0,d6
    bsr.l s3x_ow_pair_call
    cmpi.l #1,d0
    bne.w s3x_rr_pending
    cmpi.l #44,RR_PAIR+44(a4)
    bne.w s3x_rr_pending
    moveq #1,d0
    moveq #2,d6
    bsr.l s3x_ow_pair_call
    cmpi.l #1,d0
    bne.w s3x_rr_pending
    moveq #3,d0
    moveq #0,d6
    bsr.l s3x_ow_pair_call
    cmpi.l #1,d0
    bne.w s3x_rr_pending
    moveq #0,d0
    moveq #1,d6
    bsr.l s3x_ow_context_call
    cmpi.l #1,d0
    bne.w s3x_rr_pending
    moveq #0,d0
    moveq #1,d1
    bsr.l s3x_ow_swap_call
    cmpi.l #1,d0
    bne.w s3x_rr_pending
    move.l d7,RR_J(a4)
    movea.l a4,a0
    moveq #0,d0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_rr_pending
    movea.l a4,a0
    moveq #0,d0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l AGSP_S3A3_LEASE
    cmpi.l #1,d0
    bne.w s3x_rr_pending
    bra.w s3x_rr_out
s3x_rr_oom:
    bsr.w s3x_rr_match
    cmpi.l #1,d0
    bne.s s3x_rr_pending
    move.l d7,RR_J(a4)
    bra.s s3x_rr_no
s3x_rr_unlock_no:
    bsr.l i3c16_s3f_unlock
s3x_rr_no:
    moveq #0,d0
    bra.s s3x_rr_out
s3x_rr_unlock_pending:
    bsr.l i3c16_s3f_unlock
s3x_rr_pending:
    bset #7,RR_J(a4)
    move.l #-211,d0
s3x_rr_out:
    lea 28(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Match the actual selected producer identities, not the freed UCL.
s3x_rr_match:
    bsr.l i3c16_s3f_lock
    bsr.w s3x_rr_same
    bsr.l i3c16_s3f_unlock
    rts
s3x_rr_same:
    bsr.w s3x_rr_raw
    cmpi.l #1,d0
    bne.s s3x_rr_same_out
    movea.l RR_GFX(a4),a6
    move.l (a2),d0
    cmp.l 472(a6),d0
    bne.s s3x_rr_same_no
    move.l 4(a2),d0
    cmp.l 34(a6),d0
    bne.s s3x_rr_same_no
    move.l 8(a2),d0
    cmp.l 38(a6),d0
    bne.s s3x_rr_same_no
    move.l 12(a2),d0
    cmp.l 50(a6),d0
    bne.s s3x_rr_same_no
    move.l 16(a2),d0
    cmp.l 208(a6),d0
    bne.s s3x_rr_same_no
    movea.l 34(a6),a0
    move.l 20(a2),d0
    cmp.l 4(a0),d0
    bne.s s3x_rr_same_no
    movea.l 4(a0),a0
    move.l 24(a2),d0
    cmp.w 8(a0),d0
    bne.s s3x_rr_same_no
    moveq #1,d0
s3x_rr_same_out:
    rts
s3x_rr_same_no:
    moveq #0,d0
    rts

; Called under Forbid after the full retired typed audit, with no OS
; mutation. Use the same retired context, LOF and P12 startup routines,
; not a new inference from two WaitTOFs. Read-only until epoch commit.
s3x_rr_raw:
    movem.l d1-d7/a0-a6,-(sp)
    moveq #0,d4
    bsr.l s3x_ow_owner
    tst.l d0
    beq.w s3x_rr_raw_no
    bsr.l s3x_ow_cursor
    tst.l d0
    beq.w s3x_rr_raw_no
    cmpi.l #10,RR_PAIR(a4)
    bne.w s3x_rr_raw_no
    cmp.l RR_PAIR+28(a4),d5
    bne.w s3x_rr_raw_no
    tst.l RR_READY(a4)
    bne.w s3x_rr_raw_no
    tst.l 32(a2)
    bne.w s3x_rr_raw_no
    movea.l 36(a2),a0
    move.l 24(a0),d0
    andi.l #$0000e000,d0
    cmpi.l #$2000,d0
    bne.w s3x_rr_raw_no
    tst.l (a0)
    bne.w s3x_rr_raw_no
    tst.l 36(a0)
    bne.w s3x_rr_raw_no
    tst.w 44(a0)
    bne.w s3x_rr_raw_no
    bsr.l s3x_le_banks
    tst.l d0
    beq.w s3x_rr_raw_no
    move.l RR_GFX(a4),d0
    move.l #504,d1
    bsr.l i3c16_s3f_type
    tst.l d0
    beq.w s3x_rr_raw_no
    movea.l RR_GFX(a4),a6
    cmpi.w #40,20(a6)
    bne.w s3x_rr_raw_no
    cmpi.w #504,18(a6)
    bcs.w s3x_rr_raw_no
    tst.l 476(a6)
    bne.w s3x_rr_raw_no
    move.l d7,d0
    lsr.l #4,d0
    cmp.w 444(a6),d0
    bne.w s3x_rr_raw_no
    move.w $dff002,d0
    andi.w #$02a0,d0
    cmpi.w #$02a0,d0
    bne.w s3x_rr_raw_no
    move.l RR_PAIR+4(a4),d0
    cmpa.l d0,a6
    bne.w s3x_rr_raw_no
    move.l RR_PAIR+8(a4),d0
    cmp.l 4(a2),d0
    bne.w s3x_rr_raw_no
    move.l RR_PAIR+12(a4),d0
    cmp.l (a2),d0
    bne.w s3x_rr_raw_no
    cmpi.l #44,RR_PAIR+44(a4)
    bne.w s3x_rr_raw_no
    ; Context helper uses A5 pair, D2 vacant after release, D7 live
    ; screen selector, unlike the owner helper's width in D7.
    move.l d7,d6
    lea RR_PAIR(a4),a5
    moveq #2,d2
    moveq #1,d7
    cmpi.l #16,d6
    beq.s s3x_rr_16
    cmpi.l #32,d6
    beq.s s3x_rr_32
    bsr.l i3c64_s3r_context
    bra.s s3x_rr_context
s3x_rr_16:
    bsr.l i3c16_s3r_context
    bra.s s3x_rr_context
s3x_rr_32:
    bsr.l i3c32_s3r_context
s3x_rr_context:
    tst.l d0
    beq.w s3x_rr_raw_no
    move.l d6,d7
    movea.l 16(a5),a0
    tst.l 20(a0)
    bne.w s3x_rr_raw_no
    ; First tranche restricts to a single active ViewPort.
    tst.l (a0)
    bne.w s3x_rr_raw_no
    bsr.l i3c16_s3r_scan
    tst.l d0
    beq.w s3x_rr_raw_no
    movea.l 38(a6),a0
    bsr.l s3x_le_startup
    tst.l d0
    beq.w s3x_rr_raw_no
    movea.l 34(a6),a0
    movea.l 4(a0),a0
    moveq #0,d1
    move.w 8(a0),d1
    movea.l 4(a0),a0
    bsr.l s3x_le_other_ptrs
    tst.l d0
    beq.w s3x_rr_raw_no
    ; The off scanner already proves bounded CEND, no SKIP or jump.
    ; Also reject a selected-list write that disables essential DMA.
s3x_rr_dma_scan:
    move.l (a0)+,d0
    cmpi.l #$fffffffe,d0
    beq.s s3x_rr_hidden
    move.l d0,d2
    swap d2
    btst #0,d2
    bne.s s3x_rr_dma_next
    andi.w #$1fe,d2
    cmpi.w #$96,d2
    bne.s s3x_rr_dma_next
    btst #15,d0
    bne.s s3x_rr_dma_next
    andi.w #$02a0,d0
    bne.w s3x_rr_raw_no
s3x_rr_dma_next:
    subq.l #1,d1
    bne.s s3x_rr_dma_scan
    bra.w s3x_rr_raw_no
s3x_rr_hidden:
    move.l #4096,d6
    cmpi.l #64,d7
    bne.s s3x_rr_hidden_size
    move.l #8192,d6
s3x_rr_hidden_size:
    lsr.l #2,d6
    subq.l #1,d6
    movea.l 36(a5),a0
    movea.l 40(a5),a1
    move.l d6,d0
s3x_rr_hidden_loop:
    tst.l (a0)+
    bne.s s3x_rr_raw_no
    tst.l (a1)+
    bne.s s3x_rr_raw_no
    dbra d0,s3x_rr_hidden_loop
    moveq #1,d0
    bra.s s3x_rr_raw_out
s3x_rr_raw_no:
    moveq #0,d0
s3x_rr_raw_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
