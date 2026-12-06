; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P2: PRIVATE, NON-INSTALLABLE OS handoff witness.
; No AP20 token, no new library, no DMA write and no FreeMem.
; Reference: intuition.library MakeScreen A0 -378; RethinkDisplay -390.
; Valid D0 return only on V39+. Source: intuition.doc V39+.
; Caller owns a custom Intuition Screen and *both* UCopLists/CHIP streams.
; It must establish absence of other writers before calling; neither
; VPort pointer possession nor a hidden mouse proves sprite ownership.
; The external evidence input is NOT a hardware certificate. The
; retirement entry deliberately never authorizes release.
;
; P2_OS(A0=ctx,A6=IntuitionBase) -> D0:
;  1: OS accepted MakeScreen/RethinkDisplay request (NOT frame adopted).
;  0: no effect, precondition failed; -211: post-effect uncertainty.
; P2_OBSERVE(A0=ctx,A1=evidence) -> D0:
;  1: externally reported CPU/Copper witness matches, NOT DMA retired.
;  0: not yet requested; -211: post-request mismatch (sticky).
; P2_RETIRE(A0=ctx) -> D0=0: never frees; old streams pinned.
; Preserve all except D0. No calls under Disable; Forbid is ONLY around
; the VP.UCopIns pointer assignment (no scanning / blocking under lock).
;
P2_MAGIC      equ $50324832
P2_EMAGIC     equ $50324556
P2_STAGED     equ 1
P2_ATTACHED   equ 2
P2_REQUESTED  equ 3
P2_OBSERVED   equ 4
P2_QUARANTINE equ 7
P2_CTX_MAGIC  equ 0
P2_STATE      equ 4
P2_SCREEN     equ 8
P2_VP         equ 12
P2_OLD_UCL    equ 16
P2_NEW_UCL    equ 20
P2_OLD_S0     equ 24
P2_OLD_S1     equ 28
P2_NEW_S0     equ 32
P2_NEW_S1     equ 36
P2_HELD       equ 40
P2_VIEW       equ 44
P2_LOF_OLD    equ 48
P2_SHF_OLD    equ 52
P2_EPOCH      equ 56
P2_E_MAGIC    equ 0
P2_E_EPOCH    equ 4
P2_E_VIEW     equ 8
P2_E_VP       equ 12
P2_E_UCL      equ 16
P2_E_LOF      equ 20
P2_E_SHF      equ 24
P2_E_S0       equ 28
P2_E_S1       equ 32
P2_E_FLAGS    equ 36
; Bit0: external LOF decoded, bit1: SHF verified or absent,
; bit2: external time/producer witness. NOT a certified DMA fence.
P2_E_REQUIRED equ 7

P2_BASE:
P2_OS:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5
    tst.l a5
    beq.w p2_os_no
    cmpi.l #P2_MAGIC,P2_CTX_MAGIC(a5)
    bne.w p2_os_no
    cmpi.l #P2_QUARANTINE,P2_STATE(a5)
    beq.w p2_os_pending
    cmpi.l #P2_STAGED,P2_STATE(a5)
    bne.w p2_os_no
    cmpi.l #1,P2_HELD(a5)
    bne.w p2_os_no
    tst.l P2_EPOCH(a5)
    beq.w p2_os_no
    tst.l a6
    beq.w p2_os_no
    cmpi.w #39,20(a6)
    bcs.w p2_os_no
    movea.l P2_SCREEN(a5),a4
    tst.l a4
    beq.w p2_os_no
    movea.l P2_VP(a5),a3
    tst.l a3
    beq.w p2_os_no
    lea 44(a4),a2
    cmpa.l a2,a3
    bne.w p2_os_no
    movea.l P2_NEW_UCL(a5),a2
    tst.l a2
    beq.w p2_os_no
    btst #0,P2_NEW_UCL+3(a5)
    bne.w p2_os_no
    cmpa.l P2_OLD_UCL(a5),a2
    beq.w p2_os_no
    ; Distinct pinned pairs are mandatory even for this first handoff.
    move.l P2_OLD_S0(a5),d3
    move.l P2_OLD_S1(a5),d4
    tst.l d3
    beq.w p2_os_no
    tst.l d4
    beq.w p2_os_no
    cmp.l d3,d4
    beq.w p2_os_no
    move.l d3,d5
    or.l d4,d5
    btst #0,d5
    bne.w p2_os_no
    move.l P2_NEW_S0(a5),d1
    move.l P2_NEW_S1(a5),d2
    tst.l d1
    beq.w p2_os_no
    tst.l d2
    beq.w p2_os_no
    cmp.l d1,d2
    beq.w p2_os_no
    move.l d1,d5
    or.l d2,d5
    btst #0,d5
    bne.w p2_os_no
    cmp.l P2_OLD_S0(a5),d1
    beq.w p2_os_no
    cmp.l P2_OLD_S1(a5),d1
    beq.w p2_os_no
    cmp.l P2_OLD_S0(a5),d2
    beq.w p2_os_no
    cmp.l P2_OLD_S1(a5),d2
    beq.w p2_os_no
    movea.l P2_OLD_UCL(a5),a2
    cmpa.l 20(a3),a2
    bne.w p2_os_no
    movea.l 4.w,a6
    ; Forbid/Permit LVOs from Exec; never hold across Intuition calls.
    jsr -132(a6)
    cmpa.l 20(a3),a2
    bne.w p2_os_lost_before_write
    move.l P2_NEW_UCL(a5),20(a3)
    move.l #P2_ATTACHED,P2_STATE(a5)
    jsr -138(a6)
    ; After assignment, failures are ambiguous; never roll back UCL
    ; or release either generation without independent DMA evidence.
    movea.l P2_SCREEN(a5),a0
    ; Reload the saved IntuitionBase (14 saved registers, A6 at +52).
    movea.l 52(sp),a6
    jsr -378(a6)
    tst.l d0
    bne.w p2_os_uncertain
    jsr -390(a6)
    tst.l d0
    bne.w p2_os_uncertain
    move.l #P2_REQUESTED,P2_STATE(a5)
    moveq #1,d0
    bra.w p2_os_out
p2_os_lost_before_write:
    jsr -138(a6)
    bra.w p2_os_no
p2_os_uncertain:
    move.l #P2_QUARANTINE,P2_STATE(a5)
p2_os_pending:
    move.l #-211,d0
    bra.w p2_os_out
p2_os_no:
    moveq #0,d0
p2_os_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

P2_OBSERVE:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5
    movea.l a1,a4
    tst.l a5
    beq.w p2_obs_no
    cmpi.l #P2_MAGIC,P2_CTX_MAGIC(a5)
    bne.w p2_obs_no
    cmpi.l #P2_QUARANTINE,P2_STATE(a5)
    beq.w p2_obs_pending
    cmpi.l #P2_REQUESTED,P2_STATE(a5)
    bne.w p2_obs_no
    cmpi.l #1,P2_HELD(a5)
    bne.w p2_obs_uncertain
    tst.l a4
    beq.w p2_obs_uncertain
    cmpi.l #P2_EMAGIC,P2_E_MAGIC(a4)
    bne.w p2_obs_uncertain
    move.l P2_EPOCH(a5),d1
    cmp.l P2_E_EPOCH(a4),d1
    bne.w p2_obs_uncertain
    move.l P2_VIEW(a5),d1
    cmp.l P2_E_VIEW(a4),d1
    bne.w p2_obs_uncertain
    move.l P2_VP(a5),d1
    cmp.l P2_E_VP(a4),d1
    bne.w p2_obs_uncertain
    move.l P2_NEW_UCL(a5),d1
    cmp.l P2_E_UCL(a4),d1
    bne.w p2_obs_uncertain
    movea.l P2_VP(a5),a3
    cmp.l 20(a3),d1
    bne.w p2_obs_uncertain
    move.l P2_E_LOF(a4),d1
    tst.l d1
    beq.w p2_obs_uncertain
    cmp.l P2_LOF_OLD(a5),d1
    beq.w p2_obs_uncertain
    move.l P2_E_SHF(a4),d1
    tst.l P2_SHF_OLD(a5)
    bne.s p2_obs_shf_present
    tst.l d1
    bne.w p2_obs_uncertain
    bra.s p2_obs_shf_none
p2_obs_shf_present:
    tst.l d1
    beq.w p2_obs_uncertain
    cmp.l P2_SHF_OLD(a5),d1
    beq.w p2_obs_uncertain
p2_obs_shf_none:
    move.l P2_NEW_S0(a5),d1
    cmp.l P2_E_S0(a4),d1
    bne.w p2_obs_uncertain
    move.l P2_NEW_S1(a5),d1
    cmp.l P2_E_S1(a4),d1
    bne.w p2_obs_uncertain
    move.l P2_E_FLAGS(a4),d1
    andi.l #P2_E_REQUIRED,d1
    cmpi.l #P2_E_REQUIRED,d1
    bne.w p2_obs_uncertain
    ; Only an externally supplied report was checked; no hardware
    ; interrupt / copper PC / in-flight DMA was actually observed here.
    move.l #P2_OBSERVED,P2_STATE(a5)
    moveq #1,d0
    bra.s p2_obs_out
p2_obs_uncertain:
    move.l #P2_QUARANTINE,P2_STATE(a5)
p2_obs_pending:
    move.l #-211,d0
    bra.s p2_obs_out
p2_obs_no:
    moveq #0,d0
p2_obs_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

P2_RETIRE:
    ; Deliberate hard stop: no source of a hardware DMA fence exists.
    ; Holder must keep old AND new streams allocated after a request.
    moveq #0,d0
    rts

; Trailer: zero data not executed; use for two-relocation CPU tests.
    even
P2_END:
    dc.l P2_OS-P2_BASE,P2_OBSERVE-P2_BASE,P2_RETIRE-P2_BASE
