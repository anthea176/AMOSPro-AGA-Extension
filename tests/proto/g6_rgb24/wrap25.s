; AGA_NATIVE_MIN_CPU: MC68020
; One LONG consumed at the first vertical wrap only. D1 is scratch
; until rgb_move. Never mask out a horizontal bit or a WAIT mask bit.
    move.l (a5)+,d1
    cmpi.l #$ffd9fffe,d1
    beq.s rgb_line
    cmpi.l #$ffdffffe,d1
    bne.w rgb_invalid
