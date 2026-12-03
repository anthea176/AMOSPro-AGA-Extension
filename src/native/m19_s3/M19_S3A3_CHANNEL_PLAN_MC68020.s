; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 I1a - private read-only channel planner, NOT integrated.
; Source: qualified v12 planner blob 719a7b8e8e35c8500b30520071336a33185c6d54.
; A0 borrowed, caller-validated planning view, count.L +0, 8*228 records +52.
; Slots 2,3,4,5,6,7,1,0. This is NOT a persistent registry layout.
; D0 kind 2/4, D1 layer 0 auto or 1..3, D2 OS observed mask 0..255,
; D3 palette mask 0..15, D4 width 16/32/64, D5 ID 1..64.
; D6 proof 0..15: classic v12 witness; exclusive 15 requires verified
; window/VP/pointer, width/palette, foreign refs and (overlay) neutral 1
; receipt. The caller must prove these, including all normal OS receipts.
; D7 mode 0 classic, 1 armed (no low logical objects), 2 overlay
; (>=1 low logical object, exact shared neutral channel1 receipt).
; Pending/malformed/receipt drift -> -2. No admissible slot -> -1.
; Otherwise D0 physical channel 0..7 (0 is success, NOT boolean).
; Separate OS observed mask and logical use; NEVER allocate OS channel0.
; D1-D7/A0-A6 preserved, balanced A7, no OS/DMA/persistent writes.
; Entry +4 palette base helper accepts physical channel0 as well.
 
S3A_REC_BYTES equ 228
S3A_REC_BASE equ 52
S3A_REC_END equ 1876
S3A_R_WIDTH equ 12
S3A_R_KIND equ 16
S3A_R_CHANNEL equ 20
S3A_R_STATE equ 24
S3A_R_ID equ 96

S3A_KIND equ 0
S3A_LAYER equ 4
S3A_OS equ 8
S3A_PAL equ 12
S3A_WIDTH equ 16
S3A_ID equ 20
S3A_COMMON equ 24
S3A_DUP equ 28
S3A_POINTER equ 32
S3A_MODE equ 36
S3A_LOGICAL equ 40
S3A_FRAME equ 44

    bra.w AGSP_S3A3_PLAN
    bra.w AGSP_S3A3_PALETTE_BASE

AGSP_S3A3_PLAN:
    movem.l d1-d7/a0-a6,-(sp)
    lea -S3A_FRAME(sp),sp
    movea.l sp,a2
    move.l d0,S3A_KIND(a2)
    move.l d1,S3A_LAYER(a2)
    move.l d2,S3A_OS(a2)
    move.l d3,S3A_PAL(a2)
    move.l d4,S3A_WIDTH(a2)
    move.l d5,S3A_ID(a2)
    move.l d6,S3A_POINTER(a2)
    move.l d7,S3A_MODE(a2)
    cmpi.l #2,d7
    bhi.w s3a_bad
    clr.l S3A_COMMON(a2)
    clr.l S3A_DUP(a2)
    cmpi.l #2,d0
    beq.w s3a_req_kind
    cmpi.l #4,d0
    bne.w s3a_bad
s3a_req_kind:
    cmpi.l #3,d1
    bhi.w s3a_bad
    cmpi.l #255,d2
    bhi.w s3a_bad
    cmpi.l #15,d3
    bhi.w s3a_bad
    cmpi.l #15,d6
    bhi.w s3a_bad
    cmpi.l #16,d4
    beq.w s3a_req_width
    cmpi.l #32,d4
    beq.w s3a_req_width
    cmpi.l #64,d4
    bne.w s3a_bad
s3a_req_width:
    cmpi.l #1,d5
    bcs.w s3a_bad
    cmpi.l #64,d5
    bhi.w s3a_bad
    move.l a0,d0
    beq.w s3a_bad
    btst #0,d0
    bne.w s3a_bad
    addi.l #S3A_REC_END-1,d0
    bcs.w s3a_bad
    cmpi.l #8,(a0)
    bhi.w s3a_bad
    moveq #0,d6             ; owned physical channels, not logical slots
    moveq #0,d7             ; occupied record count
    moveq #2,d5             ; physical channel corresponding to slot
    lea S3A_REC_BASE(a0),a3
s3a_scan:
    move.l S3A_R_ID(a3),d0
    bne.w s3a_used
    movea.l a3,a4
    moveq #56,d1
s3a_empty:
    tst.l (a4)+
    bne.w s3a_bad
    dbra d1,s3a_empty
    bra.w s3a_next
s3a_used:
    cmpi.l #64,d0
    bhi.w s3a_bad
    cmp.l S3A_R_CHANNEL(a3),d5
    bne.w s3a_bad
    cmpi.l #31,S3A_R_STATE(a3)
    bne.w s3a_bad
    cmp.l S3A_ID(a2),d0
    bne.w s3a_no_duplicate
    move.l #1,S3A_DUP(a2)
s3a_no_duplicate:
    ; Check every earlier slot, including logical IDs in other pairs.
    lea S3A_REC_BASE(a0),a4
s3a_peer:
    cmpa.l a3,a4
    beq.w s3a_peer_done
    cmp.l S3A_R_ID(a4),d0
    beq.w s3a_bad
    lea S3A_REC_BYTES(a4),a4
    bra.w s3a_peer
s3a_peer_done:
    move.l S3A_R_WIDTH(a3),d0
    cmpi.l #16,d0
    beq.w s3a_width_ok
    cmpi.l #32,d0
    beq.w s3a_width_ok
    cmpi.l #64,d0
    bne.w s3a_bad
s3a_width_ok:
    tst.l S3A_COMMON(a2)
    beq.w s3a_first_width
    cmp.l S3A_COMMON(a2),d0
    bne.w s3a_bad
s3a_first_width:
    move.l d0,S3A_COMMON(a2)
    moveq #1,d1
    cmpi.l #2,S3A_R_KIND(a3)
    beq.w s3a_owned_mask
    cmpi.l #4,S3A_R_KIND(a3)
    bne.w s3a_bad
    btst #0,d5
    bne.w s3a_bad
    moveq #3,d1
s3a_owned_mask:
    lsl.l d5,d1
    move.l d6,d2
    and.l d1,d2
    bne.w s3a_bad          ; attached companion cannot have another record
    or.l d1,d6
    addq.l #1,d7
s3a_next:
    lea S3A_REC_BYTES(a3),a3
    tst.l d5
    beq.w s3a_scan_done
    cmpi.l #1,d5
    beq.w s3a_scan_zero
    addq.l #1,d5
    cmpi.l #8,d5
    bcs.w s3a_scan
    moveq #1,d5
    bra.w s3a_scan
s3a_scan_zero:
    moveq #0,d5
    bra.w s3a_scan
s3a_scan_done:
    cmp.l (a0),d7
    bne.w s3a_bad
    move.l d6,S3A_LOGICAL(a2)
    tst.l S3A_MODE(a2)
    bne.w s3a_exclusive_receipt
    btst #0,d6
    bne.w s3a_bad
    ; A missing OS reservation is drift, not a free channel.
    move.l S3A_OS(a2),d2
    not.l d2
    and.l d6,d2
    bne.w s3a_bad
    btst #1,d6
    beq.w s3a_pointer_ok
    cmpi.l #15,S3A_POINTER(a2)
    bne.w s3a_bad
    move.l S3A_OS(a2),d2
    btst #0,d2
    beq.w s3a_bad
    bra.w s3a_pointer_ok
s3a_exclusive_receipt:
    cmpi.l #15,S3A_POINTER(a2)
    bne.w s3a_bad
    move.l S3A_OS(a2),d2
    btst #0,d2                 ; Intuition still owns 0
    beq.w s3a_bad
    move.l d2,d1
    not.l d1
    and.l d6,d1
    andi.l #$fc,d1            ; normal OS-backed logical objects only
    bne.w s3a_bad
    move.l d6,d1
    andi.l #3,d1              ; logical low pair, not OS reservation
    cmpi.l #2,S3A_MODE(a2)
    beq.w s3a_overlay_receipt
    tst.l d1
    bne.w s3a_bad              ; armed must not have low objects
    bra.w s3a_pointer_ok
s3a_overlay_receipt:
    tst.l d1
    beq.w s3a_bad              ; overlay must have at least one low object
    btst #1,d2
    beq.w s3a_bad              ; shared neutral 1 must still be reserved
s3a_pointer_ok:
    tst.l S3A_DUP(a2)
    bne.w s3a_none
    tst.l S3A_COMMON(a2)
    beq.w s3a_choose
    move.l S3A_WIDTH(a2),d0
    cmp.l S3A_COMMON(a2),d0
    bne.w s3a_none
s3a_choose:
    or.l S3A_OS(a2),d6
    moveq #2,d5
s3a_candidate:
    move.l d5,d0
    lsr.l #1,d0
    tst.l S3A_LAYER(a2)
    beq.w s3a_layer_ok
    cmp.l S3A_LAYER(a2),d0
    bne.w s3a_candidate_next
s3a_layer_ok:
    subq.l #1,d0
    move.l S3A_PAL(a2),d3
    btst d0,d3
    beq.w s3a_candidate_next
    moveq #1,d1
    cmpi.l #4,S3A_KIND(a2)
    bne.w s3a_candidate_mask
    btst #0,d5
    bne.w s3a_candidate_next
    moveq #3,d1
s3a_candidate_mask:
    lsl.l d5,d1
    and.l d6,d1
    bne.w s3a_candidate_next
    move.l d5,d0
    bra.w s3a_done
s3a_candidate_next:
    addq.l #1,d5
    cmpi.l #8,d5
    bcs.w s3a_candidate
    tst.l S3A_MODE(a2)
    bne.w s3a_exclusive_pick
    ; Channel 1 is considered only after the qualified old choice set.
    cmpi.l #2,S3A_KIND(a2)
    bne.w s3a_none
    tst.l S3A_LAYER(a2)
    bne.w s3a_none
    cmpi.l #15,S3A_POINTER(a2)
    bne.w s3a_none
    move.l S3A_PAL(a2),d3
    btst #3,d3
    beq.w s3a_none
    btst #0,d6
    beq.w s3a_none
    btst #1,d6
    bne.w s3a_none
    moveq #1,d0
    bra.w s3a_done
s3a_exclusive_pick:
    tst.l S3A_LAYER(a2)
    bne.w s3a_none
    move.l S3A_PAL(a2),d3
    btst #3,d3
    beq.w s3a_none
    cmpi.l #2,S3A_MODE(a2)
    beq.w s3a_low_pick
    move.l S3A_OS(a2),d2
    btst #1,d2
    bne.w s3a_none             ; foreign 1, no neutral receipt yet
s3a_low_pick:
    move.l S3A_LOGICAL(a2),d6
    cmpi.l #4,S3A_KIND(a2)
    beq.w s3a_low_attach
    btst #1,d6
    beq.w s3a_choose_one
    btst #0,d6
    bne.w s3a_none
    moveq #0,d0
    bra.w s3a_done
s3a_choose_one:
    moveq #1,d0
    bra.w s3a_done
s3a_low_attach:
    andi.l #3,d6
    bne.w s3a_none
    moveq #0,d0
    bra.w s3a_done
s3a_none:
    moveq #-1,d0
    bra.w s3a_done
s3a_bad:
    moveq #-2,d0
s3a_done:
    lea S3A_FRAME(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 channel, D1 kind. Exact existing colormap contract, even and odd
; share the same 3 simple colors of their pair. Attached uses 17..31.
; Return first opaque color index, or -1. No OS access. Preserve others.
AGSP_S3A3_PALETTE_BASE:
    cmpi.l #7,d0
    bhi.w s3a_pal_bad
    cmpi.l #2,d1
    beq.w s3a_pal_simple
    cmpi.l #4,d1
    bne.w s3a_pal_bad
    btst #0,d0
    bne.w s3a_pal_bad
    moveq #17,d0
    rts
s3a_pal_simple:
    andi.l #$fffffffe,d0
    add.l d0,d0
    addi.l #17,d0
    rts
s3a_pal_bad:
    moveq #-1,d0
    rts
