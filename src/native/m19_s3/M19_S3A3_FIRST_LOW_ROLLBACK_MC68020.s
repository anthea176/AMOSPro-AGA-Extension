; AGA_NATIVE_MIN_CPU: MC68020
; Source-only delta on exact final alpha.15 preview.
; Same typed named borrow and low-relay ABI, no new token or CORE bytes.
; First Show can install a hidden pair before its logical publication.
; If the original call cleanly refuses, retire only this new empty epoch.
; Reuse the exact op10 cancel for READY1; READY0 never granted a lease,
; so the original owner retirement (no stream free until Close) applies.
; Any uncertain state is sticky -211, never a successful Show.
; Other operations and existing/rearmed epochs use the exact old relay.
FL_PAIR equ 1676
FL_CTL equ 1796
FL_FRONT equ 1820
FL_GEN equ 1824
FL_VIEWGEN equ 1828
FL_SAFEGEN equ 1832
FL_READY equ 1836
FL_J equ 1844
FL_R0 equ 1848
FL_R1 equ 1420

s3x_fl_entry:
    tst.l d0
    bne.w s3x_fl_old
    cmpi.l #1,d2
    bne.w s3x_fl_old
    ; A0 is the typed root held by the same named public borrow,
    ; exactly as the existing s3xp_rp_submit low-relay contract.
    tst.l FL_J(a0)
    bne.w s3x_fl_old
    tst.l FL_PAIR(a0)
    bne.w s3x_fl_old
    movem.l d1-d7/a0-a6,-(sp)
    moveq #0,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_fl_out
    moveq #0,d0
    bsr.l FL_OLD_LOW
; Zero-byte trace label: sample D0 and the live receipt BEFORE rollback.
s3x_fl_first_return:
    tst.l d0
    bne.w s3x_fl_out
    tst.l FL_J(a0)
    beq.w s3x_fl_out
    ; Only an initial clean refusal with no committed low record.
    ; D1/D2/D3 and A0/A3/A5 are preserved by the old relay.
    cmp.l FL_J(a0),d1
    bne.w s3x_fl_pending
    cmpi.l #4,FL_PAIR(a0)
    bne.w s3x_fl_pending
    cmpi.l #1,FL_CTL(a0)
    bne.w s3x_fl_pending
    move.l FL_FRONT(a0),d0
    or.l FL_GEN(a0),d0
    or.l FL_SAFEGEN(a0),d0
    or.l FL_R0+96(a0),d0
    or.l FL_R1+96(a0),d0
    bne.w s3x_fl_pending
    moveq #0,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_fl_pending
    cmpi.l #1,FL_READY(a0)
    beq.s s3x_fl_leased
    tst.l FL_READY(a0)
    bne.w s3x_fl_pending
    tst.l FL_VIEWGEN(a0)
    bne.w s3x_fl_pending
    ; The first lease was never granted. No frame could be packed or
    ; published. Use the existing owner retirement and retired audit.
    moveq #1,d0
    bsr.l AGSP_S3A3_OWNER
    cmpi.l #1,d0
    bne.w s3x_fl_pending
    cmpi.l #10,FL_PAIR(a0)
    bne.w s3x_fl_pending
    moveq #9,d0
    bsr.l FL_OLD_LOW
    cmpi.l #1,d0
    bne.w s3x_fl_pending
    moveq #0,d0
    bra.s s3x_fl_out
s3x_fl_leased:
    ; The old logical adapter discarded the unpublished frame, or
    ; never consumed the lease. Existing cancellation rechecks it.
    moveq #10,d0
    bsr.l FL_OLD_LOW
    tst.l d0
    beq.s s3x_fl_retired
    cmpi.l #-211,d0
    beq.s s3x_fl_out
    bra.s s3x_fl_pending
s3x_fl_retired:
    cmpi.l #10,FL_PAIR(a0)
    beq.s s3x_fl_out
s3x_fl_pending:
    bset #7,FL_J(a0)
    move.l #-211,d0
s3x_fl_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
s3x_fl_old:
    bra.l FL_OLD_LOW
    even
