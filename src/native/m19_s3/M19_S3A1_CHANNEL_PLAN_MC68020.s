; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.1 P1 - private read-only channel planner, not integrated.
; A0 = caller-pinned root view: count.L at +0, six 228-byte records
; starting at +52, ordered by physical channels 2..7.
; Allocation fields are the existing v10 offsets, not a second registry.
; This view is the proposed v11 layout, NEVER pass a v10 root.
; Caller proves root ownership/extent, all receipt/palette/context safety.
; No OS calls, allocation, publication, DMA/Chip access or persistent writes.
; D0 kind (2 simple/4 attached), D1 layer 0 auto or 1..3 pair,
; D2 unsigned OS reserved mask (8 bits), D3 compatible pair mask (3 bits),
; D4 width 16/32/64, D5 requested logical ID 1..64.
; D0 result: channel 2..7, -1 valid but unavailable, -2 malformed snapshot
; or request. D1-D7/A0-A6 preserved. A7 balanced.
; State !=31 is intentionally not eligible for NEW allocation; this is
; not the registry validator used to drain incomplete/uncertain receipts.
; Pair 0/1 is NEVER available, even if the OS mask says otherwise.

S3A_REC_BYTES equ 228
S3A_REC_BASE equ 52
S3A_REC_END equ 1420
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
S3A_FRAME equ 32

    bra.w AGSP_S3A1_PLAN
    bra.w AGSP_S3A1_PALETTE_BASE

AGSP_S3A1_PLAN:
    movem.l d1-d7/a0-a6,-(sp)
    lea -S3A_FRAME(sp),sp
    movea.l sp,a2
    move.l d0,S3A_KIND(a2)
    move.l d1,S3A_LAYER(a2)
    move.l d2,S3A_OS(a2)
    move.l d3,S3A_PAL(a2)
    move.l d4,S3A_WIDTH(a2)
    move.l d5,S3A_ID(a2)
    clr.l S3A_COMMON(a2)
    clr.l S3A_DUP(a2)
    cmpi.l #2,d0
    beq.s s3a_req_kind
    cmpi.l #4,d0
    bne.w s3a_bad
s3a_req_kind:
    cmpi.l #3,d1
    bhi.w s3a_bad
    cmpi.l #255,d2
    bhi.w s3a_bad
    cmpi.l #7,d3
    bhi.w s3a_bad
    cmpi.l #16,d4
    beq.s s3a_req_width
    cmpi.l #32,d4
    beq.s s3a_req_width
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
    cmpi.l #6,(a0)
    bhi.w s3a_bad
    moveq #0,d6             ; owned physical channels, not logical slots
    moveq #0,d7             ; occupied record count
    moveq #2,d5             ; physical channel corresponding to slot
    lea S3A_REC_BASE(a0),a3
s3a_scan:
    move.l S3A_R_ID(a3),d0
    bne.s s3a_used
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
    bne.s s3a_no_duplicate
    move.l #1,S3A_DUP(a2)
s3a_no_duplicate:
    ; Check every earlier slot, including logical IDs in other pairs.
    lea S3A_REC_BASE(a0),a4
s3a_peer:
    cmpa.l a3,a4
    beq.s s3a_peer_done
    cmp.l S3A_R_ID(a4),d0
    beq.w s3a_bad
    lea S3A_REC_BYTES(a4),a4
    bra.s s3a_peer
s3a_peer_done:
    move.l S3A_R_WIDTH(a3),d0
    cmpi.l #16,d0
    beq.s s3a_width_ok
    cmpi.l #32,d0
    beq.s s3a_width_ok
    cmpi.l #64,d0
    bne.w s3a_bad
s3a_width_ok:
    tst.l S3A_COMMON(a2)
    beq.s s3a_first_width
    cmp.l S3A_COMMON(a2),d0
    bne.w s3a_bad
s3a_first_width:
    move.l d0,S3A_COMMON(a2)
    moveq #1,d1
    cmpi.l #2,S3A_R_KIND(a3)
    beq.s s3a_owned_mask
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
    addq.l #1,d5
    cmpi.l #8,d5
    bcs.w s3a_scan
    cmp.l (a0),d7
    bne.w s3a_bad
    ; A missing OS reservation is drift, not a free channel.
    move.l S3A_OS(a2),d2
    not.l d2
    and.l d6,d2
    bne.w s3a_bad
    tst.l S3A_DUP(a2)
    bne.w s3a_none
    tst.l S3A_COMMON(a2)
    beq.s s3a_choose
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
    beq.s s3a_layer_ok
    cmp.l S3A_LAYER(a2),d0
    bne.s s3a_candidate_next
s3a_layer_ok:
    subq.l #1,d0
    move.l S3A_PAL(a2),d3
    btst d0,d3
    beq.s s3a_candidate_next
    moveq #1,d1
    cmpi.l #4,S3A_KIND(a2)
    bne.s s3a_candidate_mask
    btst #0,d5
    bne.s s3a_candidate_next
    moveq #3,d1
s3a_candidate_mask:
    lsl.l d5,d1
    and.l d6,d1
    bne.s s3a_candidate_next
    move.l d5,d0
    bra.s s3a_done
s3a_candidate_next:
    addq.l #1,d5
    cmpi.l #8,d5
    bcs.s s3a_candidate
s3a_none:
    moveq #-1,d0
    bra.s s3a_done
s3a_bad:
    moveq #-2,d0
s3a_done:
    lea S3A_FRAME(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 channel, D1 kind. Exact existing colormap contract, even and odd
; share the same 3 simple colors of their pair. Attached uses 17..31.
; Return first opaque color index, or -1. No OS access. Preserve others.
AGSP_S3A1_PALETTE_BASE:
    cmpi.l #2,d0
    bcs.s s3a_pal_bad
    cmpi.l #7,d0
    bhi.s s3a_pal_bad
    cmpi.l #2,d1
    beq.s s3a_pal_simple
    cmpi.l #4,d1
    bne.s s3a_pal_bad
    btst #0,d0
    bne.s s3a_pal_bad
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
