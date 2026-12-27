; AGA_NATIVE_MIN_CPU: MC68020
; Selected R3 Safe descriptor, same bank lookup/parser/painter as alpha34.
; AP20 wrappers preserve AMOS registers and consume args on every refusal.
m21_image_bank:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #12,d7
    bra.s m21_image_entry
m21_image_region:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #28,d7
m21_image_entry:
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.w m21_image_bad
    movea.l a0,a4
    cmpi.l #3,(a4)
    bne.w m21_image_bad
    cmpi.l #1,M21A36D_DBSTATE(a4)
    bne.w m21_image_bad
    cmpi.l #1,96(a4)
    bne.w m21_image_bad
    move.l 100(a4),d0
    beq.w m21_image_bad
    lea 108(a4),a2
    lea 144(a4),a1
    cmp.l 28(a2),d0
    bne.w m21_image_bad
    cmp.l 28(a1),d0
    bne.w m21_image_bad
    move.l M21A36D_SELECT(a4),d0
    cmpi.l #1,d0
    beq.s m21_image_selected
    cmpi.l #2,d0
    bne.w m21_image_bad
    exg a2,a1
    tst.l 192(a4)             ; PF2 already published
    bne.w m21_image_bad
m21_image_selected:
    cmpi.l #1,32(a2)
    bne.w m21_image_bad
    ; Check R3 physical descriptors and mutual non-aliasing. A3 holds args.
    move.l a3,-(sp)
    movea.l a1,a3
    bsr.w m21db_disjoint
    movea.l (sp)+,a3
    tst.l d0
    beq.w m21_image_bad
    move.l M21A36D_SELECT(a4),d0
    cmpi.l #1,d0
    beq.s m21_image_log1
    move.l M21_LOG2(a4),d0
    bra.s m21_image_log
m21_image_log1:
    move.l M21_LOG1(a4),d0
m21_image_log:
    cmpi.l #1,d0
    blo.s m21_image_bad
    cmp.l 12(a2),d0
    bhi.s m21_image_bad
    ifd HWARF_DPF2E
    cmpi.l #12,d7
    beq.s m21e_image_full_mark
    ifd HWARF_DPF2F
    movem.l d0-d3,-(sp)          ; preserve incoming mode in D3
    move.l 4(a3),d0             ; destination X
    move.l (a3),d1              ; destination Y
    move.l 12(a3),d2            ; crop width
    move.l 8(a3),d3             ; crop height
    bsr.w m21f_mark_size
    movem.l (sp)+,d0-d3
    else
    move.l (a3),d0              ; destination Y
    move.l 8(a3),d1             ; crop height
    bsr.w m21e_mark_height
    endc
    bra.s m21e_image_marked
m21e_image_full_mark:
    ifd HWARF_DPF2F
    bsr.w m21f_mark_full
    else
    bsr.w m21e_mark_full
    endc
m21e_image_marked:
    endc
    movea.l a4,a0
    movea.l a2,a1
    cmpi.l #12,d7
    bne.s m21_image_crop
    bsr.w m21_image_full_body
    bra.s m21_image_done
m21_image_crop:
    bsr.w m21_image_crop_body
m21_image_done:
    tst.l d3
    beq.s m21_image_out
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.s m21_image_out
    move.l #1,M21A36D_PF2DIRTY(a4)
    bra.s m21_image_out
m21_image_bad:
    adda.l d7,a3
    moveq #0,d3
m21_image_out:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
m21_image_full_body:
    incbin "hwarf_dpf_full.bin"
m21_image_crop_body:
    incbin "hwarf_dpf_crop.bin"
