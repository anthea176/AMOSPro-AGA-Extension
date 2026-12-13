; AGA_NATIVE_MIN_CPU: MC68020
; Private progressive profile. A5 = first LOF word, D7.L = bounded length
; in LONGs. Consume one initial WAIT and a straight-line setup. No fixed
; palette count or origin. Stop before the next WAIT (possibly CEND).
; D6 = observed BPLCON3, D5 = DIWSTRT vertical origin, D0 = success.
rgb_prefix:
    cmpi.l #2,d7
    bcs.w rgb_prefix_bad
    cmpi.l #$2201fffe,(a5)+
    bne.w rgb_prefix_bad
    subq.l #1,d7
    moveq #0,d4
rgb_scan:
    tst.l d7
    beq.s rgb_prefix_bad
    move.w (a5),d0
    btst #0,d0
    bne.s rgb_wait
    cmpi.w #$80,d0
    bcs.s rgb_prefix_bad
    cmpi.w #$1fe,d0
    bhi.s rgb_prefix_bad
    cmpi.w #$88,d0
    beq.s rgb_prefix_bad
    cmpi.w #$8a,d0
    beq.s rgb_prefix_bad
    cmpi.w #$106,d0
    bne.s rgb_try4
    move.w 2(a5),d6
    ori.w #1,d4
rgb_try4:
    cmpi.w #$10c,d0
    bne.s rgb_try_diw
    cmpi.w #$11,2(a5)
    bne.s rgb_prefix_bad
    ori.w #2,d4
rgb_try_diw:
    cmpi.w #$8e,d0
    bne.s rgb_advance
    moveq #0,d5
    move.b 2(a5),d5
    ori.w #4,d4
rgb_advance:
    addq.l #4,a5
    subq.l #1,d7
    bra.s rgb_scan
rgb_wait:
    cmpi.w #7,d4
    bne.s rgb_prefix_bad
    move.w d6,d0
    andi.w #$e200,d0
    bne.s rgb_prefix_bad
    moveq #1,d0
    rts
rgb_prefix_bad:
    moveq #0,d0
    rts
