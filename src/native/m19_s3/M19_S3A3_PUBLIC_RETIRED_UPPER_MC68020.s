; AGA_NATIVE_MIN_CPU: MC68020
; Upper-only operations after final lower Off.
; Qualified public parent d114d0ad24a6d8d3511f23c1f2356d7a06b13fd84507233dd2f8975a89c35af0.
; Entered inside saved-register shared guard, D6 full typed audit flag.
; The selected producers must stay identical throughout this borrowed
; public call, including transient upper receipt states.
; No rearm, new UCL, release or write of retained lower allocations.
s3xp_ru_guard:
    movea.l I_STATE(a2),a0
    adda.l #XP_LOW_DELTA,a0
    moveq #8,d0
    bsr.l AGSP_I_SPAN
    tst.l d0
    beq.l s3xp_upper_guard_no
    movea.l a0,a6
    movea.l I_STATE(a2),a3
    adda.l #XP_CACHE_DELTA,a3
    lea XP_RU(a2),a1
    movea.l a4,a0
    moveq #11,d0
    move.l XP_WIDTH(a2),d1
    moveq #1,d2
    move.l XP_MASK(a2),d3
    move.l d6,d4
    jsr (a6)
    bra.l s3xp_upper_guard_out

; D0 derived upper mask, A3 exact root. Channel 1 is reserved only
; during Pair4, never in the retained Pair10 state.
s3xp_ru_mask:
    ori.b #1,d0
    cmpi.l #10,1676(a3)
    beq.s s3xp_ru_mask_out
    ori.b #2,d0
s3xp_ru_mask_out:
    rts
    even
