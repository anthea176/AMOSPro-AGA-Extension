; AGA_NATIVE_MIN_CPU: MC68020
; Public rearm bridge on exact private rearm parent, no new CORE relay.
; Private op9: read-only retired typed audit, never grants mutation.
; Private op10: retire the just-rearmed, still-hidden epoch after the
; ordinary logical adapter returned clean 0. Caller holds the SAME
; authenticated named borrow across successful op8, Show and op10.
; D0 0 restored retired (Show still refused), -211 uncertainty.
; No new cache supplied to op8/op9/op10, no buffer free while live.
; All except D0 preserved. Other operations tail-call exact old entry.

s3x_rp_entry:
    cmpi.l #9,d0
    beq.w s3x_rp_audit
    cmpi.l #10,d0
    beq.w s3x_rp_cancel
    bra.l RP_OLD_REARM

s3x_rp_audit:
    moveq #10,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.s s3x_rp_audit_out
    cmpi.l #10,1676(a0)
    beq.s s3x_rp_audit_out
    moveq #0,d0
s3x_rp_audit_out:
    rts

s3x_rp_cancel:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a4
    move.l d1,d7
    move.l d3,d5
    moveq #0,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_rp_cancel_pending
    bsr.l i3c16_s3f_lock
    cmpi.l #4,1676(a4)
    bne.w s3x_rp_cancel_unlock
    cmpi.l #1,1796(a4)
    bne.w s3x_rp_cancel_unlock
    cmpi.l #1,1836(a4)
    bne.w s3x_rp_cancel_unlock
    move.l 1820(a4),d0
    or.l 1824(a4),d0
    or.l 1832(a4),d0
    bne.w s3x_rp_cancel_unlock
    move.l 1420+96(a4),d0
    or.l 1848+96(a4),d0
    bne.w s3x_rp_cancel_unlock
    moveq #2,d4
    bsr.l s3x_le_guard
    cmpi.l #1,d0
    bne.w s3x_rp_cancel_unlock
    bsr.l i3c16_s3f_unlock
    movea.l a4,a0
    moveq #1,d0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    bsr.l AGSP_S3A3_OWNER
    cmpi.l #1,d0
    bne.w s3x_rp_cancel_pending
    cmpi.l #10,1676(a4)
    bne.w s3x_rp_cancel_pending
    moveq #10,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_rp_cancel_pending
    moveq #0,d0
    bra.s s3x_rp_cancel_out
s3x_rp_cancel_unlock:
    bsr.l i3c16_s3f_unlock
s3x_rp_cancel_pending:
    ; The caller still owns the previously authenticated root under
    ; the same borrow. No new resource is freed on an uncertain path.
    bset #7,1844(a4)
    move.l #-211,d0
s3x_rp_cancel_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
