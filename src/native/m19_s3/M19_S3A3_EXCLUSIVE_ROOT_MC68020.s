; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 I3a: lifetime storage inside the ONE existing named root.
; V13 is a source-link intermediate, not a public exclusive backend.
; The seven historical records and global limits retain their offsets.
; A2 = borrowed root (named allocation+56); A0 = validated anchor.
; All 192 bytes start zero. Nonzero tail prevents legacy scan/drain and
; semaphore removal until an explicitly integrated retirement path exists.
; No writes, no OS calls, no separate named allocation or raw code pointer.
; Future slot0 will require a separately audited record/schema change.
S3X_ANCHOR_BYTES equ 1904
S3X_TAIL_ANCHOR equ 1712
S3X_TAIL_ROOT equ 1656
S3X_TAIL_BYTES equ 192
S3X_SESSION equ S3X_TAIL_ROOT
S3X_CURSOR equ S3X_SESSION+16
S3X_PAIR equ S3X_CURSOR+4
S3X_WITNESS equ S3X_PAIR+56
S3X_SWAP equ S3X_WITNESS+64
S3X_VIEWGEN equ S3X_SWAP+32
S3X_SAFEGEN equ S3X_VIEWGEN+4
S3X_READY equ S3X_SAFEGEN+4
S3X_RESERVED equ S3X_READY+4
; Tail has 8 reserved bytes, no semantics yet. The receipt layout is
; private; neither compiler tokens nor callers may activate it in I3a.

s3x_tail_zero:
    movem.l d1/a1,-(sp)
    lea S3X_TAIL_ANCHOR(a0),a1
    moveq #(S3X_TAIL_BYTES/4)-1,d1
s3x_tail_next:
    tst.l (a1)+
    bne.s s3x_tail_no
    dbra d1,s3x_tail_next
    moveq #1,d0
    bra.s s3x_tail_return
s3x_tail_no:
    moveq #0,d0
s3x_tail_return:
    movem.l (sp)+,d1/a1
    rts
