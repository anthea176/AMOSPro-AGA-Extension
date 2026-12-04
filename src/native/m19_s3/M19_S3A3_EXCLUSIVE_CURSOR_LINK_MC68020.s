; AGA_NATIVE_MIN_CPU: MC68020
; I3b.2 UNIT142 relays only. Proven I3b.1 CORE has 242 bytes free.
; A4 borrowed root / A2 State / A5 AMOS context for cursor_apply.
; No retained code address: all cross-unit callbacks are transient.
; The original Cursor prologue is reproduced for the I1d callback;
; no recursion through the public guard, no second cursor cache.
s3x_cursor_legacy:
    movem.l d0-d2/d4-d7/a0-a6,-(sp)
    move.l d3,d7
    bra.l s3x_cursor_legacy_args

s3x_cursor_apply:
    movem.l d1/a0-a2/a4,-(sp)
    lea S3X_SESSION(a4),a0
    lea (L_UNIT142_0666C.l,pc),a1
    lea s3x_cursor_legacy(pc),a2
    lea S3X_CURSOR(a4),a4
    moveq #1,d1
    bsr.w s3x_cursor_i1d
    movem.l (sp)+,d1/a0-a2/a4
    rts

; Private mode entry after successful I1c Open (not exported).
s3x_cursor_mode:
    movem.l d0-d2/d4-d7/a0-a6,-(sp)
    moveq #1,d0
    bra.s s3x_cursor_dispatch
; Six-byte source branch from ENTRY_UNIT142_0652C.
s3x_cursor_public:
    movem.l d0-d2/d4-d7/a0-a6,-(sp)
    moveq #0,d0
s3x_cursor_dispatch:
    lea p2f_root(pc),a0
    lea s2b_p2h_enter(pc),a1
    lea s2b_p2h_leave(pc),a2
    lea s3x_live(pc),a3
    lea s3x_cursor_apply(pc),a4
    lea s3x_cursor_legacy(pc),a6
    bsr.w s3x_cursor_child
    movem.l (sp)+,d0-d2/d4-d7/a0-a6
    moveq #0,d2
    rts

s3x_cursor_i1d:
    dc.w $a55a,$53b3,$0002
    rts
s3x_cursor_child:
    dc.w $a55a,$53b3,$0003
    rts
