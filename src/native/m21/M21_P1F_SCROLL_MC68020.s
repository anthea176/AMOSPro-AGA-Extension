; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1f code-only helper included by P1d for M21_P1F_SCROLL.
; 320x200 VISIBLE CLIP, independently allocated PF1 320x200,
; PF2 352x224. Actual BytesPerRow is read for EACH bitmap.
; This intentionally writes directly into DISPLAYED Chip bitplanes,
; with NO double buffering and NO claim of tear-free presentation.
; All eight Chip plane starts and last visible bytes were verified by
; m21e_fill_all BEFORE ATTACH; run requires context state 3.
; The quiet private Intuition Screen owns PF1. P1b owns PF2.
; P1c DETACH and P1b CLOSE must finish before memory can be freed.
; No custom Copper, sprite channel, blitter ownership or OS takeover.
;
; PF1: eight 8-pixel-wide vertical color bars, frame shifts 1px LEFT.
;      A 64px cyclic 4-plane master line is shifted on each frame.
; PF2: four 16-row horizontal bands, moving UP 1px per frame.
;      Local pens 0,5,10,15; 0 transparent and exposes PF1.
; 192 frames (=3 pattern cycles), WaitTOF after EACH completed pair.
; WaitTOF does not make visible writes atomic and is not a FPS proof.
;
; Expects symbols m21d_context, m21d_gfxbase, m21f_frame,
; m21f_linebuf in main HUNK writable DATA. No new allocations.
; All entrypoints preserve D2-D7/A2-A6; m21f_run returns D0=1/0.

    ifd M21_P1G_QUALIFY
M21F_FRAMES equ 128
M21F_COL_MASK equ 15
M21F_MASTER_SIZE equ 17
M21F_ROW_MASK equ 127
M21F_ROW_SHIFT equ 3
    else
M21F_FRAMES equ 192
M21F_COL_MASK equ 7
M21F_MASTER_SIZE equ 9
M21F_ROW_MASK equ 63
M21F_ROW_SHIFT equ 4
    endc

m21f_run:
    movem.l d2-d7/a2-a6,-(sp)
    clr.l m21f_frame
    moveq #0,d0
    cmpi.l #3,m21d_context
    bne.s m21f_run_out
m21f_frame_loop:
    bsr.w m21f_draw_pf1
    bsr.w m21f_draw_pf2
    movea.l m21d_gfxbase,a6
    jsr -270(a6)                ; graphics.WaitTOF in task context
    addq.l #1,m21f_frame
    cmpi.l #M21F_FRAMES,m21f_frame
    bcs.s m21f_frame_loop
    moveq #1,d0
m21f_run_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; PF1: 40-byte line cache in HUNK DATA, copied in longwords to Chip.
; Horizontal fine phase=(frame & 7), coarse=(frame>>3)&7.
; For pixel x, displayed PF1 pen is
; master[((x+frame) >> 3) & 7] = [1,3,7,15,14,12,8,0].
m21f_draw_pf1:
    movem.l d2-d7/a2-a6,-(sp)
    movea.l m21d_context+16,a2  ; OS-owned RasInfo1
    movea.l 4(a2),a2            ; PF1 BitMap
    moveq #0,d5
    move.w (a2),d5              ; PF1 actual STANDARD BytesPerRow
    lea 8(a2),a5                ; BitMap.Planes[]
    move.l m21f_frame,d6
    andi.l #7,d6                ; fine phase 0..7 pixels
    move.l m21f_frame,d7
    lsr.l #3,d7
    andi.l #M21F_COL_MASK,d7                ; coarse phase 0..7 bytes
    lea m21f_pf1_master(pc),a4
    moveq #3,d4                 ; all FOUR actual PF1 planes
m21f_x_plane:
    movea.l (a5)+,a3
    lea m21f_linebuf,a2         ; CPU-only buffer, never DMA source
    moveq #0,d3
m21f_x_build_byte:
    move.l d3,d0
    add.l d7,d0
    andi.l #M21F_COL_MASK,d0
    moveq #0,d1
    move.b 0(a4,d0.w),d1
    lsl.w #8,d1
    move.b 1(a4,d0.w),d0        ; 9th sentinel byte wraps cycle
    or.w d0,d1
    lsl.w d6,d1
    lsr.w #8,d1
    move.b d1,(a2)+
    addq.w #1,d3
    cmpi.w #40,d3
    bcs.s m21f_x_build_byte

    move.w #199,d2
m21f_x_row:
    lea m21f_linebuf,a2
    moveq #9,d1                 ; 10 LONGs = 40 visible bytes
m21f_x_copy:
    move.l (a2)+,(a3)+
    dbf d1,m21f_x_copy
    adda.l d5,a3
    suba.l #40,a3               ; preserve PF1 actual row stride
    dbf d2,m21f_x_row
    lea M21F_MASTER_SIZE(a4),a4                ; one 8-byte master + wrap byte
    dbf d4,m21f_x_plane
    movem.l (sp)+,d2-d7/a2-a6
    rts

; PF2: local palette indices 0,5,10,15. Uniform X, variable Y.
; Each 16-line band uses one pen: only the 40 visible bytes per row
; are written; PF2's extra 32 pixels and 24 lines remain untouched.
m21f_draw_pf2:
    movem.l d2-d7/a2-a6,-(sp)
    movea.l m21d_context+8,a2   ; M21-owned PF2 BitMap
    moveq #0,d5
    move.w (a2),d5              ; PF2 actual independent stride
    lea 8(a2),a5
    moveq #0,d4                 ; plane index 0..3
m21f_y_plane:
    movea.l (a5)+,a3
    moveq #0,d2                 ; visible row 0..199
m21f_y_row:
    move.l m21f_frame,d3
    add.l d2,d3
    andi.l #M21F_ROW_MASK,d3
    lsr.l #M21F_ROW_SHIFT,d3                 ; band 0..3
    lea m21f_pf2_pens(pc),a4
    moveq #0,d0
    move.b 0(a4,d3.w),d0
    btst d4,d0
    beq.s m21f_y_zero
    moveq #-1,d1                ; $FFFFFFFF if plane bit set
    bra.s m21f_y_fill
m21f_y_zero:
    moveq #0,d1
m21f_y_fill:
    moveq #9,d6                 ; 10 longs = 40 visible bytes
m21f_y_long:
    move.l d1,(a3)+
    dbf d6,m21f_y_long
    adda.l d5,a3
    suba.l #40,a3
    addq.w #1,d2
    cmpi.w #200,d2
    bcs.s m21f_y_row
    addq.w #1,d4
    cmpi.w #4,d4
    bcs.w m21f_y_plane
    movem.l (sp)+,d2-d7/a2-a6
    rts

; 8 columns x 8 pixels, local PF1 pens 1,3,7,15,14,12,8,0.
; Each plane has its own 8-byte cyclic sequence + 1 wrap byte.
m21f_pf1_master:
    ifd M21_P1G_QUALIFY
    dc.b $00,$ff,$00,$ff,$00,$ff,$00,$ff,$00,$ff,$00,$ff,$00,$ff,$00,$ff,$00
    dc.b $00,$00,$ff,$ff,$00,$00,$ff,$ff,$00,$00,$ff,$ff,$00,$00,$ff,$ff,$00
    dc.b $00,$00,$00,$00,$ff,$ff,$ff,$ff,$00,$00,$00,$00,$ff,$ff,$ff,$ff,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$00
    else
    dc.b $ff,$ff,$ff,$ff,$00,$00,$00,$00,$ff
    dc.b $00,$ff,$ff,$ff,$ff,$00,$00,$00,$00
    dc.b $00,$00,$ff,$ff,$ff,$ff,$00,$00,$00
    dc.b $00,$00,$00,$ff,$ff,$ff,$ff,$00,$00
    endc
m21f_pf2_pens:
    ifd M21_P1G_QUALIFY
    dc.b 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
    else
    dc.b 0,5,10,15
    endc
    even
