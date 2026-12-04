; AGA_NATIVE_MIN_CPU: MC68020
; I3b.1 source-linked AMOS session lifecycle, no sprite overlay or token.
; Include after the I3a root checks in UNIT142. All named root operations
; use the existing v13 Enter/Leave, and the actual legacy Close/End.
; I1c Open helper is in the existing adjacent Lifecycle AP20 unit.
; State offsets and entry ABI: legacy Open head 8ad7223e1a99fdabc53faad372d3b3d0deb39451,
; helpers 2e33983bfab09db24f52b4ce5cbfdaa56e948891.
; I3a exact SHA256 33c0daada75778da9251fb6a002a26ad35c6b701170b9bcf67f100d067110123.
; Mode 1 is a one-shot request owned by State/context/Task.
; Mode 2 is a created screen/window, NOT cursor armed or Copper active.
; Mode 3 is pending close (no Window) or an untrusted returned Window;
; the latter cannot be closed speculatively. No public activation.
; Use first formerly reserved LONG for exact owned graphics base.
S3X_GFX equ S3X_RESERVED

; Private prospective AMOS function ABI: D3 argument, D2=0/D3 result.
; Not an exported token. Valid AMOS context supplied by caller.
s3x_select:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    moveq #0,d3
    cmpi.l #1,d7
    bhi.w s3x_select_out
    movea.l 456(a5),a2
    bsr.w s3x_closed_state
    tst.l d0
    beq.w s3x_select_out
    move.l d7,d0
    bsr.w s2b_p2h_enter
    tst.l d0
    bne.s s3x_select_borrow
    tst.l d7
    bne.w s3x_select_out
    cmpi.l #1,d1
    bne.w s3x_select_out
    tst.l p2f_root(pc)
    bne.w s3x_select_out
    moveq #1,d3
    bra.w s3x_select_out
s3x_select_borrow:
    movea.l d0,a4
    bsr.w s3x_empty
    tst.l d0
    beq.w s3x_select_leave
    move.l p2f_root(pc),d0
    bne.s s3x_select_existing
    lea S3X_SESSION(a4),a0
    move.l (a0),d0
    or.l 4(a0),d0
    or.l 8(a0),d0
    or.l 12(a0),d0
    or.l 4(a4),d0
    or.l 8(a4),d0
    or.l 12(a4),d0
    or.l 48(a4),d0
    or.l S3X_GFX(a4),d0
    bne.w s3x_select_leave
    tst.l d7
    beq.s s3x_select_yes
    move.l a5,4(a4)
    move.l a2,8(a4)
    move.l 16(a4),48(a4)
    move.l #1,S3X_SESSION(a4)
    lea p2f_root(pc),a0
    move.l a4,(a0)
    bra.s s3x_select_yes
s3x_select_existing:
    cmpa.l d0,a4
    bne.s s3x_select_leave
    bsr.w s3x_request
    tst.l d0
    beq.s s3x_select_leave
    tst.l d7
    bne.s s3x_select_yes
    bsr.w s3x_drop
    move.l d0,d3
    bra.s s3x_select_out
s3x_select_yes:
    moveq #1,d3
s3x_select_leave:
    bsr.w s3x_leave
s3x_select_out:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Replace exactly the first SIX source bytes of legacy Open. Reproduce
; its original prologue and resume at the first parameter read when
; no local request exists or an already-open screen must be refused.
s3x_open_hook:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    tst.l p2f_root(pc)
    beq.w s3x_open_classic
    movea.l 456(a5),a2
    move.l a2,d0
    beq.w s3x_open_classic
    tst.l (a2)
    bne.w s3x_open_classic
    move.l (a3)+,d6
    move.l (a3)+,d5
    move.l (a3)+,d4
    moveq #0,d3
    moveq #0,d0
    bsr.w s2b_p2h_enter
    tst.l d0
    beq.w s3x_open_exit
    movea.l d0,a4
    cmp.l p2f_root(pc),d0
    bne.w s3x_open_leave
    ; A4 is the borrowed root. Preserve the width in D4 until checked.
    bsr.w s3x_request
    tst.l d0
    beq.w s3x_open_leave
    cmpi.l #320,d4
    bne.w s3x_open_drop
    cmpi.l #256,d5
    bne.w s3x_open_drop
    cmpi.l #256,d6
    bne.w s3x_open_drop
    cmpi.l #$21000,d7
    bne.w s3x_open_drop
    movea.l $4.w,a6
    btst #1,297(a6)
    beq.w s3x_open_drop
    moveq #0,d4                  ; owned Intuition
    moveq #0,d5                  ; owned graphics
    lea s3x_intui(pc),a1
    moveq #39,d0
    jsr -552(a6)
    move.l d0,d4
    beq.w s3x_open_drop
    lea s3x_graphics(pc),a1
    moveq #39,d0
    jsr -552(a6)
    move.l d0,d5
    beq.w s3x_open_release
    movea.l d5,a0
    move.b 236(a0),d0
    andi.b #$0c,d0
    cmpi.b #$0c,d0
    bne.w s3x_open_release
    lea S3X_SESSION(a4),a0
    movea.l d4,a6
    move.l #320,d0
    move.l #256,d1
    moveq #8,d2
    move.l #$21000,d3
    bsr.w s3x_session_open
    move.l d0,d3
    lea S3X_SESSION(a4),a0
    tst.l (a0)
    beq.w s3x_open_release
    ; I1c has consumed the request. Store the genuine owned screen
    ; and libraries even on rollback failure. Never adopt a Window
    ; whose Screen witness failed (I1c mode 3).
    cmpi.l #1,(a0)
    beq.w s3x_open_uncertain
    move.l 4(a0),d0
    move.l d0,(a2)
    move.l d0,12(a4)
    move.l d4,4(a2)
    move.l d5,8(a2)
    move.l d5,S3X_GFX(a4)
    move.l #320,12(a2)
    move.l #256,16(a2)
    move.l #256,20(a2)
    move.l #$21000,24(a2)
    move.l #8,28(a2)
    cmpi.l #2,(a0)
    bne.s s3x_open_pending
    move.l 8(a0),36(a2)
    bra.s s3x_open_init
s3x_open_pending:
    move.l #-211,d3
    clr.l 36(a2)
s3x_open_init:
    ; Same state initialization as legacy Open helper +$2DE.
    lea 12070(a2),a0
    moveq #35,d0
s3x_open_clear:
    clr.l (a0)+
    dbra d0,s3x_open_clear
    bra.s s3x_open_leave
s3x_open_uncertain:
    ; Only possible if the helper ABI/receipt contract was violated.
    ; Retain all resources, do not claim clean rollback.
    move.l #-211,d3
    bra.s s3x_open_leave
s3x_open_release:
    moveq #0,d3
    movea.l $4.w,a6
    tst.l d5
    beq.s s3x_open_rel_intui
    movea.l d5,a1
    jsr -414(a6)
s3x_open_rel_intui:
    movea.l d4,a1
    jsr -414(a6)
s3x_open_drop:
    bsr.w s3x_drop
    tst.l d0
    bpl.s s3x_open_exit
    move.l d0,d3
    bra.s s3x_open_exit
s3x_open_leave:
    bsr.w s3x_leave
s3x_open_exit:
    bra.l L_LEGACY_SCREEN_OPEN_0015C
s3x_open_classic:
    bra.l s3x_legacy_open_args

; Existing preclose guard has authenticated the borrow/lifetime owner
; and State before calling. D0=0 ordinary legacy; 1 handled; -211 refuse.
; Mode 1 cancellation releases borrow immediately; mode2/3 retains it
; across the legacy Safe/Disp, Window and CloseScreen transaction.
s3x_preclose:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a3,a4
    move.l S3X_SESSION(a4),d0
    beq.s s3x_pre_out
    cmpi.l #1,d0
    bne.s s3x_pre_live
    bsr.w s3x_request
    tst.l d0
    beq.s s3x_pre_no
    bsr.w s3x_drop
    bra.s s3x_pre_out
s3x_pre_live:
    bsr.w s3x_live
    tst.l d0
    bne.s s3x_pre_out
s3x_pre_no:
    move.l #-211,d0
s3x_pre_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Called AFTER real CloseScreen success, still under the same borrow;
; no dereference of a freed Screen or Window. Legacy reclaim clears the
; ordinary owner header, local cell and semaphore. Never clear an overlay.
s3x_postclose:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a3,a4
    tst.l S3X_SESSION(a4)
    beq.s s3x_post_yes
    bsr.w s3x_live_common
    tst.l d0
    beq.s s3x_post_no
    tst.l 36(a2)
    bne.s s3x_post_no
    lea S3X_SESSION(a4),a0
    clr.l (a0)+
    clr.l (a0)+
    clr.l (a0)+
    clr.l (a0)
    clr.l S3X_GFX(a4)
s3x_post_yes:
    moveq #1,d0
    bra.s s3x_post_out
s3x_post_no:
    move.l #-211,d0
s3x_post_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; CloseScreen false after legacy Window close: retain live Screen/libs,
; journal the already-consumed Window. Never retry CloseWindow on it.
s3x_close_failed:
    movem.l d0-d1/a0-a4,-(sp)
    movea.l p2f_root(pc),a4
    move.l a4,d0
    beq.s s3x_fail_out
    cmpi.l #2,S3X_SESSION(a4)
    bne.s s3x_fail_out
    bsr.w s3x_live_common
    tst.l d0
    beq.s s3x_fail_out
    tst.l 36(a2)
    bne.s s3x_fail_out
    move.l #3,S3X_SESSION(a4)
    clr.l S3X_SESSION+8(a4)
s3x_fail_out:
    movem.l (sp)+,d0-d1/a0-a4
    rts

; Shared private proofs. A4 exclusively borrowed root, A2 State,
; A5 AMOS context. D0,D1,A0 volatile; no OS calls.
s3x_owner:
    move.l 16(a4),d0
    beq.s s3x_no
    cmp.l 48(a4),d0
    bne.s s3x_no
    cmpa.l 4(a4),a5
    bne.s s3x_no
    cmpa.l 8(a4),a2
    bne.s s3x_no
    moveq #1,d0
    rts
s3x_empty:
    tst.l (a4)
    bne.s s3x_no
    lea 52(a4),a0
    move.w #400,d1
s3x_empty_records:
    tst.l (a0)+
    bne.s s3x_no
    dbra d1,s3x_empty_records
    lea S3X_SESSION+16(a4),a0
    moveq #((S3X_GFX-S3X_SESSION-16)/4)-1,d1
s3x_empty_overlay:
    tst.l (a0)+
    bne.s s3x_no
    dbra d1,s3x_empty_overlay
    tst.l S3X_GFX+4(a4)
    bne.s s3x_no
    moveq #1,d0
    rts
s3x_closed_state:
    move.l a2,d0
    beq.s s3x_no
    btst #0,d0
    bne.s s3x_no
    movea.l a2,a0
    moveq #9,d1
s3x_closed_loop:
    tst.l (a0)+
    bne.s s3x_no
    dbra d1,s3x_closed_loop
    moveq #1,d0
    rts
s3x_request:
    bsr.s s3x_owner
    tst.l d0
    beq.s s3x_no
    bsr.s s3x_empty
    tst.l d0
    beq.s s3x_no
    cmpi.l #1,S3X_SESSION(a4)
    bne.s s3x_no
    lea S3X_SESSION(a4),a0
    move.l 4(a0),d0
    or.l 8(a0),d0
    or.l 12(a0),d0
    or.l 12(a4),d0
    or.l S3X_GFX(a4),d0
    bne.s s3x_no
    bra.s s3x_closed_state
s3x_no:
    moveq #0,d0
    rts

s3x_live_common:
    bsr.s s3x_owner
    tst.l d0
    beq.s s3x_no
    bsr.s s3x_empty
    tst.l d0
    beq.s s3x_no
    lea S3X_SESSION(a4),a0
    move.l (a0),d0
    cmpi.l #2,d0
    bcs.s s3x_no
    cmpi.l #3,d0
    bhi.s s3x_no
    move.l 4(a0),d0
    beq.s s3x_no
    cmp.l (a2),d0
    bne.s s3x_no
    cmp.l 12(a4),d0
    bne.s s3x_no
    move.l 12(a0),d0
    beq.s s3x_no
    cmp.l 4(a2),d0
    bne.s s3x_no
    move.l S3X_GFX(a4),d0
    beq.s s3x_no
    cmp.l 8(a2),d0
    bne.s s3x_no
    moveq #1,d0
    rts
s3x_live:
    bsr.s s3x_live_common
    tst.l d0
    beq.s s3x_no
    lea S3X_SESSION(a4),a0
    move.l 8(a0),d0
    cmp.l 36(a2),d0
    bne.s s3x_no
    cmpi.l #2,(a0)
    bne.s s3x_live_pending
    tst.l d0
    beq.s s3x_no
    moveq #1,d0
    rts
s3x_live_pending:
    tst.l d0
    bne.s s3x_no
    moveq #1,d0
    rts

; Only called for an owned request or a proved empty I1c rollback.
s3x_drop:
    lea S3X_SESSION(a4),a0
    clr.l (a0)+
    clr.l (a0)+
    clr.l (a0)+
    clr.l (a0)
    clr.l 4(a4)
    clr.l 8(a4)
    clr.l 12(a4)
    clr.l 48(a4)
    clr.l S3X_GFX(a4)
    movea.l a4,a0
    bsr.w s2b_p2h_leave
    tst.l d0
    beq.s s3x_drop_bad
    lea p2f_root(pc),a0
    clr.l (a0)
    moveq #1,d0
    rts
s3x_drop_bad:
    move.l #-211,d0
    rts
s3x_leave:
    movea.l a4,a0
    bsr.w s2b_p2h_leave
    tst.l d0
    bne.s s3x_leave_done
    move.l #-211,d3
s3x_leave_done:
    rts

s3x_intui:
    dc.b "intuition.library",0
s3x_graphics:
    dc.b "graphics.library",0
    even
s3x_session_open:
    dc.w $a55a,$53b3,$0001
    rts
