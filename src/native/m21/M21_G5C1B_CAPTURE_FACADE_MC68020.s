; AGA_NATIVE_MIN_CPU: MC68020
; Private group280 facade. A0 request (X,Y,W,H,transparent,oldptr,oldlen,
; workptr,worklen,stageptr,stagelen); A1 960-byte cleared witness.
; D0=1/0, other registers preserved. Never writes bitmap or ColorMap.
g5c1b_facade:
    movem.l d1-d7/a0-a6,-(sp)
    move.l a0,-(sp)
    move.l a1,-(sp)
    bsr.l g5b2_write_allowed
    beq.w c1b_f_no
    bsr.l g3b_resolve
    tst.l d0
    beq.w c1b_f_no
    tst.l 760(a4)
    bne.w c1b_f_no
    cmpi.l #1,620(a4)
    bhi.w c1b_f_no
    cmpi.l #2,d5
    beq.s c1b_f_depth
    cmpi.l #4,d5
    bne.w c1b_f_no
c1b_f_depth:
    movea.l (sp),a6             ; output, recover gfx from owner later
    movea.l 4(sp),a3            ; request
    move.l 4(a2),d0
    cmpi.l #4096,d0
    bhi.w c1b_f_no
    sub.l 8(a3),d0
    bcs.w c1b_f_no
    cmp.l (a3),d0
    bcs.w c1b_f_no
    move.l 8(a2),d0
    cmpi.l #4096,d0
    bhi.w c1b_f_no
    sub.l 12(a3),d0
    bcs.w c1b_f_no
    cmp.l 4(a3),d0
    bcs.w c1b_f_no
    moveq #1,d0
    lsl.l d5,d0
    cmp.l 16(a3),d0
    bls.w c1b_f_no
    move.l 16(a2),d0
    cmpi.l #65535,d0
    bhi.w c1b_f_no
    move.l d0,44(a6)
    move.w 6(a2),48(a6)
    move.w 10(a2),50(a6)
    move.w d5,52(a6)
    move.w 2(a3),54(a6)
    move.w 6(a3),56(a6)
    move.w 14(a3),58(a6)
    move.w 18(a3),60(a6)
    move.w 10(a3),62(a6)
    move.l a4,64(a6)
    move.l 104(a4),68(a6)
    move.l 620(a4),72(a6)
    move.l a2,76(a6)
    move.l 100(a4),80(a6)
    move.l 60(a4),84(a6)
    move.l a1,88(a6)
    move.l 548(a4),92(a6)
    move.l 540(a4),96(a6)
    move.l d2,100(a6)          ; palette base validated by resolver
    movea.l a2,a0
    lea 104(a6),a1
    moveq #8,d0
c1b_f_desc:
    move.l (a0)+,(a1)+
    dbra d0,c1b_f_desc
    movea.l (a2),a0
    lea 8(a0),a0
    moveq #0,d6
c1b_f_plane:
    move.l (a0)+,d0
    move.l d0,140(a6,d6.l*4)   ; include physical padding in witness
    cmp.l d5,d6
    bhs.s c1b_f_spans
    move.l d0,0(a6,d6.l*4)
c1b_f_spans:
    move.l d0,d1
    add.l 24(a2),d1
    ; Independent allocations must not overlap even a padding plane.
    lea 20(a3),a1
    moveq #2,d7
c1b_f_overlap:
    move.l (a1)+,d3
    move.l (a1)+,d4
    beq.s c1b_f_next_span
    cmp.l d1,d3
    bhs.s c1b_f_next_span
    add.l d3,d4
    bcs.w c1b_f_no
    cmp.l d4,d0
    blo.w c1b_f_no
c1b_f_next_span:
    dbra d7,c1b_f_overlap
    addq.l #1,d6
    cmp.l 12(a2),d6
    blo.s c1b_f_plane
    ; Resolve the same pinned ColorMap again, after bitmap proof.
    move.l a6,-(sp)
    movea.l 548(a4),a6
    bsr.l m21o_cm
    movea.l (sp)+,a3
    tst.l d0
    beq.w c1b_f_no
    move.l a0,156(a3)
    move.l 100(a3),d0
    moveq #1,d1
    lsl.l d5,d1
    move.l d1,d7
    lea -192(sp),sp
    movea.l sp,a1
    jsr -900(a6)
    movea.l sp,a0
    lea 192(a3),a1
    subq.l #1,d7
c1b_f_rgb:
    move.b (a0),(a1)+
    move.b 4(a0),(a1)+
    move.b 8(a0),(a1)+
    lea 12(a0),a0
    dbra d7,c1b_f_rgb
    lea 192(sp),sp
    moveq #1,d0
    bra.s c1b_f_out
c1b_f_no:
    moveq #0,d0
c1b_f_out:
    addq.l #8,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
