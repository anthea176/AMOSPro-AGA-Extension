; AGA_NATIVE_MIN_CPU: MC68020
; P2b binding for P1b-owned bitmaps. Included in P2b CLI only.
; A0 = live P1b context, A1 = live 84-byte P2a context (initially zero).
; A6 = pinned GfxBase. D0=1/0; D1 volatile; D2-D7/A0-A6 preserved.
; Bind ONLY immediately after successful Prepare, before first Attach.
; PF1 OpenScreen front is NEVER writable. PF2 AllocBitMap detached is.
; Standard non-interleaved allocations only; cap = actual Rows*BytesPerRow.
; P2a checks overlap and pen/geometry/Chip before each write.
; Seal BEFORE any attach/detach/close attempt; no grant after failed attach,
; even if P1c rolled back. Retire only after P1b Close returns success/state0.
; Owner runs serially, never unloads live descriptors or P1 RasInfo.
m21p2b_bind:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    movea.l a1,a5
    tst.l (a5)
    bne.w m21p2b_bind_bad
    cmpi.l #1,(a4)
    bne.w m21p2b_bind_bad
    movea.l 12(a4),a2         ; ViewPort must be exactly Screen.ViewPort
    move.l 4(a4),d0
    beq.w m21p2b_bind_bad
    addi.l #44,d0
    cmp.l a2,d0
    bne.w m21p2b_bind_bad
    move.w 32(a2),d0
    btst #10,d0
    bne.w m21p2b_bind_bad
    movea.l 16(a4),a3
    move.l a3,d0
    beq.w m21p2b_bind_bad
    cmp.l 36(a2),d0
    bne.w m21p2b_bind_bad
    tst.l (a3)
    bne.w m21p2b_bind_bad
    tst.l 64(a4)
    bne.w m21p2b_bind_bad
    move.l 8(a4),d0
    beq.w m21p2b_bind_bad
    cmp.l 68(a4),d0
    bne.w m21p2b_bind_bad
    cmp.l 4(a3),d0
    beq.w m21p2b_bind_bad

    move.l 4(a5),d7          ; retained generation, no wrap/reuse
    addq.l #1,d7
    beq.w m21p2b_bind_bad
    lea 12(a5),a2
    movea.l 4(a3),a3         ; PF1 front, always unsafe
    move.l 44(a4),d6
    bsr.w m21p2b_descriptor
    tst.l d0
    beq.s m21p2b_bind_clear
    lea 48(a5),a2
    movea.l 8(a4),a3         ; PF2 owned, detached
    move.l 56(a4),d6
    bsr.w m21p2b_descriptor
    tst.l d0
    beq.s m21p2b_bind_clear
    ; PF2 must cover actual requested allocation, not just logical view.
    move.l 16(a2),d0
    lsl.l #3,d0
    cmp.l 48(a4),d0
    blo.s m21p2b_bind_clear
    move.l 20(a2),d0
    cmp.l 52(a4),d0
    blo.s m21p2b_bind_clear
    move.l 16(a2),d0
    cmp.l 92(a4),d0
    bne.s m21p2b_bind_clear
    move.l #1,80(a5)         ; only detached PF2 granted
    move.l d7,4(a5)
    move.l #1,8(a5)
    move.l #1,(a5)           ; publish draw context last
    moveq #1,d0
    bra.s m21p2b_bind_out
m21p2b_bind_clear:
    movea.l a5,a1
    bsr.w m21p2b_retire      ; failed bind was never published
m21p2b_bind_bad:
    moveq #0,d0
m21p2b_bind_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; A2 descriptor, A3 live bitmap, A4 P1 owner, D6 requested depth,
; D7 next generation. Attribute check uses real gfx library, not probe constants.
m21p2b_descriptor:
    move.l a3,d0
    cmpi.l #4096,d0
    blo.w m21p2b_desc_bad
    btst #0,d0
    bne.w m21p2b_desc_bad
    cmpi.l #1,d6
    blo.w m21p2b_desc_bad
    cmpi.l #4,d6
    bhi.w m21p2b_desc_bad
    movea.l a3,a0
    moveq #12,d1
    jsr -960(a6)
    andi.l #14,d0            ; DISPLAYABLE+STANDARD, NOT INTERLEAVED
    cmpi.l #10,d0
    bne.w m21p2b_desc_bad
    movea.l a3,a0
    moveq #4,d1
    jsr -960(a6)
    cmp.l d6,d0
    bne.w m21p2b_desc_bad
    cmp.b 5(a3),d0
    bne.w m21p2b_desc_bad
    movea.l a3,a0
    moveq #8,d1
    jsr -960(a6)
    cmp.l 36(a4),d0
    blo.w m21p2b_desc_bad
    movea.l a3,a0
    moveq #0,d1
    jsr -960(a6)
    cmp.l 40(a4),d0
    blo.w m21p2b_desc_bad
    moveq #0,d2
    move.w 2(a3),d2
    cmp.l d2,d0
    bne.w m21p2b_desc_bad
    moveq #0,d3
    move.w (a3),d3
    beq.w m21p2b_desc_bad
    btst #0,d3
    bne.w m21p2b_desc_bad
    move.l d3,d0
    lsl.l #3,d0
    cmp.l 36(a4),d0
    blo.s m21p2b_desc_bad
    move.l a3,(a2)
    move.l 36(a4),4(a2)
    move.l 40(a4),8(a2)
    move.l d6,12(a2)
    move.l d3,16(a2)
    move.l d2,20(a2)
    mulu.w d3,d2
    move.l d2,24(a2)
    move.l d7,28(a2)
    clr.l 32(a2)
    moveq #1,d0
    rts
m21p2b_desc_bad:
    moveq #0,d0
    rts

; Seal idempotently. Never restore rights on attach failure or detach.
; Caller must call BEFORE OS may publish or retire the pages.
m21p2b_seal:
    move.l #2,(a1)
    clr.l 44(a1)
    clr.l 80(a1)
    rts

; Only after confirmed Close/state0 or an unpublished bind failure.
; Keep generation; clear pointers, selection and both permission words.
m21p2b_retire:
    clr.l (a1)
    clr.l 8(a1)
    lea 12(a1),a0
    moveq #17,d0
m21p2b_retire_loop:
    clr.l (a0)+
    dbf d0,m21p2b_retire_loop
    rts

; P2b diagnostics: prove PF1 front refuses, draw PF2 while detached.
; No visible write, no new buffer, no animation. Rects/Line/Quad selected
; to show a frame with transparent holes (pen0), 16 bands and slanted face.
m21p2b_prepare_scene:
    movem.l d2-d7/a2-a6,-(sp)
    lea m21d_context,a0
    lea m21p2b_target,a1
    movea.l m21d_gfxbase,a6
    bsr.w m21p2b_bind
    tst.l d0
    beq.w m21p2b_scene_bad
    lea m21p2b_target,a0
    lea m21p2b_probe(pc),a1
    moveq #15,d0
    bsr.w m21t_fill
    tst.l d0
    bne.w m21p2b_scene_bad     ; PF1 FRONT MUST NOT DRAW
    lea m21p2b_target,a0
    moveq #2,d0
    bsr.w m21t_select
    tst.l d0
    beq.w m21p2b_scene_bad
    lea m21p2b_target,a0
    lea m21p2b_full(pc),a1
    bsr.w m21t_clear
    tst.l d0
    beq.w m21p2b_scene_bad
    lea m21p2b_band,a2
    clr.l (a2)
    moveq #0,d6
m21p2b_band_loop:
    lea m21p2b_target,a0
    movea.l a2,a1
    move.l d6,d0
    bsr.w m21t_fill
    tst.l d0
    beq.w m21p2b_scene_bad
    addi.l #20,(a2)
    addq.l #1,d6
    cmpi.l #16,d6
    blo.s m21p2b_band_loop
    lea m21p2b_target,a0
    lea m21p2b_quad(pc),a1
    moveq #10,d0
    bsr.w m21t_quad
    tst.l d0
    beq.s m21p2b_scene_bad
    lea m21p2b_target,a0
    lea m21p2b_hole(pc),a1
    bsr.w m21t_clear
    tst.l d0
    beq.s m21p2b_scene_bad
    lea m21p2b_target,a0
    lea m21p2b_line(pc),a1
    moveq #15,d0
    bsr.w m21t_line
    tst.l d0
    beq.s m21p2b_scene_bad
    lea m21p2b_pre_msg(pc),a0
    moveq #m21p2b_pre_end-m21p2b_pre_msg,d0
    bsr.w m21d_write
    moveq #1,d0
    bra.s m21p2b_scene_out
m21p2b_scene_bad:
    moveq #0,d0
m21p2b_scene_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; Post-attach prove selection/draw rights have not survived publication.
m21p2b_check_sealed:
    move.l a6,-(sp)
    movea.l m21d_gfxbase,a6
    lea m21p2b_target,a0
    moveq #1,d0
    bsr.w m21t_select
    tst.l d0
    bne.s m21p2b_sealed_bad
    lea m21p2b_target,a0
    lea m21p2b_probe(pc),a1
    moveq #15,d0
    bsr.w m21t_fill
    tst.l d0
    bne.s m21p2b_sealed_bad
    lea m21p2b_sealed_msg(pc),a0
    moveq #m21p2b_sealed_end-m21p2b_sealed_msg,d0
    bsr.w m21d_write
    moveq #1,d0
    bra.s m21p2b_sealed_out
m21p2b_sealed_bad:
    moveq #0,d0
m21p2b_sealed_out:
    movea.l (sp)+,a6
    rts

m21p2b_probe: dc.l 0,0,1,1
m21p2b_full:  dc.l 0,0,320,200
m21p2b_quad:  dc.l 65,65,257,82,217,177,43,153
m21p2b_hole:  dc.l 120,105,64,26
m21p2b_line:  dc.l -5,185,319,185
m21p2b_pre_msg: dc.b "P2B PF1 FRONT REFUSED; PF2 DETACHED DRAW OK",10
m21p2b_pre_end:
m21p2b_sealed_msg: dc.b "P2B PUBLISHED: SELECT AND DRAW REFUSED",10
m21p2b_sealed_end:
    even
    include "src/native/m21/M21_P2A_DRAW_TARGET_MC68020.s"
