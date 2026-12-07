; AGA_NATIVE_MIN_CPU: MC68020
; G4 collision math for dynamic-screen sprites and 1-plane AGBO Bob masks.
; Source provenance: src/native/m19_s2/M19_S2K_COLLISION_MC68020.s
; exact Git blob 32c4336f1135e5104b569bb74daa84ccd415a026.
; Only four bound comparisons are source-generalised: source W/H and
; effective clip R/B become 32767 instead of legacy 4096/4096/320/256.
; Fixed AGA sprite W=16/32/64, H<=256, mask depth, bitfield safety,
; half-open intersection and ABI remain unchanged. No OS, DMA or Copper.
; Private source ONLY; coupled S2j public/S2k Sprite-descriptor changes
; are prerequisites to linking and activating the runtime version.
; AGA_NATIVE_MIN_CPU: MC68020
; S2k-P1 private read-only collision core. Source design based on
; P2a collision kernel and S2j original planes, not on disassembly.
; A0/A1 pinned readable 56-byte descriptors; D0 mode 0 rect / 1 pixel.
; D0 result 1 hit, 0 no hit, -1 invalid. D1-D7/A0-A6 and SP preserved.
; Both descriptors validated before any no-hit return. No OS, allocation,
; registry, bank, graphics or DMA access. Caller owns and pins all spans.
;
; World clip L/T/R/B is exclusive, within 0..32767, or all zero.
; Origin is anchor minus reflected hotspot, NOT the clamped DMA origin.
; W/H useful original dimensions; stride=2*ceil(W/16); plane=stride*H.
; MODE bits H,V. N=0 opaque Bob, 1 AGBO mask, 2/4 AGSP original planes.
; DATA is even pointer to N contiguous plane-major planes, LEN exact.
; N=0 requires DATA=LEN=0. Original source never includes DMA control words.
    bra.w AGSP_S2K_COLLISION

C_L      equ 0
C_T      equ 4
C_R      equ 8
C_B      equ 12
C_OX     equ 16
C_OY     equ 20
C_W      equ 24
C_H      equ 28
C_STRIDE equ 32
C_PLANE  equ 36
C_MODE   equ 40
C_N      equ 44
C_DATA   equ 48
C_LEN    equ 52
C_SIZE   equ 56
F_MODE   equ 0
F_A      equ 4
F_B      equ 8
F_L      equ 12
F_T      equ 16
F_R      equ 20
F_BOT    equ 24

AGSP_S2K_COLLISION:
    movem.l d1-d7/a0-a6,-(sp)
    lea -28(sp),sp
    movea.l sp,a2
    move.l d0,F_MODE(a2)
    move.l a0,F_A(a2)
    move.l a1,F_B(a2)
    cmpi.l #1,d0
    bhi.w s2k_bad
    movea.l a0,a4
    bsr.w s2k_validate
    tst.l d0
    beq.w s2k_bad
    movea.l F_B(a2),a4
    bsr.w s2k_validate
    tst.l d0
    beq.w s2k_bad
    movea.l F_A(a2),a0
    movea.l F_B(a2),a1
    ; Half-open rectangle intersection, after complete validation.
    move.l C_L(a0),d4
    cmp.l C_L(a1),d4
    bge.s s2k_left
    move.l C_L(a1),d4
s2k_left:
    move.l d4,F_L(a2)
    move.l C_T(a0),d5
    cmp.l C_T(a1),d5
    bge.s s2k_top
    move.l C_T(a1),d5
s2k_top:
    move.l d5,F_T(a2)
    move.l C_R(a0),d6
    cmp.l C_R(a1),d6
    ble.s s2k_right
    move.l C_R(a1),d6
s2k_right:
    move.l d6,F_R(a2)
    cmp.l d4,d6
    ble.w s2k_no
    move.l C_B(a0),d7
    cmp.l C_B(a1),d7
    ble.s s2k_bottom
    move.l C_B(a1),d7
s2k_bottom:
    move.l d7,F_BOT(a2)
    cmp.l d5,d7
    ble.w s2k_no
    tst.l F_MODE(a2)
    beq.w s2k_yes
    ; Compare up to 8 world pixels at a time. No complete mask or
    ; oriented variant is materialized. Last chunk never reads padding
    ; as a useful pixel; source-byte reads are bounded by the descriptor.
s2k_row:
    move.l F_L(a2),d4
s2k_next_chunk:
    move.l F_R(a2),d6
    sub.l d4,d6
    cmpi.l #8,d6
    bls.s s2k_chunk_size
    moveq #8,d6
s2k_chunk_size:
    movea.l F_A(a2),a4
    bsr.w s2k_chunk
    tst.b d0
    beq.s s2k_advance
    move.l d0,d7
    movea.l F_B(a2),a4
    bsr.w s2k_chunk
    and.b d7,d0
    bne.w s2k_yes
s2k_advance:
    add.l d6,d4
    cmp.l F_R(a2),d4
    blt.s s2k_next_chunk
    addq.l #1,d5
    cmp.l F_BOT(a2),d5
    blt.s s2k_row
s2k_no:
    moveq #0,d0
    bra.s s2k_return
s2k_yes:
    moveq #1,d0
    bra.s s2k_return
s2k_bad:
    moveq #-1,d0
s2k_return:
    lea 28(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts

; A4 descriptor. Check arithmetic/metadata, not OS ownership or actual
; mapped memory: these are caller obligations even for rectangle mode.
s2k_validate:
    move.l a4,d0
    beq.w s2k_invalid
    btst #0,d0
    bne.w s2k_invalid
    addi.l #C_SIZE,d0
    bcs.w s2k_invalid
    move.l C_W(a4),d1
    beq.w s2k_invalid
    cmpi.l #32767,d1
    bhi.w s2k_invalid
    move.l C_H(a4),d2
    beq.w s2k_invalid
    cmpi.l #32767,d2
    bhi.w s2k_invalid
    cmpi.l #3,C_MODE(a4)
    bhi.w s2k_invalid
    move.l C_N(a4),d3
    cmpi.l #1,d3
    bls.s s2k_v_stride
    cmpi.l #2,d3
    beq.s s2k_v_sprite
    cmpi.l #4,d3
    bne.w s2k_invalid
s2k_v_sprite:
    cmpi.l #256,d2
    bhi.w s2k_invalid
    cmpi.l #16,d1
    beq.s s2k_v_stride
    cmpi.l #32,d1
    beq.s s2k_v_stride
    cmpi.l #64,d1
    bne.w s2k_invalid
s2k_v_stride:
    move.l d1,d0
    addi.l #15,d0
    lsr.l #4,d0
    lsl.l #1,d0
    cmp.l C_STRIDE(a4),d0
    bne.w s2k_invalid
    mulu.w d2,d0
    cmp.l C_PLANE(a4),d0
    bne.w s2k_invalid
    tst.l d3
    beq.s s2k_v_opaque
    ; N is exactly 1, 2 or 4. Maximum actual allocation is one
    ; validated source extent can be larger; Sprite still max 8192 bytes.
    cmpi.l #1,d3
    beq.s s2k_v_length
    add.l d0,d0
    cmpi.l #2,d3
    beq.s s2k_v_length
    add.l d0,d0
s2k_v_length:
    cmp.l C_LEN(a4),d0
    bne.w s2k_invalid
    move.l C_DATA(a4),d4
    beq.w s2k_invalid
    btst #0,d4
    bne.w s2k_invalid
    add.l d0,d4
    bcs.w s2k_invalid
    bra.s s2k_v_rect
s2k_v_opaque:
    move.l C_DATA(a4),d0
    or.l C_LEN(a4),d0
    bne.w s2k_invalid
s2k_v_rect:
    move.l C_L(a4),d4
    move.l C_T(a4),d5
    move.l C_R(a4),d6
    move.l C_B(a4),d7
    cmpi.l #32767,d6
    bhi.w s2k_invalid
    cmpi.l #32767,d7
    bhi.w s2k_invalid
    cmp.l d4,d6
    bcs.w s2k_invalid
    cmp.l d5,d7
    bcs.w s2k_invalid
    cmp.l d4,d6
    beq.s s2k_v_empty
    cmp.l d5,d7
    beq.s s2k_v_empty
    ; Subtraction rather than unbounded origin+extent. Reject any
    ; overflow or local source coordinates outside useful dimensions.
    sub.l C_OX(a4),d4
    bvs.w s2k_invalid
    bmi.w s2k_invalid
    sub.l C_OY(a4),d5
    bvs.w s2k_invalid
    bmi.w s2k_invalid
    sub.l C_OX(a4),d6
    bvs.w s2k_invalid
    cmp.l d1,d6
    bhi.w s2k_invalid
    sub.l C_OY(a4),d7
    bvs.w s2k_invalid
    cmp.l d2,d7
    bhi.w s2k_invalid
    bra.s s2k_valid
s2k_v_empty:
    or.l d5,d4
    or.l d6,d4
    or.l d7,d4
    bne.s s2k_invalid
s2k_valid:
    moveq #1,d0
    rts
s2k_invalid:
    moveq #0,d0
    rts

; A4 validated descriptor, D4 world X, D5 world Y, D6 count 1..8.
; Return D0 low byte, left-aligned bits with zero padding.
; Preserve loop registers. Source window always consists of useful pixels.
s2k_chunk:
    movem.l d1-d7/a3,-(sp)
    move.l C_N(a4),d7
    bne.s s2k_ch_source
    moveq #-1,d0
    bra.w s2k_ch_mask
s2k_ch_source:
    sub.l C_OX(a4),d4
    sub.l C_OY(a4),d5
    btst #0,C_MODE+3(a4)
    beq.s s2k_ch_x
    ; H reads the corresponding forward window, then reverses its bits.
    move.l C_W(a4),d0
    sub.l d4,d0
    sub.l d6,d0
    move.l d0,d4
s2k_ch_x:
    btst #1,C_MODE+3(a4)
    beq.s s2k_ch_y
    move.l C_H(a4),d0
    subq.l #1,d0
    sub.l d5,d0
    move.l d0,d5
s2k_ch_y:
    mulu.w C_STRIDE+2(a4),d5
    move.l d4,d1
    andi.l #7,d1
    lsr.l #3,d4
    add.l d4,d5
    movea.l C_DATA(a4),a3
    adda.l d5,a3
    move.l C_PLANE(a4),d2
    moveq #0,d0
s2k_ch_plane:
    moveq #0,d3
    move.b (a3),d3
    lsl.w #8,d3
    move.l d1,d4
    add.l d6,d4
    cmpi.l #8,d4
    bls.s s2k_ch_align
    move.b 1(a3),d3
s2k_ch_align:
    lsl.w d1,d3
    lsr.w #8,d3
    or.b d3,d0
    subq.l #1,d7
    beq.s s2k_ch_mask
    adda.l d2,a3
    bra.s s2k_ch_plane
s2k_ch_mask:
    moveq #8,d4
    sub.l d6,d4
    moveq #-1,d3
    lsl.b d4,d3
    and.l #$ff,d0
    and.b d3,d0
    btst #0,C_MODE+3(a4)
    beq.s s2k_ch_done
    ; Only the N useful bits were kept; after reversal, align them left.
    lea s2k_reverse(pc),a3
    move.b 0(a3,d0.l),d0
    lsl.b d4,d0
s2k_ch_done:
    movem.l (sp)+,d1-d7/a3
    rts

s2k_reverse:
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
