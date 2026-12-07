; AGA_NATIVE_MIN_CPU: MC68020
; G4 dynamic physical Sprite geometry for variable private AGA screens.
; Source-derived from src/native/m19_s2/M19_S2J_GEOMETRY_MC68020.s authoritative blob
; e6509f85faa2e50db3ab5f129b718587e564eebb; historical source, current alpha.14 and DMA
; ownership unaffected. A0 new request is 13 LONGs (52 bytes).
; [44]=actual screen Width, [48]=actual screen Height, copied from the
; validated private AGA state by the FUTURE public caller. A1=8 LONGs.
; Hardware sprite widths 16/32/64 and 2/4 source planes stay constrained.
; This module does not publish Copper or call graphics.library.
; Return 0 reject, 1 fully visible, 2 clipped, 3 fully outside.
; NEXT INTEGRATION: S2j Public/limit normalize and S2k descriptors must
; use the same validated screen dimensions. DO NOT link this standalone
; module into the public Lib without those coupled corrections.
; AGA_NATIVE_MIN_CPU: MC68020
; S2j P1 standalone geometry and raster. Derived from the source contract
; of M19_S2F_CLIP_KERNEL_MC68020.s, not a binary export.
; No public token, no registry, OS or DMA access. All spans caller-pinned.
; Both entries preserve D1-D7/A0-A6; D0 is the result.
    bra.w AGSP_S2J_GEOMETRY
    bra.w AGSP_S2J_PLANE

; A0: 11 LONGs (44 bytes), A1: 8 LONGs (32 bytes), disjoint even spans.
; Input: anchor X/Y, original signed16 hotspot X/Y as LONGs, W/H, flip
; 0..3, effective screen rectangle L/T/R/B with exclusive ends.
; Output: bounded DMA X/Y, translation dx/dy, LOCAL L/T/R/B.
; Return 0 refusal (output untouched), 1 full, 2 partial, 3 outside
; (all eight output LONGs zero). No signed wrap or hotspot truncation.
G_X     equ 0
G_Y     equ 4
G_HX    equ 8
G_HY    equ 12
G_W     equ 16
G_H     equ 20
G_MODE  equ 24
G_L     equ 28
G_T     equ 32
G_R     equ 36
G_B     equ 40
G_SW    equ 44
G_SH    equ 48

AGSP_S2J_GEOMETRY:
    movem.l d1-d7/a0-a6,-(sp)
    lea -32(sp),sp
    movea.l sp,a2
    move.l a0,d6
    beq.w s2j_g_bad
    btst #0,d6
    bne.w s2j_g_bad
    move.l a1,d7
    beq.w s2j_g_bad
    btst #0,d7
    bne.w s2j_g_bad
    addi.l #52,d6
    bcs.w s2j_g_bad
    addi.l #32,d7
    bcs.w s2j_g_bad
    cmpa.l d6,a1
    bcc.w s2j_g_spans
    cmpa.l d7,a0
    bcs.w s2j_g_bad
s2j_g_spans:
    ; Screen W/H are validated before any bounded placement or output.
    ; Avoid treating a user crop rectangle as the physical screen size.
    move.l G_SW(a0),d4
    cmpi.l #16,d4
    bcs.w s2j_g_bad
    cmpi.l #32767,d4
    bhi.w s2j_g_bad
    move.l G_SH(a0),d5
    cmpi.l #1,d5
    bcs.w s2j_g_bad
    cmpi.l #32767,d5
    bhi.w s2j_g_bad
    move.l G_W(a0),d2
    cmpi.l #16,d2
    beq.w s2j_g_width
    cmpi.l #32,d2
    beq.w s2j_g_width
    cmpi.l #64,d2
    bne.w s2j_g_bad
s2j_g_width:
    cmp.l G_SW(a0),d2
    bhi.w s2j_g_bad          ; real physical screen narrower than sprite
    move.l G_H(a0),d3
    beq.w s2j_g_bad
    cmpi.l #256,d3
    bhi.w s2j_g_bad         ; preserve existing 256-line sprite frame limit
    cmp.l G_SH(a0),d3
    bhi.w s2j_g_bad
    move.l G_MODE(a0),d6
    cmpi.l #3,d6
    bhi.w s2j_g_bad
    move.l G_HX(a0),d4
    move.w d4,d7
    ext.l d7
    cmp.l d4,d7
    bne.w s2j_g_bad
    move.l G_HY(a0),d5
    move.w d5,d7
    ext.l d7
    cmp.l d5,d7
    bne.w s2j_g_bad
    btst #0,d6
    beq.w s2j_g_hx
    move.l d2,d7
    subq.l #1,d7
    sub.l d4,d7
    move.l d7,d4
s2j_g_hx:
    btst #1,d6
    beq.w s2j_g_hy
    move.l d3,d7
    subq.l #1,d7
    sub.l d5,d7
    move.l d7,d5
s2j_g_hy:
    move.l G_X(a0),d0
    sub.l d4,d0
    bvs.w s2j_g_bad
    move.l G_Y(a0),d1
    sub.l d5,d1
    bvs.w s2j_g_bad
    ; Validate rectangle before using it, even for an invisible image.
    move.l G_R(a0),d4
    cmp.l G_SW(a0),d4
    bhi.w s2j_g_bad
    cmp.l G_L(a0),d4
    bcs.w s2j_g_bad
    move.l G_B(a0),d5
    cmp.l G_SH(a0),d5
    bhi.w s2j_g_bad
    cmp.l G_T(a0),d5
    bcs.w s2j_g_bad
    cmp.l G_L(a0),d4
    beq.w s2j_g_empty
    cmp.l G_T(a0),d5
    beq.w s2j_g_empty
    ; Classify disjoint positions without forming unbounded right/bottom.
    cmp.l d4,d0
    bge.w s2j_g_empty
    move.l G_L(a0),d6
    sub.l d2,d6
    cmp.l d6,d0
    ble.w s2j_g_empty
    cmp.l d5,d1
    bge.w s2j_g_empty
    move.l G_T(a0),d6
    sub.l d3,d6
    cmp.l d6,d1
    ble.w s2j_g_empty
    ; Bounded physical origin, same fixed DMA width and height as S2f.
    move.l d0,d4
    bpl.w s2j_g_xhigh
    moveq #0,d4
s2j_g_xhigh:
    move.l G_SW(a0),d6
    sub.l d2,d6
    cmp.l d6,d4
    ble.w s2j_g_xok
    move.l d6,d4
s2j_g_xok:
    move.l d4,(a2)
    move.l d0,d6
    sub.l d4,d6
    move.l d6,8(a2)
    move.l d1,d5
    bpl.w s2j_g_yhigh
    moveq #0,d5
s2j_g_yhigh:
    move.l G_SH(a0),d6
    sub.l d3,d6
    cmp.l d6,d5
    ble.w s2j_g_yok
    move.l d6,d5
s2j_g_yok:
    move.l d5,4(a2)
    move.l d1,d6
    sub.l d5,d6
    move.l d6,12(a2)
    ; Intersect image and effective limit in screen space, then localize.
    move.l d0,d6
    cmp.l G_L(a0),d6
    bge.w s2j_g_left
    move.l G_L(a0),d6
s2j_g_left:
    sub.l d4,d6
    move.l d6,16(a2)
    move.l d1,d6
    cmp.l G_T(a0),d6
    bge.w s2j_g_top
    move.l G_T(a0),d6
s2j_g_top:
    sub.l d5,d6
    move.l d6,20(a2)
    move.l d0,d6
    add.l d2,d6
    cmp.l G_R(a0),d6
    ble.w s2j_g_right
    move.l G_R(a0),d6
s2j_g_right:
    sub.l d4,d6
    move.l d6,24(a2)
    move.l d1,d6
    add.l d3,d6
    cmp.l G_B(a0),d6
    ble.w s2j_g_bottom
    move.l G_B(a0),d6
s2j_g_bottom:
    sub.l d5,d6
    move.l d6,28(a2)
    moveq #2,d0
    move.l 8(a2),d7
    or.l 12(a2),d7
    or.l 16(a2),d7
    or.l 20(a2),d7
    bne.w s2j_g_publish
    cmp.l 24(a2),d2
    bne.w s2j_g_publish
    cmp.l 28(a2),d3
    bne.w s2j_g_publish
    moveq #1,d0
    bra.w s2j_g_publish
s2j_g_empty:
    movea.l a2,a3
    moveq #7,d7
s2j_g_zero:
    clr.l (a3)+
    dbra d7,s2j_g_zero
    moveq #3,d0
s2j_g_publish:
    moveq #7,d7
s2j_g_copy:
    move.l (a2)+,(a1)+
    dbra d7,s2j_g_copy
    bra.w s2j_g_return
s2j_g_bad:
    moveq #0,d0
s2j_g_return:
    lea 32(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; A0 original single plane (MSB-first), A1 detached output, A2 request.
; Request: W,H,flip,dx,dy,local L,T,R,B,source extent,dest extent (LONG).
; Return 1 or 0 with output untouched. All three spans disjoint, request
; even, extents exact. No OS calls. Clip mask independent of bitplane.
; Byte-oriented translation as S2f, optional reversed row/byte/bit order.
R_W     equ 0
R_H     equ 4
R_MODE  equ 8
R_DX    equ 12
R_DY    equ 16
R_L     equ 20
R_T     equ 24
R_R     equ 28
R_B     equ 32
R_SRC   equ 36
R_DST   equ 40

AGSP_S2J_PLANE:
    movem.l d1-d7/a0-a6,-(sp)
    move.l a2,d0
    beq.w s2j_p_bad
    btst #0,d0
    bne.w s2j_p_bad
    addi.l #44,d0
    bcs.w s2j_p_bad
    move.l R_W(a2),d6
    cmpi.l #16,d6
    beq.w s2j_p_width
    cmpi.l #32,d6
    beq.w s2j_p_width
    cmpi.l #64,d6
    bne.w s2j_p_bad
s2j_p_width:
    move.l R_H(a2),d5
    beq.w s2j_p_bad
    cmpi.l #256,d5
    bhi.w s2j_p_bad
    cmpi.l #3,R_MODE(a2)
    bhi.w s2j_p_bad
    move.l R_DX(a2),d0
    move.l d6,d3
    neg.l d3
    cmp.l d3,d0
    ble.w s2j_p_bad
    cmp.l d6,d0
    bge.w s2j_p_bad
    move.l R_DY(a2),d1
    move.l d5,d3
    neg.l d3
    cmp.l d3,d1
    ble.w s2j_p_bad
    cmp.l d5,d1
    bge.w s2j_p_bad
    move.l R_R(a2),d3
    cmp.l d6,d3
    bhi.w s2j_p_bad
    cmp.l R_L(a2),d3
    bcs.w s2j_p_bad
    move.l R_B(a2),d4
    cmp.l d5,d4
    bhi.w s2j_p_bad
    cmp.l R_T(a2),d4
    bcs.w s2j_p_bad
    ; For a non-empty mask, all translated pixels must be in the source.
    cmp.l R_L(a2),d3
    beq.w s2j_p_extent
    cmp.l R_T(a2),d4
    beq.w s2j_p_extent
    move.l R_L(a2),d2
    sub.l d0,d2
    bmi.w s2j_p_bad
    sub.l d0,d3
    cmp.l d6,d3
    bhi.w s2j_p_bad
    move.l R_T(a2),d2
    sub.l d1,d2
    bmi.w s2j_p_bad
    sub.l d1,d4
    cmp.l d5,d4
    bhi.w s2j_p_bad
s2j_p_extent:
    move.l d6,d7
    lsr.l #3,d7
    move.l d7,d6
    mulu.w d5,d6
    cmp.l R_SRC(a2),d6
    bne.w s2j_p_bad
    cmp.l R_DST(a2),d6
    bne.w s2j_p_bad
    move.l a0,d0
    beq.w s2j_p_bad
    move.l a1,d1
    beq.w s2j_p_bad
    add.l d6,d0
    bcs.w s2j_p_bad
    add.l d6,d1
    bcs.w s2j_p_bad
    cmpa.l d0,a1
    bcc.w s2j_p_req
    cmpa.l d1,a0
    bcs.w s2j_p_bad
s2j_p_req:
    move.l a2,d3
    addi.l #44,d3
    cmpa.l d0,a2
    bcc.w s2j_p_req_dst
    cmpa.l d3,a0
    bcs.w s2j_p_bad
s2j_p_req_dst:
    cmpa.l d1,a2
    bcc.w s2j_p_clear
    cmpa.l d3,a1
    bcs.w s2j_p_bad
s2j_p_clear:
    movea.l a1,a5
    move.l d6,d0
s2j_p_zero:
    clr.b (a5)+
    subq.l #1,d0
    bne.w s2j_p_zero
    move.l R_L(a2),d0
    cmp.l R_R(a2),d0
    beq.w s2j_p_ok
    move.l R_T(a2),d6
    cmp.l R_B(a2),d6
    beq.w s2j_p_ok
    lea s2j_reverse(pc),a6
s2j_p_row:
    move.l d6,d1
    mulu.w d7,d1
    lea 0(a1,d1.l),a5
    move.l d6,d1
    sub.l R_DY(a2),d1
    btst #1,11(a2)
    beq.w s2j_p_source_row
    move.l R_H(a2),d0
    subq.l #1,d0
    sub.l d1,d0
    move.l d0,d1
s2j_p_source_row:
    mulu.w d7,d1
    lea 0(a0,d1.l),a4
    move.l R_L(a2),d2
    lsr.l #3,d2
s2j_p_byte:
    move.l d2,d4
    lsl.l #3,d4
    sub.l R_DX(a2),d4
    move.l d4,d3
    asr.l #3,d3
    andi.l #7,d4
    bsr.w s2j_p_read
    move.l d1,d0
    lsl.w #8,d0
    addq.l #1,d3
    bsr.w s2j_p_read
    or.w d1,d0
    lsl.w d4,d0
    lsr.w #8,d0
    ; Mask the partial first and last bytes (also same-byte limits).
    moveq #-1,d5
    move.l d2,d3
    lsl.l #3,d3
    move.l R_L(a2),d1
    sub.l d3,d1
    ble.w s2j_p_left_ok
    lsr.b d1,d5
s2j_p_left_ok:
    addq.l #8,d3
    sub.l R_R(a2),d3
    ble.w s2j_p_right_ok
    moveq #-1,d1
    lsl.b d3,d1
    and.b d1,d5
s2j_p_right_ok:
    and.b d5,d0
    move.b d0,0(a5,d2.l)
    addq.l #1,d2
    move.l d2,d3
    lsl.l #3,d3
    cmp.l R_R(a2),d3
    blt.w s2j_p_byte
    addq.l #1,d6
    cmp.l R_B(a2),d6
    blt.w s2j_p_row
s2j_p_ok:
    moveq #1,d0
    bra.w s2j_p_return
s2j_p_bad:
    moveq #0,d0
s2j_p_return:
    movem.l (sp)+,d1-d7/a0-a6
    rts

; Read one oriented byte, zero outside row. D3 index, D7 stride.
; D1 is the only modified register.
s2j_p_read:
    moveq #0,d1
    cmp.l d7,d3
    bcc.w s2j_p_read_done
    btst #0,11(a2)
    beq.w s2j_p_read_plain
    move.l d7,d1
    subq.l #1,d1
    sub.l d3,d1
    move.b 0(a4,d1.l),d1
    andi.l #$ff,d1
    move.b 0(a6,d1.l),d1
    rts
s2j_p_read_plain:
    move.b 0(a4,d3.l),d1
s2j_p_read_done:
    rts
s2j_reverse:
    dc.b $00,$80,$40,$c0,$20,$a0,$60,$e0,$10,$90,$50,$d0,$30,$b0,$70,$f0
    dc.b $08,$88,$48,$c8,$28,$a8,$68,$e8,$18,$98,$58,$d8,$38,$b8,$78,$f8
    dc.b $04,$84,$44,$c4,$24,$a4,$64,$e4,$14,$94,$54,$d4,$34,$b4,$74,$f4
    dc.b $0c,$8c,$4c,$cc,$2c,$ac,$6c,$ec,$1c,$9c,$5c,$dc,$3c,$bc,$7c,$fc
    dc.b $02,$82,$42,$c2,$22,$a2,$62,$e2,$12,$92,$52,$d2,$32,$b2,$72,$f2
    dc.b $0a,$8a,$4a,$ca,$2a,$aa,$6a,$ea,$1a,$9a,$5a,$da,$3a,$ba,$7a,$fa
    dc.b $06,$86,$46,$c6,$26,$a6,$66,$e6,$16,$96,$56,$d6,$36,$b6,$76,$f6
    dc.b $0e,$8e,$4e,$ce,$2e,$ae,$6e,$ee,$1e,$9e,$5e,$de,$3e,$be,$7e,$fe
    dc.b $01,$81,$41,$c1,$21,$a1,$61,$e1,$11,$91,$51,$d1,$31,$b1,$71,$f1
    dc.b $09,$89,$49,$c9,$29,$a9,$69,$e9,$19,$99,$59,$d9,$39,$b9,$79,$f9
    dc.b $05,$85,$45,$c5,$25,$a5,$65,$e5,$15,$95,$55,$d5,$35,$b5,$75,$f5
    dc.b $0d,$8d,$4d,$cd,$2d,$ad,$6d,$ed,$1d,$9d,$5d,$dd,$3d,$bd,$7d,$fd
    dc.b $03,$83,$43,$c3,$23,$a3,$63,$e3,$13,$93,$53,$d3,$33,$b3,$73,$f3
    dc.b $0b,$8b,$4b,$cb,$2b,$ab,$6b,$eb,$1b,$9b,$5b,$db,$3b,$bb,$7b,$fb
    dc.b $07,$87,$47,$c7,$27,$a7,$67,$e7,$17,$97,$57,$d7,$37,$b7,$77,$f7
    dc.b $0f,$8f,$4f,$cf,$2f,$af,$6f,$ef,$1f,$9f,$5f,$df,$3f,$bf,$7f,$ff
