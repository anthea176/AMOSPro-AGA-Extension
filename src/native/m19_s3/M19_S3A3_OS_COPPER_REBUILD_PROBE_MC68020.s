; AGA_NATIVE_MIN_CPU: MC68020
; P19 source-only OS-managed User Copper replacement PROTOTYPE.
; This module is NOT linked into any public AMOS command or active Lib.
; Source refs: NDK39 intuition/screens.h + graphics/view.h:
;   Screen.ViewPort at +44, ViewPort.UCopIns at +20 -> +64.
; NDK39 intuition_lib.fd / pragmas: MakeScreen -$17a = -378,
; RethinkDisplay -$186 = -390; A0 Screen, D0=0 means success.
; Exec Forbid -132 / Permit -138: ONLY for the pointer compare/swap.
; No blocking OS call while Forbid is held.
;
; Call preconditions (NOT verified by this helper):
;   A0 = caller-owned, live CUSTOM Screen on Intuition >=39.
;   A1 = new initialized, privately owned UCopList, pinned for full run.
;   A2 = exact expected prior Screen.ViewPort.UCopIns (or null).
;   A6 = opened intuition.library >=39.
;   D2 = 1 (owner-controlled, exclusive screen-transaction gate).
;   caller outside Forbid and Disable, no concurrent screen/UCop writers.
;   caller also pins old and new sprite CHIP streams and UCL until
;   definitive OS/display and DMA retirement evidence.
;
; D0 = 1 if both MakeScreen/RethinkDisplay returned zero (V39+);
;      0 if rejected BEFORE any side effect;
;     -211 if either OS operation failed AFTER assigning the new UCL.
; In the -211 case the new UCL STAYS installed and is never freed.
; Even success does NOT authorize freeing prior UCL or old DMA streams.
; Preserves all except D0; no allocation, no custom-chip writes.
; Do not call every frame: RethinkDisplay is globally expensive.
OSCP_PUBLISH:
    movem.l d1-d7/a0-a6,-(sp)
    moveq #0,d0
    cmpi.l #1,d2
    bne.w oscp_end
    tst.l a0
    beq.w oscp_end
    tst.l a1
    beq.w oscp_end
    tst.l a6
    beq.w oscp_end
    move.l a0,d1
    btst #0,d1
    bne.w oscp_end
    move.l a1,d1
    btst #0,d1
    bne.w oscp_end
    move.l a6,d1
    btst #0,d1
    bne.w oscp_end
    cmpa.l a2,a1
    beq.w oscp_end
    cmpi.w #39,20(a6)
    bcs.w oscp_end
    ; A4 Screen, A5 next UCL, A3 expected old, A2 IntuitionBase.
    movea.l a0,a4
    movea.l a1,a5
    movea.l a2,a3
    movea.l a6,a2
    movea.l 4.w,a6
    move.l a6,d1
    beq.w oscp_end
    btst #0,d1
    bne.w oscp_end
    cmpi.w #39,20(a6)
    bcs.w oscp_end
    ; Protected compare-and-swap only. NO waits/MakeScreen in Forbid.
    jsr -132(a6)
    cmpa.l 64(a4),a3
    bne.s oscp_abort_permit
    move.l a5,64(a4)
    jsr -138(a6)
    ; Both native Intuition calls are REAL. They can block; safe here.
    movea.l a2,a6
    movea.l a4,a0
    jsr -378(a6)
    tst.l d0
    bne.s oscp_uncertain
    jsr -390(a6)
    tst.l d0
    bne.s oscp_uncertain
    moveq #1,d0
    bra.s oscp_end
oscp_abort_permit:
    jsr -138(a6)
    moveq #0,d0
    bra.s oscp_end
oscp_uncertain:
    move.l #-211,d0
oscp_end:
    movem.l (sp)+,d1-d7/a0-a6
    rts
