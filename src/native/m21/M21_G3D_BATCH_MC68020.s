; AGA_NATIVE_MIN_CPU: MC68020
; BOB1 batch on selected Safe PF; reuse G3A/G3C2 public native bodies.
; Structural preflight is atomic; a later source failure retains prior
; writes in the private page. Caller must rebuild and must not Swap.
G3D_COUNT equ C1_FRAME
G3D_CALLER equ G3D_COUNT+4
G3D_FIRST equ G3D_CALLER+4
G3D_CUR equ G3D_FIRST+4
G3D_LEFT equ G3D_CUR+4
G3D_ARGS equ G3D_LEFT+4
G3D_FRAME equ G3D_ARGS+16
m21_g3d_batch:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    lea -G3D_FRAME(sp),sp
    movea.l sp,a2
    move.l d3,G3D_COUNT(a2)
    move.l (a3)+,C1_BANK(a2)
    move.l a3,G3D_CALLER(a2)
    clr.l C1_OWNER(a2)
    cmpi.l #1,d3
    blo.w g3d_fail
    cmpi.l #65535,d3
    bhi.w g3d_fail
    bsr.l g3c_owner
    tst.l d0
    beq.w g3d_fail
    bsr.w g3d_bank
    tst.l d0
    beq.w g3d_fail
    move.l G3D_COUNT(a2),d0
    mulu.w #20,d0
    addi.l #16,d0
    cmp.l C1_LENGTH(a2),d0
    bne.w g3d_fail
    movea.l C1_BASE(a2),a0
    cmpi.l #$424f4231,(a0)
    bne.w g3d_fail
    cmpi.l #$00010014,4(a0)
    bne.w g3d_fail
    move.l G3D_COUNT(a2),d6
    cmp.l 8(a0),d6
    bne.w g3d_fail
    tst.l 12(a0)
    bne.w g3d_fail
    lea 16(a0),a4
    move.l a4,G3D_FIRST(a2)
g3d_preflight:
    cmpi.w #1,16(a4)
    beq.s g3d_agapic_id
    cmpi.w #2,16(a4)
    bne.w g3d_fail
    move.l 12(a4),d0
    cmpi.l #1,d0
    blo.w g3d_fail
    cmpi.l #4096,d0
    bhi.w g3d_fail
    bra.s g3d_kind_ok
g3d_agapic_id:
    tst.l 12(a4)
    bne.w g3d_fail
g3d_kind_ok:
    cmpi.w #1,18(a4)
    bhi.w g3d_fail
    move.l 8(a4),d0
    cmpi.l #5,d0
    blo.w g3d_fail
    cmpi.l #65535,d0
    bhi.w g3d_fail
    move.l (a4),d0
    cmpi.l #-32768,d0
    blt.w g3d_fail
    cmpi.l #32767,d0
    bgt.w g3d_fail
    move.l 4(a4),d0
    cmpi.l #-32768,d0
    blt.w g3d_fail
    cmpi.l #32767,d0
    bgt.w g3d_fail
    lea 20(a4),a4
    subq.l #1,d6
    bne.w g3d_preflight
    move.l G3D_FIRST(a2),G3D_CUR(a2)
    move.l G3D_COUNT(a2),G3D_LEFT(a2)
g3d_draw:
    ; Revalidate original owner and its two physical descriptor snapshots.
    bsr.l g3c_owner
    tst.l d0
    beq.w g3d_fail
    movea.l G3D_CUR(a2),a4
    move.l 8(a4),C1_BANK(a2)
    ; Both CPU backends resolve live banks themselves; first prove envelope
    ; identity and disjointness with both physical PFs, including padding.
    bsr.w g3d_bank
    tst.l d0
    beq.w g3d_fail
    movea.l G3D_CUR(a2),a4
    move.l (a4),G3D_ARGS(a2)
    move.l 4(a4),G3D_ARGS+4(a2)
    moveq #0,d3
    move.w 18(a4),d3
    cmpi.w #2,16(a4)
    beq.s g3d_ficon
    move.l 8(a4),G3D_ARGS+8(a2)
    ; G3A is a CPU painter, with no WaitBlit in the direct-bank wrapper.
    move.l d3,-(sp)
    movea.l C1_GFX(a2),a6
    jsr -228(a6)
    move.l (sp)+,d3
    lea G3D_ARGS(a2),a3
    bsr.l m21_image_bank
    bra.s g3d_drawn
g3d_ficon:
    move.l 12(a4),G3D_ARGS+8(a2)
    move.l 8(a4),G3D_ARGS+12(a2)
    lea G3D_ARGS(a2),a3
    bsr.l m21_g3c2_icon
g3d_drawn:
    cmpi.l #1,d3
    bne.s g3d_fail
    addi.l #20,G3D_CUR(a2)
    subq.l #1,G3D_LEFT(a2)
    bne.w g3d_draw
    moveq #1,d3
    bra.s g3d_exit
g3d_fail:
    moveq #0,d3
g3d_exit:
    movea.l G3D_CALLER(a2),a3
    lea G3D_FRAME(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Generic live DATA envelope (Fast or Chip); avoid CBlock's 1 MiB cap.
; C1_BASE/LENGTH/END are reused by the existing alias helper.
g3d_bank:
    move.l C1_BANK(a2),d0
    cmpi.l #5,d0
    blo.w g3d_no
    cmpi.l #65535,d0
    bhi.w g3d_no
    bsr.l g3c_getbank
    move.l a0,C1_BASE(a2)
    move.l a0,d6
    cmpi.l #24,d6
    blo.w g3d_no
    btst #0,d6
    bne.w g3d_no
    move.l d6,d0
    subi.l #24,d0
    bsr.w g3d_mem
    tst.l d0
    beq.w g3d_no
    move.l d6,d0
    bsr.w g3d_mem
    tst.l d0
    beq.w g3d_no
    movea.l d6,a0
    move.l -16(a0),d0
    cmp.l C1_BANK(a2),d0
    bne.s g3d_no
    move.w -12(a0),d0
    beq.s g3d_flags
    andi.w #$fffd,d0
    cmpi.w #1,d0
    bne.s g3d_no
g3d_flags:
    move.l -20(a0),d7
    cmpi.l #32,d7
    blo.s g3d_no
    subi.l #16,d7
    cmpi.l #$1000000,d7
    bhi.s g3d_no
    move.l d7,C1_LENGTH(a2)
    move.l d6,d0
    add.l d7,d0
    bcs.s g3d_no
    move.l d0,C1_END(a2)
    subq.l #1,d0
    bsr.s g3d_mem
    tst.l d0
    beq.s g3d_no
    movea.l C1_OWNER(a2),a4
    lea 108(a4),a0
    bsr.l g3c_noalias
    tst.l d0
    beq.s g3d_no
    lea 144(a4),a0
    bsr.l g3c_noalias
    rts
g3d_mem:
    movea.l d0,a1
    movea.l 4.w,a6
    jsr -534(a6)
    rts
g3d_no:
    moveq #0,d0
    rts
