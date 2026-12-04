; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 I1d private exclusive cursor bridge. NOT linked/exported yet.
; Reuses the actual qualified R44/alpha.14 cursor entry and its cache,
; never owns a second sprite allocation. Source blob 4879e70067dc0070d6a05999d2dff90bca790e1e.
; V40 intuition.h 2944d7bfccf5aa1768e5b0fa0b8d2db1321d608b,
; pointer.c 2227369e629aeca2029d6615731b5befae07a418.
; D0 1 arm / 0 restore, D1 exact 1 = caller proof of eligibility:
; live exclusive creation receipt, no active sprites/overlay, no foreign
; pointer API, pinned extents/owners and task-level serialization.
; A0 I1c session receipt (16), A1 exact legacy cursor cache (8),
; A2 exact legacy cursor function entry, A4 saved visibility receipt (4),
; A5 AMOS context with State at +456. All supplied addresses/extent
; provenance are caller obligations; no arbitrary foreign memory allowed.
; Receipt 0 unarmed, 1 armed prior visible, 2 armed prior hidden,
; 3 pending prior visible, 4 pending prior hidden.
; Returns D0=1 accepted, 0 clean refusal, -211 uncertain/pending.
; Preserve D1-D7/A0-A6 and A7. Never frees cursor memory.
; Window.Pointer witness is a configured legacy pointer, NOT proof
; of actual hardware transparency or focus safety. V40 may fail
; conversion internally. Before overlay, reapply/check OS DMA context
; after width negotiation. Caller must gate public Cursor(1) while armed.
; Pending release is legal only with proof that no overlay can reference
; pair0; Close uses original owner/cleanup path.

    bra.w AGSP_S3A3_CURSOR

AGSP_S3A3_CURSOR:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d0
    bhi.w s3d_no
    cmpi.l #1,d1
    bne.w s3d_no
    move.l d0,d7
    move.l a0,d0
    moveq #15,d1
    bsr.w s3d_span
    tst.l d0
    beq.w s3d_no
    move.l a1,d0
    moveq #7,d1
    bsr.w s3d_span
    tst.l d0
    beq.w s3d_no
    move.l a2,d0
    moveq #1,d1
    bsr.w s3d_span
    tst.l d0
    beq.w s3d_no
    move.l a4,d0
    moveq #3,d1
    bsr.w s3d_span
    tst.l d0
    beq.w s3d_no
    move.l a5,d0
    move.l #459,d1
    bsr.w s3d_span
    tst.l d0
    beq.w s3d_no
    cmpi.l #2,(a0)
    bne.w s3d_no
    move.l (a4),d6
    cmpi.l #4,d6
    bhi.w s3d_no
    move.l 456(a5),d0
    movea.l d0,a6
    moveq #39,d1
    bsr.w s3d_span
    tst.l d0
    beq.w s3d_no
    move.l 4(a0),d0
    beq.w s3d_no
    btst #0,d0
    bne.w s3d_no
    cmp.l (a6),d0
    bne.w s3d_no
    move.l 12(a0),d0
    beq.w s3d_no
    btst #0,d0
    bne.w s3d_no
    cmp.l 4(a6),d0
    bne.w s3d_no
    move.l 8(a0),d0
    cmp.l 36(a6),d0
    bne.w s3d_no
    movea.l d0,a3
    moveq #81,d1
    bsr.w s3d_span
    tst.l d0
    beq.w s3d_no
    move.l 4(a0),d0
    cmp.l 46(a3),d0
    bne.w s3d_no

    bsr.w s3d_observe
    tst.l d7
    beq.w s3d_release
    ; A pending receipt must be restored before any new activation.
    cmpi.l #3,d6
    bcc.w s3d_pending
    tst.l d6
    bne.w s3d_armed
    tst.l d0
    bmi.w s3d_no
    beq.w s3d_arm_visible
    moveq #2,d6                  ; preserve preexisting hidden state
    bra.w s3d_success
s3d_arm_visible:
    moveq #1,d6
    moveq #1,d4                  ; desired observed hidden
    bra.w s3d_apply
s3d_armed:
    cmpi.l #1,d0
    beq.w s3d_success
    bra.w s3d_pending

s3d_release:
    tst.l d6
    bne.w s3d_restore
    tst.l d0
    bmi.w s3d_no
    bra.w s3d_success
s3d_restore:
    tst.l d0
    bmi.w s3d_pending
    moveq #1,d4
    btst #0,d6
    beq.w s3d_target
    moveq #0,d4
s3d_target:
    cmp.l d4,d0
    beq.w s3d_success
s3d_apply:
    moveq #1,d3
    sub.l d4,d3                 ; legacy Visible = 1 - desired hidden
    jsr (a2)                    ; actual historical D3 result, D2 integer
    move.l d3,d5
    bsr.w s3d_observe
    cmp.l d4,d0
    bne.w s3d_apply_failed
    cmpi.l #1,d5
    beq.w s3d_success
    bra.w s3d_pending
s3d_apply_failed:
    ; Initial hide OOM: legacy returns 0, visible state still proven.
    tst.l d7
    beq.w s3d_pending
    tst.l d5
    bne.w s3d_pending
    tst.l d0
    bne.w s3d_pending
    tst.l (a4)
    beq.w s3d_no
    bra.w s3d_pending

s3d_success:
    tst.l d7
    bne.w s3d_publish
    moveq #0,d6
s3d_publish:
    move.l d6,(a4)
    moveq #1,d0
    bra.w s3d_done
s3d_pending:
    cmpi.l #3,d6
    bcc.w s3d_keep
    addq.l #2,d6
s3d_keep:
    move.l d6,(a4)
    move.l #-211,d0
    bra.w s3d_done
s3d_no:
    moveq #0,d0
s3d_done:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; D0 pointer, D1 last byte offset; necessary arithmetic guard only.
s3d_span:
    tst.l d0
    beq.w s3d_span_no
    btst #0,d0
    bne.w s3d_span_no
    add.l d1,d0
    bcs.w s3d_span_no
    moveq #1,d0
    rts
s3d_span_no:
    moveq #0,d0
    rts

; A1 exact pinned legacy cache, A3 exact live Window.
; D0=0 default configured, 1 own hidden configured, -1 ambiguous.
; Clobber D2/D3 only besides D0; no ownership of OS private fields.
s3d_observe:
    move.l (a1),d2
    bne.w s3d_cache_live
    tst.l 4(a1)
    bne.w s3d_obs_no
    bra.w s3d_window
s3d_cache_live:
    btst #0,d2
    bne.w s3d_obs_no
    move.l d2,d3
    addi.l #71,d3
    bcs.w s3d_obs_no
    move.l a3,d3
    cmp.l 4(a1),d3
    bne.w s3d_obs_no
s3d_window:
    move.l 74(a3),d0
    bne.w s3d_obs_hidden
    tst.l 78(a3)
    bne.w s3d_obs_no
    moveq #0,d0
    rts
s3d_obs_hidden:
    cmp.l d2,d0
    bne.w s3d_obs_no
    cmpi.l #$10100000,78(a3)
    bne.w s3d_obs_no
    moveq #1,d0
    rts
s3d_obs_no:
    moveq #-1,d0
    rts
