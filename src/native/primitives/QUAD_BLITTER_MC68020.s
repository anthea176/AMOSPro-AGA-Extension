; AGA_NATIVE_MIN_CPU: MC68020
; Optional strict Blitter backend of QUAD_MC68020.s, same integer spans.
; Scratch is an existing, exclusively owned contiguous Chip allocation.
; No bank lookup, allocation, OS display change or access to a front page.
; A3=local frame, A2=BitMap, A1=vertices, A5=width, D4=pen, D7..D6=y.
; HRM 3rd ed. ch.6: descending exclusive fill, FCI reset on every line.
; BLTSIZE uses the legacy 64-word and 1024-row zero encodings.
pqb_begin:
    move.l d6,d2
    sub.l d7,d2
    ble.w pqb_refuse
    cmpi.l #1024,d2
    bhi.w pqb_refuse
    move.w d7,PQB_TOP(a3)
    move.l a5,d0
    moveq #0,d1
    moveq #3,d3
pqb_find_x:
    move.l (a1),d5
    addq.l #8,a1
    cmp.l d5,d0
    ble.s pqb_min
    move.l d5,d0
pqb_min:
    cmp.l d5,d1
    bge.s pqb_max
    move.l d5,d1
pqb_max:
    dbf d3,pqb_find_x
    tst.l d0
    bpl.s pqb_nonnegative
    moveq #0,d0
pqb_nonnegative:
    cmp.l a5,d1
    ble.s pqb_right
    move.l a5,d1
pqb_right:
    cmp.l d0,d1
    ble.w pqb_refuse
    andi.w #$fff0,d0
    move.w d0,PQB_LEFT(a3)
    sub.l d0,d1
    addi.l #15,d1
    lsr.l #4,d1
    cmpi.l #64,d1
    bhi.w pqb_refuse
    move.w d2,d3
    lsl.w #6,d3
    move.w d1,d5
    andi.w #63,d5
    or.w d5,d3
    move.w d3,PQB_SIZE(a3)
    add.l d1,d1
    move.w d1,PQB_PITCH(a3)
    moveq #0,d3
    move.w (a2),d3
    sub.l d1,d3
    cmpi.l #32767,d3
    bhi.w pqb_refuse
    lsr.l #3,d0
    move.w d7,d5
    mulu.w (a2),d5
    add.l d5,d0
    move.l d0,PQB_DEST(a3)

    mulu.w d1,d2
    ifd PRIM_MANAGED
    ; Only allocate after visible geometry and all legacy DMA bounds pass.
    ; No expunge under memory pressure (Exec V39+). No retained pointer.
    move.l d2,d0
    move.l #$80000002,d1     ; MEMF_NO_EXPUNGE | MEMF_CHIP
    movea.l 4.w,a6
    jsr -198(a6)            ; AllocMem(D0,D1)
    tst.l d0
    beq.w pqb_refuse
    move.l d0,PQB_MASK(a3)
    move.l d2,PQB_CAP(a3)
    move.l d2,PQB_OWNED(a3)
    endc
    tst.l PQB_CAP(a3)
    bmi.w pqb_refuse
    cmp.l PQB_CAP(a3),d2
    bhi.w pqb_refuse
    move.l PQB_MASK(a3),d0
    cmpi.l #4096,d0
    blo.w pqb_refuse
    btst #0,d0
    bne.w pqb_refuse
    subq.l #1,d2
    add.l d0,d2
    bcs.w pqb_refuse
    move.l d2,d1
    subq.l #1,d1
    move.l d1,PQB_LAST(a3)  ; final word, not final byte

    ; Conservative alias check includes all rows and inter-row gaps.
    ; A valid disjoint arena must end before a plane or start after it.
    move.w 2(a2),d1
    mulu.w (a2),d1
    moveq #0,d3
    move.b 5(a2),d3
    subq.w #1,d3
    lea 8(a2),a0
pqb_alias:
    move.l (a0)+,d5
    cmp.l d2,d5
    bhi.s pqb_disjoint
    add.l d1,d5
    bcs.s pqb_refuse
    cmp.l d0,d5
    bhi.s pqb_refuse
pqb_disjoint:
    dbf d3,pqb_alias

    movea.l 4.w,a6
    movea.l d0,a1
    jsr -534(a6)
    btst #1,d0
    beq.s pqb_refuse
    movea.l d2,a1
    jsr -534(a6)
    btst #1,d0
    beq.s pqb_refuse
    movea.l PQB_GFX(a3),a6
    jsr -456(a6)            ; OwnBlitter
    jsr -228(a6)            ; WaitBlit
    lea $dff000,a4
    move.w #$0100,$40(a4)   ; D only, constant zero
    move.w #0,$42(a4)
    move.w #0,$66(a4)
    move.l PQB_MASK(a3),$54(a4)
    move.w PQB_SIZE(a3),$58(a4)
    jsr -228(a6)
    jsr -462(a6)            ; release while CPU emits crossings
    moveq #1,d0
    rts
pqb_refuse:
    moveq #0,d0
    rts

pqb_finish:
    movea.l PQB_GFX(a3),a6
    jsr -456(a6)
    jsr -228(a6)
    lea $dff000,a4
    move.w #$09f0,$40(a4)   ; A to D, full words
    move.w #$0012,$42(a4)   ; EFE | DESC, FCI=0
    move.l #-1,$44(a4)
    move.w #0,$64(a4)
    move.w #0,$66(a4)
    move.l PQB_LAST(a3),$50(a4)
    move.l PQB_LAST(a3),$54(a4)
    move.w PQB_SIZE(a3),$58(a4)
    jsr -228(a6)

    ; Independent bitplane writes, with A the bounded filled mask.
    ; Complementary minterms overwrite every pen bit, preserving C outside A.
    move.w #0,$42(a4)
    move.w (a2),d0
    sub.w PQB_PITCH(a3),d0
    move.w d0,$60(a4)
    move.w d0,$66(a4)
    lea 8(a2),a5
    moveq #0,d5
    move.b 5(a2),d5
    subq.w #1,d5
pqb_compose:
    move.w #$0b0a,d0        ; C AND NOT A
    lsr.l #1,d4
    bcc.s pqb_write
    move.w #$0bfa,d0        ; C OR A
pqb_write:
    move.w d0,$40(a4)
    move.l PQB_MASK(a3),$50(a4)
    move.l (a5)+,d1
    add.l PQB_DEST(a3),d1
    move.l d1,$48(a4)
    move.l d1,$54(a4)
    move.w PQB_SIZE(a3),$58(a4)
    jsr -228(a6)
    dbf d5,pqb_compose
    jsr -462(a6)
    rts
