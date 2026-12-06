; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P16: inert, internal-only v15 named-root discriminator.
; CORE private RBSR trampoline is appended AFTER the existing CORE RTS.
; A0 MUST be an already-borrowed valid named-root pointer; this guard
; cannot establish ownership, validity of arbitrary memory or lifetime.
; D0=1 exact v15 AGSP root descriptor; D0=0 mismatch or null/odd A0.
; Preserves D1-D7/A0-A6 and stack. Never calls P2/P4/P5/P7/P8,
; never allocates, publishes, cancels, frees or modifies Copper/DMA.
; A returned 1 is NOT authorisation to call P5 or release DMA.
;
; The checks below mirror the P5 root discriminator:
; root[-8]=AGSP, root[-4]=v15 tag, root[-42].w=1.
; The tag distinguishes the already authenticated BORROW; it is not
; itself an authentication or a safe pointer probe.
P16_AUTH_GUARD:
    movem.l d1-d7/a0-a6,-(sp)
    tst.l a0
    beq.s p16_refuse
    move.l a0,d0
    btst #0,d0
    bne.s p16_refuse
    cmpi.l #$41475350,-8(a0)
    bne.s p16_refuse
    cmpi.l #$000f0858,-4(a0)
    bne.s p16_refuse
    cmpi.w #1,-42(a0)
    bne.s p16_refuse
    moveq #1,d0
    bra.s p16_done
p16_refuse:
    moveq #0,d0
p16_done:
    movem.l (sp)+,d1-d7/a0-a6
    rts
