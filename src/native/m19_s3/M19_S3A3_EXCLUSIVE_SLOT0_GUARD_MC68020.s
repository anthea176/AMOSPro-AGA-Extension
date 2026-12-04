; AGA_NATIVE_MIN_CPU: MC68020
; I3c.2a v14 named-root slot0 guard. Called only with the exact borrowed
; root in A4 by the existing I3b lifetime proof. The first Gfx receipt
; stays at +1840; check the last reserved LONG and the entire new record.
; No OS calls, allocation, mutation, or ownership claim. D0 boolean,
; Z reflects D0 for the private BSR/Rbsr/RTS path; all other regs preserved.
s3x_slot0_empty:
    movem.l d1/a0,-(sp)
    lea S3X_RESERVED+4(a4),a0
    moveq #S3X_SLOT0_BYTES/4,d1
s3x_slot0_next:
    tst.l (a0)+
    bne.s s3x_slot0_dirty
    dbra d1,s3x_slot0_next
    moveq #1,d0
    bra.s s3x_slot0_done
s3x_slot0_dirty:
    moveq #0,d0
s3x_slot0_done:
    movem.l (sp)+,d1/a0
    tst.l d0
    rts
