; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P17: private, read-only SAME-TASK borrow consistency guard.
; SOURCE ONLY, no public API, OS call, Copper write or DMA retire.
;
; Call: A0 = already authenticated/owned v15 named root (anchor+56).
;       A1 = already authenticated CURRENT Exec Task* from caller.
; D0 = 1 only if root descriptor, semaphore one-borrow lock owner and
;      named-root borrow Task agree with A1, with no foreign waiter.
; D0 = 0 on mismatch. All D1-D7/A0-A6 and stack remain unchanged.
;
; This is NOT a memory-validity probe or a substitute for Enter/Leave:
; the caller must first obtain the named root and the current Task from
; the verified OS borrow. Equal stored pointers cannot prove OS ownership.
; Never treat D0=1 as P5 publication or DMA-retirement permission.
; Precise v15 source: anchor+40 OS lock owner = root-16,
; anchor+44 waiter count = root-12, anchor+14 borrow count = root-42,
; anchor+48 magic = root-8, anchor+52 tag = root-4,
; anchor+72 borrower Task = root+16 (NDK39 semaphore contract).
P17_BORROW_GUARD:
    movem.l d1-d7/a0-a6,-(sp)
    tst.l a0
    beq.w p17_no
    tst.l a1
    beq.w p17_no
    move.l a0,d0
    btst #0,d0
    bne.w p17_no
    move.l a1,d0
    btst #0,d0
    bne.w p17_no
    cmpi.l #$41475350,-8(a0)
    bne.w p17_no
    cmpi.l #$000f0858,-4(a0)
    bne.w p17_no
    cmpi.w #1,-42(a0)
    bne.w p17_no
    tst.w -12(a0)
    bne.w p17_no
    cmpa.l 16(a0),a1
    bne.w p17_no
    cmpa.l -16(a0),a1
    bne.w p17_no
    moveq #1,d0
    bra.s p17_out
p17_no:
    moveq #0,d0
p17_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
