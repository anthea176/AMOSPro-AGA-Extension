; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P5 source-only: second natural UCL and persistent receipt.
; P4 bridge blob 4a7c8d9264ab1951828ac7dde8ed5882324bcc71.
; Production natural UCL witness: FUSION blob d0a20057f0d3ed80f25cfe9bcd68f68fb0405563.
; Prospective schema only: v14 root=2076 bytes; v15 adds one LONG.
; The caller MUST own a typed, extended root (anchor+56), authenticated
; borrow and exact pinned lease, no other writers; never call on v14.
; No modifications to the existing registry builder in this prototype.
; +0 PREPARE(A0=root) -> 1 staged, 0 clean refusal, -211 held.
; +4 REQUEST(A0=root) -> 1 OS request only, 0 refusal, -211 held.
; +8 RETIRE -> 0 (no DMA fence). Preserve D1-D7/A0-A6 throughout.
; No public RC1, no live LOF writes, no Get/FreeSprite or DMA releases.
; The already-owned private two-channel UCL is duplicated, not extended
; to additional channels; the six OS-managed channels remain untouched.
; Post-CINIT uncertainty retains every allocation. Staged cancellation
; and post-publication retirement are deliberately not implemented.
P5_SLOT     equ 2076
P5_TAG      equ $000f0858
P5_MAGIC    equ $50354f57
P5_BYTES    equ 76
P5_CTX      equ 16
P5_UCL      equ 12
P5_BUILDING equ 1
P5_STAGED   equ 2
P5_SENT     equ 3
P5_HELD     equ 7

    bra.w P5_PREPARE
    bra.w P5_REQUEST
    bra.w P5_RETIRE

P5_PREPARE:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5
    bsr.w p5_root
    tst.l d0
    beq.w p5_no
    tst.l P5_SLOT(a5)
    bne.w p5_existing
    cmpi.l #44,1720(a5)     ; pair+44: natural calibrated top
    bne.w p5_no
    movea.l 1840(a5),a6
    tst.l a6
    beq.w p5_no
    cmpi.w #40,20(a6)
    bcs.w p5_no
    cmpi.w #594,16(a6)
    bcs.w p5_no
    ; Allocate the persistent owner before the independently allocated
    ; UCL header (OS can own/free the latter separately).
    movea.l 4.w,a6
    moveq #P5_BYTES,d0
    move.l #$10001,d1
    jsr -198(a6)
    tst.l d0
    beq.w p5_no
    movea.l d0,a4
    move.l a4,P5_SLOT(a5)
    move.l #P5_MAGIC,(a4)
    move.l #P5_BUILDING,4(a4)
    move.l a5,8(a4)
    moveq #12,d0
    move.l #$10001,d1
    jsr -198(a6)
    move.l d0,P5_UCL(a4)
    beq.w p5_clean
    movea.l d0,a3
    tst.l (a3)
    bne.w p5_pending
    tst.l 4(a3)
    bne.w p5_pending
    tst.l 8(a3)
    bne.w p5_pending
    ; Authenticate root and all four pinned streams using exact P4.
    movea.l a5,a0
    lea P5_CTX(a4),a1
    movea.l a3,a2
    moveq #1,d0
    bsr.w P4_BIND
    cmpi.l #1,d0
    bne.w p5_clean
    ; The live list must be exactly the existing natural 6-instruction
    ; list, with its old pointer operands (uniform OS mark allowed).
    movea.l P5_CTX+16(a4),a0
    move.l P5_CTX+24(a4),d2
    move.l P5_CTX+28(a4),d3
    moveq #1,d4
    bsr.w p5_check_list
    tst.l d0
    beq.w p5_clean
    movea.l 1840(a5),a6
    movea.l a3,a0
    moveq #12,d0
    jsr -594(a6)
    tst.l d0
    bne.s p5_init
    tst.l (a3)
    bne.w p5_pending
    tst.l 4(a3)
    bne.w p5_pending
    tst.l 8(a3)
    bne.w p5_pending
    bra.w p5_clean
p5_init:
    movea.l d0,a2
    cmpa.l 4(a3),a2
    bne.w p5_pending
    cmpa.l 8(a3),a2
    bne.w p5_pending
    movea.l P5_CTX+16(a4),a0
    cmpa.l 4(a0),a2
    beq.w p5_pending
    moveq #32,d1
    bsr.w p5_span
    tst.l d0
    beq.w p5_pending
    tst.l (a2)
    bne.w p5_pending
    tst.w 28(a2)
    bne.w p5_pending
    cmpi.w #12,30(a2)
    bcs.w p5_pending
    move.l 12(a2),d0
    movea.l 4(a0),a0
    cmp.l 12(a0),d0
    beq.w p5_pending
    moveq #72,d1
    bsr.w p5_span
    tst.l d0
    beq.w p5_pending
    ; Exact existing natural WAIT (top 44 + signed -30 = 14),
    ; four pointer MOVEs, then CEND. No reset, palette or FMODE MOVE.
    moveq #-30,d0
    moveq #$40,d1
    bsr.w p5_wait
    move.l P5_CTX+32(a4),d7
    move.l #$dff120,d0
    move.l d7,d1
    swap d1
    andi.l #$ffff,d1
    bsr.w p5_move
    move.l #$dff122,d0
    move.l d7,d1
    andi.l #$ffff,d1
    bsr.w p5_move
    move.l P5_CTX+36(a4),d7
    move.l #$dff124,d0
    move.l d7,d1
    swap d1
    andi.l #$ffff,d1
    bsr.w p5_move
    move.l #$dff126,d0
    move.l d7,d1
    andi.l #$ffff,d1
    bsr.w p5_move
    move.l #10000,d0
    move.l #255,d1
    bsr.w p5_wait
    bsr.w p5_check_new
    tst.l d0
    beq.w p5_pending
    move.l #P5_STAGED,4(a4)
    moveq #1,d0
    bra.w p5_out
p5_existing:
    ; No second allocation while an epoch is retained.
    movea.l P5_SLOT(a5),a4
    cmpi.l #P5_MAGIC,(a4)
    bne.w p5_no
    cmpa.l 8(a4),a5
    bne.w p5_no
    cmpi.l #P5_HELD,4(a4)
    beq.w p5_held
    bra.w p5_no

P5_REQUEST:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5
    bsr.w p5_root
    tst.l d0
    beq.w p5_no
    movea.l P5_SLOT(a5),a4
    tst.l a4
    beq.w p5_no
    cmpi.l #P5_MAGIC,(a4)
    bne.w p5_no
    cmpa.l 8(a4),a5
    bne.w p5_no
    cmpi.l #P5_HELD,4(a4)
    beq.w p5_held
    cmpi.l #P5_STAGED,4(a4)
    bne.w p5_no
    cmpi.l #44,1720(a5)
    bne.w p5_pending
    ; Rebind against current root into temporary zeroed context and
    ; compare all 60 bytes. Never publish a stale prepared epoch.
    lea -60(sp),sp
    movea.l sp,a0
    moveq #14,d0
p5_zero:
    clr.l (a0)+
    dbra d0,p5_zero
    movea.l a5,a0
    movea.l sp,a1
    movea.l P5_UCL(a4),a2
    moveq #1,d0
    bsr.w P4_BIND
    cmpi.l #1,d0
    bne.s p5_stale
    movea.l sp,a0
    lea P5_CTX(a4),a1
    moveq #14,d0
p5_compare:
    cmpm.l (a0)+,(a1)+
    bne.s p5_stale
    dbra d0,p5_compare
    lea 60(sp),sp
    bsr.w p5_check_new
    tst.l d0
    beq.w p5_pending
    movea.l P5_CTX+16(a4),a0
    move.l P5_CTX+24(a4),d2
    move.l P5_CTX+28(a4),d3
    moveq #1,d4
    bsr.w p5_check_list
    tst.l d0
    beq.w p5_pending
    lea P5_CTX(a4),a0
    movea.l 1668(a5),a6
    bsr.w P4_REQUEST
    cmpi.l #1,d0
    beq.s p5_requested
    ; A clean request refusal also leaves this epoch pinned. Never
    ; retry automatically; no detached-cancel protocol is wired yet.
    bra.w p5_pending
p5_requested:
    move.l #P5_SENT,4(a4)
    bra.s p5_out
p5_stale:
    lea 60(sp),sp
    bra.w p5_pending
p5_pending:
    move.l #P5_HELD,4(a4)
p5_held:
    move.l #-211,d0
    bra.s p5_out
p5_clean:
    ; Only reached before CINIT, or CINIT null with all header fields
    ; still zero. Never free a partially initialized CopList here.
    movea.l 4.w,a6
    movea.l P5_UCL(a4),a1
    tst.l a1
    beq.s p5_clean_owner
    moveq #12,d0
    jsr -210(a6)
p5_clean_owner:
    clr.l P5_SLOT(a5)
    movea.l a4,a1
    moveq #P5_BYTES,d0
    jsr -210(a6)
p5_no:
    moveq #0,d0
p5_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
P5_RETIRE:
    moveq #0,d0
    rts

p5_root:
    ; Caller supplies authenticated typed borrow and actual allocation
    ; of prospective v15; tag is an additional discriminator, not proof.
    tst.l a5
    beq.s p5_root_no
    move.l a5,d0
    btst #0,d0
    bne.s p5_root_no
    cmpi.l #$41475350,-8(a5)
    bne.s p5_root_no
    cmpi.l #P5_TAG,-4(a5)
    bne.s p5_root_no
    cmpi.w #1,-42(a5)
    bne.s p5_root_no
    moveq #1,d0
    rts
p5_root_no:
    moveq #0,d0
    rts

p5_move:
    movea.l a3,a1
    jsr -372(a6)
    bra.s p5_bump
p5_wait:
    movea.l a3,a1
    jsr -378(a6)
p5_bump:
    movea.l a3,a1
    jsr -366(a6)
    rts

p5_check_new:
    movea.l P5_UCL(a4),a0
    move.l P5_CTX+32(a4),d2
    move.l P5_CTX+36(a4),d3
    moveq #0,d4
    bra.w p5_check_list

; D0 address, D1 bytes; TypeOfMem endpoints corroborate a caller/OS
; allocation receipt; not an ownership proof. D0 boolean, rest saved.
p5_span:
    movem.l d1-d3/a0-a1/a6,-(sp)
    tst.l d0
    beq.s p5_span_no
    btst #0,d0
    bne.s p5_span_no
    tst.l d1
    beq.s p5_span_no
    move.l d0,d2
    add.l d0,d1
    bcs.s p5_span_no
    subq.l #1,d1
    move.l d1,d3
    movea.l 4.w,a6
    movea.l d2,a1
    jsr -534(a6)
    tst.l d0
    beq.s p5_span_no
    movea.l d3,a1
    jsr -534(a6)
    tst.l d0
    beq.s p5_span_no
    moveq #1,d0
    bra.s p5_span_out
p5_span_no:
    moveq #0,d0
p5_span_out:
    movem.l (sp)+,d1-d3/a0-a1/a6
    rts

; A0 UCL, D2/D3 expected stream addresses, D4 allow live OS mark.
; Validate all 6 actual intermediate instructions, not void OS RCs.
p5_check_list:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a4
    move.l a4,d0
    moveq #12,d1
    bsr.w p5_span
    tst.l d0
    beq.w p5_list_no
    tst.l (a4)
    bne.w p5_list_no
    move.l 4(a4),d0
    cmp.l 8(a4),d0
    bne.w p5_list_no
    movea.l d0,a3
    moveq #32,d1
    bsr.w p5_span
    tst.l d0
    beq.w p5_list_no
    tst.l (a3)
    bne.w p5_list_no
    cmpi.w #6,28(a3)
    bne.w p5_list_no
    cmpi.w #12,30(a3)
    bcs.w p5_list_no
    move.l 12(a3),d0
    movea.l d0,a2
    moveq #36,d1
    bsr.w p5_span
    tst.l d0
    beq.w p5_list_no
    moveq #0,d5
    move.w (a2)+,d5
    cmpi.w #1,d5
    beq.s p5_mark_ok
    tst.l d4
    beq.w p5_list_no
    cmpi.w #$2001,d5
    bne.w p5_list_no
p5_mark_ok:
    subq.w #1,d5
    cmpi.l #$ffe20040,(a2)+
    bne.w p5_list_no
    move.w #$120,d6
    move.l d2,d7
    swap d7
    bsr.w p5_check_move
    tst.l d0
    beq.w p5_list_no
    move.w d2,d7
    bsr.w p5_check_move
    tst.l d0
    beq.w p5_list_no
    move.l d3,d7
    swap d7
    bsr.w p5_check_move
    tst.l d0
    beq.w p5_list_no
    move.w d3,d7
    bsr.w p5_check_move
    tst.l d0
    beq.w p5_list_no
    cmpi.w #1,(a2)+
    bne.s p5_list_no
    cmpi.l #$271000ff,(a2)
    bne.s p5_list_no
    moveq #1,d0
    bra.s p5_list_out
p5_list_no:
    moveq #0,d0
p5_list_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
p5_check_move:
    cmp.w (a2)+,d5
    bne.s p5_move_no
    move.w (a2)+,d0
    andi.w #$1ff,d0
    cmp.w d6,d0
    bne.s p5_move_no
    cmp.w (a2)+,d7
    bne.s p5_move_no
    addq.w #2,d6
    moveq #1,d0
    rts
p5_move_no:
    moveq #0,d0
    rts

    include "M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s"
