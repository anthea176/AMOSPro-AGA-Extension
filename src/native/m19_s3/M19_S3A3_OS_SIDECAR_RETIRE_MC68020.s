; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3: owner UCL sidecar retirement guard, source-only opt-in.
; Original 12-byte UCL A header is followed in ONE 84-byte allocation by:
;   +12..23  : independent UCL B header (12 bytes)
;   +24..83  : P2 OS handoff context (60 bytes)
; Persistent allocation is recorded by the existing root S3X_PAIR+32.
; No shadow root, changes to public tokens, or new pointer to free.
;
; Call: A0 points to the exact, caller-verified 84-byte allocation.
; D0 returns 1 only when both the B header and P2 context are ALL zero.
; D1-D7/A0-A6 preserved. NO FreeMem, OS call, Copper or DMA action.
; Caller MUST have independently verified ownership, exact 84-byte
; allocated span and detachment of the original A UCL before calling.
; A pending/observed P2 handoff is never cleared by this helper.
;
S3X_OS_UCL_A_BYTES equ 12
S3X_OS_UCL_B_OFFSET equ 12
S3X_OS_P2_OFFSET equ 24
S3X_OS_P2_BYTES equ 60
S3X_OS_ALLOC_BYTES equ 84

s3r_os_sidecar_empty:
    movem.l d1/a1,-(sp)
    movea.l a0,a1
    lea S3X_OS_UCL_B_OFFSET(a1),a1
    moveq #(S3X_OS_ALLOC_BYTES-S3X_OS_UCL_B_OFFSET)/4-1,d1
s3r_os_sidecar_loop:
    tst.l (a1)+
    bne.s s3r_os_sidecar_not_empty
    dbra d1,s3r_os_sidecar_loop
    moveq #1,d0
    bra.s s3r_os_sidecar_out
s3r_os_sidecar_not_empty:
    moveq #0,d0
s3r_os_sidecar_out:
    movem.l (sp)+,d1/a1
    rts
    even
