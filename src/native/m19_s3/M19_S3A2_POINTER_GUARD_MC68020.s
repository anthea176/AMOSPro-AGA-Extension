; AGA_NATIVE_MIN_CPU: MC68020
; S3a.2 P2b: private V39+ channel-1 pre-Get guard and guarded Get.
; Source-based on audited graphics V39/V40 simplesprites.asm and gfxbase.i.
; V39 is the API minimum, not a ceiling. Check extent, LVOs and context
; for every version. A later major alone is not a reason to refuse.
; No private IntuitionBase offsets, no dereference of foreign sprite 0.
; Scope: standard Intuition soft sprite protocol, live pinned Gfx/VP,
; private named registry held, no hostile OS patches or foreign direct DMA.
; Guard: A0 GfxBase, A1 expected ViewPort, D0 width in pixels.
; Caller excludes task-level republishing (Forbid). D0=7 when OS
; presence, channel1 vacancy and same width are corroborated; else 0.
; Also require pair0 front priority and palette base mapping in actual
; bounded Copper lists. Caller separately checks exact RGB via GET only
; before OR'ing bit3. No claim of safety from a synthetic D6 alone.
; Preserve D1-D7/A0-A6. Uses qualified s2d_c_span (TypeOfMem endpoints).
; Guarded Get: A3 full pinned private receipt, A1 exact tag list,
; A2 owned detached blank, A6 GfxBase. D0 OS result, D1=1 if no Get
; attempted, D1=0 if attempted. Preserves D2-D7/A0-A6.
; Forbid across final guard and equal-width Get only; no wait, no
; width change, no semaphore acquisition on this audited V39/V40 path.
; Caller retains the original sticky outcome and retirement checks.

S3A2_GFX_SIZE equ 453
S3A2_VIEW equ 34
S3A2_CI equ 38
S3A2_LOF equ 50
S3A2_SHF equ 54
S3A2_MODES equ 158
S3A2_RESERVED equ 166
S3A2_TABLE equ 208
S3A2_MEMTYPE equ 237
S3A2_WIDTH equ 444
S3A2_FMODE equ 446
S3A2_SOFT equ 448
S3A2_DISABLED equ 452

AGSP_S3A2_POINTER_PROOF:
    movem.l d2-d3,-(sp)
    moveq #1,d2
    moveq #0,d3
    bsr.w s3a2_pg_common
    movem.l (sp)+,d2-d3
    rts

; A0 exact pinned channel-1 receipt, A6 pinned GfxBase.
; State 0 = vacant, 5 = reserved and not yet shown,
; 31 = published. The caller has validated the full named registry,
; including all owned extents and their allocation provenance.
; Return 7 or 0, preserve all other registers. Caller holds Forbid.
AGSP_S3A2_POINTER_RECEIPT:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a3
    movea.l a6,a5
    moveq #95,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_pr_no
    cmpa.l (a3),a5
    bne.w s3a2_pr_no
    cmpi.l #1,20(a3)
    bne.w s3a2_pr_no
    cmpi.l #2,16(a3)
    bne.w s3a2_pr_no
    move.l 8(a3),d0
    or.l 56(a3),d0
    or.l 76(a3),d0
    or.l 84(a3),d0
    bne.w s3a2_pr_no
    moveq #1,d2
    moveq #0,d3
    move.l 24(a3),d0
    beq.w s3a2_pr_common
    moveq #3,d2
    cmpi.l #5,d0
    beq.w s3a2_pr_common
    cmpi.l #31,d0
    bne.w s3a2_pr_no
    move.l 52(a3),d3
    beq.w s3a2_pr_no
    movea.l d3,a4
    movea.l a4,a0
    moveq #15,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_pr_no
    cmpi.w #1,10(a4)
    bne.w s3a2_pr_no
    move.l 60(a3),d7
    beq.w s3a2_pr_no
    cmpi.l #256,d7
    bhi.w s3a2_pr_no
    cmp.w 4(a4),d7
    bne.w s3a2_pr_no
    move.l 12(a3),d4
    cmpi.l #16,d4
    beq.w s3a2_pr_width
    cmpi.l #32,d4
    beq.w s3a2_pr_width
    cmpi.l #64,d4
    bne.w s3a2_pr_no
s3a2_pr_width:
    lsr.l #4,d4
    cmp.w 12(a4),d4
    bne.w s3a2_pr_no
    movea.l (a4),a0
    move.l d4,d1
    add.l d1,d1
    move.l a0,d0
    subq.l #1,d1
    and.l d1,d0
    bne.w s3a2_pr_no
    move.l d7,d0
    addq.l #2,d0
    mulu.w d4,d0
    lsl.l #2,d0
    subq.l #1,d0
    bsr.w s2d_c_span
    btst #1,d0
    beq.w s3a2_pr_no
    btst #7,3(a0)
    bne.w s3a2_pr_no
    move.l d4,d0
    add.l d0,d0
    btst #7,1(a0,d0.l)
    bne.w s3a2_pr_no
s3a2_pr_common:
    movea.l a5,a0
    movea.l 36(a3),a1
    move.l 12(a3),d0
    bsr.w s3a2_pg_common
    tst.l d0
    beq.w s3a2_pr_no
    move.l 40(a3),d0
    cmp.l S3A2_VIEW(a5),d0
    bne.w s3a2_pr_no
    move.l 44(a3),d0
    cmp.l S3A2_CI(a5),d0
    bne.w s3a2_pr_no
    move.l 48(a3),d0
    cmp.l S3A2_TABLE(a5),d0
    bne.w s3a2_pr_no
    move.l 88(a3),d0
    cmp.l S3A2_LOF(a5),d0
    bne.w s3a2_pr_no
    move.l 92(a3),d0
    cmp.l S3A2_SHF(a5),d0
    bne.w s3a2_pr_no
    moveq #7,d0
    bra.w s3a2_pr_return
s3a2_pr_no:
    moveq #0,d0
s3a2_pr_return:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D2 expected reservation bits 0/1; D3 exact table1 descriptor or 0.
; D3 nonzero only from the validated owned receipt above.
s3a2_pg_common:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5
    movea.l a1,a4
    move.l d0,d4
    cmpi.l #16,d4
    beq.w s3a2_pg_width
    cmpi.l #32,d4
    beq.w s3a2_pg_width
    cmpi.l #64,d4
    bne.w s3a2_pg_no
s3a2_pg_width:
    lsr.l #4,d4
    movea.l a5,a0
    moveq #21,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_pg_no
    cmpi.w #39,20(a5)
    bcs.w s3a2_pg_no
    cmpi.w #S3A2_GFX_SIZE,18(a5)
    bcs.w s3a2_pg_no
    cmpi.w #1032,16(a5)
    bcs.w s3a2_pg_no
    move.l #S3A2_GFX_SIZE-1,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_pg_no
    bsr.w s3a2_pg_masks
    tst.l d0
    beq.w s3a2_pg_no
    movea.l S3A2_TABLE(a5),a3
    movea.l a3,a0
    moveq #31,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_pg_no
    ; OS soft reservation must have a published even pointer. Never
    ; follow the foreign descriptor; no odd neighbour may be published.
    move.l (a3),d0
    beq.w s3a2_pg_no
    btst #0,d0
    bne.w s3a2_pg_no
    cmp.l 4(a3),d3
    bne.w s3a2_pg_no
    cmp.l d3,d0
    beq.w s3a2_pg_no
    movea.l S3A2_CI(a5),a2
    movea.l a2,a0
    move.l #191,d0
    bsr.w s2d_c_span
    btst #1,d0
    beq.w s3a2_pg_no
    cmpi.w #$1fc,28(a2)
    bne.w s3a2_pg_no
    move.w 30(a2),d7
    andi.w #$000c,d7
    cmp.w S3A2_FMODE(a5),d7
    bne.w s3a2_pg_no
    cmpi.w #$120,88(a2)
    bne.w s3a2_pg_no
    cmpi.w #$122,92(a2)
    bne.w s3a2_pg_no
    cmpi.w #$124,96(a2)
    bne.w s3a2_pg_no
    cmpi.w #$126,100(a2)
    bne.w s3a2_pg_no
    bsr.w s3a2_pg_slot
    tst.l d0
    beq.w s3a2_pg_no
    ; The active head must be our pinned private ViewPort. Intuition
    ; can retain other ViewPorts behind it (S2c-E1 / actual V40.24).
    ; Validate the bounded chain without writing foreign structures.
    ; The merged selectable Copper streams below, not Next==NULL,
    ; are the authority for actual channel-1 DMA/mapping interference.
    movea.l S3A2_VIEW(a5),a6
    movea.l a6,a0
    moveq #17,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_pg_no
    cmpa.l (a6),a4
    bne.w s3a2_pg_no
    movea.l a4,a0
    moveq #40,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_pg_no
    bsr.w s3a2_pg_vp_chain
    tst.l d0
    beq.w s3a2_pg_no
    tst.l 12(a4)
    bne.w s3a2_pg_no
    tst.l 20(a4)
    bne.w s3a2_pg_no
    cmpi.w #320,24(a4)
    bne.w s3a2_pg_no
    cmpi.w #256,26(a4)
    bne.w s3a2_pg_no
    cmpi.w #$5000,32(a4)
    bne.w s3a2_pg_no
    moveq #0,d5
    move.b 34(a4),d5
    andi.w #$003f,d5
    move.l d5,d0
    andi.w #7,d0
    cmpi.w #4,d0
    bne.w s3a2_pg_no
    move.l d5,d0
    lsr.w #3,d0
    cmpi.w #1,d0
    bcs.w s3a2_pg_no
    cmpi.w #4,d0
    bhi.w s3a2_pg_no
    ; LoadView may retain gb_SHFlist when View.SHFCprList is NULL.
    ; Progressive VBlank selects LOF only: the residual SHF is not
    ; a DMA witness. Do not read it. Missing SHF with LACE refuses.
    movea.l 4(a6),a0
    move.l S3A2_LOF(a5),d6
    bsr.w s3a2_pg_list
    tst.l d0
    beq.w s3a2_pg_no
    move.l 8(a6),d0
    bne.w s3a2_pg_shf
    btst #2,17(a6)            ; View.Modes LACE, low byte
    bne.w s3a2_pg_no
    btst #2,S3A2_MODES+1(a5)  ; GfxBase.Modes LACE
    bne.w s3a2_pg_no
    cmp.l S3A2_LOF(a5),d6
    bne.w s3a2_pg_no
    tst.l 8(a6)
    bne.w s3a2_pg_no
    bra.w s3a2_pg_lists_done
s3a2_pg_shf:
    move.l S3A2_SHF(a5),d6
    movea.l d0,a0
    bsr.w s3a2_pg_list
    tst.l d0
    beq.w s3a2_pg_no
s3a2_pg_lists_done:
    cmpa.l S3A2_VIEW(a5),a6
    bne.w s3a2_pg_no
    cmpa.l (a6),a4
    bne.w s3a2_pg_no
    cmpa.l S3A2_CI(a5),a2
    bne.w s3a2_pg_no
    cmpa.l S3A2_TABLE(a5),a3
    bne.w s3a2_pg_no
    bsr.w s3a2_pg_slot
    tst.l d0
    beq.w s3a2_pg_no
    bsr.w s3a2_pg_masks
    tst.l d0
    beq.w s3a2_pg_no
    moveq #7,d0
    bra.w s3a2_pg_return
s3a2_pg_no:
    moveq #0,d0
s3a2_pg_return:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; A4 is the validated private head. Same bounded read-only tail
; corroboration as the B/C-qualified S2c-E1 and s2d_pub_context_now.
; D2 (reservation witness) and A0 are preserved. No foreign Sprite,
; ColorMap or Copper descriptor is followed here. The selected merged
; lists are independently checked in s3a2_pg_list, including all
; mapping writes, regardless of which ViewPort contributed them.
s3a2_pg_vp_chain:
    movem.l d2/a0,-(sp)
    movea.l a4,a0
    moveq #15,d2
s3a2_pg_vp_next:
    move.l (a0),d0
    beq.s s3a2_pg_vp_yes
    cmp.l a4,d0
    beq.s s3a2_pg_vp_no
    cmpa.l d0,a0
    beq.s s3a2_pg_vp_no
    movea.l d0,a0
    moveq #40,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.s s3a2_pg_vp_no
    dbra d2,s3a2_pg_vp_next
    tst.l (a0)
    bne.s s3a2_pg_vp_no
s3a2_pg_vp_yes:
    moveq #1,d0
    bra.s s3a2_pg_vp_return
s3a2_pg_vp_no:
    moveq #0,d0
s3a2_pg_vp_return:
    movem.l (sp)+,d2/a0
    rts

; A5 validated V39+ Gfx; D4 width in words.
s3a2_pg_masks:
    move.b S3A2_RESERVED(a5),d0
    andi.b #3,d0
    cmp.b d2,d0
    bne.w s3a2_pg_masks_no
    cmpi.b #1,S3A2_SOFT(a5)
    bne.w s3a2_pg_masks_no
    move.b S3A2_DISABLED(a5),d0
    andi.b #3,d0
    bne.w s3a2_pg_masks_no
    cmp.w S3A2_WIDTH(a5),d4
    bne.w s3a2_pg_masks_no
    cmpi.b #3,S3A2_MEMTYPE(a5)
    bhi.w s3a2_pg_masks_no
    cmpi.w #1,d4
    bne.w s3a2_pg_masks_wide
    tst.w S3A2_FMODE(a5)
    bne.w s3a2_pg_masks_no
    bra.w s3a2_pg_masks_yes
s3a2_pg_masks_wide:
    tst.b S3A2_MEMTYPE(a5)
    beq.w s3a2_pg_masks_no
    cmpi.w #4,d4
    bne.w s3a2_pg_masks_two
    cmpi.b #3,S3A2_MEMTYPE(a5)
    bne.w s3a2_pg_masks_no
    cmpi.w #12,S3A2_FMODE(a5)
    bne.w s3a2_pg_masks_no
    bra.w s3a2_pg_masks_yes
s3a2_pg_masks_two:
    cmpi.w #4,S3A2_FMODE(a5)
    beq.w s3a2_pg_masks_yes
    cmpi.w #8,S3A2_FMODE(a5)
    bne.w s3a2_pg_masks_no
s3a2_pg_masks_yes:
    moveq #1,d0
    rts
s3a2_pg_masks_no:
    moveq #0,d0
    rts

; A2 CopInit, A3 table, D3 expected slot1 descriptor (pinned or 0).
; Never dereference slot0 or an unrecognised slot1 descriptor.
s3a2_pg_slot:
    cmp.l 4(a3),d3
    bne.w s3a2_pg_slot_no
    move.l (a3),d0
    beq.w s3a2_pg_slot_no
    btst #0,d0
    bne.w s3a2_pg_slot_no
    cmp.l d3,d0
    beq.w s3a2_pg_slot_no
    move.l a2,d0
    addi.l #176,d0
    bcs.w s3a2_pg_slot_no
    tst.l d3
    beq.w s3a2_pg_slot_stream
    movea.l d3,a0
    move.l (a0),d0
s3a2_pg_slot_stream:
    cmp.w 102(a2),d0
    bne.w s3a2_pg_slot_no
    swap d0
    cmp.w 98(a2),d0
    bne.w s3a2_pg_slot_no
    moveq #1,d0
    rts
s3a2_pg_slot_no:
    moveq #0,d0
    rts

; A0 CprList, D6 active list base, D5 priority, D7 sprite FMODE.
; No jumps, no SPR1 pointer writes, no SPR1 POS/CTL/DAT/DATB writes,
; all observed BPLCON2/BPLCON4/FMODE must agree. Require all three
; witnesses before the end marker; no invented default when missing.
s3a2_pg_list:
    movem.l d1-d4/a0-a1,-(sp)
    moveq #9,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_pg_list_no
    cmp.l 4(a0),d6
    bne.w s3a2_pg_list_no
    moveq #0,d3
    move.w 8(a0),d3
    beq.w s3a2_pg_list_no
    cmpi.l #8192,d3
    bhi.w s3a2_pg_list_no
    movea.l d6,a0
    move.l d3,d0
    lsl.l #2,d0
    subq.l #1,d0
    bsr.w s2d_c_span
    btst #1,d0
    beq.w s3a2_pg_list_no
    subq.w #1,d3
    moveq #0,d4
s3a2_pg_list_loop:
    move.l (a0)+,d0
    cmpi.l #$fffffffe,d0
    beq.w s3a2_pg_list_end
    move.l d0,d1
    swap d1
    btst #0,d1
    beq.s s3a2_pg_list_move
    ; A SKIP can bypass a mapping witness. WAIT alone is admissible.
    btst #0,d0
    bne.w s3a2_pg_list_no
    bra.w s3a2_pg_list_next
s3a2_pg_list_move:
    andi.w #$01fe,d1
    cmpi.w #$88,d1
    beq.w s3a2_pg_list_no
    cmpi.w #$8a,d1
    beq.w s3a2_pg_list_no
    cmpi.w #$124,d1
    beq.w s3a2_pg_list_no
    cmpi.w #$126,d1
    beq.w s3a2_pg_list_no
    cmpi.w #$148,d1
    bcs.w s3a2_pg_list_priority
    cmpi.w #$14e,d1
    bls.w s3a2_pg_list_no
s3a2_pg_list_priority:
    cmpi.w #$104,d1
    bne.w s3a2_pg_list_palette
    andi.w #$003f,d0
    cmp.w d5,d0
    bne.w s3a2_pg_list_no
    bset #0,d4
    bra.w s3a2_pg_list_next
s3a2_pg_list_palette:
    cmpi.w #$10c,d1
    bne.w s3a2_pg_list_fmode
    cmpi.b #$11,d0
    bne.w s3a2_pg_list_no
    bset #1,d4
    bra.w s3a2_pg_list_next
s3a2_pg_list_fmode:
    cmpi.w #$1fc,d1
    bne.w s3a2_pg_list_next
    andi.w #$000c,d0
    cmp.w d7,d0
    bne.w s3a2_pg_list_no
    bset #2,d4
s3a2_pg_list_next:
    dbra d3,s3a2_pg_list_loop
    bra.w s3a2_pg_list_no
s3a2_pg_list_end:
    cmpi.l #7,d4
    bne.w s3a2_pg_list_no
    moveq #1,d0
    bra.s s3a2_pg_list_return
s3a2_pg_list_no:
    moveq #0,d0
s3a2_pg_list_return:
    movem.l (sp)+,d1-d4/a0-a1
    rts

; Real guarded acquisition entry for the v12 private blank path.
; Does not free, publish, or repair any foreign descriptor. D1 tells
; caller whether the existing sticky Get transaction actually started.
AGSP_S3A2_GET_ONE:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a6,a5
    movea.l a1,a4
    moveq #-1,d7
    moveq #1,d6
    cmpa.l (a3),a5
    bne.w s3a2_get_return
    cmpi.l #1,20(a3)
    bne.w s3a2_get_return
    cmpi.l #2,16(a3)
    bne.w s3a2_get_return
    tst.l 24(a3)
    bne.w s3a2_get_return
    cmpa.l 4(a3),a2
    bne.w s3a2_get_return
    tst.l 8(a3)
    bne.w s3a2_get_return
    cmpi.l #$82000020,(a4)
    bne.w s3a2_get_return
    cmpi.l #1,4(a4)
    bne.w s3a2_get_return
    move.l 8(a4),d0
    or.l 12(a4),d0
    or.l 16(a4),d0
    or.l 20(a4),d0
    bne.w s3a2_get_return
    movea.l $0004.w,a6
    jsr -132(a6)
    ; Verify actual ExtSprite wordwidth (offset 12) before Get.
    movea.l a2,a0
    moveq #15,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w s3a2_get_permit
    move.l 12(a3),d0
    lsr.l #4,d0
    cmp.w 12(a2),d0
    bne.w s3a2_get_permit
    movea.l a5,a0
    movea.l 36(a3),a1
    move.l 12(a3),d0
    bsr.w AGSP_S3A2_POINTER_PROOF
    cmpi.l #7,d0
    bne.w s3a2_get_permit
    move.l 40(a3),d0
    cmp.l S3A2_VIEW(a5),d0
    bne.w s3a2_get_permit
    move.l 44(a3),d0
    cmp.l S3A2_CI(a5),d0
    bne.w s3a2_get_permit
    move.l 48(a3),d0
    cmp.l S3A2_TABLE(a5),d0
    bne.w s3a2_get_permit
    move.l 88(a3),d0
    cmp.l S3A2_LOF(a5),d0
    bne.w s3a2_get_permit
    move.l 92(a3),d0
    cmp.l S3A2_SHF(a5),d0
    bne.w s3a2_get_permit
    move.l #4,24(a3)
    moveq #0,d6
    movea.l a5,a6
    movea.l a4,a1
    jsr -930(a6)
    move.l d0,d7
s3a2_get_permit:
    movea.l $0004.w,a6
    jsr -138(a6)
s3a2_get_return:
    move.l d7,d0
    move.l d6,d1
    movem.l (sp)+,d2-d7/a0-a6
    rts
