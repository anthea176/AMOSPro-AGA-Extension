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
    ifd HWARF_DPF2A_R3
M21DB_STAGE2    equ 584          ; second detached PF1 descriptor (36 bytes)
M21DB_STAGEIDX  equ 620          ; logical page parity, physical front always original
    ifd HWARF_DPF2D
M21DB_PROFILE   equ 580          ; reserved 4 bytes after M21_LOG2, diagnostic only
    endc
    endc

; M21 R2 diagnostic build only. A4 is the live owner at each guarded
; site. Trace only a taken failure; normal source assembles byte-exact.
; +564 outer DB-open guard, +568 nested witness/descriptor detail.
m21db_diag_guard macro
    ifd M21_DB_DIAG
    \2 m21db_diag_\4
    else
    \1 \3
    endc
    endm
m21db_diag_stub macro
m21db_diag_\1:
    move.l #\1,\3(a4)
    bra.w \2
    endm

M21A36_DB_OPEN:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    ifd M21_DB_DIAG
    clr.l 564(a4)
    clr.l 568(a4)
    endc
    tst.l M21DB_STATE(a4)
    m21db_diag_guard bne.w,bne.w,m21db_no,101
    tst.l M21DB_ALT2(a4)
    m21db_diag_guard bne.w,bne.w,m21db_no,102              ; retained post-DB close; must close Screen
    cmpi.l #3,(a4)
    m21db_diag_guard bne.w,bne.w,m21db_no,103
    cmpi.l #1,M21DB_TARGET(a4)
    m21db_diag_guard bne.w,bne.w,m21db_no,104
    tst.l M21DB_GRANT1(a4)
    m21db_diag_guard bne.w,bne.w,m21db_no,105
    tst.l M21DB_GRANT2(a4)
    m21db_diag_guard bne.w,bne.w,m21db_no,106
    cmpi.w #780,16(a5)
    m21db_diag_guard blo.w,blo.w,m21db_no,107
    movea.l 4.w,a0
    cmpi.w #672,16(a0)
    m21db_diag_guard blo.w,blo.w,m21db_no,108
    movea.l 16(a4),a0
    move.l 4(a0),d0
    cmp.l M21DB_DRAW1(a4),d0
    m21db_diag_guard bne.w,bne.w,m21db_no,109
    move.l d0,M21DB_ORIGINAL(a4)
    move.l 8(a4),d0
    cmp.l M21DB_DRAW2(a4),d0
    m21db_diag_guard bne.w,bne.w,m21db_no,110
    clr.l M21DB_FRONT(a4)
    clr.l M21DB_PF2FRONT(a4)
    clr.l M21DB_DIRTY(a4)
    bsr.w m21db_live
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_no,111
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
    m21db_diag_guard bne.w,bne.w,m21db_no,112
    ifd HWARF_DPF2A_R3
    ; No ScreenBuffer or DBI allocated: PF1 physical front never changes.
    ; Both logical pages are owned, displayable and always detached.
    clr.l M21DB_STAGEIDX(a4)
    lea M21DB_DESC1ALT(a4),a2
    lea M21DB_SB(a4),a3
    bsr.w m21db_r3_alloc
    tst.l d0
    beq.w m21db_clean_open
    bmi.w m21db_hold
    lea M21DB_STAGE2(a4),a2
    lea M21DB_SB+4(a4),a3
    bsr.w m21db_r3_alloc
    tst.l d0
    beq.w m21db_clean_open
    bmi.w m21db_hold
    ; Preserve original logical page contents in the second detached page.
    movea.l M21DB_ORIGINAL(a4),a0
    movea.l M21DB_STAGE2(a4),a1
    bsr.w m21db_r3_copy
    tst.l d0
    beq.w m21db_hold
    else
    movea.l 4.w,a6
    jsr -666(a6)                ; CreateMsgPort; separate exact Safe / Disp
    move.l d0,M21DB_PORTS(a4)
    m21db_diag_guard beq.w,beq.w,m21db_clean_open,113
    jsr -666(a6)
    move.l d0,M21DB_PORTS+4(a4)
    m21db_diag_guard beq.w,beq.w,m21db_clean_open,114
    cmp.l M21DB_PORTS(a4),d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,115

    lea M21DB_SB(a4),a2
    moveq #1,d2                 ; original borrowed (SB_SCREEN_BITMAP)
m21db_alloc_sb:
    movea.l a5,a6
    movea.l 4(a4),a0
    suba.l a1,a1
    move.l d2,d0
    jsr -768(a6)                ; AllocScreenBuffer
    move.l d0,(a2)+
    m21db_diag_guard beq.w,beq.w,m21db_clean_open,116
    movea.l d0,a3
    tst.l (a3)
    m21db_diag_guard beq.w,beq.w,m21db_hold,117
    tst.l 4(a3)
    m21db_diag_guard beq.w,beq.w,m21db_hold,118
    movea.l 4(a3),a3
    tst.l 22(a3)
    m21db_diag_guard bne.w,bne.w,m21db_hold,119
    tst.l 54(a3)
    m21db_diag_guard bne.w,bne.w,m21db_hold,120
    move.l M21DB_PORTS(a4),22(a3)
    move.l M21DB_PORTS+4(a4),54(a3)
    dbf d2,m21db_alloc_sb
    movea.l M21DB_SB(a4),a0
    move.l (a0),d0
    cmp.l M21DB_ORIGINAL(a4),d0
    m21db_diag_guard bne.w,bne.w,m21db_hold,121
    movea.l M21DB_SB+4(a4),a0
    cmpa.l M21DB_SB(a4),a0
    m21db_diag_guard beq.w,beq.w,m21db_hold,122
    move.l (a0),d0
    cmp.l M21DB_ORIGINAL(a4),d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,123
    cmp.l 8(a4),d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,124
    movea.l d0,a3
    movea.l 48(sp),a6           ; saved GfxBase (see outer MOVEM)
    lea M21DB_DESC1ALT(a4),a2
    move.l 44(a4),d6
    bsr.w m21db_descriptor
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_clean_open,125
    move.l M21DB_DESC1+16(a4),d0
    cmp.l M21DB_DESC1ALT+16(a4),d0
    m21db_diag_guard bne.w,bne.w,m21db_clean_open,126
    move.l M21DB_DESC1+20(a4),d0
    cmp.l M21DB_DESC1ALT+20(a4),d0
    m21db_diag_guard bne.w,bne.w,m21db_clean_open,127
    lea M21DB_DESC1ALT(a4),a2
    lea M21DB_DESC1(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,128
    lea M21DB_DESC2(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,129

    endc
    move.l 48(a4),d0
    move.l 52(a4),d1
    move.l 56(a4),d2
    moveq #3,d3                 ; BMF_CLEAR|BMF_DISPLAYABLE
    suba.l a0,a0
    jsr -918(a6)                ; AllocBitMap independent PF2 alternate
    move.l d0,M21DB_ALT2(a4)
    m21db_diag_guard beq.w,beq.w,m21db_clean_open,130
    cmp.l M21DB_ORIGINAL(a4),d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,131
    cmp.l 8(a4),d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,132
    cmp.l M21DB_DESC1ALT(a4),d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,133
    ifd HWARF_DPF2A_R3
    cmp.l M21DB_STAGE2(a4),d0
    beq.w m21db_hold
    endc
    movea.l d0,a3
    lea M21DB_DESC2ALT(a4),a2
    move.l 56(a4),d6
    bsr.w m21db_descriptor
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_clean_open,134
    move.l M21DB_DESC2+16(a4),d0
    cmp.l M21DB_DESC2ALT+16(a4),d0
    m21db_diag_guard bne.w,bne.w,m21db_clean_open,135
    move.l M21DB_DESC2+20(a4),d0
    cmp.l M21DB_DESC2ALT+20(a4),d0
    m21db_diag_guard bne.w,bne.w,m21db_clean_open,136
    lea M21DB_DESC2ALT(a4),a2
    lea M21DB_DESC1(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,137
    lea M21DB_DESC1ALT(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,138
    lea M21DB_DESC2(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,139
    ifd HWARF_DPF2A_R3
    lea M21DB_DESC2ALT(a4),a2
    lea M21DB_STAGE2(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.w m21db_hold
    endc
    ifd M21_DPF_PAD
    lea M21DB_DESC1ALT(a4),a2
    move.l M21_LOG1(a4),d0
    bsr.w m21r3_clear_padding
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,143
    lea M21DB_DESC2ALT(a4),a2
    move.l M21_LOG2(a4),d0
    bsr.w m21r3_clear_padding
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,144
    endif
    ; Keep physical witnesses synchronized before granting both fresh backs.
    bsr.w m21db_live
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,140
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    m21db_diag_guard bne.w,bne.w,m21db_hold,141
    bsr.w m21db_empty
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,142
    ifd HWARF_DPF2E
    bsr.w m21e_init
    ifd HWARF_DPF2F
    bsr.w m21f_init
    endc
    endc
    move.l #1,M21DB_STATE(a4)
    bsr.w m21db_grant
    bra.w m21db_ok

m21db_clean_open:
    movea.l 48(sp),a6
    ; No CSB / PF2 publication ever attempted at this point.
    bsr.w m21db_live
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,151
    bsr.w m21db_empty
    tst.l d0
    m21db_diag_guard beq.w,beq.w,m21db_hold,152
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
    ifd HWARF_DPF2E
    ifd HWARF_DPF2F
    bsr.w m21f_free
    endc
    bsr.w m21e_free
    endc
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
    ifd HWARF_DPF2A_R3
    tst.l M21DB_STAGEIDX(a4)
    beq.s m21db_grant1
    lea M21DB_STAGE2(a4),a1
    else
    tst.l M21DB_FRONT(a4)
    beq.s m21db_grant1
    lea M21DB_DESC1(a4),a1
    endc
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
    m21db_diag_guard blo.w,blo.w,m21db_desc_no,201
    btst #0,d0
    m21db_diag_guard bne.w,bne.w,m21db_desc_no,202
    movea.l a3,a0
    moveq #12,d1
    jsr -960(a6)
    andi.l #14,d0
    cmpi.l #10,d0
    m21db_diag_guard bne.w,bne.w,m21db_desc_no,203
    movea.l a3,a0
    moveq #4,d1
    jsr -960(a6)
    cmp.l d6,d0
    m21db_diag_guard bne.s,bne.w,m21db_desc_no,204
    cmp.b 5(a3),d0
    m21db_diag_guard bne.s,bne.w,m21db_desc_no,205
    movea.l a3,a0
    moveq #8,d1
    jsr -960(a6)
    cmp.l 36(a4),d0
    m21db_diag_guard blo.s,blo.w,m21db_desc_no,206
    movea.l a3,a0
    moveq #0,d1
    jsr -960(a6)
    cmp.l 40(a4),d0
    m21db_diag_guard blo.s,blo.w,m21db_desc_no,207
    moveq #0,d2
    move.w 2(a3),d2
    cmp.l d2,d0
    m21db_diag_guard bne.s,bne.w,m21db_desc_no,208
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
    ifd M21_DB_DIAG
    tst.l d0
    bne.s m21db_desc_done
    move.l #219,568(a4)
m21db_desc_done:
    endc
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

    ifd M21_DPF_PAD
; A2 physical descriptor, D0 logical depth. Validate full allocation
; and intra-bitmap disjointness before touching any padding plane.
; Called only on exclusively owned planes before attach/grant.
m21r3_clear_padding:
    movem.l d1-d7/a0-a6,-(sp)
    move.l d0,d7
    cmpi.l #1,d7
    blo.w m21r3_pad_no
    cmp.l 12(a2),d7
    bhi.w m21r3_pad_no
    bsr.w m21t_meta
    tst.l d0
    beq.w m21r3_pad_no
    move.l 16(a2),d2
    mulu.w 22(a2),d2
    cmp.l 24(a2),d2
    bne.w m21r3_pad_no
    movea.l (a2),a3
    lea 8(a3),a1
    move.l 12(a2),d6
    subq.l #1,d6
m21r3_pad_outer:
    tst.l d6
    beq.s m21r3_pad_checked
    move.l (a1)+,d0
    move.l d0,d1
    add.l 24(a2),d1
    movea.l a1,a0
    move.l d6,d3
    subq.l #1,d3
m21r3_pad_inner:
    move.l (a0)+,d2
    cmp.l d1,d2
    bhs.s m21r3_pad_next
    add.l 24(a2),d2
    cmp.l d2,d0
    blo.s m21r3_pad_no
m21r3_pad_next:
    dbf d3,m21r3_pad_inner
    subq.l #1,d6
    bra.s m21r3_pad_outer
m21r3_pad_checked:
    move.l 12(a2),d6
    sub.l d7,d6
    beq.s m21r3_pad_ok
    ; Check both ends of each physical allocation using Exec TypeOfMem.
    movea.l a6,a5
    movea.l 4.w,a6
    cmpi.w #534,16(a6)
    blo.s m21r3_pad_no
    lea 8(a3),a4
    move.l 12(a2),d4
m21r3_pad_chip:
    move.l (a4)+,d5
    movea.l d5,a1
    jsr -534(a6)
    btst #1,d0
    beq.s m21r3_pad_no
    add.l 24(a2),d5
    subq.l #1,d5
    movea.l d5,a1
    jsr -534(a6)
    btst #1,d0
    beq.s m21r3_pad_no
    subq.l #1,d4
    bne.s m21r3_pad_chip
    movea.l a5,a6
    jsr -228(a6)                ; WaitBlit before CPU writes
    lea 8(a3,d7.l*4),a1
m21r3_pad_plane:
    movea.l (a1)+,a0
    move.l 24(a2),d2
    lsr.l #1,d2
m21r3_pad_word:
    clr.w (a0)+
    subq.l #1,d2
    bne.s m21r3_pad_word
    subq.l #1,d6
    bne.s m21r3_pad_plane
m21r3_pad_ok:
    moveq #1,d0
    bra.s m21r3_pad_out
m21r3_pad_no:
    moveq #0,d0
m21r3_pad_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
    endif

; A4 owner, A5 Intuition, A6 Gfx preserved. Actual OS chain, original
; pointers and mode bits must agree, no inferred write grants.
m21db_live:
    bsr.w m21db_chain
    tst.l d0
    beq.s m21db_live_out
    movea.l a4,a0
    bsr.w M21A36_PALETTE_VERIFY
    ifd M21_DB_DIAG
    tst.l d0
    bne.s m21db_live_out
    move.l #230,568(a4)
    endc
m21db_live_out:
    rts
m21db_chain:
    cmpi.l #3,(a4)
    m21db_diag_guard bne.s,bne.w,m21db_chain_bad,221
    movea.l 12(a4),a0
    move.l 36(a0),d0
    cmp.l 16(a4),d0
    m21db_diag_guard bne.s,bne.w,m21db_chain_bad,222
    move.w 32(a0),d0
    andi.w #$440,d0
    cmpi.w #$440,d0
    m21db_diag_guard bne.s,bne.w,m21db_chain_bad,223
    movea.l 16(a4),a0
    lea 64(a4),a1
    cmpa.l (a0),a1
    m21db_diag_guard bne.s,bne.w,m21db_chain_bad,224
    tst.l (a1)
    m21db_diag_guard bne.s,bne.w,m21db_chain_bad,225
    tst.l 8(a1)
    m21db_diag_guard bne.s,bne.w,m21db_chain_bad,226
    move.l 8(a4),d0
    tst.l M21DB_PF2FRONT(a4)
    beq.s m21db_chain_2
    move.l M21DB_ALT2(a4),d0
m21db_chain_2:
    cmp.l 4(a1),d0
    m21db_diag_guard bne.s,bne.w,m21db_chain_bad,227
    move.l M21DB_ORIGINAL(a4),d0
    tst.l M21DB_FRONT(a4)
    beq.s m21db_chain_1
    movea.l M21DB_SB+4(a4),a1
    move.l (a1),d0
m21db_chain_1:
    cmp.l 4(a0),d0
    m21db_diag_guard bne.s,bne.w,m21db_chain_bad,228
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
    ifd HWARF_DPF2A_R3
    ; No physical PF1 exchange. Seal both grants at caller, verify the
    ; original screen is still displayed, copy the selected detached page.
    bsr.w m21db_live
    tst.l d0
    beq.w m21db_exchange_bad
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.w m21db_exchange_bad
    jsr -228(a6)                 ; previous DMA completed
    ifd HWARF_DPF2E
    ifd HWARF_DPF2F
    bsr.w m21f_prepare
    else
    bsr.w m21e_prepare
    endc
    endc
    ifd HWARF_DPF2D
    clr.l M21DB_PROFILE(a4)
    jsr -384(a6)                 ; just before WaitBOVP
    bsr.w m21db_profile_sample
    endc
    movea.l 12(a4),a0
    jsr -402(a6)                 ; start copy after visible viewport
    ifd HWARF_DPF2A_R4
    ; A level-based WaitBOVP can return twice during the same bottom
    ; interval. Keep the final WaitTOF unless a field wrap is observed
    ; across the synchronous copy. VBeamPos is public and read-only.
    jsr -384(a6)                 ; VBeamPos, signed LONG in D0
    ifd HWARF_DPF2D
    bsr.w m21db_profile_sample    ; after WaitBOVP
    endc
    move.l d0,d2                 ; copy helper preserves D2
    endc
    movea.l M21DB_DESC1ALT(a4),a0
    tst.l M21DB_STAGEIDX(a4)
    beq.s m21db_r3_publish
    movea.l M21DB_STAGE2(a4),a0
m21db_r3_publish:
    movea.l M21DB_ORIGINAL(a4),a1
    ifd HWARF_DPF2E
    ifd HWARF_DPF2F
    bsr.w m21f_copy
    else
    bsr.w m21e_copy
    endc
    else
    bsr.w m21db_r3_copy
    endc
    tst.l d0
    beq.w m21db_exchange_bad
    ifd HWARF_DPF2A_R4
    jsr -384(a6)                 ; after WaitBlit and full-plane acceptance
    ifd HWARF_DPF2D
    bsr.w m21db_profile_sample
    moveq #0,d3                  ; WaitTOF did not run (yet)
    endc
    cmpi.l #511,d2               ; unsigned bounds also reject negative values
    bhi.s m21db_r4_wait_tof
    cmpi.l #511,d0
    bhi.s m21db_r4_wait_tof
    sub.l d0,d2
    cmpi.l #3,d2                 ; conservative margin over +/-1-line sampling
    bge.s m21db_r4_paced         ; earlier beam line: observed field wrap
m21db_r4_wait_tof:
    ifd HWARF_DPF2D
    moveq #1,d3
    endc
    endc
    jsr -270(a6)                 ; pace presentation, not a Safe substitute
    ifd HWARF_DPF2A_R4
m21db_r4_paced:
    ifd HWARF_DPF2D
    jsr -384(a6)                 ; final observation, even if WaitTOF skipped
    bsr.w m21db_profile_sample
    tst.l M21DB_PROFILE(a4)
    bmi.s m21db_profile_done
    tst.l d3
    beq.s m21db_profile_done
    ori.l #$10000000,M21DB_PROFILE(a4)
m21db_profile_done:
    endc
    endc
    bsr.w m21db_live
    tst.l d0
    beq.w m21db_exchange_bad
    moveq #1,d0
    bsr.w m21db_witness
    cmpi.l #1,d0
    bne.w m21db_exchange_bad
    ifd HWARF_DPF2E
    ifd HWARF_DPF2F
    bsr.w m21f_commit
    else
    bsr.w m21e_commit
    endc
    endc
    eori.l #1,M21DB_STAGEIDX(a4) ; only after DMA complete and witness
    moveq #1,d0
    bra.w m21db_exchange_out
    else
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
    ifd HWARF_DPF2A_R2
    ; V40 ChangeVPBitMap applies single-bitmap plane deltas before
    ; ScrollVPort repairs DPF interleaving. Start the two public calls
    ; at the next top of frame, not at an arbitrary point after BOVP.
    ; WaitTOF may yield; preserve the selected ScreenBuffer in A2.
    ; No Forbid, private semaphore, or replacement of Safe/Disp.
    movea.l a1,a2
    jsr -270(a6)                 ; WaitTOF, GfxBase still in A6
    movea.l a2,a1
    endc
    movea.l 4(a4),a0
    movea.l a5,a6
    jsr -780(a6)                 ; ChangeScreenBuffer
    tst.l d0
    beq.w m21db_exchange_refused
    eori.l #1,M21DB_FRONT(a4)
    movea.l 40(sp),a6
    ifd HWARF_DPF2A
    ; Experimental R2-style immediate refresh. Avoid walking the active
    ; Copper list between CSB success and ScrollVPort. Keep R5's pre-CSB
    ; witness and final post-Safe/Disp witness. Never refresh a refused CSB.
    movea.l 12(a4),a0
    jsr -588(a6)
    else
    moveq #1,d0
    bsr.w m21db_witness
    tst.l d0
    bmi.w m21db_exchange_bad
    bne.s m21db_exchange_poll
    ; R4/R5: only recompute if actual observed pointer/modulo mismatch.
    movea.l 12(a4),a0
    jsr -588(a6)                 ; ScrollVPort
    endc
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
    endc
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
    ifd HWARF_DPF2A_R3
    movea.l d0,a0
    jsr -924(a6)                 ; detached PF1 allocation never displayed
    else
    movea.l d0,a1
    movea.l 4(a4),a0
    movea.l a5,a6
    jsr -774(a6)
    endc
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

    ifd HWARF_DPF2A_R3
; Allocate one detached PF1 page. A2 descriptor, A3 owner slot.
; D0 1 success, 0 clean allocation/geometry failure, -1 alias/uncertain.
m21db_r3_alloc:
    movem.l d2-d7/a2-a3,-(sp)
    move.l 36(a4),d0
    move.l 40(a4),d1
    move.l 44(a4),d2
    moveq #3,d3                 ; BMF_CLEAR|BMF_DISPLAYABLE
    suba.l a0,a0
    jsr -918(a6)                ; AllocBitMap
    move.l d0,(a3)
    beq.w m21db_r3_alloc_no
    cmp.l M21DB_ORIGINAL(a4),d0
    beq.w m21db_r3_alloc_hold
    cmp.l 8(a4),d0
    beq.w m21db_r3_alloc_hold
    cmp.l M21DB_SB(a4),d0
    bne.s m21db_r3_alloc_distinct
    lea M21DB_SB(a4),a0
    cmpa.l a0,a3                 ; first slot naturally equals itself
    bne.w m21db_r3_alloc_hold
m21db_r3_alloc_distinct:
    movea.l d0,a3
    move.l 44(a4),d6
    bsr.w m21db_descriptor
    tst.l d0
    beq.s m21db_r3_alloc_no
    lea M21DB_DESC1(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.s m21db_r3_alloc_hold
    lea M21DB_DESC2(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.s m21db_r3_alloc_hold
    lea M21DB_STAGE2(a4),a0
    cmpa.l a0,a2
    bne.s m21db_r3_alloc_pad
    lea M21DB_DESC1ALT(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.s m21db_r3_alloc_hold
m21db_r3_alloc_pad:
    ; Clear any padded planes only after all known allocations are disjoint.
    ; AllocBitMap BMF_DISPLAYABLE supplies Chip; m21r3_clear_padding
    ; additionally checks self-overlap and physical padding geometry.
    move.l M21_LOG1(a4),d0
    bsr.w m21r3_clear_padding
    tst.l d0
    beq.s m21db_r3_alloc_hold
    moveq #1,d0
    bra.s m21db_r3_alloc_out
m21db_r3_alloc_no:
    moveq #0,d0
    bra.s m21db_r3_alloc_out
m21db_r3_alloc_hold:
    moveq #-1,d0
m21db_r3_alloc_out:
    movem.l (sp)+,d2-d7/a2-a3
    rts

; Copy distinct validated PF1 surfaces, including physical padding planes.
; D0 returns 1 only when all planes were accepted and DMA has completed.
; BltBitMap V39 (A0/A1, D0-D7, A2=NULL); minterm $C0 source copy.
; Both descriptors were validated at allocation; no partial rectangles
; or caller-supplied pointers. Fixed front copy can tear if DMA crosses
; the beam: it does not claim atomic presentation.
m21db_r3_copy:
    movem.l d2-d7/a2,-(sp)
    moveq #0,d0
    moveq #0,d1
    moveq #0,d2
    moveq #0,d3
    move.l 36(a4),d4
    move.l 40(a4),d5
    move.l #$c0,d6
    moveq #1,d7
    move.l 44(a4),d0
    lsl.l d0,d7
    subq.l #1,d7
    moveq #0,d0
    suba.l a2,a2
    jsr -30(a6)                 ; graphics.BltBitMap
    move.l d0,d7
    jsr -228(a6)                ; WaitBlit even on partial acceptance
    moveq #0,d0
    cmp.l 44(a4),d7
    bne.s m21db_r3_copy_out
    moveq #1,d0
m21db_r3_copy_out:
    movem.l (sp)+,d2-d7/a2
    rts
    ifd HWARF_DPF2D
; Four 7-bit samples (beam line / 4), chronological, sticky invalid.
; Preserve raw D0 for the unchanged R4 pacing decision; D1 preserved.
m21db_profile_sample:
    movem.l d0-d1,-(sp)
    move.l M21DB_PROFILE(a4),d1
    bmi.s m21db_profile_sample_out
    cmpi.l #511,d0
    bhi.s m21db_profile_sample_bad
    lsr.l #2,d0
    lsl.l #7,d1
    or.l d0,d1
    move.l d1,M21DB_PROFILE(a4)
    bra.s m21db_profile_sample_out
m21db_profile_sample_bad:
    move.l #-1,M21DB_PROFILE(a4)
m21db_profile_sample_out:
    movem.l (sp)+,d0-d1
    rts
    endc
    endc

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
    m21db_diag_guard beq.s,beq.w,m21db_witness_invalid,241
    move.l 34(a6),d0             ; gb_ActiView
    cmpi.l #4096,d0
    m21db_diag_guard blo.s,blo.w,m21db_witness_invalid,242
    btst #0,d0
    m21db_diag_guard bne.s,bne.w,m21db_witness_invalid,243
    movea.l d0,a0
    move.l (a0),d0
    cmp.l 12(a4),d0
    m21db_diag_guard bne.s,bne.w,m21db_witness_invalid,244
    moveq #4,d6
    and.w 16(a0),d6              ; View.Modes LACE
    moveq #4,d0
    and.w 158(a6),d0             ; gb_Modes corroborates field selection
    cmp.l d6,d0
    m21db_diag_guard bne.s,bne.w,m21db_witness_invalid,245
    tst.l d7
    bne.s m21db_witness_lace_cmp
    move.l d6,M21DB_LACE(a4)
    bra.s m21db_witness_lof
m21db_witness_lace_cmp:
    cmp.l M21DB_LACE(a4),d6
    m21db_diag_guard bne.s,bne.w,m21db_witness_invalid,246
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
    m21db_diag_guard blo.w,blo.w,m21db_read_invalid,261
    btst #0,d1
    m21db_diag_guard bne.w,bne.w,m21db_read_invalid,262
    tst.l (a0)
    m21db_diag_guard bne.w,bne.w,m21db_read_invalid,263
    cmp.l 4(a0),d0
    m21db_diag_guard bne.w,bne.w,m21db_read_invalid,264
    cmpi.l #4096,d0
    m21db_diag_guard blo.w,blo.w,m21db_read_invalid,265
    btst #0,d0
    m21db_diag_guard bne.w,bne.w,m21db_read_invalid,266
    movea.l d0,a2
    moveq #0,d5
    move.w 8(a0),d5              ; cprlist.MaxCount, trusted live OS object
    m21db_diag_guard beq.w,beq.w,m21db_read_invalid,267
    subq.l #1,d5
    move.l #$30000,d3           ; modulo words
    move.l 44(a4),d1
    subq.l #1,d1
    cmpi.l #3,d1
    m21db_diag_guard bhi.w,bhi.w,m21db_read_invalid,268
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
    m21db_diag_guard bhi.w,bhi.w,m21db_read_invalid,269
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
    m21db_diag_guard beq.w,beq.w,m21db_read_invalid,270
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
    m21db_diag_guard bra.w,bra.w,m21db_read_invalid,271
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
    m21db_diag_guard blt.s,blt.w,m21db_read_invalid,281
    moveq #32,d1
    tst.l d6
    beq.s m21db_read_bound
    moveq #0,d2
    move.w (a2),d2               ; interlaced field may start next row
    add.l d2,d1
m21db_read_bound:
    cmp.l d1,d0
    m21db_diag_guard bgt.s,bgt.w,m21db_read_invalid,282
    btst #0,d0
    m21db_diag_guard bne.s,bne.w,m21db_read_invalid,283
    move.l d0,(a3,d5.l*4)
    bra.s m21db_read_plane_next
m21db_read_cmp:
    cmp.l (a3,d5.l*4),d0
    m21db_diag_guard bne.s,bne.w,m21db_read_mismatch,284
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
    m21db_diag_guard bne.s,bne.w,m21db_read_mismatch,285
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

    ifd M21_DB_DIAG
    m21db_diag_stub 101,m21db_no,564
    m21db_diag_stub 102,m21db_no,564
    m21db_diag_stub 103,m21db_no,564
    m21db_diag_stub 104,m21db_no,564
    m21db_diag_stub 105,m21db_no,564
    m21db_diag_stub 106,m21db_no,564
    m21db_diag_stub 107,m21db_no,564
    m21db_diag_stub 108,m21db_no,564
    m21db_diag_stub 109,m21db_no,564
    m21db_diag_stub 110,m21db_no,564
    m21db_diag_stub 111,m21db_no,564
    m21db_diag_stub 112,m21db_no,564
    m21db_diag_stub 113,m21db_clean_open,564
    m21db_diag_stub 114,m21db_clean_open,564
    m21db_diag_stub 115,m21db_hold,564
    m21db_diag_stub 116,m21db_clean_open,564
    m21db_diag_stub 117,m21db_hold,564
    m21db_diag_stub 118,m21db_hold,564
    m21db_diag_stub 119,m21db_hold,564
    m21db_diag_stub 120,m21db_hold,564
    m21db_diag_stub 121,m21db_hold,564
    m21db_diag_stub 122,m21db_hold,564
    m21db_diag_stub 123,m21db_hold,564
    m21db_diag_stub 124,m21db_hold,564
    m21db_diag_stub 125,m21db_clean_open,564
    m21db_diag_stub 126,m21db_clean_open,564
    m21db_diag_stub 127,m21db_clean_open,564
    m21db_diag_stub 128,m21db_hold,564
    m21db_diag_stub 129,m21db_hold,564
    m21db_diag_stub 130,m21db_clean_open,564
    m21db_diag_stub 131,m21db_hold,564
    m21db_diag_stub 132,m21db_hold,564
    m21db_diag_stub 133,m21db_hold,564
    m21db_diag_stub 134,m21db_clean_open,564
    m21db_diag_stub 135,m21db_clean_open,564
    m21db_diag_stub 136,m21db_clean_open,564
    m21db_diag_stub 137,m21db_hold,564
    m21db_diag_stub 138,m21db_hold,564
    m21db_diag_stub 139,m21db_hold,564
    m21db_diag_stub 140,m21db_hold,564
    m21db_diag_stub 141,m21db_hold,564
    m21db_diag_stub 142,m21db_hold,564
    ifd M21_DPF_PAD
    m21db_diag_stub 143,m21db_hold,564
    m21db_diag_stub 144,m21db_hold,564
    endif
    m21db_diag_stub 151,m21db_hold,564
    m21db_diag_stub 152,m21db_hold,564
    m21db_diag_stub 201,m21db_desc_no,568
    m21db_diag_stub 202,m21db_desc_no,568
    m21db_diag_stub 203,m21db_desc_no,568
    m21db_diag_stub 204,m21db_desc_no,568
    m21db_diag_stub 205,m21db_desc_no,568
    m21db_diag_stub 206,m21db_desc_no,568
    m21db_diag_stub 207,m21db_desc_no,568
    m21db_diag_stub 208,m21db_desc_no,568
    m21db_diag_stub 221,m21db_chain_bad,568
    m21db_diag_stub 222,m21db_chain_bad,568
    m21db_diag_stub 223,m21db_chain_bad,568
    m21db_diag_stub 224,m21db_chain_bad,568
    m21db_diag_stub 225,m21db_chain_bad,568
    m21db_diag_stub 226,m21db_chain_bad,568
    m21db_diag_stub 227,m21db_chain_bad,568
    m21db_diag_stub 228,m21db_chain_bad,568
    m21db_diag_stub 241,m21db_witness_invalid,568
    m21db_diag_stub 242,m21db_witness_invalid,568
    m21db_diag_stub 243,m21db_witness_invalid,568
    m21db_diag_stub 244,m21db_witness_invalid,568
    m21db_diag_stub 245,m21db_witness_invalid,568
    m21db_diag_stub 246,m21db_witness_invalid,568
    m21db_diag_stub 261,m21db_read_invalid,568
    m21db_diag_stub 262,m21db_read_invalid,568
    m21db_diag_stub 263,m21db_read_invalid,568
    m21db_diag_stub 264,m21db_read_invalid,568
    m21db_diag_stub 265,m21db_read_invalid,568
    m21db_diag_stub 266,m21db_read_invalid,568
    m21db_diag_stub 267,m21db_read_invalid,568
    m21db_diag_stub 268,m21db_read_invalid,568
    m21db_diag_stub 269,m21db_read_invalid,568
    m21db_diag_stub 270,m21db_read_invalid,568
    m21db_diag_stub 271,m21db_read_invalid,568
    m21db_diag_stub 281,m21db_read_invalid,568
    m21db_diag_stub 282,m21db_read_invalid,568
    m21db_diag_stub 283,m21db_read_invalid,568
    m21db_diag_stub 284,m21db_read_mismatch,568
    m21db_diag_stub 285,m21db_read_mismatch,568
    endc

    ifd HWARF_DPF2E
    include "HWARF_DPF_DIRTY_MC68020.s"
    endc

    ifd HWARF_DPF2F
    include "HWARF_DPF_RECT_DIRTY_MC68020.s"
    endc
