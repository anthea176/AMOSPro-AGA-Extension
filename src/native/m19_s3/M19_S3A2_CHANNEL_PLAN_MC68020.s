; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.2 P1 - private read-only channel planner, NOT integrated.
; Source derived from qualified S3a.1 planner on main; no binary decoding.
; Proposed v12 view: count.L at +0, seven 228-byte records from +52.
; Slots 0..5 retain physical 2..7; slot 6 is channel 1, simple only.
; The caller must prove registry ownership/extent and receipt validity.
; D0 kind 2/4, D1 layer 0 auto or 1..3 pair, D2 OS reserved mask (8 bits),
; D3 palette mask: bits 0..2 old pairs, bit 3 pointer pair colors compatible.
; D4 width 16/32/64, D5 ID 1..64, D6 proof mask 0..15:
; bit 0 normal nonattached channel-0 OS pointer proven;
; bit 1 channel-1 table/Copper/LOF/SHF references absent or our exact receipt;
; bit 2 shared width/FMODE safe for pointer and this operation;
; bit 3 pair-0 priority/palette mapping proven unchanged.
; Proof flags are supplied by future audited callers, not asserted OS facts.
; All four plus reserved bit0 and free bit1 are required for new channel1.
; Existing channel1 with drift rejects new allocations. Drain is separate.
; Preserve original 2..7 order; channel1 is AUTO fallback only, no attach.
; D0 channel 2..7/1, -1 valid but unavailable, -2 malformed/drift.
; D1-D7/A0-A6 preserved, A7 balanced; no OS/DMA/persistent writes.

S3A_REC_BYTES equ 228
S3A_REC_BASE equ 52
S3A_REC_END equ 1648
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
S3A_FRAME equ 36

    bra.w AGSP_S3A2_PLAN
    bra.w AGSP_S3A2_PALETTE_BASE

AGSP_S3A2_PLAN:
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
    cmpi.l #7,(a0)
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
    cmpi.l #1,d5
    beq.w s3a_scan_done
    addq.l #1,d5
    cmpi.l #8,d5
    bcs.w s3a_scan
    moveq #1,d5
    bra.w s3a_scan
s3a_scan_done:
    cmp.l (a0),d7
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
AGSP_S3A2_PALETTE_BASE:
    cmpi.l #1,d0
    bcs.w s3a_pal_bad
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
