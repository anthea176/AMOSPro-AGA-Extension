; AGA_NATIVE_MIN_CPU: MC68020
; Private P2a, Fbin; no AP20, no display or allocation. All calls serialized
; by the task owning both BitMaps and context; pointers must remain live.
; A0 context, A1 packed LONG args (Line/Quad XY pairs or Fill/Clear x,y,w,h),
; D0 pen (Select: PF 1 or 2), A6 pinned graphics.library V39+.
; Return D0=1/0, D1 volatile; preserve D2-D7/A0-A6 and stack.
; Entries +0 Select, +4 Line, +8 Quad, +12 Fill, +16 Clear.
; Context (84 bytes): state=1 open/prepared, generation nonzero, PF=1/2,
; then two 36-byte descriptors (below). State other than 1 refuses ALL.
; Descriptor page state 1 = owner-confirmed exclusive nonvisible writable
; allocation, 0 = unavailable (including front, pending Safe, detached).
; No operation sets this state or consumes Safe/Disp. Owner must withdraw
; permission BEFORE publish/free; must know actual sizes and non-aliasing
; with other allocations, including visible pages not in this context.
; Row/stride/plane capacity are physical, W/H logical. Standard separate
; displayable bitmaps only. No fixed video mode/resolution; DPF 1..4 planes.
; Select changes only selected PF (even if not currently writable).
M21T_STATE  equ 0
M21T_GEN    equ 4
M21T_PF     equ 8
M21T_FIRST  equ 12
M21T_REC    equ 36
M21T_BM     equ 0
M21T_W      equ 4
M21T_H      equ 8
M21T_DEPTH  equ 12
M21T_STRIDE equ 16
M21T_ROWS   equ 20
M21T_CAP    equ 24
M21T_EPOCH  equ 28
M21T_SAFE   equ 32

    bra.w m21t_select
    bra.w m21t_line
    bra.w m21t_quad
    bra.w m21t_fill
    bra.w m21t_clear

m21t_select:
    move.l a0,d1
    cmpi.l #4096,d1
    blo.s m21t_sel_bad
    btst #0,d1
    bne.s m21t_sel_bad
    cmpi.l #1,M21T_STATE(a0)
    bne.s m21t_sel_bad
    move.l M21T_GEN(a0),d1
    beq.s m21t_sel_bad
    cmp.l M21T_FIRST+M21T_EPOCH(a0),d1
    bne.s m21t_sel_bad
    cmp.l M21T_FIRST+M21T_REC+M21T_EPOCH(a0),d1
    bne.s m21t_sel_bad
    cmpi.l #1,d0
    beq.s m21t_sel_ok
    cmpi.l #2,d0
    bne.s m21t_sel_bad
m21t_sel_ok:
    move.l d0,M21T_PF(a0)
    moveq #1,d0
    rts
m21t_sel_bad:
    moveq #0,d0
    rts

m21t_line:
    movem.l d2-d7/a0-a6,-(sp)
    moveq #0,d4
    bra.s m21t_draw
m21t_quad:
    movem.l d2-d7/a0-a6,-(sp)
    moveq #1,d4
    bra.s m21t_draw
m21t_clear:
    moveq #0,d0
m21t_fill:
    movem.l d2-d7/a0-a6,-(sp)
    moveq #2,d4
m21t_draw:
    move.l d0,d5
    movea.l a1,a3
    movea.l a0,a4
    move.l a4,d0
    cmpi.l #4096,d0
    blo.w m21t_bad
    btst #0,d0
    bne.w m21t_bad
    move.l a3,d0
    cmpi.l #4096,d0
    blo.w m21t_bad
    btst #0,d0
    bne.w m21t_bad
    cmpi.l #1,M21T_STATE(a4)
    bne.w m21t_bad
    move.l M21T_GEN(a4),d0
    beq.w m21t_bad
    lea M21T_FIRST(a4),a2
    lea M21T_REC(a2),a5
    cmp.l M21T_EPOCH(a2),d0
    bne.w m21t_bad
    cmp.l M21T_EPOCH(a5),d0
    bne.w m21t_bad
    move.l M21T_PF(a4),d0
    cmpi.l #1,d0
    beq.s m21t_selected
    cmpi.l #2,d0
    bne.w m21t_bad
    exg a2,a5
m21t_selected:
    cmpi.l #1,M21T_SAFE(a2)
    bne.w m21t_bad
    ; Check BOTH descriptors' physical geometry before using any planes.
    ; Selected/unselected may have different layout and Safe state.
    bsr.w m21t_meta
    tst.l d0
    beq.w m21t_bad
    exg a2,a5
    bsr.w m21t_meta
    exg a2,a5
    tst.l d0
    beq.w m21t_bad
    movea.l M21T_BM(a2),a4
    movea.l M21T_BM(a5),a0
    cmpa.l a0,a4
    beq.w m21t_bad
    ; Ensure selected ranges disjoint both internally and from other PF.
    ; Use actual physical extent, not logical bounds; cap is owner-known.
    move.l M21T_DEPTH(a2),d6
    subq.l #1,d6
    lea 8(a4),a1
m21t_plane:
    move.l (a1)+,d0
    ; m21t_meta has validated start/extent, so addition cannot wrap.
    move.l d0,d1
    add.l M21T_CAP(a2),d1      ; exclusive end
    move.l d6,d7
    movea.l a1,a0
    tst.l d7
    beq.s m21t_other
m21t_self_loop:
    move.l (a0)+,d2
    bsr.w m21t_overlap_self
    tst.l d3
    bne.w m21t_bad
    subq.l #1,d7
    bne.s m21t_self_loop
m21t_other:
    movea.l M21T_BM(a5),a0
    lea 8(a0),a0
    move.l M21T_DEPTH(a5),d7
m21t_other_loop:
    move.l (a0)+,d2
    cmp.l d1,d2
    bhs.s m21t_no_overlap
    add.l M21T_CAP(a5),d2
    cmp.l d2,d0
    blo.w m21t_bad
m21t_no_overlap:
    subq.l #1,d7
    bne.s m21t_other_loop
    dbf d6,m21t_plane

    move.l M21T_DEPTH(a2),d0
    move.l d5,d1
    lsr.l d0,d1
    bne.w m21t_bad
    move.l M21T_W(a2),d6
    move.l M21T_H(a2),d7

    move.l a6,d0
    cmpi.l #4096,d0
    blo.w m21t_bad
    btst #0,d0
    bne.w m21t_bad
    cmpi.w #39,20(a6)
    blo.w m21t_bad
    cmpi.w #960,16(a6)
    blo.w m21t_bad
    movea.l 4.w,a0
    move.l a0,d0
    cmpi.l #4096,d0
    blo.w m21t_bad
    btst #0,d0
    bne.w m21t_bad
    cmpi.w #534,16(a0)
    blo.w m21t_bad

    ; Line/Quad use the exact alpha35 checked entry, not a copied raster.
    cmpi.l #2,d4
    beq.s m21t_rectangle
    movea.l a4,a0
    movea.l a3,a1
    move.l d5,d0
    move.l d6,d1
    move.l d7,d2
    moveq #1,d3                ; ONLY after owner state/range validation
    tst.l d4
    bne.s m21t_do_quad
    bsr.w prim_checked_line
    bra.w m21t_done
m21t_do_quad:
    bsr.w prim_checked_quad
    bra.w m21t_done

; Selected rectangle: reject rather than clip, matching alpha35 Fill/Clear.
; Validate actual Gfx attributes and Chip endpoints before any OS draw.
m21t_rectangle:
    move.l (a3),d0
    bmi.w m21t_bad
    move.l 4(a3),d1
    bmi.w m21t_bad
    move.l 8(a3),d2
    ble.w m21t_bad
    move.l 12(a3),d3
    ble.w m21t_bad
    sub.l d2,d6
    bmi.w m21t_bad
    cmp.l d6,d0
    bhi.w m21t_bad
    sub.l d3,d7
    bmi.w m21t_bad
    cmp.l d7,d1
    bhi.w m21t_bad
    movea.l a4,a0
    moveq #12,d1
    jsr -960(a6)
    andi.l #10,d0
    cmpi.l #10,d0
    bne.w m21t_bad
    movea.l a4,a0
    moveq #8,d1
    jsr -960(a6)
    cmp.l M21T_W(a2),d0
    blo.w m21t_bad
    movea.l a4,a0
    moveq #0,d1
    jsr -960(a6)
    cmp.l M21T_ROWS(a2),d0
    bne.w m21t_bad
    movea.l a4,a0
    moveq #4,d1
    jsr -960(a6)
    cmp.l M21T_DEPTH(a2),d0
    bne.w m21t_bad
    movea.l a6,a5
    movea.l 4.w,a6
    move.l a6,d0
    cmpi.l #4096,d0
    blo.w m21t_bad
    btst #0,d0
    bne.w m21t_bad
    cmpi.w #534,16(a6)
    blo.w m21t_bad
    lea 8(a4),a0
    move.l M21T_DEPTH(a2),d6
    subq.l #1,d6
m21t_rect_chip:
    move.l (a0)+,d7
    ; A0/A1/D0/D1 volatile in Exec.
    move.l a0,-(sp)
    movea.l d7,a1
    jsr -534(a6)
    btst #1,d0
    beq.w m21t_chip_bad
    add.l M21T_CAP(a2),d7
    subq.l #1,d7
    movea.l d7,a1
    jsr -534(a6)
    btst #1,d0
    beq.w m21t_chip_bad
    movea.l (sp)+,a0
    dbf d6,m21t_rect_chip
    movea.l a5,a6
    ; R56 body: InitRastPort/SetRast or SetAPen+SetDrMd+RectFill,
    ; then WaitBlit before releasing the temporary RastPort.
    lea -128(sp),sp
    movea.l sp,a2
    movea.l a2,a1
    jsr -198(a6)
    move.l a4,4(a2)
    tst.l (a3)
    bne.s m21t_rect_partial
    tst.l 4(a3)
    bne.s m21t_rect_partial
    moveq #0,d0
    move.w (a4),d0
    lsl.l #3,d0
    cmp.l 8(a3),d0
    bne.s m21t_rect_partial
    moveq #0,d0
    move.w 2(a4),d0
    cmp.l 12(a3),d0
    bne.s m21t_rect_partial
    move.l d5,d0
    movea.l a2,a1
    jsr -234(a6)
    bra.s m21t_rect_wait
m21t_rect_partial:
    movea.l a2,a1
    move.l d5,d0
    jsr -342(a6)
    movea.l a2,a1
    moveq #0,d0
    jsr -354(a6)
    move.l (a3),d0
    move.l 4(a3),d1
    move.l d0,d2
    add.l 8(a3),d2
    subq.l #1,d2
    move.l d1,d3
    add.l 12(a3),d3
    subq.l #1,d3
    movea.l a2,a1
    jsr -306(a6)
m21t_rect_wait:
    jsr -228(a6)
    lea 128(sp),sp
    moveq #1,d0
    bra.s m21t_done
m21t_chip_bad:
    addq.l #4,sp
m21t_bad:
    moveq #0,d0
m21t_done:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; Metadata check on A2. Uses D0-D3/A0-A1, preserves caller state.
; Owner records uniform usable capacity per plane, >= physical extent.
m21t_meta:
    movea.l M21T_BM(a2),a0
    move.l a0,d0
    cmpi.l #4096,d0
    blo.w m21t_meta_bad
    btst #0,d0
    bne.w m21t_meta_bad
    move.l M21T_DEPTH(a2),d0
    subq.l #1,d0
    cmpi.l #3,d0
    bhi.w m21t_meta_bad
    addq.l #1,d0
    cmp.b 5(a0),d0
    bne.w m21t_meta_bad
    move.l M21T_W(a2),d1
    subq.l #1,d1
    cmpi.l #32766,d1
    bhi.w m21t_meta_bad
    addi.l #16,d1
    lsr.l #4,d1
    add.l d1,d1
    moveq #0,d2
    move.w (a0),d2
    cmp.l M21T_STRIDE(a2),d2
    bne.w m21t_meta_bad
    btst #0,d2
    bne.w m21t_meta_bad
    cmp.l d1,d2
    blo.w m21t_meta_bad
    move.l M21T_H(a2),d1
    subq.l #1,d1
    cmpi.l #32766,d1
    bhi.w m21t_meta_bad
    addq.l #1,d1
    moveq #0,d3
    move.w 2(a0),d3
    cmp.l M21T_ROWS(a2),d3
    bne.w m21t_meta_bad
    cmp.l d1,d3
    blo.w m21t_meta_bad
    mulu.w d3,d2
    cmp.l M21T_CAP(a2),d2
    bhi.w m21t_meta_bad
    lea 8(a0),a1
    subq.l #1,d0
m21t_meta_plane:
    move.l (a1)+,d1
    cmpi.l #4096,d1
    blo.w m21t_meta_bad
    btst #0,d1
    bne.w m21t_meta_bad
    add.l M21T_CAP(a2),d1
    bcs.w m21t_meta_bad
    dbf d0,m21t_meta_plane
    moveq #1,d0
    rts
m21t_meta_bad:
    moveq #0,d0
    rts

m21t_overlap_self:
    moveq #0,d3
    cmp.l d1,d2
    bhs.s m21t_overlap_end
    add.l M21T_CAP(a2),d2
    cmp.l d2,d0
    bhs.s m21t_overlap_end
    moveq #1,d3
m21t_overlap_end:
    rts

; Included unchanged, with the exact alpha35 CPU P2 build switch.
    include "src/native/primitives/PRIMITIVES_MC68020.s"
