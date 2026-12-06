; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3: read back the REAL OS-merged Copper LOF after P4/P2.
; Requires an authenticated, borrowed P2 context and a stable, owned
; GfxBase supplied by the caller. No arbitrary pointers may enter here.
; A0 = persistent P2 context (60 bytes), A1 = matching GfxBase.
; D0 = 1: selected CPU-visible LOF has the last SPR0/1 MOVE values
;         for the detached generation, not evidence of DMA execution.
;      0: request not yet completed, no LOF transition, or incomplete list.
;   -211: post-request identity conflict; all generations stay pinned.
; Preserve D1-D7/A0-A6. No allocation, no FreeCopList/FreeMem, no
; direct custom register write, no timing deadline, no public RC1.
; Single noninterlaced View; all other display topologies fail closed.
; NDK39 GfxBase ActiView+34, LOFlist+50, SHFlist+54; View
; LOFCprList+4; cprlist Next+0/start+4/MaxCount+8.
; A successful OS request is NOT a successful Sprite publication.
;
C1_MAGIC equ $50324832
C1_REQUESTED equ 3
C1_MAX_PAIRS equ 2048

AGSP_S3A3_OS_LOF_CONFIRM:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5
    movea.l a1,a6
    move.l a5,d0
    beq.w c1_no
    move.l a6,d0
    beq.w c1_no
    cmpi.l #C1_MAGIC,(a5)
    bne.w c1_no
    cmpi.l #C1_REQUESTED,4(a5)
    bne.w c1_no
    cmpi.l #1,40(a5)
    bne.w c1_hold
    cmpi.l #1,56(a5)
    bne.w c1_hold
    cmpi.w #40,20(a6)
    bcs.w c1_hold
    movea.l 12(a5),a3
    movea.l 20(a5),a4
    move.l a3,d0
    beq.w c1_hold
    move.l a4,d0
    beq.w c1_hold
    cmpa.l 20(a3),a4
    bne.w c1_hold
    movea.l 44(a5),a2
    move.l a2,d0
    beq.w c1_hold
    cmpa.l 34(a6),a2
    bne.w c1_hold
    tst.l 52(a5)
    bne.w c1_hold
    tst.l 54(a6)
    bne.w c1_hold
    move.l 50(a6),d0
    beq.w c1_no
    cmp.l 48(a5),d0
    beq.w c1_no
    movea.l d0,a0
    movea.l 4(a2),a1
    move.l a1,d0
    beq.w c1_no
    tst.l (a1)
    bne.w c1_hold
    move.l 4(a1),d0
    cmp.l 50(a6),d0
    bne.w c1_hold
    moveq #0,d4
    move.w 8(a1),d4
    cmpi.l #5,d4
    bcs.w c1_no
    cmpi.l #C1_MAX_PAIRS,d4
    bhi.w c1_hold
    moveq #0,d5
    moveq #0,d2
    moveq #0,d3
    moveq #0,d6
    moveq #0,d7
c1_scan:
    tst.l d4
    beq.w c1_no
    subq.l #1,d4
    moveq #0,d0
    moveq #0,d1
    move.w (a0)+,d0
    move.w (a0)+,d1
    cmpi.w #$ffff,d0
    beq.w c1_end
    btst #0,d0
    bne.s c1_scan
    cmpi.w #$0120,d0
    beq.s c1_s0h
    cmpi.w #$0122,d0
    beq.s c1_s0l
    cmpi.w #$0124,d0
    beq.s c1_s1h
    cmpi.w #$0126,d0
    beq.s c1_s1l
    bra.s c1_scan
c1_s0h:
    move.w d1,d2
    ori.b #1,d5
    bra.s c1_scan
c1_s0l:
    move.w d1,d3
    ori.b #2,d5
    bra.s c1_scan
c1_s1h:
    move.w d1,d6
    ori.b #4,d5
    bra.s c1_scan
c1_s1l:
    move.w d1,d7
    ori.b #8,d5
    bra.s c1_scan
c1_end:
    cmpi.w #$fffe,d1
    bne.w c1_hold
    cmpi.b #15,d5
    bne.w c1_no
    move.l 32(a5),d0
    swap d0
    cmp.w d0,d2
    bne.w c1_no
    swap d0
    cmp.w d0,d3
    bne.w c1_no
    move.l 36(a5),d0
    swap d0
    cmp.w d0,d6
    bne.w c1_no
    swap d0
    cmp.w d0,d7
    bne.w c1_no
    ; Re-read the owner OS identities after traversing the bounded LOF.
    cmpa.l 20(a3),a4
    bne.w c1_hold
    cmpa.l 34(a6),a2
    bne.w c1_hold
    move.l 4(a1),d0
    cmp.l 50(a6),d0
    bne.w c1_hold
    tst.l 54(a6)
    bne.w c1_hold
    cmpi.l #C1_REQUESTED,4(a5)
    bne.w c1_hold
    moveq #1,d0
    bra.s c1_out
c1_hold:
    move.l #-211,d0
    bra.s c1_out
c1_no:
    moveq #0,d0
c1_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    even
