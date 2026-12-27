; AGA_NATIVE_MIN_CPU: MC68020
; Alpha.36 DPF public adapters, called by the AP20 route gate only.
; A0 = live/pinned P1b context, A6 = pinned graphics.library V39+.
; A5 = caller AMOS base, A3 = reverse LONG argument stack, D3 = last arg.
; Function return D2=0 integer, D3=result. Preserve D0/D1/D4-D7/
; A0-A2/A4-A6. Consume the same A3 bytes on success and all refusals.
; No context or library ownership acquired here; owner and DB serialize.
; P1b state3 = attached, P2a context at +96; DB state1 and selected Safe
; required before pixel writes. PF2 dirty set ONLY after successful draw.
; Shared exact P2a + primitive kernels; assemble PRIM_P2=1.
; Palette Set/Get go through owner (independent logical-local pen).
M21A36D_TARGET equ 96
M21A36D_SELECT equ 104
M21A36D_DBSTATE equ 180
M21A36D_PF2DIRTY equ 188

M21A36_DRAW_SELECT:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #0,d6
    cmpi.l #3,(a0)
    bne.w m21a36d_return_zero
    cmpi.l #2,M21A36D_DBSTATE(a0)
    beq.w m21a36d_return_zero
    move.l d3,d0
    lea M21A36D_TARGET(a0),a0
    bsr.w m21t_select
    bra.w m21a36d_return

M21A36_DRAW_LINE:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #0,d6
    moveq #3,d4
    bra.s m21a36d_pack
M21A36_DRAW_QUAD:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #1,d6
    moveq #7,d4
    bra.s m21a36d_pack
M21A36_DRAW_FILL:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #2,d6
    moveq #3,d4
m21a36d_pack:
    move.l d3,d5                ; pen, then [X1,Y1,...] / [x,y,w,h]
    lea -32(sp),sp
    movea.l sp,a1
    lea 4(a1,d4.l*4),a2         ; one past end of packed args
    bra.s m21a36d_pop
M21A36_DRAW_CLEAR:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #2,d6
    moveq #2,d4
    moveq #0,d5                 ; Clear last arg is h, not pen
    lea -32(sp),sp
    movea.l sp,a1
    move.l d3,12(a1)
    lea 12(a1),a2
m21a36d_pop:
    move.l (a3)+,-(a2)
    dbf d4,m21a36d_pop

    moveq #0,d0                 ; reject only after popping all AMOS args
    cmpi.l #3,(a0)
    ifd HWARF_DPF2E
    bne.w m21a36d_draw_done
    else
    bne.s m21a36d_draw_done
    endc
    cmpi.l #1,M21A36D_DBSTATE(a0)
    bne.s m21a36d_draw_done
    ifd M21_DPF_PAD
    ; Reject padded/negative pens before any physical drawing operation.
    move.l M21A36D_SELECT(a0),d1
    cmpi.l #1,d1
    beq.s m21a36d_log1
    cmpi.l #2,d1
    bne.s m21a36d_draw_done
    move.l M21_LOG2(a0),d1
    bra.s m21a36d_logdepth
m21a36d_log1:
    move.l M21_LOG1(a0),d1
m21a36d_logdepth:
    cmpi.l #1,d1
    blo.s m21a36d_draw_done
    cmpi.l #4,d1
    bhi.s m21a36d_draw_done
    move.l d5,d7
    lsr.l d1,d7
    bne.s m21a36d_draw_done
    endif
    movea.l a0,a4
    ifd HWARF_DPF2E
    ifd HWARF_DPF2F
    bsr.w m21f_primitive_mark
    else
    bsr.w m21e_primitive_mark
    endc
    endc
    lea M21A36D_TARGET(a0),a0
    move.l d5,d0
    tst.l d6
    bne.s m21a36d_not_line
    bsr.w m21t_line
    bra.s m21a36d_dirty
m21a36d_not_line:
    cmpi.l #1,d6
    bne.s m21a36d_rectangle
    bsr.w m21t_quad
    bra.s m21a36d_dirty
m21a36d_rectangle:
    bsr.w m21t_fill
m21a36d_dirty:
    ifd HWARF_DPF2E
    bsr.w m21e_clear_known
    endc
    tst.l d0
    beq.s m21a36d_draw_done
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.s m21a36d_draw_done
    move.l #1,M21A36D_PF2DIRTY(a4)
m21a36d_draw_done:
    lea 32(sp),sp
    bra.s m21a36d_return

M21A36_DRAW_PALETTE_SET:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7                ; B
    move.l (a3)+,d6             ; G
    move.l (a3)+,d5             ; R
    move.l (a3)+,d4             ; pen
    cmpi.l #255,d7              ; unsigned, reject negative or >255
    bhi.s m21a36d_return_zero
    cmpi.l #255,d6
    bhi.s m21a36d_return_zero
    cmpi.l #255,d5
    bhi.s m21a36d_return_zero
    cmpi.l #3,(a0)
    bne.s m21a36d_return_zero
    cmpi.l #2,M21A36D_DBSTATE(a0)
    beq.s m21a36d_return_zero
    move.l d5,d1
    lsl.l #8,d1
    or.l d6,d1
    lsl.l #8,d1
    or.l d7,d1
    move.l d4,d0
    bsr.w M21A36_PALETTE_SET
    bra.s m21a36d_return
M21A36_DRAW_PALETTE_GET:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #-1,d0                ; invalid state is -1, not black
    cmpi.l #3,(a0)
    bne.s m21a36d_return
    cmpi.l #2,M21A36D_DBSTATE(a0)
    beq.s m21a36d_return
    move.l d3,d0
    bsr.w M21A36_PALETTE_GET
    bra.s m21a36d_return
m21a36d_return_zero:
    moveq #0,d0
m21a36d_return:
    move.l d0,d3
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

M21A36_DRAW_WAIT_VBL:
    movem.l d0-d7/a0-a6,-(sp)   ; original Wait Vbl instruction preserves all
    cmpi.l #3,(a0)
    bne.s m21a36d_wait_out
    jsr -270(a6)
m21a36d_wait_out:
    movem.l (sp)+,d0-d7/a0-a6
    rts

    include "src/native/m21/M21_P2A_DRAW_TARGET_MC68020.s"
