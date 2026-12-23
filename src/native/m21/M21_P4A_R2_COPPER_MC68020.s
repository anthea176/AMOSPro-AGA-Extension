; AGA_NATIVE_MIN_CPU: MC68020
; Read-only observation of top private progressive viewport's merged LOF.
; D0=0 capture baseline relative fetch addresses/modulos; D0=1 compare.
; No writes to Copper, no inferred DMA retirement. Only the first complete
; group of BPL pointer words and modulo words is observed (not Copper PC).
; GfxBase ActiView+34, LOFlist+50; View ViewPort+0, LOFCprList+4;
; cprlist Next+0,start+4,MaxCount+8. NDK V39 documented layouts.
m21p4r2_verify:
    movem.l d2-d7/a2-a6,-(sp)
    move.l d0,d7
    movea.l 4.w,a6
    jsr -132(a6)                ; Forbid: no task switches while reading
    bsr.w m21p4r2_read
    move.l d0,d6
    movea.l 4.w,a6
    jsr -138(a6)
    tst.l d6
    beq.s m21p4r2_report_bad
    tst.l d7
    bne.s m21p4r2_out
    lea m21p4r2_baseline(pc),a0
    moveq #m21p4r2_baseline_end-m21p4r2_baseline,d0
    bsr.w m21d_write
    bra.s m21p4r2_out
m21p4r2_report_bad:
    move.l m21p4r2_stage,d0
    lea m21p4r2_stage_hex,a1
    bsr.w m21d_hex8
    lea m21p4r2_bad,a0
    moveq #m21p4r2_bad_end-m21p4r2_bad,d0
    bsr.w m21d_write
m21p4r2_out:
    move.l d6,d0
    movem.l (sp)+,d2-d7/a2-a6
    rts

m21p4r2_read:
    move.l #1,m21p4r2_stage
    movea.l m21d_gfxbase,a6
    move.l 34(a6),d0
    beq.w m21p4r2_read_bad
    btst #0,d0
    bne.w m21p4r2_read_bad
    movea.l d0,a0
    move.l (a0),d0
    cmp.l m21d_context+12,d0    ; scan only our first viewport
    bne.w m21p4r2_read_bad
    move.l #2,m21p4r2_stage
    move.l 4(a0),d0
    beq.w m21p4r2_read_bad
    btst #0,d0
    bne.w m21p4r2_read_bad
    movea.l d0,a0
    tst.l (a0)
    bne.w m21p4r2_read_bad
    move.l 4(a0),d0
    cmp.l 50(a6),d0
    bne.w m21p4r2_read_bad
    cmpi.l #4096,d0
    blo.w m21p4r2_read_bad
    btst #0,d0
    bne.w m21p4r2_read_bad
    movea.l d0,a2
    moveq #0,d5
    move.w 8(a0),d5
    beq.w m21p4r2_read_bad
    ; A diagnostic work bound, not a graphics API limit.
    cmpi.l #4096,d5
    bls.s m21p4r2_limit
    move.l #4096,d5
m21p4r2_limit:
    move.l #3,m21p4r2_stage
    subq.l #1,d5
    lea m21p4r2_values,a3      ; 16 pointer words + 2 modulo words
    moveq #0,d4                ; seen bit mask
m21p4r2_scan:
    moveq #0,d0
    move.w (a2)+,d0
    move.w (a2)+,d1
    cmpi.w #$ffff,d0
    bne.s m21p4r2_not_end
    cmpi.w #$fffe,d1
    beq.w m21p4r2_read_bad
m21p4r2_not_end:
    cmpi.w #$e0,d0
    blo.s m21p4r2_other
    cmpi.w #$fe,d0
    bhi.s m21p4r2_other
    btst #0,d0
    bne.s m21p4r2_next
    subi.w #$e0,d0
    bra.s m21p4r2_word
m21p4r2_other:
    cmpi.w #$108,d0
    beq.s m21p4r2_mod
    cmpi.w #$10a,d0
    bne.s m21p4r2_next
m21p4r2_mod:
    subi.w #$e8,d0             ; $108 -> 32, $10a -> 34
m21p4r2_word:
    move.w d1,(a3,d0.w)
    lsr.w #1,d0
    bset d0,d4
    cmpi.l #$3ffff,d4
    beq.s m21p4r2_complete
m21p4r2_next:
    dbf d5,m21p4r2_scan
    bra.w m21p4r2_read_bad
m21p4r2_complete:
    move.l #4,m21p4r2_stage
    ; Check the eight values against actual plane addresses, independently
    ; for odd PF1 and even PF2. Keep the original small fetch displacement
    ; per plane (AGA mode/prefetch), never infer an address from a palette.
    movea.l m21d_context+16,a0
    movea.l 4(a0),a4
    lea 8(a4),a4
    ifd M21_P4B
    movea.l m21d_context+68,a5
    else
    movea.l m21d_context+8,a5
    endc
    lea 8(a5),a5
    lea m21p4r2_offsets,a1
    moveq #7,d5
m21p4r2_plane:
    move.l (a3)+,d0
    sub.l (a4)+,d0
    tst.l d7
    bne.s m21p4r2_compare
    cmpi.l #-32,d0
    blt.s m21p4r2_read_bad
    cmpi.l #32,d0
    bgt.s m21p4r2_read_bad
    btst #0,d0
    bne.s m21p4r2_read_bad
    move.l d0,(a1)+
    bra.s m21p4r2_plane_next
m21p4r2_compare:
    cmp.l (a1)+,d0
    bne.s m21p4r2_read_bad
m21p4r2_plane_next:
    exg a4,a5
    dbf d5,m21p4r2_plane
    move.l #5,m21p4r2_stage
    move.l m21p4r2_mods,d0
    tst.l d7
    bne.s m21p4r2_compare_mod
    move.l d0,m21p4r2_savedmods
    bra.s m21p4r2_read_ok
m21p4r2_compare_mod:
    cmp.l m21p4r2_savedmods,d0
    bne.s m21p4r2_read_bad
m21p4r2_read_ok:
    moveq #1,d0
    rts
m21p4r2_read_bad:
    moveq #0,d0
    rts

m21p4r2_baseline: dc.b "P4R2 COPPER BASELINE: 8 PTR + 2 MOD",10
m21p4r2_baseline_end:
    even
