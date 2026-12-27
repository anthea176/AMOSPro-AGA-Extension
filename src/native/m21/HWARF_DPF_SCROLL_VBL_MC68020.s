; AGA_NATIVE_MIN_CPU: MC68020
; Private VBL scroll worker, DPF2G fixed PF1 front. NOT wired into AP20.
; A1 = immutable/owned context (except OFFSET,TICKS,ENABLED).
; Owner must prove every extent and disjointness, reserve the band from
; ALL foreground writes/copies, and retire the interrupt before freeing.
; Only arm on a qualified raster where the entire copy precedes the band.
; No OS calls, no Blitter, no Copper mutation, no PF2, no wait in IRQ.
; Source: 16 phase blocks; for phase p, plane k and row r,
; data contains the periodic text strip starting at logical bit p.
; Each row repeats through PERIOD+WIDTH+15 bits (owner validates sizes).
; ROWBYTES is the visible band width rounded to words; no fixed screen size.
; Each destination pointer already includes the band's Y offset.
SC_ENABLED   equ 0
SC_OFFSET    equ 4
SC_PERIOD    equ 8
SC_TICKS     equ 12
SC_SOURCE    equ 16
SC_SRCSTRIDE equ 20
SC_PHASESIZE equ 24
SC_ROWBYTES  equ 28
SC_DSTSTRIDE equ 32
SC_HEIGHT    equ 36
SC_DEPTH     equ 40
SC_PLANES    equ 44             ; up to four private PF1 plane pointers
SC_SIZE      equ 60

HWARF_SCROLL_VBL:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a1,a4
    tst.l SC_ENABLED(a4)
    beq.w sc_exit
    move.l SC_OFFSET(a4),d0
    move.l d0,d1
    andi.l #15,d1
    mulu.l SC_PHASESIZE(a4),d1
    lsr.l #4,d0
    add.l d0,d0
    add.l d0,d1
    movea.l SC_SOURCE(a4),a2
    adda.l d1,a2
    lea SC_PLANES(a4),a5
    move.l SC_DEPTH(a4),d7
    subq.l #1,d7
sc_plane:
    movea.l (a5)+,a3
    move.l SC_HEIGHT(a4),d6
    subq.l #1,d6
sc_row:
    movea.l a2,a0
    movea.l a3,a1
    move.l SC_ROWBYTES(a4),d5
    move.l d5,d4
    lsr.l #2,d5
    beq.s sc_tail
    subq.l #1,d5
sc_long:
    move.l (a0)+,(a1)+
    dbf d5,sc_long
sc_tail:
    btst #1,d4
    beq.s sc_next
    move.w (a0)+,(a1)+
sc_next:
    adda.l SC_SRCSTRIDE(a4),a2
    adda.l SC_DSTSTRIDE(a4),a3
    dbf d6,sc_row
    dbf d7,sc_plane
    addq.l #1,SC_OFFSET(a4)
    move.l SC_OFFSET(a4),d0
    cmp.l SC_PERIOD(a4),d0
    blo.s sc_count
    clr.l SC_OFFSET(a4)
sc_count:
    addq.l #1,SC_TICKS(a4)
sc_exit:
    movem.l (sp)+,d1-d7/a0-a6
    moveq #0,d0                 ; Z=1: continue other Exec servers
    rts
