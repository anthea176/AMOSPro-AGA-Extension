; AGA_NATIVE_MIN_CPU: MC68020
; I3b.2 LIFE child: D0=0 public legacy Cursor, 1 private arm/restore.
; D3 argument, D3 result. Outer CORE saves caller registers.
; A0 local root cell; A1 Enter; A2 Leave; A3 live proof;
; A4 cursor_apply; A5 AMOS context; A6 legacy bypass.
; Callback addresses never written to a durable receipt.
; Enter/Leave preserve D2-D7 and A0-A6. No nested borrow.
; Unarmed classic uses the same legacy body. Unknown/busy owner refuses.
; Only the private entry can arm/restore. Public Cursor keeps 0/1 ABI.
s3x_cursor_dispatch_body:
    move.l d0,d7
    move.l d3,d6
    moveq #0,d3
    cmpi.l #1,d6
    bhi.w s3x_cd_return
    moveq #0,d0
    jsr (a1)
    tst.l d0
    bne.s s3x_cd_borrow
    tst.l d7
    bne.w s3x_cd_return
    cmpi.l #1,d1
    bne.w s3x_cd_return
    tst.l (a0)
    bne.w s3x_cd_return
    bra.w s3x_cd_legacy

s3x_cd_borrow:
    move.l d0,d4
    move.l a4,d5
    movea.l a2,a1               ; Leave callback
    movea.l d4,a4               ; exact borrowed root
    move.l (a0),d0
    beq.s s3x_cd_unlinked
    cmp.l d4,d0
    bne.w s3x_cd_leave
    tst.l S3X_SESSION(a4)
    bne.s s3x_cd_session
    bra.s s3x_cd_classic
s3x_cd_unlinked:
    ; A lost local link is never permission to show a pointer on a
    ; possibly exclusive Window. An unrelated classic zero tail is safe.
    tst.l S3X_SESSION(a4)
    bne.w s3x_cd_leave
s3x_cd_classic:
    tst.l d7
    bne.w s3x_cd_leave
    lea S3X_SESSION(a4),a0
    moveq #(S3X_TAIL_BYTES/4)-1,d0
s3x_cd_tail:
    tst.l (a0)+
    bne.w s3x_cd_leave
    dbra d0,s3x_cd_tail
    bra.s s3x_cd_allow

s3x_cd_session:
    cmpi.l #2,S3X_SESSION(a4)
    bne.s s3x_cd_leave
    movea.l 456(a5),a2
    move.l a2,d0
    beq.s s3x_cd_leave
    btst #0,d0
    bne.s s3x_cd_leave
    jsr (a3)                    ; lifetime, owner, records and overlay
    tst.l d0
    beq.s s3x_cd_leave
    tst.l d7
    bne.s s3x_cd_private
    tst.l S3X_CURSOR(a4)
    beq.s s3x_cd_allow
    tst.l d6
    bne.s s3x_cd_leave           ; show forbidden while armed/pending
    moveq #1,d0                 ; verify idempotent public hide
    bra.s s3x_cd_apply
s3x_cd_private:
    move.l d6,d0
s3x_cd_apply:
    movea.l d5,a0
    jsr (a0)                    ; CORE -> LIFE I1d, original cursor callback
    move.l d0,d3
    tst.l d7
    bne.s s3x_cd_leave
    cmpi.l #1,d3
    beq.s s3x_cd_leave
    moveq #0,d3                 ; legacy public ABI; receipt keeps pending
    bra.s s3x_cd_leave
s3x_cd_allow:
    moveq #2,d7                 ; call legacy only after proved release
s3x_cd_leave:
    movea.l d4,a0
    jsr (a1)
    tst.l d0
    bne.s s3x_cd_released
    moveq #0,d3
    cmpi.l #1,d7
    bne.s s3x_cd_return
    move.l #-211,d3
    rts
s3x_cd_released:
    cmpi.l #2,d7
    bne.s s3x_cd_return
s3x_cd_legacy:
    move.l d6,d3
    jsr (a6)
s3x_cd_return:
    rts
