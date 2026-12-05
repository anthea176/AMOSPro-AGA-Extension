; AGA_NATIVE_MIN_CPU: MC68020
; Public lower Show after last Off, exact private rearm parent SHA256
; 148e4f46e1c7f203fbba6c4525a7a5ddf27d1f2f8288a4186ae9a5851b21840f.
; Same AMOS token, borrowed root, bank snapshot and canonical cache.
; Retired state permits read-only typed lookup via existing LIFE relay.
; No implicit migration, upper mutation or width change in Pair10.
; Rearm only after the actual planner picked a vacant low slot and
; cache/scratch allocations succeeded. Op8 does not consume the cache.
; A clean logical refusal after rearm retires the hidden pair again
; through op10, with strict owner/lease proof, or quarantines -211.
; Keep a possibly published cache only on the ordinary logical -211.
; No new CORE entry, no physical DMA claim.

s3xp_rp_audit:
    cmpi.l #10,1676(a4)
    beq.s s3xp_rp_retired
    jmp (a6)
s3xp_rp_retired:
    movem.l d1-d7/a0-a6,-(sp)
    move.l I_STATE(a2),d0
    addi.l #XP_LOW_DELTA,d0
    bcs.w s3xp_rp_audit_no
    movea.l d0,a0
    moveq #8,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.w s3xp_rp_audit_no
    movea.l a0,a6
    movea.l a4,a0
    moveq #9,d0
    move.l d7,d1
    moveq #1,d2
    move.l d5,d3
    jsr (a6)
    bra.s s3xp_rp_audit_out
s3xp_rp_audit_no:
    moveq #0,d0
s3xp_rp_audit_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; All submit ABI registers are already set by the source public adapter.
; The only extra effect here is the qualified retained-pair transition.
s3xp_rp_submit:
    cmpi.l #10,1676(a0)
    bne.w s3xp_rp_normal
    tst.l d0
    bne.w s3xp_rp_no
    cmp.l 1844(a0),d1
    bne.w s3xp_rp_no
    cmpi.l #2,I_TYPE(a2)
    beq.s s3xp_rp_kind
    cmpi.l #4,I_TYPE(a2)
    bne.w s3xp_rp_no
    ; Attached occupies both low streams, with its record in slot0.
    tst.l XP_REQ+32(a2)
    bne.w s3xp_rp_no
s3xp_rp_kind:
    tst.l I_REC(a2)
    bne.w s3xp_rp_no
    move.l XP_REQ+8(a2),d4
    beq.w s3xp_rp_no
    cmp.l W_CACHE(a2),d4
    bne.w s3xp_rp_no
    move.l a0,d4
    move.l XP_REQ+32(a2),d5
    beq.s s3xp_rp_slot0
    cmpi.l #1,d5
    bne.w s3xp_rp_no
    addi.l #1420,d4
    bra.s s3xp_rp_slot
s3xp_rp_slot0:
    addi.l #1848,d4
s3xp_rp_slot:
    cmp.l XP_TARGET(a2),d4
    bne.w s3xp_rp_no
    moveq #8,d0
    jsr (a6)
    cmpi.l #1,d0
    bne.l s3xp_submit_save
    ; Only now hand the cache/request to the unchanged logical adapter.
    moveq #0,d0
    jsr (a6)
    tst.l d0
    bne.l s3xp_submit_result
    ; Clean refusal: no new cache ownership. Restore retired lifetime,
    ; not the old epoch or back bytes. Do not retry publication blindly.
    moveq #10,d0
    jsr (a6)
    bra.l s3xp_submit_save
s3xp_rp_no:
    moveq #0,d0
    bra.l s3xp_submit_save
s3xp_rp_normal:
    jsr (a6)
    bra.l s3xp_submit_result
    even
