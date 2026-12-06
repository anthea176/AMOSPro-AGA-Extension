; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P7 -- SOURCE ONLY, NEVER branch into installed alpha.17.
; Strict detached-stage cancellation of P5's second User Copper List.
; P5 owner source Git blob 17586aad81bbb61469372b53ff2b52c1556165e9.
; P4 bridge blob 4a7c8d9264ab1951828ac7dde8ed5882324bcc71.
; Amiga graphics.library FreeCopList(CopList*) -546 A0 (NOT UCopList*);
; UCopperListInit(CINIT) -594 A0,D0; Exec FreeVec -210 A1.
; Sources: ADCD graphics.doc FreeCopList, Classic Graphics Primitives.
;
; Link layout: entry +0 P7_CANCEL; +4 P5_PREPARE; +8 P5_REQUEST;
; +12 P5_RETIRE. Wrapper leaves EXACT P5 body untouched and all names
; private; neither source is linked to AP20 or public AMOS dispatch.
;
; P7_CANCEL(A0=authenticated v15 root), -> D0:
;  1 detached UCL+owned CopList+owner released / root slot cleared;
;  0 no owner, bad identity / no effect;
; -211 used/uncertain/quarantined; no memory released.
; Caller proves exclusive same-task root borrow and no foreign writers
; for entire call. No calls from interrupts or with Forbid/Disable.
; ONLY stage2 P5_STAGED and ctx P2_STAGED are eligible; the P2_OS
; request path MUST never have executed for this generation.
; Never call FreeVPortCopLists on Intuition's ViewPort; no FreeSprite;
; never touch an active LOF, SHF, current UCL or old/new Chip streams.
; The P5_RETIRE (old generations) remains an unconditional hard stop.
P7_CANCELING equ 5
    bra.w P7_CANCEL

    include "M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s"

P7_CANCEL:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5
    bsr.w p5_root
    tst.l d0
    beq.w p7_no
    movea.l P5_SLOT(a5),a4
    tst.l a4
    beq.w p7_no
    ; A typed root is an identity check, NOT a proof of ownership.
    move.l a4,d0
    moveq #P5_BYTES,d1
    bsr.w p5_span
    tst.l d0
    beq.w p7_no
    cmpi.l #P5_MAGIC,(a4)
    bne.w p7_no
    cmpa.l 8(a4),a5
    bne.w p7_no
    cmpi.l #P5_STAGED,4(a4)
    bne.w p7_not_staged
    cmpi.l #P4_P2_MAGIC,P5_CTX(a4)
    bne.w p7_hold
    cmpi.l #P4_P2_STAGED,P5_CTX+4(a4)
    bne.w p7_hold
    cmpi.l #1,P5_CTX+40(a4)
    bne.w p7_hold
    cmpi.l #1,P5_CTX+56(a4)
    bne.w p7_hold
    cmpi.l #44,1720(a5)
    bne.w p7_hold
    ; Check P5's fresh UCL header and exactly ONE intermediate CopList.
    movea.l P5_UCL(a4),a3
    tst.l a3
    beq.w p7_hold
    move.l a3,d0
    moveq #12,d1
    bsr.w p5_span
    tst.l d0
    beq.w p7_hold
    cmpa.l P5_CTX+20(a4),a3
    bne.w p7_hold
    tst.l (a3)
    bne.w p7_hold
    movea.l 4(a3),a2
    tst.l a2
    beq.w p7_hold
    cmpa.l 8(a3),a2
    bne.w p7_hold
    move.l a2,d0
    moveq #32,d1
    bsr.w p5_span
    tst.l d0
    beq.w p7_hold
    tst.l (a2)              ; CopList.Next is NULL
    bne.w p7_hold
    cmpi.w #6,28(a2)        ; six intermediate instructions including CEND
    bne.w p7_hold
    cmpi.w #12,30(a2)       ; CINIT capacity for original P5 build
    bcs.w p7_hold
    movea.l P5_CTX+16(a4),a0
    cmpa.l a3,a0
    beq.w p7_hold
    movea.l 4(a0),a0
    cmpa.l a0,a2            ; never free the OS-owned old CopList
    beq.w p7_hold
    movea.l 12(a2),a1
    tst.l a1
    beq.w p7_hold
    cmpa.l 12(a0),a1        ; never free OS-owned old instructions
    beq.w p7_hold
    move.l a1,d0
    moveq #36,d1
    bsr.w p5_span
    tst.l d0
    beq.w p7_hold
    ; Compare all 60 context bytes against a fresh P4 owned-root bind.
    ; This disallows stale screen, VP, UCL, bank index, LOF, View and
    ; opaque generation. The temporary receipt must start zeroed.
    lea -60(sp),sp
    movea.l sp,a1
    moveq #14,d0
p7_zero_ctx:
    clr.l (a1)+
    dbra d0,p7_zero_ctx
    movea.l a5,a0
    movea.l sp,a1
    movea.l a3,a2
    moveq #1,d0
    bsr.w P4_BIND
    cmpi.l #1,d0
    bne.w p7_stale_ctx
    movea.l sp,a0
    lea P5_CTX(a4),a1
    moveq #14,d0
p7_same_ctx:
    cmpm.l (a0)+,(a1)+
    bne.w p7_stale_ctx
    dbra d0,p7_same_ctx
    lea 60(sp),sp
    bsr.w p5_check_new
    tst.l d0
    beq.w p7_hold
    ; The only topology proof: new UCL never passed to P2, and the
    ; Intuition-owned VP must STILL point to the exact old UCL.
    movea.l P5_CTX+12(a4),a2
    movea.l P5_CTX+16(a4),a3
    cmpa.l 20(a2),a3
    bne.w p7_hold
    movea.l 4.w,a6
    jsr -132(a6)            ; Forbid: short atomic recheck only
    cmpa.l 20(a2),a3
    bne.w p7_lost
    move.l #P7_CANCELING,4(a4)
    jsr -138(a6)            ; Permit, no OS freeing under Forbid
    ; B is privately owned, never attached. FreeCopList accepts the
    ; FIRST CopList, and frees its intermediate CopIns, NOT our UCL.
    movea.l P5_UCL(a4),a0
    movea.l 4(a0),a0
    movea.l 1840(a5),a6
    jsr -546(a6)            ; FreeCopList(CopList*) / no result
    movea.l 4.w,a6
    movea.l P5_UCL(a4),a1
    moveq #12,d0            ; non-ABI size witness for CPU harness
    jsr -210(a6)            ; FreeVec(UCL), ABI A1 only
    movea.l a4,a1
    moveq #76,d0            ; non-ABI size witness for CPU harness
    jsr -210(a6)            ; FreeVec(owner), ABI A1 only
    clr.l P5_SLOT(a5)      ; root+2076 is the last field of v15
    moveq #1,d0
    bra.s p7_out
p7_stale_ctx:
    lea 60(sp),sp
    bra.s p7_hold
p7_lost:
    jsr -138(a6)
p7_hold:
    move.l #P5_HELD,4(a4)  ; sticky, all allocations retained
p7_held_result:
    move.l #-211,d0
    bra.s p7_out
p7_not_staged:
    ; SENT, HELD, CANCELING, BUILDING: no reclaim, ever.
    bra.s p7_held_result
p7_no:
    moveq #0,d0
p7_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
