; AGA_NATIVE_MIN_CPU: MC68020
; Per-ID destination write mask, zero-initialized complement encodes 255.
; D3=mask, A3 points to ID; same GetP ABI as M19 P2c.
G5B3B1_MASKS equ 4100
m21_g5b3b1_planes:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    move.l (a3)+,d6
    cmpi.l #255,d7
    bhi.s g5b3b1_no
    cmpi.l #1,d6
    blo.s g5b3b1_no
    cmpi.l #64,d6
    bhi.s g5b3b1_no
    bsr.l g5b3a_context
    tst.l d0
    beq.s g5b3b1_no
    ; Reuse read-only checked getter: active + live bank stamp/epoch.
    ; Getter preserves D6/D7 and A4, consumes no stack arguments.
    move.l d6,d3
    bsr.l m21_g5b1_i
    tst.l d3
    ble.s g5b3b1_no
    subq.l #1,d6
    eori.b #255,d7
    move.b d7,G5B3B1_MASKS(a4,d6.l)
    moveq #1,d3
    bra.s g5b3b1_out
g5b3b1_no:
    moveq #0,d3
g5b3b1_out:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
