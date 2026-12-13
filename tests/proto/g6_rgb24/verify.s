; AGA_NATIVE_MIN_CPU: MC68020
; A0 ViewPort, A1 CprList, A2 CopIns, A5 LOF, D3 Count including CEND.
; Caller verifies spans. RGB24-only progressive streams, no arbitrary MOVEs.
; BPLCON4 $0011 only. Reject Sprites' simple pens and any interrupted group.
rgb_verify:
    movem.l d1-d7/a0-a5,-(sp)
    moveq #0,d7
    move.w 8(a1),d7
    bsr.w rgb_prefix
    tst.l d0
    beq.w rgb_invalid
    ; Reserve the entire source suffix including CEND before reading.
    ; A4 holds spare LOF words, never borrow CEND for a wrap WAIT.
    sub.l d3,d7
    bcs.w rgb_invalid
    movea.l d7,a4
    subq.l #1,d3
    moveq #-1,d2
rgb_group:
    cmpi.l #6,d3
    bcs.w rgb_invalid
    subq.l #6,d3
    cmpi.w #1,(a2)+
    bne.w rgb_invalid
    moveq #0,d0
    move.w (a2)+,d0
    cmp.w 26(a0),d0
    bcc.w rgb_invalid
    tst.w (a2)+
    bne.w rgb_invalid
    add.l d5,d0
    cmpi.l #511,d0
    bhi.w rgb_invalid
    cmp.l d2,d0
    ble.w rgb_invalid
    ; One late horizontal WAIT precisely before the first physical
    ; line >= 256. D2 starts at -1, so a first group above 255 works.
    cmpi.l #256,d0
    bcs.s rgb_line
    cmpi.l #256,d2
    bge.s rgb_line
    move.l a4,d1
    beq.w rgb_invalid
    cmpi.l #$ffdffffe,(a5)+
    bne.w rgb_invalid
rgb_line:
    move.l d0,d2
    andi.l #255,d0
    lsl.l #8,d0
    swap d0
    ori.l #$0001fffe,d0
    cmp.l (a5)+,d0
    bne.w rgb_invalid
    moveq #0,d1
rgb_move:
    tst.w (a2)+
    bne.w rgb_invalid
    move.w (a2)+,d0
    cmpi.w #$f000,d0
    bcs.s rgb_offset
    subi.w #$f000,d0
rgb_offset:
    cmp.w (a5)+,d0
    bne.w rgb_invalid
    move.w (a2)+,d7
    cmp.w (a5)+,d7
    bne.w rgb_invalid
    btst #0,d1
    bne.s rgb_colour
    cmpi.w #$106,d0
    bne.w rgb_invalid
    tst.w d1
    bne.s rgb_low
    move.w d7,d4
    andi.w #$1fff,d7
    cmp.w d6,d7
    bne.w rgb_invalid
    bra.s rgb_next
rgb_low:
    cmpi.w #2,d1
    bne.s rgb_restore
    ori.w #$200,d4
    cmp.w d4,d7
    bne.w rgb_invalid
    bra.s rgb_next
rgb_restore:
    cmp.w d6,d7
    bne.w rgb_invalid
    bra.s rgb_next
rgb_colour:
    cmpi.w #$fff,d7
    bhi.w rgb_invalid
    cmpi.w #1,d1
    bne.s rgb_second
    cmpi.w #$180,d0
    bcs.w rgb_invalid
    cmpi.w #$1be,d0
    bhi.w rgb_invalid
    btst #0,d0
    bne.w rgb_invalid
    movea.w d0,a3
    cmp.w d6,d4
    bne.s rgb_next
    cmpi.w #$1a0,d0
    bcs.s rgb_next
    andi.w #6,d0
    bne.w rgb_invalid
    bra.s rgb_next
rgb_second:
    cmpa.w d0,a3
    bne.w rgb_invalid
rgb_next:
    addq.w #1,d1
    cmpi.w #5,d1
    bne.w rgb_move
    tst.l d3
    bne.w rgb_group
    cmpi.l #$fffffffe,(a5)
    bne.s rgb_invalid
    cmpi.l #$00012710,(a2)+
    bne.s rgb_invalid
    cmpi.w #255,(a2)
    bne.s rgb_invalid
    moveq #1,d0
    bra.s rgb_leave
rgb_invalid:
    moveq #0,d0
rgb_leave:
    movem.l (sp)+,d1-d7/a0-a5
    rts
