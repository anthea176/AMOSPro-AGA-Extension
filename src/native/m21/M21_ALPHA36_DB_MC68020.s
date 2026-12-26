; AGA_NATIVE_MIN_CPU: MC68020
; M21 alpha.36 production DB ownership, context relative. R5 strategy:
; PF1 Safe+Disp after CSB, Copper witness, conditional ScrollVPort.
; PF2 only publish a previously detached page when ORIGINAL PF1 is front.
; PF2 gets one initial writable staging page; NO PF2 Safe inferred from VBL.
; Once published, both PF2 pages are immutable until Screen close.
; Context A0 0..95 P1b, +96..179 P2a, +180..511 DB owner.
; A5 pinned Intuition, A6 pinned GfxBase, Exec from 4.w. Task serialized.
; D0=1 success / 0 clean refusal / -211 uncertain, D1 reason (0/1/5).
; Preserve D2-D7/A0-A6. Close DB before detach; release PF2 only after
; P1b state0 (confirmed screen closure), never on uncertain paths.
M21DB_STATE     equ 180
M21DB_FRONT     equ 184
M21DB_DIRTY     equ 188
M21DB_PF2FRONT  equ 192
M21DB_ORIGINAL  equ 196
M21DB_ALT2      equ 200
M21DB_SB        equ 204
M21DB_PORTS     equ 212
M21DB_EXPECTED  equ 220
M21DB_DESC1     equ 228
M21DB_DESC1ALT  equ 264
M21DB_DESC2     equ 300
M21DB_DESC2ALT  equ 336
M21DB_LOF       equ 372          ; per-plane offsets (8 LONG) + modulo words
M21DB_SHF       equ 408
M21DB_LACE      equ 444          ; observed active View.Modes LACE
M21DB_TARGET    equ 96
M21DB_DRAW1     equ 108
M21DB_DRAW2     equ 144
M21DB_GRANT1    equ 140
M21DB_GRANT2    equ 176

M21A36_DB_OPEN:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    tst.l M21DB_STATE(a4)
    bne.w m21db_no
    tst.l M21DB_ALT2(a4)
    bne.w m21db_no              ; retained post-DB close; must close Screen
    cmpi.l #3,(a4)
    bne.w m21db_no
    cmpi.l #1,M21DB_TARGET(a4)
    bne.w m21db_no
    tst.l M21DB_GRANT1(a4)
    bne.w m21db_no
    tst.l M21DB_GRANT2(a4)
    bne.w m21db_no
    cmpi.w #780,16(a5)
    blo.w m21db_no
    movea.l 4.w,a0
    cmpi.w #672,16(a0)
    blo.w m21db_no
    movea.l 16(a4),a0
    move.l 4(a0),d0
    cmp.l M21DB_DRAW1(a4),d0
    bne.w m21db_no
    move.l d0,M21DB_ORIGINAL(a4)
    move.l 8(a4),d0
    cmp.l M21DB_DRAW2(a4),d0
    bne.w m21db_no
    clr.l M21DB_FRONT(a4)
    clr.l M21DB_PF2FRONT(a4)
    clr.l M21DB_DIRTY(a4)
    bsr.w m21db_live
    tst.l d0
    beq.w m21db_no
    ; Snapshot original owner descriptors (always sealed).
    lea M21DB_DRAW1(a4),a1
    lea M21DB_DESC1(a4),a2
    bsr.w m21db_copydesc
    lea M21DB_DRAW2(a4),a1
    lea M21DB_DESC2(a4),a2
    bsr.w m21db_copydesc
    ; Validate current Copper before any new allocation/publication.
    moveq #0,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.w m21db_no
    movea.l 4.w,a6
    jsr -666(a6)                ; CreateMsgPort; separate exact Safe / Disp
    move.l d0,M21DB_PORTS(a4)
    beq.w m21db_clean_open
    jsr -666(a6)
    move.l d0,M21DB_PORTS+4(a4)
    beq.w m21db_clean_open
    cmp.l M21DB_PORTS(a4),d0
    beq.w m21db_hold

    lea M21DB_SB(a4),a2
    moveq #1,d2                 ; original borrowed (SB_SCREEN_BITMAP)
m21db_alloc_sb:
    movea.l a5,a6
    movea.l 4(a4),a0
    suba.l a1,a1
    move.l d2,d0
    jsr -768(a6)                ; AllocScreenBuffer
    move.l d0,(a2)+
    beq.w m21db_clean_open
    movea.l d0,a3
    tst.l (a3)
    beq.w m21db_hold
    tst.l 4(a3)
    beq.w m21db_hold
    movea.l 4(a3),a3
    tst.l 22(a3)
    bne.w m21db_hold
    tst.l 54(a3)
    bne.w m21db_hold
    move.l M21DB_PORTS(a4),22(a3)
    move.l M21DB_PORTS+4(a4),54(a3)
    dbf d2,m21db_alloc_sb
    movea.l M21DB_SB(a4),a0
    move.l (a0),d0
    cmp.l M21DB_ORIGINAL(a4),d0
    bne.w m21db_hold
    movea.l M21DB_SB+4(a4),a0
    cmpa.l M21DB_SB(a4),a0
    beq.w m21db_hold
    move.l (a0),d0
    cmp.l M21DB_ORIGINAL(a4),d0
    beq.w m21db_hold
    cmp.l 8(a4),d0
    beq.w m21db_hold
    movea.l d0,a3
    movea.l 48(sp),a6           ; saved GfxBase (see outer MOVEM)
    lea M21DB_DESC1ALT(a4),a2
    move.l 44(a4),d6
    bsr.w m21db_descriptor
    tst.l d0
    beq.w m21db_clean_open
    move.l M21DB_DESC1+16(a4),d0
    cmp.l M21DB_DESC1ALT+16(a4),d0
    bne.w m21db_clean_open
    move.l M21DB_DESC1+20(a4),d0
    cmp.l M21DB_DESC1ALT+20(a4),d0
    bne.w m21db_clean_open
    lea M21DB_DESC1ALT(a4),a2
    lea M21DB_DESC1(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.w m21db_hold
    lea M21DB_DESC2(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.w m21db_hold

    move.l 48(a4),d0
    move.l 52(a4),d1
    move.l 56(a4),d2
    moveq #3,d3                 ; BMF_CLEAR|BMF_DISPLAYABLE
    suba.l a0,a0
    jsr -918(a6)                ; AllocBitMap independent PF2 alternate
    move.l d0,M21DB_ALT2(a4)
    beq.w m21db_clean_open
    cmp.l M21DB_ORIGINAL(a4),d0
    beq.w m21db_hold
    cmp.l 8(a4),d0
    beq.w m21db_hold
    cmp.l M21DB_DESC1ALT(a4),d0
    beq.w m21db_hold
    movea.l d0,a3
    lea M21DB_DESC2ALT(a4),a2
    move.l 56(a4),d6
    bsr.w m21db_descriptor
    tst.l d0
    beq.w m21db_clean_open
    move.l M21DB_DESC2+16(a4),d0
    cmp.l M21DB_DESC2ALT+16(a4),d0
    bne.w m21db_clean_open
    move.l M21DB_DESC2+20(a4),d0
    cmp.l M21DB_DESC2ALT+20(a4),d0
    bne.w m21db_clean_open
    lea M21DB_DESC2ALT(a4),a2
    lea M21DB_DESC1(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.w m21db_hold
    lea M21DB_DESC1ALT(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.w m21db_hold
    lea M21DB_DESC2(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.w m21db_hold
    ; Keep physical witnesses synchronized before granting both fresh backs.
    bsr.w m21db_live
    tst.l d0
    beq.w m21db_hold
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.w m21db_hold
    bsr.w m21db_empty
    tst.l d0
    beq.w m21db_hold
    move.l #1,M21DB_STATE(a4)
    bsr.w m21db_grant
    bra.w m21db_ok

m21db_clean_open:
    movea.l 48(sp),a6
    ; No CSB / PF2 publication ever attempted at this point.
    bsr.w m21db_live
    tst.l d0
    beq.w m21db_hold
    bsr.w m21db_empty
    tst.l d0
    beq.w m21db_hold
    bsr.w m21db_free_sb
    tst.l M21DB_ALT2(a4)
    beq.s m21db_clean_open_done
    jsr -228(a6)
    movea.l M21DB_ALT2(a4),a0
    jsr -924(a6)
    clr.l M21DB_ALT2(a4)
m21db_clean_open_done:
    clr.l M21DB_STATE(a4)
    bra.w m21db_no

M21A36_DB_SWAP:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    cmpi.l #1,M21DB_STATE(a4)
    bne.w m21db_no
    cmpi.l #1,M21DB_TARGET(a4)
    bne.w m21db_no
    cmpi.l #3,(a4)
    bne.w m21db_hold
    bsr.w m21db_seal
    ; PF2 staging may be presented at either original PF1 boundary.
    ; Before swap if already original, otherwise after confirmed restore.
    tst.l M21DB_DIRTY(a4)
    beq.s m21db_swap_pf1
    tst.l M21DB_FRONT(a4)
    bne.s m21db_swap_pf1
    bsr.w m21db_toggle2
    tst.l d0
    beq.w m21db_hold
m21db_swap_pf1:
    bsr.w m21db_exchange
    tst.l d0
    bmi.w m21db_hold
    beq.s m21db_swap_refuse
    tst.l M21DB_DIRTY(a4)
    beq.s m21db_swap_grant
    tst.l M21DB_FRONT(a4)
    bne.s m21db_swap_grant
    bsr.w m21db_toggle2
    tst.l d0
    beq.w m21db_hold
m21db_swap_grant:
    bsr.w m21db_grant
    bra.w m21db_ok
m21db_swap_refuse:
    ; CSB refusal verified unchanged chain/empty ports. Preserve safe backs.
    bsr.w m21db_grant
    bra.w m21db_no

M21A36_DB_CLOSE:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    bsr.w m21db_seal
    tst.l M21DB_STATE(a4)
    beq.w m21db_ok
    cmpi.l #1,M21DB_STATE(a4)
    bne.w m21db_hold
    ; Never free or detach an alternate which remains displayed.
    tst.l M21DB_FRONT(a4)
    beq.s m21db_close_pf2
    bsr.w m21db_exchange
    tst.l d0
    bmi.w m21db_hold
    beq.w m21db_no              ; no grant on failed Close, retry permitted
m21db_close_pf2:
    tst.l M21DB_PF2FRONT(a4)
    beq.s m21db_close_clean
    bsr.w m21db_toggle2
    tst.l d0
    beq.w m21db_hold
m21db_close_clean:
    bsr.w m21db_live
    tst.l d0
    beq.w m21db_hold
    bsr.w m21db_empty
    tst.l d0
    beq.w m21db_hold
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.w m21db_hold
    bsr.w m21db_free_sb
    ; Restore original descriptors, both sealed. Keep PF2 alternate
    ; allocation until actual Screen Close, even if never published.
    lea M21DB_DESC1(a4),a1
    lea M21DB_DRAW1(a4),a2
    bsr.w m21db_copydesc
    lea M21DB_DESC2(a4),a1
    lea M21DB_DRAW2(a4),a2
    bsr.w m21db_copydesc
    bsr.w m21db_seal
    clr.l M21DB_DIRTY(a4)
    clr.l M21DB_STATE(a4)
    bra.w m21db_ok

M21A36_DB_RELEASE:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    tst.l (a4)                  ; P1b state0 only !
    bne.w m21db_no
    tst.l M21DB_STATE(a4)
    bne.w m21db_hold
    tst.l M21DB_SB(a4)
    bne.w m21db_hold
    tst.l M21DB_SB+4(a4)
    bne.w m21db_hold
    tst.l M21DB_PORTS(a4)
    bne.w m21db_hold
    tst.l M21DB_PORTS+4(a4)
    bne.w m21db_hold
    tst.l M21DB_ALT2(a4)
    beq.s m21db_ok
    jsr -228(a6)
    movea.l M21DB_ALT2(a4),a0
    jsr -924(a6)
    clr.l M21DB_ALT2(a4)
m21db_ok:
    moveq #0,d1
    moveq #1,d0
    bra.s m21db_out
m21db_hold:
    bsr.w m21db_seal
    move.l #2,M21DB_STATE(a4)    ; sticky uncertainty; do not free
    moveq #5,d1
    move.l #-211,d0
    bra.s m21db_out
m21db_no:
    moveq #1,d1
    moveq #0,d0
m21db_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

m21db_seal:
    clr.l M21DB_GRANT1(a4)
    clr.l M21DB_GRANT2(a4)
    rts

; Both physical page allocations validated and only safe detached backs
; granted. After PF2 first publish, describe its actual immutable front.
m21db_grant:
    lea M21DB_DESC1ALT(a4),a1
    tst.l M21DB_FRONT(a4)
    beq.s m21db_grant1
    lea M21DB_DESC1(a4),a1
m21db_grant1:
    lea M21DB_DRAW1(a4),a2
    bsr.w m21db_copydesc
    move.l #1,M21DB_GRANT1(a4)
    lea M21DB_DESC2ALT(a4),a1
    lea M21DB_DRAW2(a4),a2
    bsr.w m21db_copydesc
    ; Once PF2 alternate published no further write grant until real close.
    tst.l M21DB_PF2FRONT(a4)
    bne.s m21db_grant_done
    move.l #1,M21DB_GRANT2(a4)
m21db_grant_done:
    rts

m21db_copydesc:
    moveq #8,d0
m21db_copydesc_loop:
    move.l (a1)+,(a2)+
    dbf d0,m21db_copydesc_loop
    rts

; A2 descriptor, A3 live bitmap, D6 depth. P2a witnesses physical stride
; and Rows; original and alternate allocation layouts must match.
m21db_descriptor:
    move.l a3,d0
    cmpi.l #4096,d0
    blo.w m21db_desc_no
    btst #0,d0
    bne.w m21db_desc_no
    movea.l a3,a0
    moveq #12,d1
    jsr -960(a6)
    andi.l #14,d0
    cmpi.l #10,d0
    bne.w m21db_desc_no
    movea.l a3,a0
    moveq #4,d1
    jsr -960(a6)
    cmp.l d6,d0
    bne.s m21db_desc_no
    cmp.b 5(a3),d0
    bne.s m21db_desc_no
    movea.l a3,a0
    moveq #8,d1
    jsr -960(a6)
    cmp.l 36(a4),d0
    blo.s m21db_desc_no
    movea.l a3,a0
    moveq #0,d1
    jsr -960(a6)
    cmp.l 40(a4),d0
    blo.s m21db_desc_no
    moveq #0,d2
    move.w 2(a3),d2
    cmp.l d2,d0
    bne.s m21db_desc_no
    moveq #0,d3
    move.w (a3),d3
    move.l a3,(a2)
    move.l 36(a4),4(a2)
    move.l 40(a4),8(a2)
    move.l d6,12(a2)
    move.l d3,16(a2)
    move.l d2,20(a2)
    mulu.w d3,d2
    move.l d2,24(a2)
    move.l M21DB_TARGET+4(a4),28(a2)
    clr.l 32(a2)
    bsr.w m21t_meta
    rts
m21db_desc_no:
    moveq #0,d0
    rts

; A2/A3 physical extents. Four allocations must all be disjoint.
m21db_disjoint:
    movem.l d2-d7/a0-a5,-(sp)
    movea.l a3,a5
    bsr.w m21t_meta
    tst.l d0
    beq.s m21db_alias
    exg a2,a5
    bsr.w m21t_meta
    exg a2,a5
    tst.l d0
    beq.s m21db_alias
    movea.l (a2),a3
    lea 8(a3),a3
    move.l 12(a2),d6
    subq.l #1,d6
m21db_alias_outer:
    move.l (a3)+,d0
    move.l d0,d1
    add.l 24(a2),d1
    movea.l (a5),a4
    lea 8(a4),a4
    move.l 12(a5),d7
    subq.l #1,d7
m21db_alias_inner:
    move.l (a4)+,d2
    cmp.l d1,d2
    bhs.s m21db_alias_next
    add.l 24(a5),d2
    cmp.l d2,d0
    blo.s m21db_alias
m21db_alias_next:
    dbf d7,m21db_alias_inner
    dbf d6,m21db_alias_outer
    moveq #1,d0
    bra.s m21db_alias_out
m21db_alias:
    moveq #0,d0
m21db_alias_out:
    movem.l (sp)+,d2-d7/a0-a5
    rts

; A4 owner, A5 Intuition, A6 Gfx preserved. Actual OS chain, original
; pointers and mode bits must agree, no inferred write grants.
m21db_live:
    bsr.w m21db_chain
    tst.l d0
    beq.s m21db_live_out
    movea.l a4,a0
    bsr.w M21A36_PALETTE_VERIFY
m21db_live_out:
    rts
m21db_chain:
    cmpi.l #3,(a4)
    bne.s m21db_chain_bad
    movea.l 12(a4),a0
    move.l 36(a0),d0
    cmp.l 16(a4),d0
    bne.s m21db_chain_bad
    move.w 32(a0),d0
    andi.w #$440,d0
    cmpi.w #$440,d0
    bne.s m21db_chain_bad
    movea.l 16(a4),a0
    lea 64(a4),a1
    cmpa.l (a0),a1
    bne.s m21db_chain_bad
    tst.l (a1)
    bne.s m21db_chain_bad
    tst.l 8(a1)
    bne.s m21db_chain_bad
    move.l 8(a4),d0
    tst.l M21DB_PF2FRONT(a4)
    beq.s m21db_chain_2
    move.l M21DB_ALT2(a4),d0
m21db_chain_2:
    cmp.l 4(a1),d0
    bne.s m21db_chain_bad
    move.l M21DB_ORIGINAL(a4),d0
    tst.l M21DB_FRONT(a4)
    beq.s m21db_chain_1
    movea.l M21DB_SB+4(a4),a1
    move.l (a1),d0
m21db_chain_1:
    cmp.l 4(a0),d0
    bne.s m21db_chain_bad
    moveq #1,d0
    rts
m21db_chain_bad:
    moveq #0,d0
    rts

; Empty private ports, including absent ports during clean-open rollback.
m21db_empty:
    movem.l d2/a2/a6,-(sp)
    lea M21DB_PORTS(a4),a2
    moveq #1,d2
    movea.l 4.w,a6
m21db_empty_loop:
    move.l (a2)+,d0
    beq.s m21db_empty_next
    movea.l d0,a0
    jsr -372(a6)
    tst.l d0
    bne.s m21db_empty_no
m21db_empty_next:
    dbf d2,m21db_empty_loop
    moveq #1,d0
    bra.s m21db_empty_out
m21db_empty_no:
    moveq #0,d0
m21db_empty_out:
    movem.l (sp)+,d2/a2/a6
    rts

; Both exact accepted replies, or clean refusal if no changes/replies.
; Return 1 accepted / 0 proved refusal / -211 uncertain.
m21db_exchange:
    movem.l d2-d7/a2-a6,-(sp)
    bsr.w m21db_live
    tst.l d0
    beq.w m21db_exchange_bad
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.w m21db_exchange_bad
    bsr.w m21db_empty
    tst.l d0
    beq.w m21db_exchange_bad
    jsr -228(a6)
    movea.l 12(a4),a0
    jsr -402(a6)                 ; WaitBOVP; not a substitute for DBI
    move.l M21DB_FRONT(a4),d7
    eori.l #1,d7
    lsl.l #2,d7
    lea M21DB_SB(a4),a2
    movea.l (a2,d7.l),a1
    movea.l 4(a1),a0
    lea 8(a0),a2
    move.l a2,M21DB_EXPECTED(a4)
    lea 40(a0),a2
    move.l a2,M21DB_EXPECTED+4(a4)
    movea.l 4(a4),a0
    movea.l a5,a6
    jsr -780(a6)                 ; ChangeScreenBuffer
    tst.l d0
    beq.w m21db_exchange_refused
    eori.l #1,M21DB_FRONT(a4)
    movea.l 40(sp),a6
    moveq #1,d0
    bsr.w m21db_witness
    tst.l d0
    bmi.w m21db_exchange_bad
    bne.s m21db_exchange_poll
    ; R4/R5: only recompute if actual observed pointer/modulo mismatch.
    movea.l 12(a4),a0
    jsr -588(a6)                 ; ScrollVPort
m21db_exchange_poll:
    move.w #149,d3
m21db_poll:
    lea M21DB_EXPECTED(a4),a2
    lea M21DB_PORTS(a4),a3
    moveq #1,d2
    movea.l 4.w,a6
m21db_get_reply:
    movea.l (a3)+,a0
    jsr -372(a6)
    tst.l d0
    beq.s m21db_get_next
    cmp.l (a2),d0
    bne.w m21db_exchange_bad
    clr.l (a2)
m21db_get_next:
    addq.l #4,a2
    dbf d2,m21db_get_reply
    move.l M21DB_EXPECTED(a4),d0
    or.l M21DB_EXPECTED+4(a4),d0
    beq.s m21db_exchange_confirm
    movea.l 40(sp),a6
    jsr -270(a6)                 ; bounded task yield, never grants by VBL
    dbf d3,m21db_poll
    bra.s m21db_exchange_bad
m21db_exchange_confirm:
    movea.l 40(sp),a6
    bsr.w m21db_live
    tst.l d0
    beq.s m21db_exchange_bad
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.s m21db_exchange_bad
    bsr.w m21db_empty
    tst.l d0
    beq.s m21db_exchange_bad
    moveq #1,d0
    bra.s m21db_exchange_out
m21db_exchange_refused:
    movea.l 40(sp),a6
    bsr.w m21db_live
    tst.l d0
    beq.s m21db_exchange_bad
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.s m21db_exchange_bad
    bsr.w m21db_empty
    tst.l d0
    beq.s m21db_exchange_bad
    clr.l M21DB_EXPECTED(a4)
    clr.l M21DB_EXPECTED+4(a4)
    moveq #0,d0
    bra.s m21db_exchange_out
m21db_exchange_bad:
    move.l #-211,d0
m21db_exchange_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; PF2 immutable page publication, ONLY at original PF1 boundary (R5).
; Two TOFs are for settling; never authorize writing retired PF2.
m21db_toggle2:
    movem.l d2-d7/a2-a6,-(sp)
    tst.l M21DB_FRONT(a4)
    bne.w m21db_toggle_no
    bsr.w m21db_live
    tst.l d0
    beq.w m21db_toggle_no
    bsr.w m21db_empty
    tst.l d0
    beq.w m21db_toggle_no
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.w m21db_toggle_no
    jsr -228(a6)
    movea.l 12(a4),a0
    jsr -402(a6)
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.w m21db_toggle_no
    move.l M21DB_ALT2(a4),d2
    tst.l M21DB_PF2FRONT(a4)
    beq.s m21db_toggle_publish
    move.l 8(a4),d2
m21db_toggle_publish:
    movea.l 4.w,a6
    jsr -132(a6)
    move.l d2,68(a4)
    eori.l #1,M21DB_PF2FRONT(a4)
    jsr -138(a6)
    movea.l a5,a6
    movea.l 4(a4),a0
    jsr -378(a6)
    tst.l d0
    bne.s m21db_toggle_no
    jsr -390(a6)
    tst.l d0
    bne.s m21db_toggle_no
    movea.l 40(sp),a6
    jsr -270(a6)
    jsr -270(a6)
    bsr.w m21db_live
    tst.l d0
    beq.s m21db_toggle_no
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.s m21db_toggle_no
    bsr.w m21db_empty
    tst.l d0
    beq.s m21db_toggle_no
    clr.l M21DB_DIRTY(a4)
    moveq #1,d0
    bra.s m21db_toggle_out
m21db_toggle_no:
    moveq #0,d0
m21db_toggle_out:
    movem.l (sp)+,d2-d7/a2-a6
    rts

; Only after original front + both queues empty, or unpublished open rollback.
m21db_free_sb:
    movem.l d2/a2/a6,-(sp)
    jsr -228(a6)
    lea M21DB_SB+4(a4),a2
    moveq #1,d2
m21db_free_loop:
    move.l (a2),d0
    beq.s m21db_free_next
    movea.l d0,a1
    movea.l 4(a4),a0
    movea.l a5,a6
    jsr -774(a6)
    clr.l (a2)
m21db_free_next:
    subq.l #4,a2
    dbf d2,m21db_free_loop
    lea M21DB_PORTS(a4),a2
    moveq #1,d2
    movea.l 4.w,a6
m21db_delete_loop:
    move.l (a2),d0
    beq.s m21db_delete_next
    movea.l d0,a0
    jsr -672(a6)
    clr.l (a2)
m21db_delete_next:
    addq.l #4,a2
    dbf d2,m21db_delete_loop
    movem.l (sp)+,d2/a2/a6
    rts

; Read-only observation of complete active pointer groups. R5 capture/
; compare on LOF, and SHF if actual mode is interlaced. D0 input 0 capture
; /1 compare; output 1 match,0 observable mismatch,-1 invalid/unavailable.
; Required BPL pointer mask derived independently from both depths, no
; 4+4 or fixed dimensions. First viewport must be our quiet private one.
; Forbid bounds list traversal; never rebuild or wait while forbidden.
m21db_witness:
    movem.l d2-d7/a2-a6,-(sp)
    move.l d0,d7
    movea.l 4.w,a6
    jsr -132(a6)
    movea.l 40(sp),a6
    bsr.w m21db_chain
    tst.l d0
    beq.s m21db_witness_invalid
    move.l 34(a6),d0             ; gb_ActiView
    cmpi.l #4096,d0
    blo.s m21db_witness_invalid
    btst #0,d0
    bne.s m21db_witness_invalid
    movea.l d0,a0
    move.l (a0),d0
    cmp.l 12(a4),d0
    bne.s m21db_witness_invalid
    moveq #4,d6
    and.w 16(a0),d6              ; View.Modes LACE
    moveq #4,d0
    and.w 158(a6),d0             ; gb_Modes corroborates field selection
    cmp.l d6,d0
    bne.s m21db_witness_invalid
    tst.l d7
    bne.s m21db_witness_lace_cmp
    move.l d6,M21DB_LACE(a4)
    bra.s m21db_witness_lof
m21db_witness_lace_cmp:
    cmp.l M21DB_LACE(a4),d6
    bne.s m21db_witness_invalid
m21db_witness_lof:
    movea.l 4(a0),a0             ; View.LOFCprList
    move.l 50(a6),d0             ; gb_LOFlist raw address
    lea M21DB_LOF(a4),a3
    bsr.w m21db_read_field
    cmpi.l #1,d0
    bne.s m21db_witness_unlock
    tst.l d6
    beq.s m21db_witness_unlock
    movea.l 34(a6),a0
    movea.l 8(a0),a0             ; View.SHFCprList
    move.l 54(a6),d0             ; gb_SHFlist raw address
    lea M21DB_SHF(a4),a3
    bsr.w m21db_read_field
    bra.s m21db_witness_unlock
m21db_witness_invalid:
    moveq #-1,d0
m21db_witness_unlock:
    move.l d0,d6
    movea.l 4.w,a6
    jsr -138(a6)
    move.l d6,d0
    movem.l (sp)+,d2-d7/a2-a6
    rts

; A0 cprlist, D0 exact raw identity, A3 baseline, D6 Lace, D7 compare.
; 18 scratch words (16 ptr halves, 2 modulo). The required mask includes
; ONLY present planes. The physically unused slot of an unequal pair
; need not have an emitted pointer. LACE uses independent field baselines.
m21db_read_field:
    movem.l d2-d7/a2-a5,-(sp)
    lea -36(sp),sp
    movea.l sp,a5
    move.l a0,d1
    cmpi.l #4096,d1
    blo.w m21db_read_invalid
    btst #0,d1
    bne.w m21db_read_invalid
    tst.l (a0)
    bne.w m21db_read_invalid
    cmp.l 4(a0),d0
    bne.w m21db_read_invalid
    cmpi.l #4096,d0
    blo.w m21db_read_invalid
    btst #0,d0
    bne.w m21db_read_invalid
    movea.l d0,a2
    moveq #0,d5
    move.w 8(a0),d5              ; cprlist.MaxCount, trusted live OS object
    beq.w m21db_read_invalid
    subq.l #1,d5
    move.l #$30000,d3           ; modulo words
    move.l 44(a4),d1
    subq.l #1,d1
    cmpi.l #3,d1
    bhi.w m21db_read_invalid
    moveq #0,d0
m21db_mask_pf1:
    bset d0,d3
    addq.l #1,d0
    bset d0,d3
    addq.l #3,d0
    dbf d1,m21db_mask_pf1
    move.l 56(a4),d1
    subq.l #1,d1
    cmpi.l #3,d1
    bhi.w m21db_read_invalid
    moveq #2,d0
m21db_mask_pf2:
    bset d0,d3
    addq.l #1,d0
    bset d0,d3
    addq.l #3,d0
    dbf d1,m21db_mask_pf2
    moveq #0,d4
m21db_scan:
    moveq #0,d0
    move.w (a2)+,d0
    move.w (a2)+,d1
    cmpi.w #$ffff,d0
    bne.s m21db_scan_not_end
    cmpi.w #$fffe,d1
    beq.w m21db_read_invalid
m21db_scan_not_end:
    cmpi.w #$e0,d0
    blo.s m21db_scan_mod
    cmpi.w #$fe,d0
    bhi.s m21db_scan_mod
    btst #0,d0
    bne.s m21db_scan_next
    subi.w #$e0,d0
    bra.s m21db_scan_word
m21db_scan_mod:
    cmpi.w #$108,d0
    beq.s m21db_scan_mod_word
    cmpi.w #$10a,d0
    bne.s m21db_scan_next
m21db_scan_mod_word:
    subi.w #$e8,d0              ; $108 -> 32
m21db_scan_word:
    move.w d1,(a5,d0.w)
    lsr.w #1,d0
    bset d0,d4
    move.l d4,d1
    and.l d3,d1
    cmp.l d3,d1
    beq.s m21db_read_complete
m21db_scan_next:
    dbf d5,m21db_scan
    bra.w m21db_read_invalid
m21db_read_complete:
    moveq #0,d5                 ; physical slot index
m21db_read_plane:
    move.l d5,d4
    add.l d4,d4
    btst d4,d3
    beq.s m21db_read_plane_next
    move.l d5,d1
    lsr.l #1,d1
    btst #0,d5
    bne.s m21db_read_pf2
    movea.l 16(a4),a2
    movea.l 4(a2),a2
    bra.s m21db_read_pf
m21db_read_pf2:
    movea.l 68(a4),a2
m21db_read_pf:
    move.l (a5,d5.l*4),d0
    sub.l 8(a2,d1.l*4),d0
    tst.l d7
    bne.s m21db_read_cmp
    cmpi.l #-32,d0               ; AGA fetch alignment witness from R5
    blt.s m21db_read_invalid
    moveq #32,d1
    tst.l d6
    beq.s m21db_read_bound
    moveq #0,d2
    move.w (a2),d2               ; interlaced field may start next row
    add.l d2,d1
m21db_read_bound:
    cmp.l d1,d0
    bgt.s m21db_read_invalid
    btst #0,d0
    bne.s m21db_read_invalid
    move.l d0,(a3,d5.l*4)
    bra.s m21db_read_plane_next
m21db_read_cmp:
    cmp.l (a3,d5.l*4),d0
    bne.s m21db_read_mismatch
m21db_read_plane_next:
    addq.l #1,d5
    cmpi.l #8,d5
    blo.s m21db_read_plane
    move.l 32(a5),d0
    tst.l d7
    bne.s m21db_read_modcmp
    move.l d0,32(a3)
    bra.s m21db_read_match
m21db_read_modcmp:
    cmp.l 32(a3),d0
    bne.s m21db_read_mismatch
m21db_read_match:
    moveq #1,d0
    bra.s m21db_read_out
m21db_read_mismatch:
    moveq #0,d0
    bra.s m21db_read_out
m21db_read_invalid:
    moveq #-1,d0
m21db_read_out:
    lea 36(sp),sp
    movem.l (sp)+,d2-d7/a2-a5
    rts
