; AGA_NATIVE_MIN_CPU: MC68020
; Bounded reschedule of the exact I2h clean PRE-WRITE late path.
; Linked separately for 16/32/64 by the authenticated source emitter.
; Entry: same I2h stack frame/registers, IRQs disabled, task lock held.
; Old front and detached packed pair unchanged. No logical commit.
; H_ACT low WORD remains 1 (publish); high WORD counts missed windows.
; From i2h_after_wait onward the unchanged dispatch reads H_ACT only
; to distinguish 0 / 2 from publication. No other action enters here.
; At most 3 attempts total, no extra packing, no threshold relaxation.
; Release both locks BEFORE any scan or WaitTOF; revalidate buffers,
; then full context, locate, fixed identity and both original beams.
; A post-write uncertainty or any other failure NEVER retries.
TR_ACT equ 20

s3x_tr_late:
    bsr.l TR_ENABLE
    bsr.l TR_UNLOCK
    cmpi.w #1,TR_ACT+2(a2)
    bne.w s3x_tr_no
    addq.w #1,TR_ACT(a2)
    cmpi.w #3,TR_ACT(a2)
    bcc.s s3x_tr_no
    bsr.l TR_BUFFERS
    tst.l d0
    beq.s s3x_tr_no
    bsr.l TR_CHECK
    cmpi.l #-211,d0
    beq.s s3x_tr_lost
    cmpi.l #1,d0
    bne.s s3x_tr_no
    movea.l 4(a5),a6
    jsr -270(a6)
    bra.l TR_AFTER_WAIT
s3x_tr_no:
    bra.l TR_NO
s3x_tr_lost:
    bra.l TR_LOST
    even
